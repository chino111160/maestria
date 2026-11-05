"""Registra UN punto de medida del site survey (Laboratorio L10, Parte 0) con el nodo RECEPTOR conectado.

Lee las lineas `RX,...` que imprime el receptor (ver p2p_nodo/src/main.cpp), las guarda una a una en
`mediciones_raw.csv` y añade una fila-resumen a `tabla_medidas.csv` con RSSI, SNR y PDR.

Ejemplo (punto 3, 400 m, SF9, sin obstaculo, 90 s):
    python registrar_enlace.py --puerto COM3 --punto 3 --distancia 400 --sf 9 --obstaculo no --duracion 90

Para una prueba que NO debe entrar en el informe, añade  --tipo prueba.

IMPORTANTE: el SF/BW/frecuencia deben coincidir en los DOS nodos. `--ajustar-rx` solo configura el receptor;
el transmisor hay que configurarlo aparte (comando `SET SF n` por su puerto serie). Los ajustes no se guardan al reiniciar.

PDR: se calcula de dos formas porque la numeracion solo permite contar huecos ENTRE paquetes recibidos:
  - PDR_seq    = recibidos / (ultimo n - primer n + 1)   (optimista si el enlace es marginal)
  - PDR_tiempo = recibidos / (duracion / intervalo del transmisor)   (no depende de la numeracion)
    El intervalo NO es fijo: el transmisor espera 2 s despues de cada envio, asi que es 2 s + tiempo en el aire
    (~2,05 s en SF7, ~2,13 s en SF9, ~3,0 s en SF12). Se calcula solo; se puede forzar con --intervalo.
"""
import argparse
import csv
import math
import statistics as st
import sys
import time
from datetime import datetime
from pathlib import Path

import serial

AQUI = Path(__file__).parent
ESPERA_TX_S = 2.0              # el transmisor espera 2 s DESPUES de cada envio (ver p2p_nodo/src/main.cpp)
SOBRECOSTE_TX_S = 0.008        # ~7-8 ms medidos de mas respecto a la formula (SF7 y SF9)


def tiempo_aire_s(bytes_carga, sf, bw_khz, cr=1, preambulo=8):
    """Tiempo en el aire (s) con la formula del fabricante (CRC si, cabecera explicita)."""
    bw = bw_khz * 1000.0
    de = 1 if (sf >= 11 and bw_khz == 125) else 0
    ts = 2 ** sf / bw
    n = 8 + max(math.ceil((8 * bytes_carga - 4 * sf + 28 + 16) / (4 * (sf - 2 * de))) * (cr + 4), 0)
    return (preambulo + 4.25 + n) * ts


def intervalo_tx_s(sf, bw_khz):
    """Intervalo entre paquetes del transmisor: 2 s de espera + tiempo en el aire (carga de ~8 bytes)."""
    return ESPERA_TX_S + tiempo_aire_s(8, sf, bw_khz) + SOBRECOSTE_TX_S
CAMPOS_RAW = ["hora_pc", "tipo", "punto", "distancia_m", "obstaculo", "ms", "seq", "carga", "largo",
              "rssi_dBm", "snr_dB", "err_frec_Hz", "freq_MHz", "SF", "BW_kHz"]
CAMPOS_TABLA = ["fecha", "hora", "tipo", "punto", "distancia_m", "azimut_deg", "obstaculo", "SF", "BW_kHz", "freq_MHz",
                "pot_tx_dBm", "n_rx", "n_esperados_seq", "PDR_seq_pct", "n_esperados_tiempo", "PDR_tiempo_pct",
                "rssi_med_dBm", "rssi_min_dBm", "rssi_max_dBm", "rssi_desv_dB", "snr_med_dB", "snr_min_dB",
                "snr_max_dB", "err_frec_med_Hz", "duracion_s", "reinicios_tx", "notas"]


def abrir(puerto, espera=30):
    fin = time.time() + espera
    while True:
        try:
            return serial.Serial(puerto, 115200, timeout=0.2)
        except serial.SerialException as e:
            if time.time() > fin:
                raise SystemExit(f"No se pudo abrir {puerto}: {e}")
            time.sleep(0.1)


def leer_lineas(s, buf):
    buf += s.read(256)
    lineas = []
    while b"\n" in buf:
        l, buf = buf.split(b"\n", 1)
        lineas.append(l.decode("utf-8", "replace").strip())
    return lineas, buf


def analizar_secuencias(seqs):
    """Devuelve (esperados, reinicios): suma de (ultimo - primero + 1) de cada tramo con numeracion creciente."""
    if not seqs:
        return 0, 0
    tramos, ini, prev, reinicios = [], seqs[0], seqs[0], 0
    for q in seqs[1:]:
        if q < prev:               # el transmisor se reinicio: nuevo tramo
            tramos.append((ini, prev))
            ini, reinicios = q, reinicios + 1
        prev = q
    tramos.append((ini, prev))
    return sum(b - a + 1 for a, b in tramos), reinicios


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--puerto", default="COM3")
    a.add_argument("--punto", required=True, help="numero o nombre del punto (1..6 en la guia)")
    a.add_argument("--distancia", type=float, required=True, help="distancia al nodo fijo en metros")
    a.add_argument("--sf", type=int, help="SF esperado (solo para comprobar; se registra el que reporta el receptor)")
    a.add_argument("--obstaculo", default="no", help="no / nave / ... (descripcion corta)")
    a.add_argument("--azimut", type=float, default=None, help="direccion del punto respecto al nodo fijo (grados, 0=norte)")
    a.add_argument("--duracion", type=float, default=60, help="segundos de medida")
    a.add_argument("--pot-tx", type=float, default=10.0, help="potencia del transmisor en dBm (por defecto 10)")
    a.add_argument("--tipo", default="medida", choices=["medida", "prueba"])
    a.add_argument("--notas", default="")
    a.add_argument("--ajustar-rx", action="store_true", help="envia SET SF/(BW) al receptor antes de medir")
    a.add_argument("--bw", type=float, default=None, help="con --ajustar-rx: ancho de banda en kHz")
    a.add_argument("--intervalo", type=float, default=None, help="intervalo real entre paquetes del transmisor (s); por defecto se calcula segun SF y BW")
    a.add_argument("--salida", default=str(AQUI))
    r = a.parse_args()

    salida = Path(r.salida)
    s = abrir(r.puerto)
    buf = b""
    if r.ajustar_rx:
        if r.sf:
            s.write(f"SET SF {r.sf}\n".encode()); time.sleep(0.4)
        if r.bw:
            s.write(f"SET BW {r.bw}\n".encode()); time.sleep(0.4)
    s.write(b"RESET\n"); time.sleep(0.3)
    s.reset_input_buffer()

    print(f"Midiendo punto {r.punto} ({r.distancia:.0f} m, obstaculo: {r.obstaculo}) durante {r.duracion:.0f} s... Ctrl+C para cortar")
    filas, t0, arranques = [], time.time(), 0
    try:
        while time.time() - t0 < r.duracion:
            lineas, buf = leer_lineas(s, buf)
            for l in lineas:
                if l.startswith("ESP-ROM") or l.startswith("rst:"):
                    arranques += 1
                if not l.startswith("RX,"):
                    continue
                c = l.split(",")
                if len(c) != 11:
                    continue
                try:
                    f = dict(zip(CAMPOS_RAW[5:], [int(c[1]), int(c[2]), c[3], int(c[4]), float(c[5]), float(c[6]),
                                                  float(c[7]), float(c[8]), int(c[9]), float(c[10])]))
                except ValueError:
                    continue
                f["hora"] = datetime.now().strftime("%H:%M:%S")
                filas.append(f)
                print(f"  rx n={f['seq']:>5}  RSSI {f['rssi_dBm']:>6.1f} dBm  SNR {f['snr_dB']:>5.1f} dB  SF{f['SF']} BW{f['BW_kHz']:.0f}")
    except KeyboardInterrupt:
        print("\n(cortado por el usuario)")
    dur = time.time() - t0
    s.close()

    ahora = datetime.now()
    raw = salida / "mediciones_raw.csv"
    nuevo = not raw.exists()
    with open(raw, "a", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        if nuevo:
            w.writerow(CAMPOS_RAW)
        for f in filas:
            w.writerow([f["hora"], r.tipo, r.punto, r.distancia, r.obstaculo] + [f[k] for k in CAMPOS_RAW[5:]])

    n = len(filas)
    sf_ref = filas[-1]["SF"] if filas else (r.sf or 7)
    bw_ref = filas[-1]["BW_kHz"] if filas else (r.bw or 125.0)
    intervalo = r.intervalo if r.intervalo else intervalo_tx_s(sf_ref, bw_ref)
    esp_tiempo = max(1, int(dur / intervalo))
    resumen = {k: "" for k in CAMPOS_TABLA}
    resumen.update(fecha=ahora.strftime("%Y-%m-%d"), hora=ahora.strftime("%H:%M:%S"), tipo=r.tipo, punto=r.punto,
                   distancia_m=r.distancia, azimut_deg="" if r.azimut is None else r.azimut, obstaculo=r.obstaculo,
                   pot_tx_dBm=r.pot_tx, n_rx=n, n_esperados_tiempo=esp_tiempo, duracion_s=round(dur, 1),
                   PDR_tiempo_pct=round(100 * min(n, esp_tiempo) / esp_tiempo, 1), notas=r.notas)
    if n:
        sfs = {f["SF"] for f in filas}
        if len(sfs) > 1:
            print(f"AVISO: el receptor cambio de SF durante la medida ({sorted(sfs)}): revisa los parametros.")
        esp_seq, reinicios = analizar_secuencias([f["seq"] for f in filas])
        rs, sn = [f["rssi_dBm"] for f in filas], [f["snr_dB"] for f in filas]
        resumen.update(SF=filas[-1]["SF"], BW_kHz=filas[-1]["BW_kHz"], freq_MHz=filas[-1]["freq_MHz"],
                       n_esperados_seq=esp_seq, PDR_seq_pct=round(100 * n / esp_seq, 1) if esp_seq else "",
                       rssi_med_dBm=round(st.mean(rs), 1), rssi_min_dBm=min(rs), rssi_max_dBm=max(rs),
                       rssi_desv_dB=round(st.pstdev(rs), 2), snr_med_dB=round(st.mean(sn), 1), snr_min_dB=min(sn),
                       snr_max_dB=max(sn), err_frec_med_Hz=round(st.mean(f["err_frec_Hz"] for f in filas)),
                       reinicios_tx=reinicios)
        if r.sf and filas[-1]["SF"] != r.sf:
            print(f"AVISO: pediste SF{r.sf} pero el receptor usa SF{filas[-1]['SF']}.")
    else:
        resumen.update(PDR_seq_pct="", SF=r.sf or "", notas=(r.notas + " | SIN RECEPCION").strip(" |"))
        print("AVISO: no se recibio ningun paquete (¿fuera de alcance, SF distinto en los nodos o transmisor apagado?)")
    if arranques:
        resumen["notas"] = (resumen["notas"] + f" | el receptor se reinicio {arranques} vez/veces").strip(" |")

    tabla = salida / "tabla_medidas.csv"
    nueva = not tabla.exists()
    with open(tabla, "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=CAMPOS_TABLA)
        if nueva:
            w.writeheader()
        w.writerow(resumen)

    print("\n== Resumen del punto ==")
    print(f"  intervalo del transmisor usado para el PDR por tiempo: {intervalo:.2f} s")
    print(f"  paquetes recibidos: {n}   PDR (por numeracion): {resumen['PDR_seq_pct']} %   PDR (por tiempo): {resumen['PDR_tiempo_pct']} %")
    if n:
        print(f"  RSSI medio {resumen['rssi_med_dBm']} dBm (min {resumen['rssi_min_dBm']}, max {resumen['rssi_max_dBm']}, desv {resumen['rssi_desv_dB']})")
        print(f"  SNR medio {resumen['snr_med_dB']} dB (min {resumen['snr_min_dB']}, max {resumen['snr_max_dB']})")
    print(f"  guardado en {tabla.name} y {raw.name} (tipo: {r.tipo})")


if __name__ == "__main__":
    sys.exit(main())

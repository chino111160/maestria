"""Genera una tabla de medidas SIMULADA (no son datos reales) para probar analizar_medidas.py.

Escribe demo_SIMULADO/tabla_medidas.csv. El modelo (inventado) es log-distancia con sombra gaussiana:
  PL = 31.7 + 10*2.8*log10(d) + N(0,3) dB  (+18 dB tras una nave),  RSSI = 10 + 4 - PL,  PDR logistica en el margen.
"""
import csv
import math
import random
from pathlib import Path

from analizar_medidas import SENS125, SNR_MIN  # noqa: F401  (reutiliza las constantes)

random.seed(7)
PUNTOS = [(1, 100, "no"), (2, 200, "no"), (3, 400, "no"), (4, 600, "no"), (5, 400, "nave"), (6, 600, "nave")]
AZ = {1: 80, 2: 100, 3: 95, 4: 110, 5: 160, 6: 140}
CAMPOS = ["fecha", "hora", "tipo", "punto", "distancia_m", "azimut_deg", "obstaculo", "SF", "BW_kHz", "freq_MHz", "pot_tx_dBm",
          "n_rx", "n_esperados_seq", "PDR_seq_pct", "n_esperados_tiempo", "PDR_tiempo_pct", "rssi_med_dBm", "rssi_min_dBm",
          "rssi_max_dBm", "rssi_desv_dB", "snr_med_dB", "snr_min_dB", "snr_max_dB", "err_frec_med_Hz", "duracion_s",
          "reinicios_tx", "notas"]

carpeta = Path(__file__).parent / "demo_SIMULADO"
carpeta.mkdir(exist_ok=True)
with open(carpeta / "tabla_medidas.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=CAMPOS)
    w.writeheader()
    for sf in (7, 9, 12):
        for p, d, ob in PUNTOS:
            pl = 31.7 + 28 * math.log10(d) + random.gauss(0, 3) + (18 if ob != "no" else 0)
            rssi = 14 - pl
            sens = SENS125[sf]
            margen = rssi - sens
            piso = -174 + 10 * math.log10(125e3) + 6
            esp = 45
            pdr = 100 / (1 + math.exp(-(margen - 3) / 1.5)) if margen > -3 else 0
            n = int(round(esp * pdr / 100))
            fila = {k: "" for k in CAMPOS}
            fila.update(fecha="SIMULADO", hora="SIMULADO", tipo="medida", punto=p, distancia_m=d, azimut_deg=AZ[p], obstaculo=ob,
                        SF=sf, BW_kHz=125, freq_MHz=915, pot_tx_dBm=10, n_rx=n, n_esperados_tiempo=esp,
                        PDR_tiempo_pct=round(100 * n / esp, 1), duracion_s=92, reinicios_tx=0, notas="DATOS SIMULADOS")
            if n:
                fila.update(n_esperados_seq=n, PDR_seq_pct=100, rssi_med_dBm=round(rssi, 1), rssi_min_dBm=round(rssi - 3),
                            rssi_max_dBm=round(rssi + 3), rssi_desv_dB=1.5, snr_med_dB=round(min(rssi - piso, 13), 1),
                            snr_min_dB=round(min(rssi - piso, 13) - 2, 1), snr_max_dB=round(min(rssi - piso, 13) + 1.5, 1),
                            err_frec_med_Hz=-150)
            w.writerow(fila)
print("escrito", carpeta / "tabla_medidas.csv")

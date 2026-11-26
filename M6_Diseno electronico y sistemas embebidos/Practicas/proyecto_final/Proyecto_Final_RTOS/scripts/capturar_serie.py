"""Captura y valida la salida serie del simulador Wokwi de VS Code (sin gastar minutos de Wokwi CLI).

Requisito: en wokwi.toml, dentro de [wokwi], la línea  rfc2217ServerPort = 4000
Uso:
  1. En VS Code: F1 -> "Wokwi: Start Simulator" (la pestaña del simulador debe quedar visible).
  2. python scripts/capturar_serie.py --segundos 60 --espera "texto 1" --espera "texto 2" --falla "Guru Meditation"

Hace lo mismo que  wokwi-cli --expect-text/--fail-text, pero sobre el simulador de VS Code:
  - guarda el log en docs/evidencia/serial-AAAAMMDD-HHMMSS.log, cada línea con la hora del PC (ms desde el inicio);
  - termina con código 0 si aparecieron todos los textos --espera y ninguno de --falla; 1 en otro caso.
Con --hasta-completar se detiene en cuanto aparecen todos los textos esperados.
"""
import argparse
import datetime as dt
import os
import sys
import time

import serial  # pyserial

FALLAS_POR_DEFECTO = [
    "Guru Meditation",
    "abort() was called",
    "Stack canary watchpoint",
    "stack overflow",
    "Task watchdog got triggered",
    "Backtrace:",
]


def abrir(puerto, modo, intentos):
    url = f"rfc2217://localhost:{puerto}?ign_set_control" if modo == "rfc2217" else f"socket://localhost:{puerto}"
    for i in range(intentos):
        try:
            return serial.serial_for_url(url, baudrate=115200, timeout=0.2)
        except Exception as e:  # el simulador aún no arrancó
            print(f"[{i + 1}/{intentos}] sin conexión a {url}: {e}")
            time.sleep(2)
    sys.exit(f"No se pudo conectar a {url}. ¿Está corriendo el simulador en VS Code con rfc2217ServerPort = {puerto}?")


def limpiar_telnet(datos):
    """En modo socket, quita las secuencias de control Telnet (IAC = 0xFF)."""
    salida, i = bytearray(), 0
    while i < len(datos):
        b = datos[i]
        if b == 0xFF and i + 1 < len(datos):
            i += 3 if datos[i + 1] in (0xFB, 0xFC, 0xFD, 0xFE) else 2
            continue
        salida.append(b)
        i += 1
    return bytes(salida)


def main():
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--puerto", type=int, default=4000)
    ap.add_argument("--modo", choices=["rfc2217", "socket"], default="rfc2217")
    ap.add_argument("--segundos", type=float, default=30, help="duración máxima de la captura")
    ap.add_argument("--espera", action="append", default=[], help="texto que debe aparecer (repetible)")
    ap.add_argument("--falla", action="append", default=[], help="texto que no debe aparecer (repetible)")
    ap.add_argument("--sin-fallas-por-defecto", action="store_true", help="no buscar Guru Meditation, abort, etc.")
    ap.add_argument("--hasta-completar", action="store_true", help="parar al ver todos los textos esperados")
    ap.add_argument("--salida", default=os.path.join(raiz, "docs", "evidencia"))
    ap.add_argument("--intentos", type=int, default=15, help="intentos de conexión, cada 2 s, mientras arranca el simulador")
    a = ap.parse_args()

    fallas = list(a.falla) + ([] if a.sin_fallas_por_defecto else FALLAS_POR_DEFECTO)
    os.makedirs(a.salida, exist_ok=True)
    ruta = os.path.join(a.salida, "serial-" + dt.datetime.now().strftime("%Y%m%d-%H%M%S") + ".log")

    puerto = abrir(a.puerto, a.modo, intentos=a.intentos)
    vistos, fallas_vistas, pendiente = {}, {}, b""
    t0 = time.monotonic()
    print(f"Capturando hasta {a.segundos:.0f} s en {ruta}")
    with open(ruta, "w", encoding="utf-8") as log:
        while time.monotonic() - t0 < a.segundos:
            datos = puerto.read(4096)
            if not datos:
                continue
            if a.modo == "socket":
                datos = limpiar_telnet(datos)
            pendiente += datos
            *lineas, pendiente = pendiente.split(b"\n")
            for cruda in lineas:
                linea = cruda.decode("utf-8", errors="replace").rstrip("\r")
                ms = int((time.monotonic() - t0) * 1000)
                log.write(f"{ms:>8} | {linea}\n")
                log.flush()
                print(linea)
                for t in a.espera:
                    if t in linea and t not in vistos:
                        vistos[t] = ms
                for t in fallas:
                    if t in linea and t not in fallas_vistas:
                        fallas_vistas[t] = ms
            if a.hasta_completar and a.espera and len(vistos) == len(a.espera):
                break
    puerto.close()

    print("\n=== Resultado ===")
    for t in a.espera:
        print(f"  {'OK   ' if t in vistos else 'FALTA'} espera '{t}'" + (f" (a los {vistos[t]} ms)" if t in vistos else ""))
    for t, ms in fallas_vistas.items():
        print(f"  FALLA apareció '{t}' a los {ms} ms")
    ok = len(vistos) == len(a.espera) and not fallas_vistas
    print("PASA" if ok else "NO PASA", "| log:", ruta)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()

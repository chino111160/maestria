"""Escucha un nodo por el puerto serie SIN enviarle nada y guarda cada linea con su hora (CSV).

    python observar_nodo.py COM3 180 observacion_nodo2.csv
"""
import csv
import re
import sys
import time
from datetime import datetime

import serial

SECRETAS = re.compile(r"(AppKey|NwkKey|AppSKey|NwkSKey)(\s*[=:]\s*)([0-9A-Fa-f]{16,})")


def main(puerto, segundos, salida):
    s, fin = None, time.time() + 30
    while s is None:
        try:
            s = serial.Serial(puerto, 115200, timeout=0.2)
        except serial.SerialException as e:
            if time.time() > fin:
                raise SystemExit(f"No se pudo abrir {puerto}: {e}")
            time.sleep(0.1)
    t0, buf, n = time.time(), b"", 0
    with open(salida, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["hora", "t_s", "linea"])
        while time.time() - t0 < segundos:
            buf += s.read(256)
            while b"\n" in buf:
                linea, buf = buf.split(b"\n", 1)
                txt = SECRETAS.sub(r"\1\2(oculta)", linea.decode("utf-8", "replace").strip())
                if txt:
                    ahora = time.time()
                    w.writerow([datetime.fromtimestamp(ahora).strftime("%H:%M:%S.%f")[:-3], round(ahora - t0, 3), txt])
                    n += 1
    s.close()
    print(f"{n} lineas guardadas en {salida}")


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]), sys.argv[3])

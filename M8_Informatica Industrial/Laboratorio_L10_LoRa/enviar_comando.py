"""Manda uno o varios comandos a un nodo por el puerto serie y muestra su respuesta.

    python enviar_comando.py COM3 STATUS
    python enviar_comando.py COM3 "SET SF 9" STATUS          # cambia el SF (se guarda en el nodo) y lo comprueba
    python enviar_comando.py COM3 DEFAULTS STATUS            # vuelve a valores de fabrica

Comandos del firmware: STATUS, SET FREQ|SF|BW|SYNC|PWR <valor>, SCAN, SAVE, DEFAULTS, RESET, ROLE TX|RX, OFF, BOTON.
El puerto se abre con DTR/RTS ya apagados para NO reiniciar el nodo (comprobado: el contador de recibidos del receptor
siguio subiendo). Al abrirlo pueden salir algunas lineas '# boton' sueltas: son ruido de esas lineas, inofensivas.
"""
import sys
import time

import serial


def abrir(puerto, espera=30):
    fin = time.time() + espera
    while True:
        try:
            s = serial.Serial()
            s.port, s.baudrate, s.timeout = puerto, 115200, 0.2
            s.dtr = False          # con las lineas de control ya apagadas ANTES de abrir, para no pulsar el reset
            s.rts = False
            s.open()
            return s
        except serial.SerialException as e:
            if time.time() > fin:
                raise SystemExit(f"No se pudo abrir {puerto} (¿otro programa lo usa?): {e}")
            time.sleep(0.1)


def leer(s, seg):
    t, b = time.time(), b""
    while time.time() - t < seg:
        b += s.read(256)
    return b.decode("utf-8", "replace").replace("\r", "")


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    s = abrir(sys.argv[1])
    for cmd in sys.argv[2:]:
        s.reset_input_buffer()
        s.write((cmd + "\n").encode())
        resp = [l for l in leer(s, 1.6).split("\n") if l.startswith("#")]
        print(f">> {cmd}")
        for l in resp or ["(sin respuesta: ¿el nodo esta encendido y con el firmware P2P?)"]:
            print("   ", l)
    s.close()


if __name__ == "__main__":
    main()

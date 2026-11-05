"""Lee el mensaje de arranque y hace consultas de SOLO LECTURA al nodo LoRaWAN por su puerto serie (comandos AT).

No cambia ninguna configuracion. Oculta las claves secretas (AppKey, NwkKey, AppSKey, NwkSKey) en lo que muestra.

    python leer_nodo_at.py COM3
"""
import re
import sys
import time

import serial

SECRETAS = re.compile(r"(AppKey|NwkKey|AppSKey|NwkSKey|GenAppKey)(\s*[=:]\s*)([0-9A-Fa-f]{16,})")


def ocultar(texto: str) -> str:
    return SECRETAS.sub(lambda m: f"{m.group(1)}{m.group(2)}{'*' * 8}...(oculta)", texto)


def leer(s, segundos):
    t0, datos = time.time(), b""
    while time.time() - t0 < segundos:
        datos += s.read(512)
    return datos.decode("utf-8", "replace")


def main(puerto):
    # Otro programa (p. ej. el servicio Odoo IoT) puede sondear el puerto: se reintenta rapido hasta
    # encontrar un hueco y, una vez abierto, se mantiene abierto durante toda la sesion.
    s, fin = None, time.time() + 40
    while s is None:
        try:
            s = serial.Serial(puerto, 115200, timeout=0.3)
        except serial.SerialException as e:
            if time.time() > fin:
                raise SystemExit(f"No se pudo abrir {puerto} en 40 s: {e}")
            time.sleep(0.05)
    if "--reset" in sys.argv:          # pulso en RTS = reinicio normal de la placa (como su boton RESET)
        s.dtr = False
        s.rts = True
        time.sleep(0.15)
        s.rts = False
    print("== Mensaje de arranque ==")
    print(ocultar(leer(s, 4)).replace("\r\r\n", "\n").replace("\r\n", "\n").strip())
    # Consultas de lectura ("=?"); si el firmware no las entiende, devolvera ERROR.
    for cmd in ["AT", "AT+ChipID=?", "AT+Class=?", "AT+ADR=?", "AT+ChMask=?", "AT+Region=?",
                "AT+DutyCycle=?", "AT+DR=?", "AT+Join=?", "AT+Help=?"]:
        s.reset_input_buffer()
        s.write((cmd + "\r\n").encode())
        resp = leer(s, 1.2).strip().replace("\r\r\n", " | ").replace("\r\n", " | ")
        print(f"{cmd:16s} -> {ocultar(resp)[:230] or '(sin respuesta)'}")
    s.close()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "COM3")

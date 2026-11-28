"""Practica L10 (equipos reales): el PC hace de esclavo Modbus RTU en lugar del Controllino.

Mismo mapa que programas_reales/controllino_esclavo_l10 (direccion 1, 19200 8N1, 10 registros):
  [0]   "A0" temperatura, cuentas 0-1023  (decimas = c*1000/1023 -> 0,0-100,0 C)
  [1-7] sin uso (0)
  [8]   "A1" nivel, cuentas 0-1023        (0,0-100,0 %)
  [9]   estado: b0 = alarma T (fuera de [5, 30] C), b1 = alarma nivel (fuera de [20, 90] %)

Atiende la funcion 3 (Read Holding Registers); cualquier otra funcion responde con la excepcion 01.
Los valores son SIMULADOS (senoides que cruzan los umbrales de alarma) o fijos con --fijo T N.

Uso (adaptador USB-RS485 al bus del ESP32 PLC 14: A+ con A+, B- con B-, GND comun):
  .venv\\Scripts\\python.exe programas_reales\\esclavo_pc\\esclavo_controllino_pc.py --com COM5
  ... --fijo 22.5 60          (temperatura 22,5 C y nivel 60 %, sin alarmas)
  ... --csv ..\\resultados\\modbus_pc_<fecha>.csv   (registra cada consulta atendida)
"""
import argparse
import csv
import math
import struct
import sys
import time

import serial

DIRECCION = 1
N_REGS = 10


def crc16(datos: bytes) -> int:
    crc = 0xFFFF
    for b in datos:
        crc ^= b
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return crc


def con_crc(trama: bytes) -> bytes:
    return trama + struct.pack("<H", crc16(trama))


def a_cuentas(valor: float) -> int:          # 0,0-100,0 -> 0-1023 (inverso de c*1000/1023)
    return max(0, min(1023, round(valor * 1023 / 100)))


def a_decimas(c: int) -> int:                # igual que aDecimas() del Controllino y del nodo
    return c * 1000 // 1023


def registros(t0: float, fijo):
    if fijo:
        temp, niv = fijo
    else:
        t = time.time() - t0
        temp = 17.5 + 15.0 * math.sin(2 * math.pi * t / 300)        # 2,5-32,5 C, periodo 5 min
        niv = 55.0 + 40.0 * math.sin(2 * math.pi * t / 420 + 1.0)   # 15-95 %, periodo 7 min
    reg = [0] * N_REGS
    reg[0], reg[8] = a_cuentas(temp), a_cuentas(niv)
    td, nd = a_decimas(reg[0]), a_decimas(reg[8])
    reg[9] = (0x01 if td < 50 or td > 300 else 0) | (0x02 if nd < 200 or nd > 900 else 0)
    return reg


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--com", required=True, help="puerto del adaptador USB-RS485 (p. ej. COM5)")
    ap.add_argument("--baudios", type=int, default=19200)
    ap.add_argument("--fijo", type=float, nargs=2, metavar=("T_C", "NIVEL_PCT"))
    ap.add_argument("--csv", help="archivo CSV donde registrar cada consulta atendida")
    a = ap.parse_args()

    s = serial.Serial(a.com, a.baudios, bytesize=8, parity="N", stopbits=1, timeout=0.01)
    s.dtr = s.rts = False
    salida = open(a.csv, "a", newline="", encoding="utf-8") if a.csv else None
    escritor = csv.writer(salida) if salida else None
    if escritor and salida.tell() == 0:
        escritor.writerow(["hora_unix", "funcion", "inicio", "cantidad", "reg0_A0", "reg8_A1", "reg9_estado",
                           "temp_C", "nivel_pct"])
    print(f"Esclavo Modbus RTU en {a.com}: direccion {DIRECCION}, {a.baudios} 8N1, {N_REGS} registros"
          f" ({'fijos' if a.fijo else 'simulados'}). Ctrl+C para salir.")
    t0, buf, atendidas, ultimo = time.time(), b"", 0, 0.0
    try:
        while True:
            buf += s.read(64)
            while len(buf) >= 8:
                if buf[0] != DIRECCION:                       # otra direccion o ruido: se descarta
                    buf = buf[1:]
                    continue
                pet = buf[:8]
                if crc16(pet[:6]) != struct.unpack("<H", pet[6:8])[0]:
                    buf = buf[1:]
                    continue
                buf = buf[8:]
                fc, inicio, cant = pet[1], *struct.unpack(">HH", pet[2:6])
                reg = registros(t0, a.fijo)
                if fc != 3:
                    resp = con_crc(bytes([DIRECCION, fc | 0x80, 0x01]))            # funcion no soportada
                elif cant < 1 or inicio + cant > N_REGS:
                    resp = con_crc(bytes([DIRECCION, 0x83, 0x02]))                 # direccion ilegal
                else:
                    datos = struct.pack(f">{cant}H", *reg[inicio:inicio + cant])
                    resp = con_crc(bytes([DIRECCION, 3, len(datos)]) + datos)
                s.write(resp)
                s.flush()
                atendidas += 1
                temp, niv = a_decimas(reg[0]) / 10, a_decimas(reg[8]) / 10
                if escritor:
                    escritor.writerow([f"{time.time():.3f}", fc, inicio, cant, reg[0], reg[8], reg[9], temp, niv])
                    salida.flush()
                if time.time() - ultimo >= 5:
                    ultimo = time.time()
                    print(f"{time.strftime('%H:%M:%S')}  consultas {atendidas:5d}  T={temp:5.1f} C  "
                          f"N={niv:5.1f} %  estado=0b{reg[9]:02b}")
    except KeyboardInterrupt:
        pass
    finally:
        s.close()
        if salida:
            salida.close()
        print(f"Fin: {atendidas} consultas atendidas")


if __name__ == "__main__":
    sys.exit(main())

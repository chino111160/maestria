#!/usr/bin/env python3
"""Lee o escribe registros Modbus TCP desde la terminal.

Ejemplos (contra modbus-sim de ot-lab, puerto 5020):
  python modbus_reg.py leer  --dir 0                    # 1 holding register
  python modbus_reg.py leer  --dir 0 --cantidad 3       # 3 seguidos
  python modbus_reg.py leer  --tipo input --dir 0
  python modbus_reg.py escribir --dir 1 --valor 999     # holding register
  python modbus_reg.py escribir --tipo coil --dir 0 --valor 1
"""
import argparse
import sys

from pymodbus.client import ModbusTcpClient

TIPOS = ("holding", "input", "coil", "discrete")
ESCRIBIBLES = ("holding", "coil")


def llamar(funcion, *args, unidad, **kw):
    # pymodbus >= 3.10 usa device_id; las anteriores usan slave
    try:
        return funcion(*args, device_id=unidad, **kw)
    except TypeError:
        return funcion(*args, slave=unidad, **kw)


def leer(c, tipo, direccion, cantidad, unidad):
    f = {"holding": c.read_holding_registers, "input": c.read_input_registers,
         "coil": c.read_coils, "discrete": c.read_discrete_inputs}[tipo]
    r = llamar(f, direccion, count=cantidad, unidad=unidad)
    if r.isError():
        sys.exit(f"Error del esclavo: {r}")
    if tipo in ("holding", "input"):
        return r.registers
    return [int(b) for b in r.bits[:cantidad]]


def escribir(c, tipo, direccion, valor, unidad):
    if tipo == "holding":
        if not 0 <= valor <= 65535:
            sys.exit("Un registro admite valores entre 0 y 65535")
        r = llamar(c.write_register, direccion, valor, unidad=unidad)
    else:
        if valor not in (0, 1):
            sys.exit("Una bobina solo admite 0 o 1")
        r = llamar(c.write_coil, direccion, bool(valor), unidad=unidad)
    if r.isError():
        sys.exit(f"Error del esclavo: {r}")


def main():
    p = argparse.ArgumentParser(description="Leer o escribir un registro Modbus TCP")
    p.add_argument("accion", choices=("leer", "escribir"))
    p.add_argument("--tipo", choices=TIPOS, default="holding")
    p.add_argument("--dir", type=int, required=True, dest="direccion",
                   help="direccion desde 0 (no desde 40001)")
    p.add_argument("--valor", type=int, help="obligatorio al escribir")
    p.add_argument("--cantidad", type=int, default=1, help="solo al leer")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--puerto", type=int, default=5020)
    p.add_argument("--unidad", type=int, default=1)
    a = p.parse_args()

    if a.accion == "escribir":
        if a.valor is None:
            p.error("escribir requiere --valor")
        if a.tipo not in ESCRIBIBLES:
            p.error(f"'{a.tipo}' es de solo lectura; use holding o coil")

    c = ModbusTcpClient(a.host, port=a.puerto, timeout=3)
    if not c.connect():
        sys.exit(f"No se pudo conectar a {a.host}:{a.puerto} (esta corriendo modbus-sim?)")
    try:
        if a.accion == "leer":
            print(leer(c, a.tipo, a.direccion, a.cantidad, a.unidad))
        else:
            escribir(c, a.tipo, a.direccion, a.valor, a.unidad)
            print("Leido de vuelta:", leer(c, a.tipo, a.direccion, 1, a.unidad))
    finally:
        c.close()


if __name__ == "__main__":
    main()

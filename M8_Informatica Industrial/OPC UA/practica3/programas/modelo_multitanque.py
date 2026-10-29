"""Practica 3: modelo PROPIO de dos tanques en cascada (NO es el gemelo digital del laboratorio).

Sirve para probar el controlador en casa. Dos modos:

  python modelo_multitanque.py servidor [--ids texto|numericos] [--puerto 14840]
      Crea un servidor OPC UA con el objeto MultiTanque (Remote, CtrlBomba, CtrlPValve, CtrlSValve,
      CtrlBValve, NivelTanque1/2, CaudalEntrada/Intermedio/Salida) y le pone la fisica de abajo.
      El puerto 54840 que usaba el ejercicio original esta reservado en Windows (WinError 10013).

  python modelo_multitanque.py cliente --url opc.tcp://localhost:53530/OPCUA/SimulationServer
      Se conecta a un servidor que ya tiene las variables (por ejemplo Prosys) y escribe en el
      NivelTanque1/2 lo que calcula la fisica a partir de las ordenes Ctrl* que lee.

Fisica (Torricelli, caudales en cm3/s, alturas en cm, ordenes de 0 a 1):
    entrada      = QIN_MAX * CtrlBomba * CtrlPValve
    caudal 1->2  = K12 * CtrlSValve * sqrt(h1)          (valvula solenoide)
    salida       = K2  * CtrlBValve * sqrt(h2)          (valvula de bola)
    dh/dt        = (caudal que entra - caudal que sale) / AREA
Los parametros son supuestos mios, no medidas del sistema real.
"""
import argparse
import asyncio
import math
import time

from asyncua import Client, Server, ua

from multitanque_util import (CAUDALES, CONTROL, NIVELES, buscar_variables, escribir_bool,
                              escribir_double, parsear_nodos)

AREA = 154.0       # cm2 de cada tanque
QIN_MAX = 100.0    # cm3/s con bomba y valvula proporcional al maximo
K12 = 30.0         # cm^2.5/s de la solenoide
K2 = 30.0          # cm^2.5/s de la valvula de bola
HMAX = 50.0        # cm


def acotar(x, lo, hi):
    return max(lo, min(hi, x))


class Modelo:
    def __init__(self):
        self.h1 = 0.0
        self.h2 = 0.0

    def paso(self, bomba, pvalve, svalve, bvalve, dt):
        q_in = QIN_MAX * acotar(bomba, 0, 1) * acotar(pvalve, 0, 1)
        q12 = K12 * acotar(svalve, 0, 1) * math.sqrt(self.h1)
        q_out = K2 * acotar(bvalve, 0, 1) * math.sqrt(self.h2)
        self.h1 = acotar(self.h1 + (q_in - q12) / AREA * dt, 0.0, HMAX)
        self.h2 = acotar(self.h2 + (q12 - q_out) / AREA * dt, 0.0, HMAX)
        return q_in, q12, q_out


async def ciclo(modelo, leer_ctrl, escribir_salidas, dt):
    ultimo = time.monotonic()
    while True:
        await asyncio.sleep(dt)
        ahora = time.monotonic()
        real_dt, ultimo = ahora - ultimo, ahora
        bomba, pv, sv, bv, remoto = await leer_ctrl()
        q = modelo.paso(bomba, pv, sv, bv, real_dt) if remoto else (0.0, 0.0, 0.0)
        await escribir_salidas(modelo.h1, modelo.h2, q)


async def modo_servidor(args):
    srv = Server()
    await srv.init()
    srv.set_endpoint(f"opc.tcp://0.0.0.0:{args.puerto}/multitanque/")
    srv.set_server_name("Modelo propio MultiTanque (no es el gemelo digital)")
    idx = await srv.register_namespace("http://virtual.multitank.com")
    obj = await srv.nodes.objects.add_object(idx, "MultiTanque")

    def nodeid(nombre, num):
        return ua.NodeId(num, idx) if args.ids == "numericos" else ua.NodeId(f"MultiTanque.{nombre}", idx)

    n = {}
    n["Remote"] = await obj.add_variable(nodeid("Remote", 1010), ua.QualifiedName("Remote", idx), True,
                                         ua.VariantType.Boolean)
    for i, nombre in enumerate(CONTROL):
        n[nombre] = await obj.add_variable(nodeid(nombre, 1011 + i), ua.QualifiedName(nombre, idx), 0.0,
                                           ua.VariantType.Double)
    for i, nombre in enumerate(NIVELES):
        n[nombre] = await obj.add_variable(nodeid(nombre, 1015 + i), ua.QualifiedName(nombre, idx), 0.0,
                                           ua.VariantType.Double)
    for i, nombre in enumerate(CAUDALES):
        n[nombre] = await obj.add_variable(nodeid(nombre, 1017 + i), ua.QualifiedName(nombre, idx), 0.0,
                                           ua.VariantType.Double)
    for nombre in ["Remote"] + CONTROL:       # solo estas se pueden escribir desde un cliente
        await n[nombre].set_writable()

    async def leer_ctrl():
        v = [await n[c].read_value() for c in CONTROL]
        return (*v, await n["Remote"].read_value())

    async def escribir(h1, h2, q):
        await n["NivelTanque1"].write_value(ua.DataValue(ua.Variant(h1, ua.VariantType.Double)))
        await n["NivelTanque2"].write_value(ua.DataValue(ua.Variant(h2, ua.VariantType.Double)))
        for nombre, valor in zip(CAUDALES, q):
            await n[nombre].write_value(ua.DataValue(ua.Variant(valor, ua.VariantType.Double)))

    async with srv:
        print(f"Servidor listo en opc.tcp://localhost:{args.puerto}/multitanque/  (NodeId {args.ids}, ns={idx})")
        await ciclo(Modelo(), leer_ctrl, escribir, args.dt)


async def modo_cliente(args):
    async with Client(args.url, timeout=8) as c:
        v = await buscar_variables(c, args.objeto, parsear_nodos(args.nodo))
        print("Animando", args.url, "| variables:", sorted(v))

        async def leer_ctrl():
            vals = [await v[x].read_value() for x in CONTROL]
            remoto = await v["Remote"].read_value() if "Remote" in v else True
            return (*[float(a or 0.0) for a in vals], bool(remoto))

        async def escribir(h1, h2, q):
            await escribir_double(v["NivelTanque1"], h1)
            await escribir_double(v["NivelTanque2"], h2)
            for nombre, valor in zip(CAUDALES, q):
                if nombre in v:
                    await escribir_double(v[nombre], valor)

        await ciclo(Modelo(), leer_ctrl, escribir, args.dt)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="modo", required=True)
    s = sub.add_parser("servidor")
    s.add_argument("--ids", choices=["texto", "numericos"], default="texto")
    s.add_argument("--puerto", type=int, default=14840)
    s.add_argument("--dt", type=float, default=0.5)
    c = sub.add_parser("cliente")
    c.add_argument("--url", default="opc.tcp://localhost:53530/OPCUA/SimulationServer")
    c.add_argument("--objeto", default="MultiTanque")
    c.add_argument("--nodo", action="append", help="NOMBRE=NodeId (repetible)")
    c.add_argument("--dt", type=float, default=0.5)
    args = p.parse_args()
    try:
        asyncio.run(modo_servidor(args) if args.modo == "servidor" else modo_cliente(args))
    except KeyboardInterrupt:
        print("\nModelo detenido.")


if __name__ == "__main__":
    main()

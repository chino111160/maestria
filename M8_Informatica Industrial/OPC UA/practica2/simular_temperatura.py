"""Practica 2, reto: simula la Temperatura (ns=3;i=1018) que lee el termostato.

Prosys gratuito no simula procesos propios y sus variables de demostracion solo varian entre
-2 y 2, asi que el umbral de 500 del manual nunca se alcanzaria. Este programa escribe en
Temperatura una onda entre 400 y 600 (periodo 60 s; empieza en 400, llega a 600 a los 30 s),
una muestra cada 0,5 s, durante DURACION segundos. Al terminar deja Temperatura en 450.
La temperatura es SIMULADA: no sale de un proceso real.

Uso:  python simular_temperatura.py [segundos]      (por defecto 70)
"""
import asyncio
import math
import sys
import time

from asyncua import Client, ua

URL = "opc.tcp://localhost:53530/OPCUA/SimulationServer"
DURACION = float(sys.argv[1]) if len(sys.argv) > 1 else 70.0


async def escribir(nodo, valor):
    await nodo.write_value(ua.DataValue(ua.Variant(float(valor), ua.VariantType.Double)))


async def main():
    async with Client(URL, timeout=8) as c:
        temp = c.get_node(ua.NodeId(1018, 3))
        t0 = time.monotonic()
        n = 0
        while (t := time.monotonic() - t0) < DURACION:
            await escribir(temp, 500 + 100 * math.sin(2 * math.pi * t / 60 - math.pi / 2))
            n += 1
            await asyncio.sleep(0.5)
        await escribir(temp, 450.0)
        print(f"listo: {n} escrituras en {time.monotonic() - t0:.1f} s; Temperatura vuelve a 450")


asyncio.run(main())

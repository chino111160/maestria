"""Practica 1 (OPC UA, Prosys + UaExpert): mueve NivelTanque1 para el reto de laboratorio.

Escribe en ns=3;i=1015 (NivelTanque1) una onda senoidal entre 20 y 90 con periodo de 60 s,
una muestra cada 0,5 s, durante DURACION segundos. Con esos valores el nivel cruza el
SetPoint_Alarma de 80 (ns=3;i=1017) y la grafica muestra la alarma.

Si SetPoint_Alarma existe, el script tambien le pone el valor 80 al empezar. No crea nodos.
Al terminar deja NivelTanque1 en 50, su valor inicial.

Uso:  python simular_nivel.py            (75 s)
      python simular_nivel.py 120        (120 s)
Requiere:  pip install asyncua
"""
import asyncio
import math
import sys
import time

from asyncua import Client, ua

URL = "opc.tcp://localhost:53530/OPCUA/SimulationServer"
NS = 3
ID_NIVEL1 = 1015
ID_SETPOINT = 1017
CENTRO, AMPLITUD, PERIODO = 55.0, 35.0, 60.0   # 20 a 90
PASO = 0.5
DURACION = float(sys.argv[1]) if len(sys.argv) > 1 else 75.0


async def escribir(nodo, valor):
    await nodo.write_value(ua.DataValue(ua.Variant(float(valor), ua.VariantType.Double)))


async def main():
    async with Client(URL, timeout=8) as c:
        nivel = c.get_node(ua.NodeId(ID_NIVEL1, NS))
        setpoint = c.get_node(ua.NodeId(ID_SETPOINT, NS))
        try:
            await escribir(setpoint, 80.0)
            print("SetPoint_Alarma = 80 (escrito)")
        except Exception as ex:
            print("SetPoint_Alarma no disponible:", type(ex).__name__)
        t0 = time.monotonic()
        n = 0
        while (t := time.monotonic() - t0) < DURACION:
            valor = CENTRO + AMPLITUD * math.sin(2 * math.pi * t / PERIODO)
            await escribir(nivel, valor)
            n += 1
            await asyncio.sleep(PASO)
        await escribir(nivel, 50.0)
        print(f"listo: {n} escrituras en {time.monotonic() - t0:.1f} s; NivelTanque1 vuelve a 50")


asyncio.run(main())

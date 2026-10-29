"""Practica 1, reto: registra NivelTanque1 y SetPoint_Alarma cada 0,5 s en un CSV.

Es un respaldo independiente de la grafica de UaExpert: lee con OPC UA los mismos nodos
(ns=3;i=1015 y ns=3;i=1017) y guarda hora, valores y si el nivel supera el SetPoint.

Uso:  python registrar_reto.py [segundos]      (por defecto 80)
"""
import asyncio
import csv
import sys
import time
from datetime import datetime
from pathlib import Path

from asyncua import Client, ua

URL = "opc.tcp://localhost:53530/OPCUA/SimulationServer"
DURACION = float(sys.argv[1]) if len(sys.argv) > 1 else 80.0
SALIDA = Path(__file__).with_name("reto_registro.csv")


async def main():
    async with Client(URL, timeout=8) as c:
        nivel = c.get_node(ua.NodeId(1015, 3))
        sp = c.get_node(ua.NodeId(1017, 3))
        t0 = time.monotonic()
        with open(SALIDA, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["hora", "t_s", "NivelTanque1", "SetPoint_Alarma", "nivel_supera_setpoint"])
            while (t := time.monotonic() - t0) < DURACION:
                n = (await nivel.read_value())
                s = (await sp.read_value())
                w.writerow([datetime.now().strftime("%H:%M:%S.%f")[:-3], round(t, 2),
                            round(n, 3), s, int(n > s)])
                await asyncio.sleep(0.5)
        print("registro guardado en", SALIDA)


asyncio.run(main())

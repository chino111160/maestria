"""Tarea 4 (Taller 3, OPC UA): cuántos cambios llegan en 60 s con tres ajustes de monitoreo.

Se suscribe a ns=3;s=FastUInt1 de opc-plc con tres MonitoredItems a la vez, cada uno en su
propia suscripción: (A) sampling 0 ms, (B) sampling 2000 ms y (C) sampling 0 con deadband
absoluto 5. Cuenta las notificaciones de cada uno durante DURACION segundos.

Corre dentro de la red del laboratorio, por ejemplo:
  docker run --rm -i --network ot-lab_ot-lab python:3.12-slim \
      sh -c "pip -q install asyncua >/dev/null 2>&1 && python -" < suscripcion_fastuint1.py
Solo lee el nodo: no escribe nada.
"""
import asyncio
import time

from asyncua import Client, ua

ENDPOINT = "opc.tcp://172.28.0.20:50000"
NODO = "ns=3;s=FastUInt1"
DURACION = 60

CASOS = [
    ("A  sampling 0 ms (por defecto)", 0.0, None),
    ("B  sampling 2000 ms", 2000.0, None),
    ("C  sampling 0 ms + deadband 5", 0.0, 5.0),
]


class Contador:
    def __init__(self):
        self.n = 0
        self.valores = []

    def datachange_notification(self, node, val, data):
        self.n += 1
        self.valores.append(val)


async def crear(client, nodo, muestreo, deadband):
    cont = Contador()
    sub = await client.create_subscription(500, cont)
    par = ua.MonitoringParameters()
    par.SamplingInterval = muestreo
    par.QueueSize = 1
    par.DiscardOldest = True
    if deadband is not None:
        par.Filter = ua.DataChangeFilter(
            Trigger=ua.DataChangeTrigger.StatusValue,
            DeadbandType=ua.DeadbandType.Absolute,
            DeadbandValue=deadband,
        )
    rv = ua.ReadValueId()
    rv.NodeId = nodo.nodeid
    rv.AttributeId = ua.AttributeIds.Value
    mir = ua.MonitoredItemCreateRequest()
    mir.ItemToMonitor = rv
    mir.MonitoringMode = ua.MonitoringMode.Reporting
    mir.RequestedParameters = par
    res = await sub.create_monitored_items([mir])
    return cont, res[0]


async def main():
    async with Client(ENDPOINT) as c:
        nodo = c.get_node(NODO)
        print("valor inicial:", await nodo.read_value())
        activos = []
        for nombre, muestreo, deadband in CASOS:
            cont, res = await crear(c, nodo, muestreo, deadband)
            # asyncua devuelve el manejador (int) si el servidor acepta el item y un StatusCode si lo rechaza
            estado = "Good (manejador %d)" % res if isinstance(res, int) else res.name
            print(f"{nombre}: CreateMonitoredItems -> {estado}")
            activos.append((nombre, cont))
        t0 = time.monotonic()
        await asyncio.sleep(DURACION)
        dt = time.monotonic() - t0
        print(f"\n--- {dt:.1f} s de observación ---")
        for nombre, cont in activos:
            ini = cont.valores[0] if cont.valores else None
            fin = cont.valores[-1] if cont.valores else None
            print(f"{nombre}: {cont.n} notificaciones (valor {ini} -> {fin})")


asyncio.run(main())

"""Registrador (datalogger) por SUSCRIPCION de la sombra digital: guarda lo que cambia en un CSV.

En vez de preguntar cada segundo por 24 variables (polling, como en Modbus), le pide al servidor
que avise solo cuando FlujoFusionado, FuentesActivas o Calidad cambian. Cada fila del CSV trae
el valor, el codigo de calidad OPC UA (Good / Uncertain / Bad) y la hora de la fuente.
Ese CSV es la semilla del dataset de la Fase 3 (series fusionadas con su calidad).

    python registrador_suscripcion.py --duracion 240 --csv sombra_log.csv

Requiere: pip install asyncua
"""
import argparse
import asyncio
import csv
import time

from asyncua import Client


class Manejador:
    def __init__(self, escritor, nombres):
        self.w, self.nombres, self.notificaciones = escritor, nombres, 0

    def datachange_notification(self, node, val, data):
        self.notificaciones += 1
        dv = data.monitored_item.Value
        hora = dv.SourceTimestamp.strftime("%H:%M:%S.%f")[:-3] if dv.SourceTimestamp else ""
        estado = dv.StatusCode.name if dv.StatusCode is not None else "Good"
        self.w.writerow([hora, self.nombres[node.nodeid], val, estado])


async def main(args):
    async with Client(args.url, timeout=10) as client:
        idx = await client.get_namespace_index("http://synchrocity.ucuenca.edu.ec/sombra")
        raiz = await client.nodes.objects.get_child([f"{idx}:SynchroCity"])
        vigiladas, nombres = [], {}
        for inter in await raiz.get_children():
            nom = (await inter.read_browse_name()).Name
            for var in await inter.get_children():
                vn = (await var.read_browse_name()).Name
                if vn in ("FlujoFusionado_vehmin", "FuentesActivas", "Calidad"):
                    vigiladas.append(var)
                    nombres[var.nodeid] = f"{nom}.{vn}"
        with open(args.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["hora_fuente", "variable", "valor", "calidad_opcua"])
            h = Manejador(w, nombres)
            sub = await client.create_subscription(args.publicacion_ms, h)
            await sub.subscribe_data_change(vigiladas)
            print(f"Suscrito a {len(vigiladas)} variables; registrando {args.duracion:.0f} s en {args.csv} ...")
            t0 = time.monotonic()
            try:
                await asyncio.sleep(args.duracion)
            except KeyboardInterrupt:
                pass
            await sub.delete()
        dur = time.monotonic() - t0
    # Comparacion con el polling: preguntar 1 vez/s por cada variable.
    polling = int(len(vigiladas) * dur)
    print(f"Notificaciones recibidas: {h.notificaciones}  |  lecturas que habria hecho un polling a 1 Hz: {polling}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--url", default="opc.tcp://localhost:14850/synchrocity/")
    p.add_argument("--duracion", type=float, default=240.0)
    p.add_argument("--publicacion-ms", type=float, default=1000.0)
    p.add_argument("--csv", default="sombra_log.csv")
    asyncio.run(main(p.parse_args()))

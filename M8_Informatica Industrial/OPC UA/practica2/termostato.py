"""Practica 2, reto: termostato con OPC UA (Datalogger + escritura).

Cada segundo lee Temperatura (ns=3;i=1018) y, si es mayor que UMBRAL (500), escribe True en
Ventilador_ON (ns=3;i=1019); si no, escribe False. Guarda cada ciclo en termostato.csv.

Uso:  python termostato.py [segundos]      (por defecto, hasta Ctrl+C)
Requiere:  pip install asyncua
"""
import asyncio
import csv
import datetime
import sys
from pathlib import Path

from asyncua import Client, ua

url = "opc.tcp://localhost:53530/OPCUA/SimulationServer"
NODE_ID_TEMPERATURA = "ns=3;i=1018"
NODE_ID_VENTILADOR = "ns=3;i=1019"
UMBRAL = 500
DURACION = float(sys.argv[1]) if len(sys.argv) > 1 else None
SALIDA = Path(__file__).with_name("termostato.csv")


async def main():
    print(f"Conectando a {url} ...")
    async with Client(url=url) as client:
        print("¡Conectado exitosamente!")
        nodo_temp = client.get_node(NODE_ID_TEMPERATURA)
        nodo_ventilador = client.get_node(NODE_ID_VENTILADOR)
        with open(SALIDA, "w", newline="") as archivo:
            escritor = csv.writer(archivo)
            escritor.writerow(["Fecha", "Hora", "Temperatura", "Ventilador_ON"])
            inicio = asyncio.get_event_loop().time()
            anterior = None
            try:
                while True:
                    temperatura = await nodo_temp.read_value()
                    encender = temperatura > UMBRAL
                    await nodo_ventilador.write_value(
                        ua.DataValue(ua.Variant(encender, ua.VariantType.Boolean)))
                    ahora = datetime.datetime.now()
                    escritor.writerow([ahora.strftime("%Y-%m-%d"), ahora.strftime("%H:%M:%S"),
                                       round(temperatura, 2), int(encender)])
                    if encender != anterior:
                        print(f"[{ahora:%H:%M:%S}] T={temperatura:.1f} -> Ventilador_ON = {encender}")
                        anterior = encender
                    if DURACION and asyncio.get_event_loop().time() - inicio >= DURACION:
                        break
                    await asyncio.sleep(1)
            except KeyboardInterrupt:
                print("\nTermostato detenido por el usuario.")


if __name__ == "__main__":
    asyncio.run(main())

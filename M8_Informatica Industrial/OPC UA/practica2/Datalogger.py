"""Practica 2 (OPC UA, scripting con Python): Datalogger.

Lee una variable del servidor OPC UA (Prosys) cada segundo y la guarda con fecha y hora en
datos_planta.csv. Es el codigo del manual; solo se agregaron (1) la lectura de la variable y
la duracion por la linea de comandos y (2) la carpeta de salida junto al script.

Uso:  python Datalogger.py                  (hasta pulsar Ctrl+C)
      python Datalogger.py ns=3;i=1002 15   (variable y segundos de captura)
Requiere:  pip install asyncua
"""
import asyncio
import csv
import datetime
import sys
from pathlib import Path

from asyncua import Client

# --- CONFIGURACION ---
url = "opc.tcp://localhost:53530/OPCUA/SimulationServer"
NODE_ID_TEMPERATURA = sys.argv[1] if len(sys.argv) > 1 else "ns=3;i=1002"   # Random de Prosys
DURACION = float(sys.argv[2]) if len(sys.argv) > 2 else None
SALIDA = Path(__file__).with_name("datos_planta.csv")


async def main():
    print(f"Conectando a {url} ...")
    async with Client(url=url) as client:
        print("¡Conectado exitosamente!")
        nodo_temp = client.get_node(NODE_ID_TEMPERATURA)
        with open(SALIDA, "w", newline="") as archivo:
            escritor = csv.writer(archivo)
            escritor.writerow(["Fecha", "Hora", "Valor_Temperatura"])
            print("Iniciando captura de datos (Ctrl+C para detener) ...")
            inicio = asyncio.get_event_loop().time()
            try:
                while True:
                    valor = await nodo_temp.read_value()
                    ahora = datetime.datetime.now()
                    fecha = ahora.strftime("%Y-%m-%d")
                    hora = ahora.strftime("%H:%M:%S")
                    escritor.writerow([fecha, hora, valor])
                    print(f"[{hora}] Dato guardado: {valor}")
                    if DURACION and asyncio.get_event_loop().time() - inicio >= DURACION:
                        break
                    await asyncio.sleep(1)
            except KeyboardInterrupt:
                print("\nCaptura detenida por el usuario.")


if __name__ == "__main__":
    asyncio.run(main())

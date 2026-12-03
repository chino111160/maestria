import asyncio
from asyncua import Client
import csv
import datetime

#--- CONFIGURACIÓN--
# 1. URL del Servidor (Cópiala de UaExpert o Prosys)
url = "opc.tcp://localhost:53530/OPCUA/SimulationServer"
# 2. Identificador del Nodo (El "DNI" de la variable que queremos leer)
# NOTA: En Prosys, busca un nodo ’Double’ en la carpeta Simulation
# Formato típico: "ns=Indice;s=Nombre" o "ns=Indice;i=Numero"

NODE_ID_TEMPERATURA = "ns=3;i=1002" # <-- CAMBIAR ESTO según tu servidor
async def main():
    print(f"Conectando a {url} ...")
    # Iniciamos el cliente
    async with Client(url=url) as client:
        print("¡Conectado exitosamente!")
        # Obtenemos el objeto nodo usando su ID
        nodo_temp = client.get_node(NODE_ID_TEMPERATURA)
        # Preparamos el archivo CSV (Excel)
        with open('datos_planta.csv', 'w', newline='') as archivo:
            escritor = csv.writer(archivo)
            escritor.writerow(["Fecha", "Hora", "Valor_Temperatura"]) # Cabeceras
            print("Iniciando captura de datos (Ctrl+C para detener)")

            try:
                # Bucle infinito de lectura
                while True:
                    # 1. Leer el valor actual del servidor
                    valor = await nodo_temp.read_value()
                    # 2. Obtener fecha y hora actual
                    ahora = datetime.datetime.now()
                    fecha = ahora.strftime("%Y-%m-%d")
                    hora = ahora.strftime("%H:%M:%S")
                    # 3. Guardar en el archivo y mostrar en pantalla
                    escritor.writerow([fecha, hora, valor])
                    print(f"[{hora}] Dato guardado: {valor}")
                    # 4. Esperar 1 segundo antes de la siguiente lectura
                    await asyncio.sleep(1)

            except KeyboardInterrupt:
                print("\nCaptura detenida por el usuario.")

if __name__ == "__main__":
    # Ejecutar la función asíncrona principal
    asyncio.run(main())
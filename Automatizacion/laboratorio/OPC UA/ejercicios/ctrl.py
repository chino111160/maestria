import asyncio
import logging
from asyncua import Client, ua

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("OPCUA_Pure_Client_Controller")

class ClientOnOffController:
    def __init__(self, server_url, ns_idx=1, setpoint=5.0, hysteresis=0.3):
        self.server_url = server_url
        self.ns_idx = ns_idx
        self.sp = setpoint
        self.hys = hysteresis
        self.client = Client(url=self.server_url)

    async def run(self):
        logger.info(f"Conectando al servidor OPC UA en {self.server_url}...")
        await self.client.connect()
        logger.info("¡Conexión establecida exitosamente!")

        # Enlace a los NodeIds definidos en tu arquitectura
        node_remote = self.client.get_node(ua.NodeId(1010, self.ns_idx))
        node_bomba = self.client.get_node(ua.NodeId(1011, self.ns_idx))
        node_nivel_1 = self.client.get_node(ua.NodeId(1013, self.ns_idx))

        dt = 1.0  # Período de muestreo y control (segundos)

        try:
            while True:
                # 1. Leer el estado del modo remoto y el nivel actual del servidor
                is_remote = await node_remote.get_value()
                nivel_actual = await node_nivel_1.get_value()
                estado_bomba_actual = await node_bomba.get_value()

                # 2. Evaluar lógica de control solo si está habilitado el modo remoto
                if is_remote:
                    nuevo_estado_bomba = estado_bomba_actual

                    # Algoritmo ON-OFF con Histéresis
                    if nivel_actual <= (self.sp - self.hys):
                        nuevo_estado_bomba = 100.0  # Encender bomba
                    elif nivel_actual >= (self.sp + self.hys):
                        nuevo_estado_bomba = 0.0    # Apagar bomba

                    # 3. Escribir el nuevo comando de la bomba de vuelta al servidor solo si cambió
                    if nuevo_estado_bomba != estado_bomba_actual:
                        await node_bomba.write_value(ua.DataValue(ua.Variant(nuevo_estado_bomba, ua.VariantType.Double)))
                        
                    estado_str = "ENCENDIDA 🟢" if nuevo_estado_bomba > 0 else "APAGADA 🔴"
                    logger.info(
                        f"Control ACTIVO -> Nivel T1: {nivel_actual:.2f}m | "
                        f"SP: {self.sp}m | Bomba: {estado_str}"
                    )
                else:
                    logger.info("Modo REMOTO desactivado (Control local en planta). Esperando...")

                await asyncio.sleep(dt)

        except Exception as e:
            logger.error(f"Error durante el ciclo de control: {e}")
        finally:
            await self.client.disconnect()
            logger.info("Desconectado del servidor OPC UA.")

if __name__ == "__main__":
    # URL de tu servidor OPC UA local y el índice de Namespace (usualmente 1)
    URL_SERVIDOR = "opc.tcp://localhost:53530/OPCUA/SimulationServer"
    
    # Instanciar y ejecutar el cliente con un Setpoint de 5.0 metros y 0.3m de histéresis
    controlador = ClientOnOffController(server_url=URL_SERVIDOR, ns_idx=3, setpoint=5.0, hysteresis=0.3)
    
    try:
        asyncio.run(controlador.run())
    except KeyboardInterrupt:
        logger.info("Cliente detenido manualmente por el usuario.")
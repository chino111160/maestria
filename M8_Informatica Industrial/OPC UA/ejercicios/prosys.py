import asyncio
import logging
from asyncua import Client, ua

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("OPCUA_Client_Model")

class MultiTankDigitalModel:
    def __init__(self):
        # Variables de control locales
        self.remote = True
        self.ctrl_bomba = 0.0
        self.ctrl_p_valve = 0.0
        self.ctrl_s_valve = 0.0
        self.ctrl_b_valve = 0.0
        
        # Variables de proceso / Estado de los tanques
        self.nivel_tanque_1 = 0.0
        self.nivel_tanque_2 = 0.0
        self.max_nivel = 10.0

    def actualizar(self, dt=1.0):
        """Ejecuta el balance físico de los tanques."""
        if self.remote:
            q_entrada = (self.ctrl_bomba / 100.0) * (self.ctrl_p_valve / 100.0) * 2.0
            q_trans = (self.ctrl_s_valve / 100.0) * 1.5 * (max(0.0, self.nivel_tanque_1) ** 0.5)
            q_salida_2 = (self.ctrl_b_valve / 100.0) * 1.5 * (max(0.0, self.nivel_tanque_2) ** 0.5)

            # Balance de masa
            self.nivel_tanque_1 = max(0.0, min(self.max_nivel, self.nivel_tanque_1 + (q_entrada - q_trans) * dt))
            self.nivel_tanque_2 = max(0.0, min(self.max_nivel, self.nivel_tanque_2 + (q_trans - q_salida_2) * dt))

async def run_client():
    # URL del servidor OPC UA local al que se conectará el cliente
    server_url = "opc.tcp://localhost:53530/OPCUA/SimulationServer"
    
    # Namespace index (usualmente 1 o 2 dependiendo del servidor, aquí asumimos 1 o búsqueda automática)
    ns_idx = 3 

    client = Client(url=server_url)
    logger.info(f"Conectando al servidor OPC UA en {server_url}...")
    
    await client.connect()
    logger.info("¡Conectado exitosamente al servidor OPC UA!")

    modelo = MultiTankDigitalModel()

    try:
        # Definir los nodos según los NodeId proporcionados
        # Nota: Asumimos que el servidor usa el Namespace Index 1. 
        # Si usas NodeIds absolutos en string o enteros puros, ajústalo según tu servidor.
        node_remote = client.get_node(ua.NodeId(1010, ns_idx))
        node_bomba = client.get_node(ua.NodeId(1011, ns_idx))
        node_p_valve = client.get_node(ua.NodeId(1012, ns_idx))
        node_s_valve = client.get_node(ua.NodeId(1013, ns_idx))
        node_b_valve = client.get_node(ua.NodeId(1014, ns_idx))
        node_nivel_1 = client.get_node(ua.NodeId(1013, ns_idx))
        node_nivel_2 = client.get_node(ua.NodeId(1015, ns_idx))

        dt = 1.0  # Intervalo de ejecución en segundos

        while True:
            try:
                # 1. Leer los comandos de control desde el servidor OPC UA
                modelo.remote = await node_remote.get_value()
                modelo.ctrl_bomba = await node_bomba.get_value()
                modelo.ctrl_p_valve = await node_p_valve.get_value()
                modelo.ctrl_s_valve = await node_s_valve.get_value()
                modelo.ctrl_b_valve = await node_b_valve.get_value()

                # 2. Ejecutar la simulación del modelo digital localmente
                modelo.actualizar(dt)

                # 3. Publicar/escribir los datos calculados de los niveles de vuelta al servidor OPC UA
                await node_nivel_1.write_value(ua.DataValue(ua.Variant(modelo.nivel_tanque_1, ua.VariantType.Double)))
                await node_nivel_2.write_value(ua.DataValue(ua.Variant(modelo.nivel_tanque_2, ua.VariantType.Double)))

                logger.info(
                    f"Modelo Digital Sincronizado -> "
                    f"Bomba: {modelo.ctrl_bomba}% | "
                    f"Tanque 1: {modelo.nivel_tanque_1:.2f}m | "
                    f"Tanque 2: {modelo.nivel_tanque_2:.2f}m"
                )

            except Exception as read_write_err:
                logger.warning(f"Error en lectura/escritura de variables: {read_write_err}")

            await asyncio.sleep(dt)

    except Exception as e:
        logger.error(f"Error general en el cliente OPC UA: {e}")
    finally:
        await client.disconnect()
        logger.info("Desconectado del servidor OPC UA.")

if __name__ == "__main__":
    try:
        asyncio.run(run_client())
    except KeyboardInterrupt:
        logger.info("Cliente detenido por el usuario.")
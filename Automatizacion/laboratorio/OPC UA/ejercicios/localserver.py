import asyncio
import logging
from asyncua import Server, ua

# Configurar logging para ver el estado del servidor OPC UA
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("OPCUA_Server")

class MultiTankOPCUAServer:
    def __init__(self):
        self.server = Server()
        
        # Variables de estado del modelo digital
        self.remote = True
        self.ctrl_bomba = 0.0
        self.ctrl_p_valve = 0.0
        self.ctrl_s_valve = 0.0
        self.ctrl_b_valve = 0.0
        self.nivel_tanque_1 = 0.0
        self.nivel_tanque_2 = 0.0
        self.max_nivel = 10.0

        # Referencias a los nodos en el servidor OPC UA
        self.node_remote = None
        self.node_ctrl_bomba = None
        self.node_ctrl_p_valve = None
        self.node_ctrl_s_valve = None
        self.node_ctrl_b_valve = None
        self.node_nivel_1 = None
        self.node_nivel_2 = None

    async def setup_server(self):
        # Configurar endpoint del servidor local
        await self.server.init()
        self.server.set_endpoint("opc.tcp://0.0.0.0:54840/freeopcua/server/")
        self.server.set_server_name("Servidor OPC UA - Sistema Multitanque")

        # Registrar un espacio de nombres (Namespace)
        uri = "http://virtual.multitank.com"
        idx = await self.server.register_namespace(uri)

        # Crear un objeto organizador para el sistema en el nodo raíz de Objetos
        objects = self.server.nodes.objects
        sistema_obj = await objects.add_object(idx, "SistemaMultitanque")

        # Crear variables asociando los NodeId numéricos solicitados (1010 a 1016)
        # Nota: Usamos ua.NodeId(identificador, namespace_index)
        self.node_remote = await sistema_obj.add_variable(ua.NodeId(1010, idx), "Remote", self.remote)
        self.node_ctrl_bomba = await sistema_obj.add_variable(ua.NodeId(1011, idx), "CtrlBomba", self.ctrl_bomba)
        self.node_ctrl_p_valve = await sistema_obj.add_variable(ua.NodeId(1012, idx), "CtrlPValve", self.ctrl_p_valve)
        self.node_ctrl_s_valve = await sistema_obj.add_variable(ua.NodeId(1013, idx), "CtrlSValve", self.ctrl_s_valve)
        self.node_ctrl_b_valve = await sistema_obj.add_variable(ua.NodeId(1014, idx), "CtrlBValve", self.ctrl_b_valve)
        self.node_nivel_1 = await sistema_obj.add_variable(ua.NodeId(1015, idx), "NivelTanque1", self.nivel_tanque_1)
        self.node_nivel_2 = await sistema_obj.add_variable(ua.NodeId(1016, idx), "NivelTanque2", self.nivel_tanque_2)

        # Permitir que los clientes escriban en las variables de control
        await self.node_remote.set_writable()
        await self.node_ctrl_bomba.set_writable()
        await self.node_ctrl_p_valve.set_writable()
        await self.node_ctrl_s_valve.set_writable()
        await self.node_ctrl_b_valve.set_writable()
        
        # Las variables de proceso son de solo lectura para el cliente externo (las escribe el modelo)
        await self.node_nivel_1.set_writable(False)
        await self.node_nivel_2.set_writable(False)

        logger.info("Nodos OPC UA configurados correctamente.")

    async def simulation_loop(self):
        """Bucle en tiempo real que ejecuta el balance físico y actualiza el servidor."""
        dt = 1.0  # Intervalo de actualización en segundos
        while True:
            try:
                # 1. Leer los valores actuales desde el servidor OPC UA (escritos por clientes o SCADA)
                self.remote = await self.node_remote.get_value()
                self.ctrl_bomba = await self.node_ctrl_bomba.get_value()
                self.ctrl_p_valve = await self.node_ctrl_p_valve.get_value()
                self.ctrl_s_valve = await self.node_ctrl_s_valve.get_value()
                self.ctrl_b_valve = await self.node_ctrl_b_valve.get_value()

                # 2. Ejecutar modelo físico (si está en modo remoto)
                if self.remote:
                    q_entrada = (self.ctrl_bomba / 100.0) * (self.ctrl_p_valve / 100.0) * 2.0
                    q_trans = (self.ctrl_s_valve / 100.0) * 1.5 * (max(0.0, self.nivel_tanque_1) ** 0.5)
                    q_salida_2 = (self.ctrl_b_valve / 100.0) * 1.5 * (max(0.0, self.nivel_tanque_2) ** 0.5)

                    # Balance de masa
                    self.nivel_tanque_1 = max(0.0, min(self.max_nivel, self.nivel_tanque_1 + (q_entrada - q_trans) * dt))
                    self.nivel_tanque_2 = max(0.0, min(self.max_nivel, self.nivel_tanque_2 + (q_trans - q_salida_2) * dt))

                    # 3. Escribir los nuevos niveles calculados de vuelta al servidor OPC UA
                    await self.node_nivel_1.write_value(self.nivel_tanque_1)
                    await self.node_nivel_2.write_value(self.nivel_tanque_2)

                    logger.info(f"T1: {self.nivel_tanque_1:.2f} m | T2: {self.nivel_tanque_2:.2f} m | Bomba: {self.ctrl_bomba}%")

            except Exception as e:
                logger.error(f"Error en el ciclo de simulación: {e}")

            await asyncio.sleep(dt)

    async def start(self):
        await self.setup_server()
        async with self.server:
            logger.info("Servidor OPC UA iniciado en opc.tcp://0.0.0.0:4840/freeopcua/server/")
            # Ejecutar la simulación concurrentemente con el servidor
            await self.simulation_loop()

if __name__ == "__main__":
    sim_server = MultiTankOPCUAServer()
    try:
        asyncio.run(sim_server.start())
    except KeyboardInterrupt:
        logger.info("Servidor detenido por el usuario.")
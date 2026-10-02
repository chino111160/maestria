# Practica 2 - OPC UA (Taller 5, Bloque 2)

## 2a - Los dos servidores OPC UA

Verificados ambos con el cliente minimo en contenedor (alternativa que la propia guia ofrece a
UaExpert, lamina 32):

- **opcua-py** (propio, :4840/lab/): Tanque1.Nivel=79.58 (rango 20-80 OK), Temperatura=22.97
  (rango 15-25 OK), Valvula=False.
- **opc-plc** (simulador oficial Microsoft, :50000): arbol de 9 nodos bajo Objects (Aliases,
  NetworkSet, Locations, DeviceTopology, OpcPlc...) - mucho mas rico que el servidor propio,
  confirma su rol de "estresar" con cientos de nodos.

## 2b - Escritura de Valvula

write_value(True) y write_value(False) sobre Tanque1.Valvula confirmados por lectura posterior -
variable realmente escribible (a diferencia de Nivel/Temperatura, que son de solo lectura por
diseno del servidor propio).

## 2c - Ignition como cliente OPC UA

Se encontro que ya existia una conexion "opcua-py-lab" (de la sesion del 24-sep) apuntando al
mismo servidor que "OPC_Python" pediria crear - se uso esa en vez de duplicar. Se creo la
conexion que faltaba, **OPC_PLC** (opc.tcp://opc-plc:50000, Security None/None, autenticacion
Anonymous, certificado confiado), vulnerando el asistente de Ignition paso a paso (discovery ->
seleccion de servidor -> seleccion de endpoint -> certificado -> confirmar -> configurar).

**Resultado: 3/3 Connected Servers** (Ignition OPC UA Server interno + OPC_PLC + opcua-py-lab) -
exactamente el criterio de exito de la lamina 34. Captura en capturas/practica2c_3_3_connected_servers.jpg.

## Nota

No se instalo UaExpert (pide cuenta en Unified Automation) - se uso la alternativa en contenedor
que la guia explicitamente ofrece como equivalente para 2a/2b. 2c si se hizo por la interfaz web
real de Ignition.

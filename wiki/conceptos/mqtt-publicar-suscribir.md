---
tipo: concepto
modulo: [M8]
tags: [redes-industriales, mqtt, iiot, protocolos, node-red]
fecha_creacion: 2026-10-01
fecha_actualizacion: 2026-12-03
fuentes: 1
estado: activo
---

# MQTT: publicar/suscribir frente al modelo cliente-servidor de Modbus y OPC UA

Tercer protocolo del banco de control físico ([[../entidades/banco-de-control-ot-lab]]), y el primero del curso que rompe el patrón cliente-servidor de [[protocolos-modbus-opcua-practica|Modbus y OPC UA]]. Probado en el bloque extra del [[../entidades/taller-5-practicas-guiadas-otlab|Taller 5]].

## El cambio de modelo

En Modbus y OPC UA, el cliente pregunta directo al servidor — uno a uno, y cada lado necesita conocer la dirección del otro. MQTT intercala un **bróker** (`mosquitto`, siempre corriendo en `ot-lab`) entre todos los participantes:

- Un **publicador** manda un dato a un **tópico** (una cadena tipo ruta, p. ej. `ot/nodered/tanque1`) sin saber quién lo va a leer.
- Cualquier **suscriptor** de ese tópico (incluido con comodines, `ot/nodered/#`) lo recibe, sin saber quién lo publicó.
- Publicador y suscriptor solo necesitan conocer el nombre del tópico en común — nunca la dirección del otro extremo.

Es el patrón que permite que cientos de sensores IIoT publiquen sin que nadie tenga que programar explícitamente "quién habla con quién", y que un mismo dato tenga N consumidores (un dashboard, un histórico, una alarma) sin que el publicador sepa que existen.

## La cadena construida: OPC UA → Node-RED → MQTT

Usando Node-RED (`localhost:1880`) como pasarela/traductor:

1. **Lectura Modbus directa** (práctica de calentamiento): nodo `Modbus-Read` (paquete `node-red-contrib-modbus`) contra `modbus-sim` (172.28.0.30:5020, FC3, dirección 0, cantidad 3) → `[260, 500, 800]` en un nodo `debug`, repitiendo cada 10 s.
2. **Lectura OPC UA**: nodo `OpcUa-Client` (paquete `node-red-contrib-opcua`) contra `opcua-py` (`opc.tcp://172.28.0.21:4840`, seguridad `None/None`). Los 3 Node-IDs de `Tanque1` (`Nivel`=`ns=2;i=2`, `Temperatura`=`ns=2;i=3`, `Valvula`=`ns=2;i=4`) se descubrieron navegando con un nodo `OpcUa-Browser` dedicado — no vienen documentados de antemano, hay que recorrer el árbol `Objects (ns=0;i=85) → Tanque1 (ns=2;i=1) → hijos`.
3. **Consolidación**: un nodo `function` acumula en contexto de flujo (`flow.set`/`flow.get`) el último valor de cada una de las 3 lecturas (llegan en mensajes separados, no de una vez) y arma un único JSON `{"nivel":..., "temperatura":..., "valvula":...}`.
4. **Publicación**: nodo `mqtt out` hacia el bróker `mosquitto` (172.28.0.60:1883), tópico `ot/nodered/tanque1`.
5. **Verificación independiente**: un suscriptor **fuera** del propio flujo de Node-RED (`mosquitto_sub -t 'ot/nodered/#'` ejecutado directo contra el contenedor `mosquitto`) recibió el JSON completo — confirma que el mensaje de verdad pasó por el bróker como un tercero cualquiera lo vería, no solo que Node-RED "cree" haberlo publicado.

## MQTT en el 1883 va en claro

Capturando el puerto 1883 en el espacio de red de `mosquitto` (25 s), un `PUBLISH` se ve con su cabecera `0x30` (tipo 3, QoS 0, sin retención), el tópico `ot/nodered/tanque1` y el contenido completo legible en el volcado: `{"temperatura":18.19…,"valvula":false,"nivel":70.86…}`. No hace falta ninguna herramienta especial; cualquier equipo del segmento que vea el tráfico lee el valor de proceso. Además el bróker aceptó la conexión de Node-RED sin credenciales, así que también cualquiera podría publicar. Las mitigaciones habituales: TLS (8883), autenticación y listas de acceso por tópico. Es el mismo contraste que con OPC UA ([[protocolos-modbus-opcua-practica]]): allí el cifrado deja visible solo el "sobre" (`MSGF`); aquí, con la configuración por defecto del laboratorio, no hay sobre que valga.

Cada lectura publicada aparece dos veces en la captura: de Node-RED al bróker y del bróker de vuelta, porque el propio flujo tiene un `mqtt in` suscrito a `ot/nodered/#`. 18 `PUBLISH` en 25 s = 3 lecturas × 3 ciclos de 10 s × 2 sentidos.

## Lección: un editor con copia vieja sobrescribe lo desplegado por otra vía

Los flujos de Node-RED se pueden modificar por la API HTTP (`POST /flows`) además de por el editor. Si el editor del navegador sigue abierto con una copia anterior y se pulsa "Instanciar", despliega esa copia y borra en silencio lo hecho por la API: así se perdió la cadena MQTT el 02-oct y hubo que restaurarla. Antes de editar un flujo tocado por otra vía, recargar la página.

## Hallazgo real: el nodo OPC UA Client no lee de `msg.payload`

El error más costoso en tiempo de esta práctica: el nodo `OpcUa-Client` de `node-red-contrib-opcua` (con `Action=READ`) espera el Node-ID a leer en **`msg.topic`**, no en `msg.payload` como sería intuitivo — enviar un array de items en `payload` solo produce el aviso `can't work without OPC UA NodeId - msg.topic empty`. Además, por defecto trae **3 salidas** (no 1), y si ninguna está conectada a un nodo `debug`, el nodo lee con éxito en silencio: ni error ni resultado visible, lo que simula un fallo pero en realidad es un cable faltante. Diagnosticado exportando el flujo completo a JSON (menú ☰ → Exportar → flujo actual → JSON) para inspeccionar los `wires` de cada nodo directamente, en vez de confiar en lo que parecía visualmente conectado en el canvas.

## Hallazgo secundario: la temperatura del simulador oscila, no es ruido aleatorio

Leyendo `Temperatura` repetidamente cada 10 s se observó un patrón: 24.9 → 23.1 → 21.3 → 20.0 → 16.9 → 15.1 → 15.5 → 17.7 → 21.0 → 23.8 → 25.0 → 24.1 → 21.4 → 18.1 → 15.5 → 22.4 ... — una onda, no una caminata aleatoria. El simulador de `opcua-py` modela un ciclo de calentamiento/enfriamiento periódico (probablemente una función seno con el tiempo), no simplemente ruido — relevante si se usa este tanque simulado como fuente de datos para probar un algoritmo de control o detección de anomalías: una serie de tiempo realista tiene estructura, no es puro ruido blanco.

## Conexión con IA + automatización / tesis

El patrón pub/sub es el que usa cualquier arquitectura IIoT real de borde (edge) hacia la nube — el mismo que [[../modulos/m8-informatica-industrial|M8]] ya documentó en la arquitectura de 4 eslabones (cosas→edge→premisas→nube). Para [[../tesis/protocolo|SynchroCity]], es el modelo natural para que múltiples sensores de tráfico (cámaras, lazos inductivos, APIs externas) publiquen de forma desacoplada hacia la capa de fusión bayesiana, sin que cada fuente necesite conocer de antemano qué componente va a consumir su dato.

## Ver también

[[protocolos-modbus-opcua-practica]], [[../entidades/taller-5-practicas-guiadas-otlab]], [[../entidades/banco-de-control-ot-lab]], [[redes-industriales-fundamentos]], [[../entidades/zanella-2014-iot-smart-cities]] (el mismo dilema consultar/suscribirse en IoT urbano: *observe* de CoAP)

---
tipo: concepto
modulo: [M8]
tags: [redes-industriales, modbus, opc-ua, scada, protocolos]
fecha_creacion: 2026-09-24
fecha_actualizacion: 2026-10-02
fuentes: 2
estado: activo
---

# Modbus y OPC UA en la práctica: bytes reales, no solo teoría

Complemento práctico de [[redes-industriales-fundamentos]] (que los presenta como ejemplos de "modelo de conexión") — aquí se documenta cómo se ven **de verdad**, byte a byte, usando el laboratorio [[../entidades/banco-de-control-ot-lab|ot-lab]] ([[../entidades/taller-1-docker]]).

## Modbus TCP: la trama completa, a mano

Una petición Modbus TCP de "leer 3 holding registers desde el offset 0" son exactamente estos 12 bytes:

```
00 01 00 00 00 06 01 03 00 00 00 03
```

| Bytes | Campo | Valor | Significado |
|---|---|---|---|
| `00 01` | Transaction ID | 1 | El cliente lo elige; el servidor lo copia en la respuesta para que el cliente empareje petición/respuesta |
| `00 00` | Protocol ID | 0 | Siempre 0 para Modbus |
| `00 06` | Length | 6 | Cuántos bytes siguen (Unit ID + PDU) |
| `01` | Unit ID | 1 | Para pasarelas TCP→RTU; un servidor TCP puro casi nunca lo usa para filtrar |
| `03` | Function Code | 3 | Read Holding Registers |
| `00 00` | Starting Address | 0 | Offset **0-based** |
| `00 03` | Quantity | 3 | Leer 3 registros |

La respuesta trae los datos: `00 01 00 00 00 09 01 03 06 00 19 00 48 00 00` → Byte Count `06` (3 registros × 2 bytes) + `00 19`=25, `00 48`=72, `00 00`=0 → **`[25, 72, 0]`**.

Estos 12+15 bytes se pueden armar y enviar sin ninguna librería, con un socket TCP crudo (se hizo así desde PowerShell contra `localhost:5020`, ver [[../entidades/taller-1-docker]]) — Modbus no tiene nada de "mágico", es un acuerdo muy simple sobre el orden de unos pocos bytes.

### La trampa del direccionamiento 0-based vs. 4xxxx

Modbus nació con una convención de nombrar registros como `40001, 40002…` (prefijo `4` = holding register, número **empezando en 1**). Las librerías modernas (pymodbus, etc.) direccionan **desde 0**. En `ot-lab`, `server.json` define las claves `"0","1","2"` = `1234, 25, 72`, pero leer desde el offset 0 devuelve `25` (la clave `"1"`) — un desfase de uno que reproduce exactamente esa confusión histórica. Es una fuente de errores real al conectar un SCADA a un PLC de otra marca/generación.

### Modbus no tiene control de acceso

Se probó escribir directamente sobre el registro 0 del simulador (`write_register`) y **se aceptó sin ninguna verificación**, sobrescribiendo el valor que "se suponía" de solo lectura. Modbus (protocolo de los 80) no distingue quién pregunta ni qué debería poder tocar — cualquier cliente que alcance el puerto puede escribir cualquier registro. La seguridad depende enteramente de capas externas (segmentación de red, listas de acceso), nunca del protocolo mismo. Ver [[seguridad-en-redes-ot]].

## OPC UA: nodos con nombre, tipo y permisos

Frente a Modbus, OPC UA organiza los datos en un árbol navegable (`Objects → Tanque1 → Nivel`), con nombre, tipo de dato y **permisos por nodo**. Se probó:

- Escribir `Tanque1.Valvula = true` → aceptado (es un actuador, diseñado para escritura).
- Escribir `Tanque1.Nivel = 999` → rechazado con **`BadUserAccessDenied`**: el servidor decide, nodo por nodo, qué se puede escribir, independientemente de qué cliente pregunte.

Esa es la diferencia estructural entre los dos protocolos: en Modbus el control de acceso (si existe) vive en la aplicación que interpreta los números; en OPC UA vive en el propio modelo de datos del servidor.

## Conectar OPC UA a un SCADA real (Ignition)

Se construyó de punta a punta la cadena `sensor simulado (servidor OPC UA propio en Python, asyncua) → conexión OPC UA en Ignition → tag del proyecto → componente visual (Numeric Label) en una pantalla` — ver el recorrido completo, con los errores reales encontrados (`Error_Configuration` por ruta OPC vacía, selección múltiple de tags al arrastrar), en [[../entidades/taller-1-docker]].

La misma cadena se repitió con Modbus en el [[../entidades/taller-5-practicas-guiadas-otlab|Taller 5]]: `Device Connection` (Modbus TCP) → **servidor OPC UA interno de Ignition**, que actúa de traductor universal de protocolos → tag con sintaxis `[NombreDispositivo]Dirección` → componente en una vista Perspective. El dato clave: aunque `ModbusSim` se conecta por Modbus (no OPC UA), Ignition expone *todos* sus dispositivos — sin importar el protocolo real — a través de ese servidor OPC UA interno; por eso el tag se crea eligiendo "Ignition OPC UA Server", no el nombre del dispositivo Modbus directamente.

## Cifrado real en OPC UA: verlo en la captura, no solo leerlo

Con dos capturas de Wireshark sobre la misma variable (`Tanque1.Nivel` de `opcua-py`), se comparó `None/None` contra `Basic256Sha256`/`SignAndEncrypt`:

- **Sin cifrar**: el filtro `opcua` de Wireshark reconoce `PublishRequest`/`PublishResponse`; inspeccionando un paquete se lee el valor real en texto plano: `Double: 76.8887457065281`.
- **Cifrado**: el mismo filtro no encuentra nada — Wireshark ni siquiera etiqueta el protocolo, solo `TCP` genérico. En el volcado hexadecimal solo son legibles 4 bytes (`MSGF`, la cabecera "es un mensaje OPC UA completo"); todo lo demás es ruido sin patrón. Un atacante sabe que hay una conversación OPC UA (el "sobre" es visible), pero no puede leer ni un valor (el "contenido" está sellado).

Es la demostración con bytes reales de por qué OPC UA puede ser "seguro por diseño" y Modbus, estructuralmente, no — Modbus nunca tuvo esta opción desde su diseño original.

## Quién sondea y cada cuánto: Modbus es "pregunta y respuesta", el ritmo lo pone el cliente

Modbus es puramente de sondeo (*polling*): el servidor nunca avisa de nada, el cliente tiene que preguntar. Por eso la **frecuencia de lectura no es una propiedad del protocolo sino de cada cliente**. Midiendo 60 s de tráfico real hacia el mismo simulador (`modbus-sim`), tres herramientas distintas leyendo la misma función (FC 3) se comportaron así: Ignition cada 1.00 s, FUXA cada 3.00 s y Node-RED cada 10.00 s, con variación imperceptible (temporizadores de reloj). Antes, OpenPLC como maestro había mostrado un sondeo de 100 ms.

Lo que se aprende de esa comparativa ([[../entidades/taller-5-practicas-guiadas-otlab|Taller 5, bloque extra]]):

- **Costo de red proporcional al ritmo**: a 100 ms, un cliente genera ~600 peticiones por minuto; a 1 s, 60; a 10 s, 6. Elegir el periodo de sondeo es dimensionar el tráfico de la red, no un detalle cosmético.
- **Los relojes se superponen**: tres clientes con periodos de 1, 3 y 10 s producen un patrón total que se repite cada 30 s (mínimo común múltiplo). Es la "línea base" de la red: un cliente nuevo o una lectura fuera de ese ritmo se nota en el I/O Graph de Wireshark.
- **La conexión TCP es persistente en los tres** (0 conexiones nuevas en 60 s): abrir y cerrar por lectura es una decisión del cliente, no una exigencia de Modbus.
- **Unit ID distinto por cliente** (Ignition 0, FUXA 1) y el servidor responde igual a todos: refuerza lo dicho arriba, el servidor Modbus TCP no valida quién pregunta.
- **Transaction ID como huella**: es un contador por conexión y por cliente (Ignition iba por ~10 118, FUXA por ~41), así que delata cuántas peticiones lleva cada uno y, por tanto, desde cuándo está conectado.

Contraste con la cadena MQTT de [[mqtt-publicar-suscribir]]: allí el bróker empuja los datos a los suscriptores en cuanto se publican, sin que nadie tenga que sondear.

## Ver también

[[redes-industriales-fundamentos]], [[seguridad-en-redes-ot]], [[contenedores-docker]], [[../entidades/taller-1-docker]], [[../entidades/taller-5-practicas-guiadas-otlab]], [[../entidades/banco-de-control-ot-lab]]

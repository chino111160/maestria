---
tipo: entidad
modulo: [M8]
tags: [opc-ua, prosys, uaexpert, multitanque, suscripcion, practica]
fecha_creacion: 2026-10-29
fecha_actualizacion: 2026-10-29
fuentes: 1
estado: activo
---

# Prácticas OPC UA con Prosys y UaExpert (manual de prácticas, parte I)

Fuente: `M8_Informatica Industrial/OPC UA/guia.pdf` («Manual de prácticas · Informática Industrial», 26 págs., PDF de imágenes sin texto; tiene tres prácticas: 1 *Entry Level*, 2 *Scripting con Python* y 3 *Control de un sistema multitanque con Python*). Es distinto de los talleres del `ot-lab` ([[taller-3-opcua-ot-lab]]): aquí el servidor es **Prosys OPC UA Simulation Server** (Windows, puerto 53530) y el cliente **UaExpert**, sin Docker. Conecta con [[taller-3-opcua-ot-lab]] (mismos conceptos: nodos, NodeId, suscripción, atributos) y con [[../conceptos/protocolos-modbus-opcua-practica]].

## Práctica 1 — montar un servidor y navegar variables (hecha 28/29-oct-2026)

Informe: `OPC UA/practica1/Informe_Practica1_OPCUA_IEEE.pdf` (IEEE, 4 págs., lenguaje sencillo, sin mencionar a Claude ni al docente, por pedido del usuario). Archivos de apoyo en `OPC UA/practica1/`: `simular_nivel.py`, `registrar_reto.py`, `grafica_reto.py`, `reto_registro.csv`, `figuras/` y la fuente en `informe_ieee/`.

- Prosys 2026.1.0-16 (edición gratuita; instalador con firma válida de Prosys OPC Oy) y UaExpert 2.0.2 ya instalados. Proyecto guardado en `OPC UA/project.uasim` (se guardó **antes** de crear `SetPoint_Alarma`; conviene volver a guardar).
- Objeto `MultiTanque` (`ns=3;i=1008`, NodeId numérico en vez del `String` que pedía la guía) con 7 variables del Cuadro 1.1 (NodeId 1010–1016, nombres corregidos a mayúsculas como en la guía) y, para el reto, `SetPoint_Alarma` (1017). Las crearon el usuario a mano; Prosys gratuito responde `BadServiceUnsupported` a `AddNodes`, así que no se pueden crear desde un cliente. Se crearon **sin valor** y se les puso uno por OPC UA (`Remote=false`, controles y `NivelTanque2`=0, `NivelTanque1`=50, `SetPoint_Alarma`=80).
- **El servidor ofrece 11 endpoints** y, aunque se elige `None`, UaExpert pide confiar en el certificado autofirmado de Prosys (`BadCertificateUntrusted`); la guía no lo menciona.
- Atributos leídos del servidor: `Counter` Int32 (`ns=3;i=1001`), `Random` (1002), `Sawtooth` (1003) y `Sinusoid` (1004) Double, todas solo lectura (`CurrentRead`, `HistoryRead`).
- Escritura: `Remote` pasó a `true` desde UaExpert (`Write ... succeeded [ret = Good]`, confirmado con lectura independiente a las 20:25:34). **No se probó** la escritura rechazada en una variable de solo lectura.
- **Reto:** el nivel no lo mueve ningún proceso: lo mueve `simular_nivel.py` (onda 20–90, periodo 60 s, 75 s, una escritura cada 0,5 s). Con `registrar_reto.py` se guardaron 155 muestras: el nivel estuvo **21,5 s sobre el SetPoint de 80**, con primer cruce a los 8,7 s. La vista **Trend View de UaExpert sí existe** (Document → Add...), pero con *Show All Data* comprimía la onda en un trazo y no dibujaba la línea fija del 80; la gráfica del informe se hizo con el CSV (declarado en el informe). El icono de la curva en la barra de UaExpert no es la gráfica: es la captura para Wireshark (pide *keylog file*).
- Las tres preguntas del informe: `Random` = `ns=3;i=1002` (namespace 3 = `http://www.prosysopc.com/OPCUA/SimulationNodes/`); `Sinusoid` es Double; `BadConnectionRejected` = el servidor rechaza la conexión (explicación general, no se produjo).

## Pendiente

- **Subir el informe de la práctica 1** (no se sabe en qué parte de la web se entrega; el usuario no lo indicó) y, si se quiere, repetir la gráfica con la Trend View (desmarcar *Show All Data*, duración 2 min).
- Prácticas 2 (*Datalogger.py*, `asyncua`) y 3 (control de un sistema multitanque con Python, UaExpert contra «gemelo digital») del mismo manual: sin leer en detalle ni hacer.

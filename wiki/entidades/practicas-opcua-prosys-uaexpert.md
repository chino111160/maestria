---
tipo: entidad
modulo: [M8]
tags: [opc-ua, prosys, uaexpert, multitanque, suscripcion, practica]
fecha_creacion: 2026-10-29
fecha_actualizacion: 2026-12-03
fuentes: 2
estado: activo
---

# Prácticas OPC UA con Prosys y UaExpert (manual de prácticas, parte I)

Fuente: `M8_Informatica Industrial/OPC UA/guia.pdf` («Manual de prácticas · Informática Industrial», 26 págs., PDF de imágenes sin texto; tiene tres prácticas: 1 *Entry Level*, 2 *Scripting con Python* y 3 *Control de un sistema multitanque con Python*). Es distinto de los talleres del `ot-lab` ([[taller-3-opcua-ot-lab]]): aquí el servidor es **Prosys OPC UA Simulation Server** (Windows, puerto 53530) y el cliente **UaExpert**, sin Docker. Conecta con [[taller-3-opcua-ot-lab]] (mismos conceptos: nodos, NodeId, suscripción, atributos) y con [[../conceptos/protocolos-modbus-opcua-practica]].

**Copia con texto (ingerida 2026-12-03):** `Automatizacion/laboratorio/OPC UA/Practicas OPC UA.pdf` es el mismo manual, pero compilado desde LaTeX, así que tiene texto y se puede buscar. Su portada da lo que la copia impresa no mostraba:
- autor: **Ing. Galo Guzmán-Guillén, Mgs.** ([[galo-guzman]]);
- origen: manual de la materia **Informática Industrial (INGE-00107) de la carrera de Telecomunicaciones** de la U. de Cuenca, nivel 7, 96 h, período marzo–agosto 2026, reutilizado en M8.

Contenido técnico, código y tablas iguales a la copia anterior. Al citarlo, ojo con dos descuidos del manual: el objetivo OE3 de la práctica 1 está incompleto («OE3. 3.») y la figura 3.2 conserva el rótulo de plantilla «Enter Caption». Los cuatro scripts de `Automatizacion/laboratorio/OPC UA/ejercicios/` son idénticos a los de `practica3/ejercicios/` (ver la práctica 3 más abajo: no funcionaban tal cual).

## Práctica 1 — montar un servidor y navegar variables (hecha 28/29-oct-2026)

Informe: `OPC UA/practica1/Informe_Practica1_OPCUA_IEEE.pdf` (IEEE, 4 págs., lenguaje sencillo, sin mencionar a Claude ni al docente, por pedido del usuario). Archivos de apoyo en `OPC UA/practica1/`: `simular_nivel.py`, `registrar_reto.py`, `grafica_reto.py`, `reto_registro.csv`, `figuras/` y la fuente en `informe_ieee/`.

- Prosys 2026.1.0-16 (edición gratuita; instalador con firma válida de Prosys OPC Oy) y UaExpert 2.0.2 ya instalados. Proyecto guardado en `OPC UA/project.uasim` (se guardó **antes** de crear `SetPoint_Alarma`; conviene volver a guardar).
- Objeto `MultiTanque` (`ns=3;i=1008`, NodeId numérico en vez del `String` que pedía la guía) con 7 variables del Cuadro 1.1 (NodeId 1010–1016, nombres corregidos a mayúsculas como en la guía) y, para el reto, `SetPoint_Alarma` (1017). Las crearon el usuario a mano; Prosys gratuito responde `BadServiceUnsupported` a `AddNodes`, así que no se pueden crear desde un cliente. Se crearon **sin valor** y se les puso uno por OPC UA (`Remote=false`, controles y `NivelTanque2`=0, `NivelTanque1`=50, `SetPoint_Alarma`=80).
- **El servidor ofrece 11 endpoints** y, aunque se elige `None`, UaExpert pide confiar en el certificado autofirmado de Prosys (`BadCertificateUntrusted`); la guía no lo menciona.
- Atributos leídos del servidor: `Counter` Int32 (`ns=3;i=1001`), `Random` (1002), `Sawtooth` (1003) y `Sinusoid` (1004) Double, todas solo lectura (`CurrentRead`, `HistoryRead`).
- Escritura: `Remote` pasó a `true` desde UaExpert (`Write ... succeeded [ret = Good]`, confirmado con lectura independiente a las 20:25:34). **No se probó** la escritura rechazada en una variable de solo lectura.
- **Reto:** el nivel no lo mueve ningún proceso: lo mueve `simular_nivel.py` (onda 20–90, periodo 60 s, 75 s, una escritura cada 0,5 s). Con `registrar_reto.py` se guardaron 155 muestras: el nivel estuvo **21,5 s sobre el SetPoint de 80**, con primer cruce a los 8,7 s. La vista **Trend View de UaExpert sí existe** (Document → Add...), pero con *Show All Data* comprimía la onda en un trazo y no dibujaba la línea fija del 80; la gráfica del informe se hizo con el CSV (declarado en el informe). El icono de la curva en la barra de UaExpert no es la gráfica: es la captura para Wireshark (pide *keylog file*).
- Las tres preguntas del informe: `Random` = `ns=3;i=1002` (namespace 3 = `http://www.prosysopc.com/OPCUA/SimulationNodes/`); `Sinusoid` es Double; `BadConnectionRejected` = el servidor rechaza la conexión (explicación general, no se produjo).

## Práctica 2 — scripting con Python (hecha 29-oct-2026)

Informe: `OPC UA/practica2/Informe_Practica2_OPCUA_IEEE.pdf` (IEEE, 3 págs., lenguaje sencillo, sin mencionar a Claude ni al docente). Archivos en `OPC UA/practica2/`: `Datalogger.py` (código del manual, con variable y duración por línea de comandos), `datos_planta.csv`, `termostato.py`, `termostato.csv`, `simular_temperatura.py`, `grafica_termostato.py`, `informe_ieee/`.

- **Registrador:** 13 lecturas de `Random` (`ns=3;i=1002`) en 12 s, una por segundo; Python 3.12.10 y `asyncua` 2.1.0 en un entorno temporal (en el equipo del usuario basta `pip install asyncua`). La salida con Ctrl+C no se probó.
- **Tres desajustes de la guía:** (1) no existe `Ventilador_ON` en Prosys: el usuario lo creó (`ns=3;i=1019`, Boolean) junto con `Temperatura` (`ns=3;i=1018`, Double); (2) el umbral de 500 no se alcanza con las variables de demostración (−2 a 2; `Counter` ≈ 30), así que `simular_temperatura.py` escribe en `Temperatura` una onda 400–600 (**temperatura simulada**); (3) el nodo `ns=3;i=1003` que sugiere la guía es `Sawtooth` (solo lectura, Double).
- **Termostato:** 67 ciclos, T entre 400,15 y 599,97, ventilador encendido a las 00:46:22 (T=508,5) y apagado a las 00:46:52 (T=492,8), **29 s encendido y 0 de 67 ciclos que contradigan `T > 500`**. Sin histéresis (no se probó). Se corrigió en la redacción una explicación mía anterior: la onda pasa por 500 a los 15 y 45 s de su inicio (30 s), y los 29 s vienen de que el registro empezó ≈2 s después.
- Falta volver a guardar el proyecto de Prosys (File → Save) con las variables nuevas.

## Práctica 3 — control del multitanque con Python (preparada, sin datos del laboratorio)

La práctica 3 del manual pide controlar por OPC UA el **gemelo digital** de un sistema de dos tanques (aplicación 3D de los computadores del laboratorio) y migrar al **sistema real** (`opc.tcp://10.21.162.10:4840`, «disponible únicamente en el Laboratorio», admite un solo cliente). Pregunta de la guía: replicar con Python el control ON/OFF de la figura 3.4. **Ni el gemelo ni el sistema real son accesibles desde casa**: el gemelo no está instalado en el PC y una prueba TCP al puerto 4840 del real falló (el PC sale por el Wi-Fi doméstico 192.168.18.x; la única VPN es Radmin, no la de la universidad).

El usuario había dejado cuatro archivos en `OPC UA/practica3/ejercicios/` (`script.py`, `localserver.py`, `prosys.py`, `ctrl.py`). Se probaron con copias y **no servían tal cual**: `localserver.py` usa el puerto 54840, reservado por Windows (rango 54807–54906, `WinError 10013`); `prosys.py` usa NodeId equivocados (1009, 1013, 1015) y falla siempre con `BadNodeIdUnknown`; `ctrl.py` lee `NivelTanque1` en el 1013 (que es `CtrlSValve`), controla la bomba en vez de la solenoide, no abre válvulas (el modelo no llena con `CtrlPValve=0`) y trabaja en 0–100 y metros, no en 0–1 y cm como el manual.

Se dejó una versión corregida en `OPC UA/practica3/programas/` (ver `LEEME.md`): `multitanque_util.py` (busca variables por nombre), `modelo_multitanque.py` (**modelo propio con parámetros supuestos, no el gemelo**; modo servidor o cliente sobre Prosys) y `controlador_onoff.py` (solenoide con histéresis; protecciones: exige `--confirmo-fuera-de-este-pc`, no escribe `Remote` salvo `--habilitar-remote`, apaga al terminar). Pruebas en casa: oscilación 18,8–21,6 cm con setpoint 20 y 15 cambios de solenoide en 150 s; funciona con NodeId de texto y numéricos; sobre Prosys con setpoint 10 el nivel se queda en 11,1 cm (límite del modelo: el setpoint debe superar ≈11,1 cm). Todo esto es **de casa**; no hay resultados del laboratorio, y el informe de la práctica 3 se **pospone hasta tener datos reales**.

## Pendiente

- **Subir los informes de las prácticas 1 y 2** (no se sabe en qué parte de la web se entrega; el usuario no lo indicó) y, si se quiere, repetir la gráfica con la Trend View (desmarcar *Show All Data*, duración 2 min).
- **Práctica 3:** ejecutar en el laboratorio (gemelo y sistema real) con `programas/controlador_onoff.py`, ajustar setpoint e histéresis, y redactar entonces el informe. Faltan: fecha de entrega, fecha de acceso al laboratorio y si hay VPN de la universidad.

## Práctica 3 — prueba con el gemelo digital (2026-10-30)
El usuario ejecutó `DT_Multitanque/DTSistemaMultitanque.exe` y eligió **Modo Servidor** (por defecto arrancaba en Modo Cliente apuntando a `10.21.162.10:4840`, el sistema real); el gemelo publicó `opc.tcp://localhost:4840` (None, anónimo, `ns=1;s=<nombre>`). `controlador_onoff.py` (sin cambios) lo controló: con setpoint 15 cm el nivel se estabiliza en ~16 cm (equilibrio con la solenoide abierta); con setpoint 20 cm hubo ciclo ON/OFF entre 18,99 y 21,16 cm, 5 cambios de solenoide y periodo de 85–89 s. El tanque 2 llegó a 14,3 cm (marcado máximo 13). Datos y gráfica en `practica3/programas/pruebas_gemelo/`. Sigue pendiente el **sistema real** (solo en el laboratorio) y el informe de la práctica. Ver [[entidades/dt-multitanque-gemelo-digital]].

### Informe de la práctica 3 (2026-11-04)
Redactado en `OPC UA/practica3/informe_ieee/Informe_Practica3_OPCUA_IEEE.tex` (copia del PDF en `practica3/`; IEEEtran, 3 págs., lenguaje sencillo, sin mencionar a Claude ni al docente). Usa **solo datos del gemelo digital** (setpoint 15 y 20 cm) y declara de forma explícita que la **prueba con el sistema real no se realizó**; incluye un plan de cinco pasos para hacerla en el laboratorio. Cuando haya datos reales hay que añadir esa sección y comparar. Referencias hechas de memoria: la guía, IEC 62541 y el repositorio de asyncua (verificar antes de entregar).

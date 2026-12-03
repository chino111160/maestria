---
tipo: modulo
modulo: [M8]
tags: [redes-industriales, industria-4.0, docker, scada]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-12-03
fuentes: 7
estado: activo
---

# M8 — Informática Industrial

Fuente cruda: [`../../M8_Informatica Industrial/`](<../../M8_Informatica Industrial/>)

Redes industriales e Industria 4.0, pirámide CIM y modelo Purdue, redes de control vs. redes de datos, contenedores Docker para un laboratorio OT completo. Profesor: [[pablo-barbecho]]. Curso muy orientado a práctica: banco de control físico + laboratorio OT en Docker (ver [[banco-de-control-ot-lab]]).

## Fuentes ingeridas

- [x] `Clase 1 - Redes industriales e Industria 4.0.pdf` (2026-09-16, 56 slides) — presentación del módulo, motivación (casos DataLights Cuenca), qué es una red industrial (controladores, SCADA/DCS, modelos de conexión, tipos de tráfico, topologías), Industria 4.0 (4 revoluciones, CPS, tecnologías habilitadoras, arquitectura IIoT), OT vs IT, aterrizaje en el banco de control. Ver [[redes-industriales-fundamentos]], [[industria-4-0]].
- [x] `Clase 2 - Piramide CIM y redes de control vs datos.pdf` (2026-09-16, 74 slides) — modelo de madurez (4 etapas, con el mismo banco de control como hilo conductor), pirámide CIM (5 niveles) vs. modelo Purdue (0-5 + IDMZ 3.5), actualización 2026 (NAMUR NOA), redes de control vs. redes de datos, cierre de Unidad 1 con quiz de 5 preguntas. Ver [[piramide-cim-y-modelo-purdue]], [[redes-de-control-vs-redes-de-datos]].
- [x] `docker/Instalacion Docker y WSL2 - OT-Lab (registro).docx` (2026-09-16) — registro propio de instalación del entorno OT-Lab (WSL2+Docker+Ubuntu), 100% operativo, con 2 problemas reales resueltos. Ver [[entorno-ot-lab-docker]].
- [x] `formato_horario_profesores Pablo Barbecho-signed.pdf` (2026-09-22) — **horario oficial de clases** de M8 (no es solo "horario del profesor" como se había catalogado antes — corregido). Firmado electrónicamente el 22-jul-2025 por Fabián Astudillo Salinas, PhD., director de la maestría (mismo firmante que el horario de [[../modulos/m7-modelado-identificacion|M7]] — ver [[../entidades/fabian-astudillo-salinas]]). 15 sesiones del 9-sep al 25-nov-2026 (miércoles 18h00–21h00, salvo 3 sábados 08h00–12h00), 49 horas totales. Cruzado con la hoja de ruta de [[../entidades/pablo-barbecho]] (16 sesiones numeradas S1-S16): S1 = 9-sep, **S2 = 16-sep** — es decir que **"cierra U1: prueba + informe L1" (fila S2 de la hoja de ruta) cayó el 16-sep-2026, antes de hoy** — ver nota urgente en [estudio/pendientes.md](../estudio/pendientes.md). Mapeo de S3 en adelante no confirmado (el calendario tiene 15 fechas para 16 sesiones, posible que alguna S no tenga clase presencial propia).

- [x] `Taller1_Docker_otlab_INI.pdf` (2026-09-23, 35 diapositivas) — **Taller 1: gestión y despliegue de contenedores Docker** (17 y 21-sep). Cubre conceptos, Dockerfile, volúmenes, redes, Compose, bitácora de evidencias y el cap. 4 de la guía (instalación de ot-lab: 9 servicios y 4 comprobaciones). Se resolvió completo en la misma sesión, salvo el `docker push`; entregables en [`Taller1_entrega/`](<../../M8_Informatica Industrial/Taller1_entrega/>). Ver [[taller-1-docker]], [[contenedores-docker]].
- [x] `Taller4_otlab_puesta_en_marcha_INI.pdf` (2026-09-23, 36 diapositivas) — **guía del docente ampliada del mismo cap. 4** (puesta en marcha de ot-lab): mismo contenido técnico que la sección D del Taller 1, pero mucho más detallado y con una **quinta comprobación** que el Taller 1 no tenía (ingreso a Ignition + modo trial explicado). Recorrida en vivo, explicada paso a paso para alguien nuevo en Docker/redes industriales, sobre el laboratorio ya en marcha del Taller 1: confirmó 9/9 servicios `Up`, Modbus `[25,72,0]`, OPC UA `Tanque1.Nivel`, y de paso destapó que el contenedor `conpot` corría con un mapeo de puerto (`10080`) anterior a la corrección ya presente en el archivo (`18800`, el que evita el bloqueo `ERR_UNSAFE_PORT` de Chrome) — se recreó solo ese servicio (`--force-recreate`) sin tocar los demás. Ver [[taller-1-docker]].
- [x] Prácticas de "capítulo 5" (24-sep-2026, sesión propia, sin PDF nuevo) — a pedido explícito del usuario, recorrido práctico de las 4 áreas que el propio Taller 4 anuncia como siguientes: Modbus/OPC UA a fondo (lectura/escritura/permisos), primera pantalla SCADA construida en Ignition Designer, Wireshark + captura real de tráfico Modbus dentro de Docker, y seguridad con `nmap` contra Conpot (incluido un incidente real: el escaneo tumbó el HTTP del honeypot). Ver [[protocolos-modbus-opcua-practica]], [[seguridad-en-redes-ot]], [[taller-1-docker]].
- [x] `Taller2_Practicas_guiadas_otlab_INI.pdf` (2026-09-30/2026-10-02, 70 diapositivas) — **Taller 5: prácticas guiadas del laboratorio** (título interno distinto del nombre de archivo, mismo patrón que `Taller4_...`). Cubre los 5 bloques campo→control→SCADA→tráfico→seguridad más el bloque extra: Modbus (con 2 retos completos), OPC UA (incluida Ignition como cliente), SCADA con Ignition (Device Connections, tags, vista Perspective), captura de tráfico (cifrado vs. claro, estadísticas, `nmap`), honeypot Conpot (ataque simulado + correlación forense), y FUXA + Node-RED + MQTT (pasarela OPC UA/Modbus → bróker, publicación/suscripción verificada) con la comparativa de frecuencia de sondeo de Ignition/FUXA/Node-RED medida en Wireshark. Resuelto por el usuario mismo, tecleando cada paso, con guía detallada por ser nuevo en el tema. Ver [[taller-5-practicas-guiadas-otlab]].
- [x] `Taller3_PLC_fisicos_INI.pdf` (2026-11-18, 35 láminas; título interno **Taller 6**, en la web «Taller 3b») — **integración de los PLC físicos** (Controllino + ESP32 PLC 14) con ot-lab: red física `192.168.10.0/24`, bridge+NAT vs macvlan, firmware (OpenPLC, Tools40, ArduinoModbus), `mbpoll`, RS485 y pasarela RTU→TCP, MQTT con TLS, ejercicios E8–E14. **Solo leído; no hecho** (exige hardware real). Ver [[taller-6-plc-fisicos]].
- [x] `Laboratorio_L10_LoRa/TallerLoRa_P2P_INI.pdf` (2026-11-18, 32 láminas) — **Taller LoRa P2P**: un mensaje entre dos Heltec V3 (tiempo en el aire, SF, RSSI/SNR, canales por grupo, buffer del radio), Entregables 1–2 y el reto de fragmentar una página de ≈2000 caracteres. Solo leído; entregables sin hacer. Ver [[taller-lora-p2p]], [[laboratorio-l10-lora]].
- [x] `ii-l10-guia-v2.pdf` (2026-11-18, 29 págs.) — **guía oficial de la práctica L10** (IIoT de largo alcance con LoRaWAN, RN2903 + ESP32 PLC 14): cinco partes, reto de envío por excepción, rúbrica de 100 + 10 y 10 entregables, informe conjunto con L9. Hecha en el banco virtual con datos simulados; faltan el ítem 5 del §i y piezas de L9. Ver [[guia-l10-lorawan-oficial]], [[laboratorio-l10-lora]].
- [x] `Clase12_Cierre_Proyecto_INI.pdf` (2026-11-28, 59 láminas; título interno **Sesión 16 de 16**, cierre del curso). Tiene tres bloques:
  - repaso de RA1–RA4 y de las unidades U1–U7;
  - **prueba escrita U5–U7** (15 min, sin apuntes, con el desglose de una trama);
  - **enunciado del proyecto final integrador (30 %)**: piso mínimo Modbus RTU sobre RS-485 entre el ESP32 PLC 14 (esclavo, con la temperatura) y el Controllino Mega (maestro, con la lógica y el relé), más el HMI Stone. Exige al menos dos de cinco extensiones: Modbus TCP, MQTT nativo a ThingsBoard, LoRaWAN, seguridad TLS/IEC 62443 y HMI de varias páginas.

  La rúbrica, los entregables (informe IEEE, repositorio y video de respaldo) y la defensa de 12 min están en la página del proyecto. Las fechas se publican en el aula virtual. Ver [[proyecto-final-m8-integrador]].

## Fuentes de referencia (no ingeridas en detalle)

- `docker/Docker y WSL2 para el OT-Lab.html` (+ `_files/`) — guardado roto de un Artifact (sin contenido real); el registro real está en el `.docx` ya ingerido.
- `taller 1 Gestion de contenedores de docker.pdf` — mismo Taller 1 (mismo título interno, 35 págs.) sin capa de texto; se usó la versión `_INI` de arriba.

## Conceptos generados

[[redes-industriales-fundamentos]], [[industria-4-0]], [[piramide-cim-y-modelo-purdue]], [[redes-de-control-vs-redes-de-datos]], [[contenedores-docker]], [[protocolos-modbus-opcua-practica]], [[seguridad-en-redes-ot]], [[mqtt-publicar-suscribir]]

## Entidades relacionadas

[[pablo-barbecho]], [[banco-de-control-ot-lab]], [[entorno-ot-lab-docker]], [[taller-1-docker]], [[taller-5-practicas-guiadas-otlab]], [[taller-6-plc-fisicos]], [[taller-lora-p2p]], [[guia-l10-lorawan-oficial]], [[proyecto-final-m8-integrador]], [[proyectos-tia-multitanque-opcua]] (S7-1500 como cliente OPC UA del multitanque, con HMI TP900), [[programa-plc-scada-siemens-rockwell]] (curso externo de PLC/SCADA con programa de estudio propio), [[programa-master-ciberseguridad]] (plan de un máster de ciberseguridad; profundiza la seguridad OT)

## Conexión con tesis / enfoque IA+automatización

La pirámide CIM formaliza dónde encaja un sistema de control de tráfico inteligente (nivel de control vs. nivel de datos/supervisión) — marco útil para justificar la arquitectura de SynchroCity, la sombra digital de la tesis. La arquitectura IIoT de 4 eslabones (cosas→edge→premisas→nube) es prácticamente un plano reutilizable para cualquier proyecto de sensado urbano/tráfico: sensores de tráfico como "cosas", un gateway/edge que filtra localmente, y la nube con modelos de IA — el mismo patrón que ya usa DataLights en sus casos de Cuenca (fugas de agua + IA).

**Conexión con [[m5-redes-complejas|M5]]**: [[../conceptos/redes-de-control-vs-redes-de-datos]] distingue OT/IT a nivel de arquitectura física; [[../conceptos/teoria-de-percolacion]] de M5 da el marco matemático para responder, sobre esa misma red OT, qué tan degradada puede estar (qué fracción de nodos/enlaces caídos) antes de perder funcionalidad — directamente relevante para argumentar la resiliencia de cualquier despliegue industrial o de SynchroCity ante fallos de sensores/comunicación.

**Conexión con M7** (hardware compartido, no solo temática): el EPC del [[../entidades/banco-de-control-ot-lab|banco de control]] (motor DC + encoder de 36 pulsos/rev) es el mismo "Entrenador de Planta de Control (EPC, DataLights)" que usan las Prácticas 2-5 del Manual de Laboratorios APE de [[../modulos/m7-modelado-identificacion|M7]] — confirmado por la resolución de encoder (36 ppr) coincidente en ambas fuentes, ingeridas por separado. M8 pone esa planta en contexto de arquitectura (nivel de campo/control de la [[../conceptos/piramide-cim-y-modelo-purdue|pirámide CIM]], supervisada por SCADA vía Modbus/OPC UA); M7 la identifica y modela (AR/ARMA, espacio de estados, Kalman).

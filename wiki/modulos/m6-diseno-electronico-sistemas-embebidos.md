---
tipo: modulo
modulo: [M6]
tags: [electronica, pcb, altium, sistemas-embebidos]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-12-04
fuentes: 9
estado: activo
---

# M6 — Diseño Electrónico y Sistemas Embebidos

Fuente cruda: [`../../M6_Diseno electronico y sistemas embebidos/`](<../../M6_Diseno electronico y sistemas embebidos/>)

Diseño de PCB y esquemáticos con Altium Designer, ejemplos jerárquicos, práctica de librerías de esquemático/PCB propias. Profesor: [[juan-diego-belesaca]]. Módulo con actividad reciente.

## Fuentes ingeridas

- [x] `DisenoElectronicoYSistemasEmbebidos-JuanDiegoBelesaca-V2026-CIV-signed-signed.pdf` (2026-09-16) — sílabo oficial: 5 unidades, evaluación, bibliografía. Ver [[juan-diego-belesaca]].
- [x] `Capitulo1.pdf` (2026-09-16) — introducción: flujo esquemático/hardware/software, PCB (THT/SMT, pistas, capas), Altium Designer, comparación ESP32/Atmel/Microchip, historia de Espressif. Ver [[flujo-de-diseno-electronico]], [[sistemas-embebidos-soc-esp]].
- [x] `ejemplos/` (2026-09-16) — serie propia de 8 ejemplos progresivos de Altium (01-02 armados en Altium, 03-08 con guía completa y capstone diseñado). Ver [[proyecto-serie-ejemplos-altium]].
- [x] `practica_1/` (2026-09-16) — tarea real de clase: fuente dual regulada 5V/12V (7805+7812), en construcción en Altium. Ver [[practica-1-fuente-dual-7805-7812]].
- [x] `practica_2/` (2026-09-29) — tarea real de clase: shield para Arduino Uno con regulador buck TPS562201 a 5V y banco de 2 LED de alta potencia a 12V, en construcción en Altium. Ver [[practica-2-shield-arduino-tps562201]].
- [x] `practica_3/` (2026-10-05) — tarea real de clase sin enunciado: rehacer en Altium un proyecto jerárquico de 5 hojas de referencia (hoja superior, fuente 5 V/12 V, amplificador de audio con LM386, circuito con dsPIC30F4011 + DAC0808 y tornillos de montaje); compila sin errores. Ver [[practica-3-fuente-amplificador-microcontrolador]].
- [x] `DISEÑOELECTRÓNICOYSISTEMASEMBEBIDOS.pdf` (2026-09-16) — resultó ser un horario de profesores de 1 página (`formato_horario_profesores Juan Belesaca-signed.pdf`), sin contenido de curso; no genera página propia.

## Depuración (2026-12-04)

Pasaron a `reciclaje/`:
- la carpeta `build/` del Tema 1, compilada en Docker;
- el historial local de Altium (`History/`) de `ejemplos/` y de las prácticas;
- los PDF de la raíz que repetían los de `Practicas/practica_3/` y `practica_4/`;
- `Practicas/ejemplos_respaldo_2026-09-20/`.

Las demás carpetas `build/` de la práctica 5 y del proyecto final son *junctions* a `C:\b\…`, fuera del vault. Siguen en su sitio porque Wokwi las necesita. Ese directorio ocupa unos 1,2 GB y tiene además compilaciones viejas (`p1`–`p3`, `p5v55`, `c2`), que se pueden borrar a mano.

## Fuentes de referencia (no ingeridas en detalle — bajo valor relativo o material externo genérico)

- `Guia_Licencia_Descarga_Altium.pdf` — guía de instalación/licenciamiento, procedimental.
- `hetpro_tutorial_pcb_eagle.pdf` (55p) — tutorial genérico externo de PCB en Eagle (no Altium).
- `cauca.pdf` — "Minicurso de Diseño de Placas de Circuito Impreso (PCB)", Universidad del Cauca, X Seminario de Automática. Material genérico de PCB, redundante con [[flujo-de-diseno-electronico]] y la serie de ejemplos propia.
- `regulador de voltage.pdf` — datasheet µA7800 Series (TI) de los reguladores 7805/7812/etc. — es PDF vectorial sin texto extraíble; citado en [[practica-1-fuente-dual-7805-7812]] sin extracción detallada (specs estándar bien conocidas: salida fija, TO-220, hasta 1.5A, dropout ~2V).
- `espol tesis.pdf` — **ya no está en el vault** (comprobado el 2026-12-03: no está en M6, ni en `reciclaje/`, ni en Documents, Downloads, Desktop u OneDrive; queda solo esta referencia). Si vuelve a estar disponible, por ejemplo desde el repositorio de ESPOL, se puede ingerir. Era **relevante pero no se leyó en profundidad**: tesis ESPOL 2023 (Martínez Ramírez & Nicolalde Perugachi), *"Diseño e implementación de sistemas de control embebidos: PID, por retroalimentación de estados y lógica difusa, en plantas de temperatura y velocidad de motor DC, para prácticas de laboratorio de control automático y microcontroladores"* — 180 páginas. Combina exactamente [[espacio-de-estados]]/control por retroalimentación de estado (M7) con sistemas embebidos (M6) y control difuso — candidata fuerte para una ingesta dedicada futura, especialmente como referencia para la tesis (control con lógica difusa aplicado a plantas físicas).

## Detalle técnico: `README6.md` y `README8.md` (duplicados, no contenido nuevo)

Al revisar los archivos untracked `ejemplos/06-esquema-jerarquico/README6.md` y `ejemplos/08-placa-entrenamiento-integradora/README8.md`: **no son revisiones nuevas**. `README6.md` es una copia accidental del índice raíz (`ejemplos/README.md`) guardada en la carpeta equivocada. `README8.md` es el mismo contenido que `08-placa-entrenamiento-integradora/README.md` pero reformateado (viñetas `*` en vez de `-`, caracteres markdown escapados `\*\*`, `\---`) — probablemente una exportación/conversión accidental. Vale la pena que el usuario los borre en una futura sesión de limpieza del repo (candidato para `lint`).

## Conceptos generados

[[flujo-de-diseno-electronico]], [[sistemas-embebidos-soc-esp]]

## Entidades relacionadas

[[juan-diego-belesaca]], [[proyecto-serie-ejemplos-altium]], [[practica-1-fuente-dual-7805-7812]], [[practica-2-shield-arduino-tps562201]], [[practica-3-fuente-amplificador-microcontrolador]], [[tankatwin-simulator-tiempo-real]] (Taller RT 2026: el mismo lazo en Python, C, Arduino y Linux RT, con medición del jitter), [[proyecto-final-m6-rtos-verificacion-ia]] (proyecto final: verificación del firmware generado por IA en FreeRTOS/ESP32 con Wokwi, Tema 6; listo para el 30-nov-2026)

## Conexión con tesis / enfoque IA+automatización

Diseño electrónico es la capa física de cualquier sistema de automatización (sensores, actuadores, controladores embebidos) que eventualmente corre los modelos/algoritmos vistos en M4/M7. La tesis ESPOL detectada (`espol tesis.pdf`) es el ejemplo más directo en todo el vault de esa integración: control (PID, retroalimentación de estados, lógica difusa) sobre hardware embebido real.

**Conexión con [[m7-modelado-identificacion|M7]]**: el ejemplo de circuito RLC en espacio de estados de `04_StateSpace.pdf` (ver [[../conceptos/espacio-de-estados]]) es, literalmente, el tipo de circuito analógico que se diseña en M6; y el [[../entidades/proyecto-identificacion-valvula-control|proyecto de identificación de la válvula]] de M7 identifica y controla un actuador físico real — el mismo tipo de sistema (planta física + PID) que M6 lleva hasta el nivel de PCB/hardware. La tesis ESPOL (`espol tesis.pdf`, ver arriba) es la evidencia más directa de que ambos módulos convergen en el mismo tipo de proyecto: control embebido de plantas físicas.

**Conexión con [[m8-informatica-industrial|M8]]**: los nodos embebidos de M6 (ESP32 con FreeRTOS, [[../entidades/practica-5-nodo-monitoreo-freertos]]) son los dispositivos de campo que M8 conecta por Modbus, OPC UA, MQTT y LoRa; el análisis de jitter de [[../entidades/tankatwin-simulator-tiempo-real]] une la planificación de tiempo real de M6 con el gemelo del multitanque de M8.

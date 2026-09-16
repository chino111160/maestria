---
tipo: entidad
modulo: [M6]
tags: [proyecto, altium, pcb, stm32]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Proyecto: serie de 8 ejemplos progresivos de Altium Designer

Currículo propio (no asignado por el profesor, construido por el usuario con Claude en sesiones previas) en [`M6 .../ejemplos/`](<../../M6 Diseno electronico y sistemas embebidos/ejemplos/>): 8 ejemplos independientes, cada uno agrega exactamente un concepto de diseño y una o dos herramientas nuevas de Altium, de lo más simple a un capstone integrador. No atado a una familia de MCU específica hasta el ejemplo 07 (STM32).

## Roadmap

| # | Ejemplo | Concepto nuevo | Herramienta Altium nueva | Estado |
|---|---|---|---|---|
| 01 | LED indicador básico | Captura de esquema y PCB desde cero, librerías, ERC/DRC | — | ✔️ Armado en Altium |
| 02 | Filtro RC pasa-bajos | Múltiples nets, conectores I/O, footprints SMD pasivos | — | ✔️ Armado en Altium |
| 03 | Fuente lineal regulada (7805/LM317) | Análisis térmico, ancho de pista IPC-2221, protección de polaridad | Clases de nets, prioridad de reglas, polygon pour | ✅ Guía lista, sin capturar |
| 04 | Antirrebote de pulsador | Rebote de contactos, histéresis, pull-up/down | Componentes multi-parte, pines ocultos, `.RUL` | ✅ Guía lista |
| 05 | Acondicionador de señal (op-amp, MCP6002) | Alimentación single-supply, referencia virtual, polos de acoplo, GBW | Simulación SPICE (AC/transitorio), SOIC/SMD, ActiveBOM | ✅ Guía lista |
| 06 | Esquema jerárquico multi-hoja | Descomposición funcional | Sheet symbols, ports/sheet entries, buses, multicanal, rooms | ✅ Guía lista |
| 07 | Sistema mínimo MCU (STM32F103C8T6) | 5 bloques del sistema mínimo, cálculo de cristales | Layer Stack Manager, fanout, 3D, Draftsman | ✅ Guía lista |
| 08 | Placa de entrenamiento integradora (capstone) | Integración: interfaces, mapa de pines, presupuesto, particionado, bring-up, design review | Output Job, Project Releaser, variantes de ensamblaje | ✅ Guía lista |

## Diseño del capstone (08) — decisiones ya tomadas

Placa 100×80mm, 2 capas, 6 bloques jerárquicos: **POWER** (7805→AMS1117-3.3 en cascada) · **MCU** (STM32F103C8T6) · **INPUT** (4 canales antirrebote con Repeat) · **ANALOG_IN** (MCP6004, G=7.8) · **ANALOG_OUT** (PWM filtrado 2º orden + buffer) · **DRIVER** (MOSFET logic-level).

- Todo el dominio MCU corre a 3.3V; el riel de 5V solo alimenta expansión y la entrada del AMS1117.
- Re-escalado del bloque analógico de 5V→3.3V: `VREF=1.65V`, swing ±1.6V, `G=1+6.8k/1k=7.8`, entrada máx 205mV pico. Polos: 1.6Hz (acoplo), 3.4Hz (lazo), 7.1kHz (anti-alias, `C5=3.3nF` dimensionado desde muestreo de 20kSa/s).
- Presupuesto de potencia: 3.3V≈110mA, 5V≈100mA; el 7805 carga con 210mA → `Pd=1.28W` a 12V de entrada → necesita disipador por encima de 9V.
- PWM-DAC: 20kHz, dos polos de 159Hz → rizado 0.21mV (bajo 1 LSB de 12 bits = 0.81mV), asentamiento ~10ms, resolución ~11.8 bits.
- Mapa de pines: ADC en PA0, PWM en PB0/PB1 (libera SPI1 en PA5-PA7), botones en PB12-PB15 (EXTI12-15 sin conflicto), UART1 PA9/PA10, I2C1 PB6/PB7, LED usuario PC13 (sumidero).

## Restricción técnica

Los archivos `.PrjPcb`/`.SchDoc`/`.PcbDoc` son binarios propietarios de Altium — no se generan/editan por fuera de Altium Designer. El entregable de cada guía es markdown; el usuario captura el diseño en Altium siguiéndola.

## Automatización relacionada

[`altium-365-sync/`](<../../M6 Diseno electronico y sistemas embebidos/ejemplos/altium-365-sync/>) — script Python (extensión Altium Developer de VS Code) que sincroniza metadata del workspace de Altium 365 a la carpeta local. Queda pendiente montar ese flujo en Docker.

## Conexión con enfoque IA+automatización

El capstone (08) es un sistema embebido de instrumentación/control completo (entrada analógica acondicionada, salida PWM-DAC, MCU) — plantilla física reutilizable para cualquier proyecto de automatización que necesite leer un sensor y actuar sobre una planta, incluyendo posibles extensiones de la tesis (sensado de tráfico, actuación de semáforos).

## Fuentes

- [`M6 .../ejemplos/README.md`](<../../M6 Diseno electronico y sistemas embebidos/ejemplos/README.md>), [`Serie de ejemplos de Altium.txt`](<../../M6 Diseno electronico y sistemas embebidos/ejemplos/Serie de ejemplos de Altium.txt>)

## Ver también

[[flujo-de-diseno-electronico]], [[juan-diego-belesaca]]

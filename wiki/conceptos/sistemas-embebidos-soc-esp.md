---
tipo: concepto
modulo: [M6]
tags: [sistemas-embebidos, esp32, esp-idf, rtos]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Sistemas embebidos (SoC ESP)

Un sistema embebido es un sistema computacional basado en un micro(procesador/controlador) diseñado para una o algunas funciones dedicadas, generalmente sobre un sistema de cómputo en tiempo real. Marcas principales: Espressif, Microchip, Atmel.

## Comparación de plataformas (según `Capitulo1.pdf`)

| Característica | ESP32 (Espressif) | Atmel (AVR) | Microchip (ARM Cortex-M) |
|---|---|---|---|
| Arquitectura | Xtensa LX6, 32 bits | AVR, 8 bits | ARM Cortex-M, 32 bits |
| Reloj | hasta 240 MHz | hasta ~20 MHz | hasta ~120 MHz |
| Conectividad | Wi-Fi + Bluetooth integrados | ninguna | ninguna |
| RAM | 520 KB (+ ext.) | ~8 KB | hasta ~256 KB |
| Flash | hasta 16 MB | ~256 KB | hasta ~1 MB |
| RTOS | FreeRTOS | no común | FreeRTOS, embOS, RTX |
| Cifrado HW | sí | no | sí |
| Costo | moderado | bajo | moderado-alto |
| Aplicaciones típicas | IoT, conectividad, portátiles | educativo, control básico | industrial, control avanzado |

## Historia de Espressif / ESP32

- 2014: Espressif (empresa china de semiconductores) lanza el **ESP-01**, pensado como interfaz serial simple basada en comandos AT para módems — se volvió popular en la comunidad Arduino para agregar WiFi a un Arduino Uno.
- 2015: se publica la API para programar el **ESP8266**; aparece `esptool` para Arduino IDE.
- Finales de 2015: se lanza el **ESP32** — dos núcleos, 520 KB de RAM, aplicaciones industriales.

## ESP32 vs. ESP8266

| | ESP32 | ESP8266 |
|---|---|---|
| Procesador | Dual-core Xtensa LX6, 240 MHz | Single-core Xtensa LX106, 160 MHz |
| Conectividad | WiFi + Bluetooth 4.2 BLE + Classic | WiFi 802.11 b/g/n |
| RAM | 520 KB | 160 KB |
| GPIO | hasta 36 pines | hasta 17 pines |
| Periféricos | ADC (12-bit), DAC, SPI, I2C, I2S, UART, PWM | ADC (10-bit), SPI, I2C, UART, PWM |
| Seguridad | Secure Boot, Flash Encryption | básica |
| Aplicaciones | IoT avanzado, multimedia, portátiles | IoT básico, automatización |

## Programación

`ESP-IDF` (framework oficial de Espressif) + `FreeRTOS` (sistema operativo en tiempo real) — el par de herramientas que la unidad 5 del sílabo enseña a usar para integrar componentes electrónicos en sistemas eficientes y funcionales.

## Fuentes

- [`M6_Diseno electronico y sistemas embebidos/Capitulo1.pdf`](<../../M6_Diseno electronico y sistemas embebidos/Capitulo1.pdf>)

## Ver también

[[flujo-de-diseno-electronico]], [[juan-diego-belesaca]]

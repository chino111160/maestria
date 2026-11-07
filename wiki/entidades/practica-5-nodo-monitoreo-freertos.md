---
tipo: entidad
modulo: [M6]
tags: [freertos, esp32, esp-idf, wokwi, adc, rate-monotonic, practica-real]
fecha_creacion: 2026-11-07
fecha_actualizacion: 2026-11-07
fuentes: 1
estado: activo
---

# Práctica 5, Parte 1: nodo de monitoreo de un tablero eléctrico (FreeRTOS en ESP32)

Práctica de M6 (tutor [[juan-diego-belesaca]]), guía `M6_.../Practicas/practica_5/practica_5.pdf` (6 págs.; es una impresión a PDF sin capa de texto, se leyó como imagen). Proyecto generado en `Practicas/practica_5/01_clase1/`.

## Qué pide

Un nodo de monitoreo con tres tareas periódicas (T_corriente 100 ms, T_temperatura 1 s, T_panel 1 s) sobre un ESP32 en Wokwi: potenciómetro (corriente 0 a 20 A, GPIO34), NTC (temperatura, GPIO35), LED de alarma si I > 15 A (GPIO26), relé del ventilador si T > 40 °C (GPIO25), pulsador (GPIO27, para la Parte 2) y un panel de 4 líneas por consola. El método: el estudiante diseña la Tabla 3 (periodo, prioridad, stack) **sin IA**, la IA genera estructura, circuito y código con tres plantillas de prompt, se compila, se simula y el estudiante verifica; si falla, se corrige el diseño o el prompt, no el código a mano. Los entregables se definen en la Parte 3.

## Decisiones de la Tabla 3

Prioridades por Rate Monotonic: T_corriente 3, T_temperatura 2, T_panel 1; stack de partida 3072 bytes en las tres (se ajusta en la Parte 3). El desempate entre T_temperatura y T_panel (mismo periodo) sigue la pista de la guía, «por la consecuencia de su retraso»: un retraso de la temperatura deja el tablero sin ventilar; uno del panel solo retrasa lo mostrado. Es una propuesta pendiente de confirmar por el usuario.

## Lo no obvio

- Las limitaciones de la Parte 1 son **intencionales**: variables globales sin protección y dos tareas que escriben en la consola (el panel se mezcla con los avisos). La Parte 2 las resuelve.
- En ESP-IDF el stack de `xTaskCreate*` se da en **bytes**, no en palabras; un error típico de la IA que la guía lista.
- «Mismo núcleo» se resolvió con `xTaskCreatePinnedToCore(..., 0)`; la cadena `xTaskCreate` aparece tres veces, como pide la lista de verificación.
- Con la ecuación Beta y el NTC en la parte baja del divisor, a 25 °C la lectura es ≈ 2047 y el umbral de 40 °C cae en ≈ 1419 (la temperatura sube cuando la lectura baja).
- `wokwi-cli lint` valida nombres de pines y piezas del `diagram.json` sin simular ni usar token.

## Estado (2026-11-07)

Escritos y comprobados: `diagram.json` (lint sin errores), `main.c` (3 `xTaskCreate`, 3 `vTaskDelayUntil`, sin `delay(` ni `adc1_get_raw`), fórmula del NTC y **compilación con ESP-IDF v5.3 en Docker** (imagen `espressif/idf:v5.3`, ya presente; sin errores ni advertencias; binario de 0x2f100 bytes, 82 % de la partición libre; `CONFIG_FREERTOS_HZ=1000`). Primero el sistema de permisos bloqueó el comando de Docker; el usuario lo autorizó explícitamente y se ejecutó. **Simulado en Wokwi dentro de VS Code** (licencia activada por el usuario): según su captura, el circuito está completo; `T_corriente` sale cada 100 ticks exactos; el panel de 4 líneas se imprime con 0,0 A, 24,0 °C y LED y relé apagados; a 1:34 de simulación el tick era 94031, sin reinicios. A 24,0 °C la fórmula Beta coincide con el modelo del NTC de Wokwi. Faltan: dos ciclos consecutivos de T_temperatura y T_panel, la prueba de sobrecorriente (LED en menos de 100 ms), el calentamiento sobre 40 °C (relé) y llegar a 2 minutos. La simulación no la corrió Claude: el token de la CLI no estaba disponible.

## Conexión con el proyecto final y la tesis

Este circuito es, con alta probabilidad, el «nodo de monitoreo» del curso que el enunciado del proyecto final pide como punto de partida ([[proyecto-final-m6-rtos-verificacion-ia]]), y ya trae un potenciómetro, lo que sirve para el Tema 1 ([[planificacion-tiempo-real-rta]]). Para la línea automatización + IA es un caso completo de monitoreo y actuación sobre un tablero eléctrico, el mismo tipo de nodo que enviaría datos a un sistema SCADA.

## Ver también

[[sistemas-embebidos-soc-esp]]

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

Escrita, compilada y **verificada en simulación** (ESP-IDF v5.3 en Docker; Wokwi CLI 0.29.1 con un token creado por el usuario, que además cambió el primero porque quedó visible en una captura). Resultados medidos en 121 s simulados: 1 solo arranque y 0 errores; `T_corriente` 1215 ciclos con periodo de 100 ms en todos y `T_temperatura`/`T_panel` 122 ciclos con 1000 ms en todos (desfases fijos de 1 y 4 ticks por el orden de arranque); sobrecorriente: `AVISO` con 20,0 A y GPIO26 = 1, y vuelve a 0 al bajar; calentamiento: con el NTC a 60 °C el panel muestra 60,0 °C, relé ENCENDIDO y GPIO25 = 1; a 24 °C el panel marca 24,0 °C, así que la fórmula Beta coincide con el modelo de Wokwi. Pruebas y logs en `01_clase1/tests/` y `evidencia/`.

Detalle no obvio: el NTC **no tiene controles de automatización** en Wokwi CLI (un `set-control` sobre él no hace nada y el escenario se queda esperando); el calentamiento se prueba con un diagrama aparte donde el NTC parte a 60 °C. Pendiente solo de confirmación del usuario: el desempate de prioridades T_temperatura 2 frente a T_panel 1, y comprobar a la vista que el módulo de relé conmuta con nivel alto.

## Conexión con el proyecto final y la tesis

Este circuito es, con alta probabilidad, el «nodo de monitoreo» del curso que el enunciado del proyecto final pide como punto de partida ([[proyecto-final-m6-rtos-verificacion-ia]]), y ya trae un potenciómetro, lo que sirve para el Tema 1 ([[planificacion-tiempo-real-rta]]). Para la línea automatización + IA es un caso completo de monitoreo y actuación sobre un tablero eléctrico, el mismo tipo de nodo que enviaría datos a un sistema SCADA.

## Ver también

[[sistemas-embebidos-soc-esp]]

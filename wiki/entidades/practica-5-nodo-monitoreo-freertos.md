---
tipo: entidad
modulo: [M6]
tags: [freertos, esp32, esp-idf, wokwi, adc, rate-monotonic, practica-real]
fecha_creacion: 2026-11-07
fecha_actualizacion: 2026-11-16
fuentes: 4
estado: activo
---

# Práctica 5: nodo de monitoreo de un tablero eléctrico (FreeRTOS en ESP32) — Partes 1 a 3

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

## Partes 2 y 3 — con las guías reales (2026-11-16)

El 2026-11-09 se había hecho un borrador de las Partes 2 y 3 sin las guías (parámetros deducidos: temperatura a 30 s, dos núcleos, «50 ms» de carga); al llegar las guías (`Guia_Practica5_Parte2_FreeRTOS.pdf` y `Parte3`, y la teoría de `Capitulo5.pdf`) resultó que **el diseño era otro** y se rehizo desde la Parte 1. Los borradores están en `reciclaje/M6_.../practica_5/` (y en el commit `3bf05ae`).

- **Parte 2** (`02_clase2/`): cola de 10 elementos (tipo, valor, tick) en lugar de globales, mutex de consola, ISR de GPIO27 que solo notifica a **T_alarma** (prioridad 4) con la marca de tiempo, LED y relé en `INPUT_OUTPUT`, aviso como quinta línea del panel, antirrebote de 200 ms. Verificada en Wokwi CLI: estrés de 123 s con 33 ráfagas de pulsaciones, 124 paneles ordenados, latencia de reconocimiento de 19 a 40 µs, 1 solo arranque.
- **Parte 3** (`03_clase3/`): T_monitor (5 s) con stack, heap, CPU, cola y descartes; stacks ajustados con (asignado − libre) × 1,3 de 16 384 a **12 000 B**; cuatro optimizaciones medidas por separado contra predicciones escritas antes (`predicciones.md`); energía con la Table 4-2 del datasheet del ESP32 v5.3. Tabla 4: heap mínimo 281 616 → 288 648 B, stacks 16 384 → 9664 B (−41 %), firmware +792 B, CPU de la tarea más pesada 0,94 → 0,90 %.
- **Hallazgos no obvios:** (1) la cola de 10 elementos de la guía hace que el panel **nunca actualice la temperatura** (T_corriente llena la cola antes que T_temperatura escriba; 1 descarte por segundo, 120 en 120 s); la cola de 12 lo resuelve por 24 B. (2) Medir el stack sin forzar el camino de error habría dado ≈ 960 B a T_corriente y desbordado en la primera falla del ADC (imprimir cuesta ≈ 1,7 kB); se forzó con `SIMULAR_ERROR_ADC`. (3) `OPT_LOG_WARN` con `esp_log_level_set` **aumentó** el firmware 388 B. (4) T_monitor es la tarea que más CPU usa (0,94 %), no T_panel. (5) La autonomía la decide dormir, no las optimizaciones: 45–74 h sin light-sleep y ≈ 85–93 días con él; las cuatro optimizaciones mueven menos del 2 %.
- **Predicciones que fallaron** (y quedan registradas): suma de stacks 8–10 kB (fue 12 kB), tarea más pesada T_panel (fue T_monitor), firmware ±16 B con `OPT_LOG_WARN` (fue +388 B), heap combinado +7,7–8,0 kB (fue +7,0 kB por contar dos veces el stack de T_temperatura).
- **Compilación con ESP-IDF v6.1 (2026-11-16, en las carpetas reales):** las tres partes compilan con v6.1 y pasan en Wokwi CLI los mismos escenarios (Parte 2: 2 reconocimientos, latencia 19–20 µs; Parte 3: 6 reconocimientos, 4 tablas de métricas, 1 arranque). Cambios necesarios: `PRIV_REQUIRES esp_driver_gpio` (en v6.1 `driver` ya no da `driver/gpio.h`) y, por el límite MAX_PATH de Windows con la ruta larga del vault, `build/` es una *junction* a `C:\b\b1..b3`. El uso de stack baja a casi la mitad frente a v5.3, así que la Parte 3 se **remidió entera con v6.1** (se entrega con v6.1): stacks ajustados 16 384 → **6304 B** (−61,5 %; los de v5.3 eran 12 000 B), heap mínimo 284 036 → 292 876 B con stacks + `OPT_TEMP_TIMER` + `OPT_CORRIENTE_200MS`, estrés de 120,5 s sin reinicios. Hallazgos nuevos de v6.1: (1) `OPT_TEMP_TIMER` casi no ahorra: la tarea de timers solo se crea si la aplicación usa un timer, así que la optimización la crea (+648 B de heap, +2284 B de firmware; con stacks ajustados deja 1208 B menos libres que sin timer); (2) T_panel varió de 872 a 1032 B usados entre corridas (el contexto de las interrupciones va en el stack de la tarea interrumpida), por eso 1280 B dejan un 24 % y no el 30 % de la fórmula (1344 B sin verificar). **Pendiente:** Wokwi CLI agotó la cuota mensual del plan gratuito, así que falta repetir el escenario funcional y el relé con el build final y medir la combinación stacks + `OPT_CORRIENTE_200MS` sin timer. La evidencia de v5.3 y los scripts de Docker se movieron a `reciclaje/`. Antes de volver a usar Docker/`compilar.sh` hay que quitar la junction `build` y borrar el `sdkconfig` regenerado.
- **Pendiente de entrega:** ZIP con el nombre del estudiante e informe técnico en PDF con las tres partes (la práctica es en equipos de dos).

Concepto asociado: [[medicion-recursos-freertos]].

## Conexión con el proyecto final y la tesis

Este circuito es, con alta probabilidad, el «nodo de monitoreo» del curso que el enunciado del proyecto final pide como punto de partida ([[proyecto-final-m6-rtos-verificacion-ia]]), y ya trae un potenciómetro, lo que sirve para el Tema 1 ([[planificacion-tiempo-real-rta]]). Para la línea automatización + IA es un caso completo de monitoreo y actuación sobre un tablero eléctrico, el mismo tipo de nodo que enviaría datos a un sistema SCADA.

## Ver también

[[sistemas-embebidos-soc-esp]]

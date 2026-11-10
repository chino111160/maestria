---
tipo: entidad
modulo: [M6]
tags: [freertos, esp32, esp-idf, wokwi, adc, rate-monotonic, practica-real]
fecha_creacion: 2026-11-07
fecha_actualizacion: 2026-11-09
fuentes: 1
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

## Partes 2 y 3 — borrador provisional (2026-11-09)

**Las guías de las Partes 2 y 3 no están disponibles** (solo existe el PDF de la Parte 1). Se hicieron como borrador deducido de lo que la Parte 1 anuncia y de los parámetros que dio el usuario: periodos corriente 100 ms, panel 1 s, temperatura 30 s; stack 3072 B; «50 ms» en corriente y temperatura; corriente en un núcleo, temperatura y panel en el otro. Hay que contrastarlo con las guías reales y con el formato de entrega (que la guía dice que se define en la Parte 3).

- **Parte 2** (`02_clase2/`): mutex para los datos compartidos, **una sola tarea** que imprime (T_consola, cola de mensajes completos, el panel viaja en un solo mensaje), pulsador GPIO27 por interrupción con antirrebote de 50 ms y semáforo binario para reconocer la alarma (el `AVISO` se calla, el LED sigue encendido, se rearma al bajar de 15 A). Verificada con Wokwi CLI: 0 avisos entre `RECONOCIDA` y el rearme, paneles completos sin mezclar, relé a 60 °C, 1 arranque.
- **Parte 3** (`03_clase3/`): T_monitor mide stack libre mínimo, duración de ciclo, intervalo entre inicios, CPU por tarea y heap. Con 3072 B en todas, el uso real fue 1528 a 2132 B; con regla «usado + 25 %, múltiplo de 256» los stacks quedaron en 2560/2560/2560/2048 y 2816 (consola y monitor), unos **3,6 kB (22 %) menos** y todo re-verificado. T_corriente usa 50,1 % del núcleo 0 y termina cada ciclo en 51,1 ms de 100.
- **Decisiones que tomé yo (a revisar):** «50 ms» = carga de cómputo simulada, no un periodo; «core 1/2» = núcleos 0 y 1; prioridades corregidas a Rate Monotonic (panel 2 por encima de temperatura 1, al revés de lo dicho); el periodo de temperatura de 30 s choca con «Leer temperatura (1s)» de la Parte 1 y de ENOVA.
- **Lo no obvio:** una espera activa por reloj de pared cuenta como cómputo propio el tiempo en que otra tarea la interrumpe, por eso `consumir_cpu_ms` suma solo saltos cortos de `esp_timer`; la prioridad solo compite dentro del **mismo núcleo**; el log de la CLI de Wokwi pierde saltos de línea entre trozos y parece mezclar líneas aunque cada mensaje sale entero; el stack de T_consola varió entre 2016 y 2064 B según la corrida, así que se usó el peor.

## Conexión con el proyecto final y la tesis

Este circuito es, con alta probabilidad, el «nodo de monitoreo» del curso que el enunciado del proyecto final pide como punto de partida ([[proyecto-final-m6-rtos-verificacion-ia]]), y ya trae un potenciómetro, lo que sirve para el Tema 1 ([[planificacion-tiempo-real-rta]]). Para la línea automatización + IA es un caso completo de monitoreo y actuación sobre un tablero eléctrico, el mismo tipo de nodo que enviaría datos a un sistema SCADA.

## Ver también

[[sistemas-embebidos-soc-esp]]

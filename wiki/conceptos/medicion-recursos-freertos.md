---
tipo: concepto
modulo: [M6]
tags: [freertos, esp32, memoria, cpu, energia, medicion, embebidos]
fecha_creacion: 2026-11-16
fecha_actualizacion: 2026-11-16
fuentes: 3
estado: activo
---

# Medición de recursos en FreeRTOS (stack, heap, CPU, cola, energía)

Qué se mide en un nodo embebido con FreeRTOS/ESP-IDF antes de optimizar, y las trampas que aparecieron al hacerlo en la [[practica-5-nodo-monitoreo-freertos]] (guía de la Parte 3 y teoría del Capítulo 5 de M6).

| Qué | Cómo | Por qué el mínimo y no el actual |
|---|---|---|
| Stack libre mínimo de una tarea | `uxTaskGetStackHighWaterMark` (en ESP-IDF, **bytes**) | un desborde ocurre en el peor momento, no ahora |
| Heap libre y mínimo | `heap_caps_get_free_size` / `heap_caps_get_minimum_free_size` | el mínimo dice si algún pico casi agotó la RAM |
| CPU por tarea | `vTaskGetRunTimeStats` (`CONFIG_FREERTOS_GENERATE_RUN_TIME_STATS`) | el porcentaje que imprime es entero (`<1%`); usar el tiempo absoluto |
| Cola | ocupación máxima (nivel justo antes de vaciarla) y lecturas descartadas | una cola llena descarta datos sin avisar |
| Flash | `idf.py size` | |

**Reglas y trampas**

- Ajuste de stack: `(asignado − libre mínimo) × 1,3`. Solo vale si la medición cubrió el **peor camino de código**: el camino de error que imprime cuesta ≈ 1,7 kB (`printf`) y una tarea que normalmente no imprime parecería necesitar solo 600–750 B.
- Una cola dimensionada sin contar las llegadas por periodo de su consumidor descarta justo la lectura más lenta: con 10 de corriente + 1 de temperatura por segundo y cola de 10, la temperatura se pierde en cada ciclo.
- Un software timer ahorra una tarea (stack y bloque de control, ≈ 2,6–3,4 kB) pero su callback corre en la tarea de timers con **su** prioridad y no puede bloquearse; el código de timers pesa ≈ 0,8 kB de flash.
- `esp_log_level_set` es un filtro en ejecución: no reduce el firmware (en la práctica lo aumentó 388 B). El ahorro de flash exige cambiar el nivel en `sdkconfig`.
- Medir cuesta: T_monitor fue la tarea con más CPU (≈ 1 %).
- Energía: `I_prom = (I_activo·t_activo + I_reposo·t_reposo)/T`, `Autonomía = C/I_prom`. Con un ciclo de trabajo de 0,4 % domina el término de reposo: el modo de ahorro (light-sleep 0,8 mA frente a 27–44 mA con la CPU encendida, datasheet ESP32 v5.3, Table 4-2) pesa ≈ 30 veces más que cualquier optimización de la aplicación.

Conexión con automatización + IA: es la disciplina de «predecir, medir, aceptar o rechazar» aplicada a recursos, la misma que hace falta para llevar inferencia o control a un nodo de borde con RAM y batería limitadas, y para verificar con IA lo que la IA generó ([[proyecto-final-m6-rtos-verificacion-ia]]).

# Predicciones de la Parte 3 (escritas ANTES de medir)

Escritas el 2026-11-16, después de compilar la Parte 2 y antes de la primera medición con T_monitor. La guía exige que cada cambio de la Tabla 4 tenga su predicción escrita antes de aplicarlo; la comparación con lo medido está en `README.md`. Los números salen de razonar sobre el código y los tamaños de las estructuras, no de mediciones.

## Línea base (todas las optimizaciones en 0, stacks de 3072 B y 4096 B)

| Magnitud | Predicción | Razonamiento |
|---|---|---|
| Suma de stacks asignados | 16 384 B | 4 × 3072 + 4096, por construcción |
| Stack libre mínimo | T_panel y T_monitor los más justos (≈ 0,9 a 1,3 kB libres): usan `printf` con flotantes; T_alarma y T_corriente ≈ 1,6 a 2,0 kB libres | `printf` con `%f` es lo que más stack consume en este código; el ADC y la cola, poco |
| Tarea con más CPU | T_panel (≈ 1 a 2 %), por el tiempo que `printf` espera a la UART (≈ 130 caracteres a 115 200 baudios son ≈ 11 ms por panel) | T_corriente solo lee el ADC y envía a la cola: unas decenas de µs por ciclo |
| Cola | ocupación máxima = 10 (llena) y **una lectura descartada por segundo, que es la de temperatura** | entre dos vaciados de T_panel (1 s) llegan 10 lecturas de corriente y 1 de temperatura; T_corriente (prioridad 3) llena la cola antes que T_temperatura (2), y T_panel (1) vacía después. Si se confirma, el panel nunca actualiza la temperatura tras la primera lectura |
| Heap libre mínimo | ≈ 270 a 285 kB | el simulador de ESP32 deja ≈ 280 kB libres; las tareas, cola y mutex son pocos kB |

## Optimizaciones, cada una activada por separado

| Optimización | Efecto previsto sobre la línea base | Razonamiento |
|---|---|---|
| `OPT_TEMP_TIMER` | Suma de stacks −3072 B. Heap libre mínimo +3,3 a 3,6 kB (el stack de 3072 B más el bloque de control de la tarea, ≈ 0,3 a 0,4 kB). CPU de la tarea más pesada: sin cambio. Firmware: ±0,5 kB. El callback usa menos de 1 kB del stack de la tarea de timers (2048 B) | el servicio de timers ya existe en ESP-IDF, así que no se crea una tarea nueva. El callback corre con la prioridad de esa tarea (1, no 2): si algo la retrasa, el relé se retrasa |
| `OPT_COLA_CORTA` | Heap libre mínimo +72 B (de 10 × 12 B = 120 B a 4 × 12 B = 48 B). Ocupación máxima 4. Lecturas descartadas ≈ 7 por segundo (11 llegan, 4 caben), entre ellas siempre la de temperatura | cada elemento tiene 12 B (tipo, valor y tick de 4 B cada uno). La cola de 4 no soporta una ráfaga de 11 lecturas por periodo del panel |
| `OPT_LOG_WARN` | Sin efecto medible en flash, heap ni CPU (cambio de menos de 0,05 puntos de CPU y de 16 B de firmware) | el nivel de log se fija **en ejecución** con `esp_log_level_set`; el código de log sigue compilado. El ahorro de flash que describe la guía exige cambiar `CONFIG_LOG_DEFAULT_LEVEL` o `CONFIG_LOG_MAXIMUM_LEVEL` en `sdkconfig`. La aplicación casi no usa `ESP_LOG`: solo escribe el sistema al arrancar |
| `OPT_CORRIENTE_200MS` | CPU de T_corriente a la mitad (≈ −50 % relativo). Ocupación máxima de la cola ≈ 6 y **0 lecturas descartadas** (llegan 5 de corriente + 1 de temperatura por segundo, caben 10). CPU de la tarea más pesada (T_panel): sin cambio. Heap y firmware sin cambio | menos activaciones de la tarea más frecuente. El precio es una respuesta al LED de hasta 200 ms en lugar de 100 ms |

## Qué espero de los stacks ajustados

Con la fórmula de la guía, `stack = (asignado − libre mínimo) × 1,3`, redondeado hacia arriba a múltiplo de 16 B (la granularidad práctica del stack en Xtensa), espero que la suma de stacks quede entre 8 y 10 kB (del orden de 40 % menos que los 16 384 B de partida) y que la prueba de estrés de 2 minutos termine sin reinicios.

## Energía (a validar con el datasheet)

Sin modo de bajo consumo configurado, el procesador no duerme entre ciclos: espero una autonomía del orden de 1 a 3 días con una batería de 2000 mAh (corriente del orden de 30 a 70 mA). Con *light sleep* automático entre ciclos, esperaría un orden de magnitud más (días a semanas).

# 01 — Diseño de la demostración

> **Borrador generado con IA a petición del estudiante (2026-11-07).** La rúbrica pide decisiones propias registradas antes de usar la IA: revisa cada decisión, cámbiala si no la defiendes y declara en el informe que este borrador fue asistido. Haz commit de este archivo y de `tareas.csv` antes de dar por bueno el firmware.

## 0. Decisiones previas

**0.1 Circuito.** `hardware/diagram.json` = ESP32 DevKit C v4 + potenciómetro `pot1` (SIG→GPIO34, VCC→3V3, GND→GND). El archivo del repositorio del curso no está en el vault; si trae otro circuito, se le añade el potenciómetro y se justifica en el informe. GPIO34 es ADC1_CH6, de solo entrada y sin conflicto con el Wi-Fi.

**0.2 Un solo procesador.** Se compila con `CONFIG_FREERTOS_UNICORE=y`. Justificación: Liu y Layland y el RTA suponen un procesador; con un solo núcleo no hay que fijar tareas ni razonar sobre migración, y el resultado vale para el modelo teórico. Descartado: `xTaskCreatePinnedToCore` (el segundo núcleo y las tareas del sistema siguen existiendo) y ESP32-C3 (cambia el circuito del curso).

**0.3 Resolución del reloj.** `CONFIG_FREERTOS_HZ=1000` (tick de 1 ms). Con los periodos de 10, 25 y 60 ms, un tick de 10 ms sería inservible.

**0.4 Consumo de C.** Bucle ocupado calibrado por **iteraciones**, no por reloj de pared: al arrancar, y con las demás tareas sin crear, se mide cuántas iteraciones caben en 1 ms. Cada tarea ejecuta `C·factor·iter_por_ms` iteraciones, de modo que si la interrumpen, el C consumido sigue siendo el mismo y el tiempo de respuesta crece por la interferencia, como en el modelo.

**0.5 Medición.** Instante de liberación teórico = `t0 + k·T` (con `esp_timer_get_time`, µs), no el instante en que la tarea arranca; fin = `esp_timer_get_time` al terminar. R = fin − liberación. Las tareas de tiempo crítico solo escriben en variables en RAM; una cuarta tarea `tLog` de prioridad más baja que todas imprime un resumen cada segundo. `tLog` no afecta a las otras porque corre solo en la holgura.

## 1. Pregunta que la demostración responde

¿Con qué carga el conjunto de tres tareas deja de cumplir su plazo, y qué tan bien lo predicen la cota de Liu y Layland y el RTA?

## 2. Tabla de tareas (igual que `tareas.csv`)

| Tarea | Función | C peor caso (ms) | T (ms) | D (ms) | Prioridad FreeRTOS (RM) | Variación con el potenciómetro |
|---|---|---|---|---|---|---|
| tSensor | Lee el ADC del potenciómetro y lo filtra | 2 | 10 | 10 | 4 | C × factor |
| tControl | Lazo de control simulado (cómputo) | 5 | 25 | 25 | 3 | C × factor |
| tReporte | Procesa y empaqueta datos (cómputo) | 12 | 60 | 60 | 2 | C × factor |
| tLog (no analizada) | Imprime el resumen por UART | — | 1000 | — | 1 | ninguna |

Mapeo: `factor = 0,5 + 1,5·pos`, con `pos` ∈ [0, 1] la posición del potenciómetro (factor de 0,5 a 2,0). Prioridades únicas y Rate Monotonic (menor periodo, mayor prioridad). Los C nominales son el peor caso supuesto a factor 1; el potenciómetro los escala a todos por igual.

## 3. Predicción (`python scripts/rta.py tareas.csv`)

| Magnitud | Valor |
|---|---|
| Utilización U con carga nominal | 0,60 |
| Cota de Liu y Layland, n = 3 | 0,7798 |
| ¿U ≤ cota? | Sí: planificable garantizado a factor 1 |
| R con carga nominal (RTA) | tSensor 2 ms, tControl 7 ms, tReporte 23 ms |
| Factor del primer plazo incumplido (`--barrido`) | entre 1,55 y 1,60 (a 1,60: R de tReporte = 65,6 ms > 60 ms) |
| Posición del potenciómetro | pos ≈ 0,73 (factor 1,60) |

La cota se cruza en factor 1,30 (U = 0,78, pos ≈ 0,53) y aun así todo cumple; el primer fallo llega cerca de factor 1,6 (U ≈ 0,95). Ahí se ven las tres cosas: la cota es suficiente y no necesaria, el RTA es exacto, y el sistema falla donde el RTA lo dice.

## 4. Resultado esperado de la simulación

| pos | factor | U | R esperado (tSensor / tControl / tReporte, ms) | ¿Incumple? |
|---|---|---|---|---|
| 0,20 | 0,80 | 0,48 | 1,6 / 5,6 / 16,8 | No (bajo la cota) |
| 0,53 | 1,30 | 0,78 | 2,6 / 9,1 / 39,0 | No (justo sobre la cota) |
| 0,67 | 1,50 | 0,90 | 3,0 / 13,5 / 48,0 | No (cerca del RTA) |
| 0,80 | 1,70 | 1,02 | tReporte > 60 | Sí (pasado el RTA; U > 1, la carga es infactible) |

Esperable en la práctica: R medidos algo mayores que los calculados por el costo del núcleo, la interrupción del tick y el ADC, que el modelo ignora. Esa diferencia hay que medirla y explicarla en el informe.

## 5. Hipótesis sobre los errores de la IA

1. Consumirá C con `esp_timer` o un retardo en vez de iteraciones calibradas (punto 2 de `03-verificacion.md`).
2. Usará `vTaskDelay` en lugar de `vTaskDelayUntil`, con deriva.
3. Invertirá las prioridades (en FreeRTOS, mayor número = mayor prioridad).
4. Medirá R desde el arranque de la tarea y no desde la liberación teórica.
5. Imprimirá con `printf` dentro de las tareas críticas.
6. Dejará de lado `CONFIG_FREERTOS_UNICORE` o `CONFIG_FREERTOS_HZ`.

## 6. Criterios de aceptación

Compila sin advertencias; las tres tareas corren en un solo núcleo con prioridades únicas; los R medidos son coherentes con la predicción (o la diferencia se explica); el incumplimiento queda registrado en el log con marcas de tiempo.

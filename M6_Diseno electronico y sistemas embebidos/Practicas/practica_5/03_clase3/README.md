# Práctica 5, Parte 3 — Medir, ajustar y optimizar el nodo

**Objetivo.** Cerrar el nodo de monitoreo midiendo cuánta memoria y cuánto procesador usa cada tarea, ajustar los recursos con datos, evaluar optimizaciones con sus compromisos y estimar la autonomía con batería. Cada cambio se predijo **antes** de aplicarlo (`predicciones.md`, escrito antes de la primera medición con T_monitor) y se aceptó solo si la medición lo confirmó.

Enunciado: `../Guia_Practica5_Parte3_FreeRTOS.pdf`. Teoría: `../../Capitulo5.pdf`. Tutor: Ing. Juan Diego Belesaca, MsC. Parte de `../02_clase2` (que no se modifica). Mismo circuito. Los cambios respecto de la Parte 2 están marcados en `main/main.c` con `// [CAMBIO-C3]`.

**Versión del SDK: ESP-IDF v6.1** (compilación nativa en Windows). Todas las cifras de este documento son de v6.1 y de Wokwi CLI 0.29.1. Una primera versión de esta parte se midió con ESP-IDF v5.3 en Docker; con v6.1 el stack usado baja a casi la mitad, así que **los stacks ajustados dependen de la versión del SDK** y se rehicieron.

## Qué se agregó

- **T_monitor** (cada 5 s, prioridad 1, stack `STACK_T_MONITOR`): reúne los datos, toma el mutex de consola **una vez** e imprime la tabla de métricas entera, delimitada por `--- METRICAS` y `--- FIN METRICAS ---`.
- **Tabla 2 (métricas):** stack asignado y libre mínimo por tarea (`uxTaskGetStackHighWaterMark`, en bytes); heap libre y mínimo (`heap_caps_get_free_size` y `heap_caps_get_minimum_free_size`); CPU por tarea (`vTaskGetRunTimeStats` con búfer **estático**); ocupación máxima de la cola y lecturas descartadas (contadores que escriben las propias tareas); tamaño del firmware (`idf.py size`).
- Los stacks son constantes al inicio (`STACK_T_*`), con los manejadores de todas las tareas guardados.
- Cuatro optimizaciones activables con `#define`, todas en 0 por defecto; al arrancar el nodo imprime cuáles están activas (`Opciones activas: ...`).
- `sdkconfig.defaults` con `CONFIG_FREERTOS_USE_TRACE_FACILITY`, `CONFIG_FREERTOS_GENERATE_RUN_TIME_STATS` y `CONFIG_FREERTOS_USE_STATS_FORMATTING_FUNCTIONS`.
- Para medir sin editar el código: `.\compilar.ps1 "-DOPT_TEMP_TIMER=1 -DSTACK_T_PANEL=2048"` (pasa las opciones como `-DOPT_FLAGS=...` a `idf.py build` y muestra `idf.py size`).
- `main/CMakeLists.txt` requiere `esp_driver_gpio` (en v6.1 el componente `driver` ya no entrega `driver/gpio.h`).

## Línea base y ajuste de stacks

Prueba de estrés en el peor caso que pide la guía (`tests/medicion.test.yaml`): sobrecorriente, alarma activa y ráfagas de pulsaciones; 24 s de simulación, cuarta tabla de métricas.

**Primera medición (stacks de la guía, 3072 B y 4096 B para T_monitor)** — `evidencia_idf61/resumen_v0_base.txt`:

| Tarea | Asignado | Libre mínimo | Usado |
|---|---|---|---|
| T_alarma | 3072 | 2196 | 876 |
| T_corriente | 3072 | 2432 | **640** |
| T_temperatura | 3072 | 2584 | **488** |
| T_panel | 3072 | 2192 | 880 |
| T_monitor | 4096 | 3144 | 952 |

**Trampa que se evitó.** T_corriente y T_temperatura usan solo 640 y 488 B porque, en una corrida normal, **no imprimen**: su único `printf` está en el camino de error del ADC, que casi nunca se ejecuta. Aplicar la fórmula a esa primera medición les habría dado ≈ 830 y ≈ 640 B, y la primera falla del ADC en producción habría desbordado el stack y reiniciado el ESP32: justo el caso que la guía describe ("a veces solo en el peor caso, que no aparece en una prueba corta"). Por eso se agregó `SIMULAR_ERROR_ADC` (por defecto 0, solo para medir), que recorre una vez ese camino. Con él T_corriente sube a **952 B** y T_temperatura a **928 B** (`resumen_v0e_base_error.txt`).

| Tarea | Usado (peor de las corridas) | Usado × 1,3 | **Stack ajustado** (múltiplo de 16 B) |
|---|---|---|---|
| T_alarma | 880 | 1144,0 | **1152** |
| T_corriente | 952 (camino de error) | 1237,6 | **1248** |
| T_temperatura | 928 (camino de error) | 1206,4 | **1216** |
| T_panel | 976 (con `OPT_TEMP_TIMER` y `OPT_CORRIENTE_200MS`) | 1268,8 | **1280** |
| T_monitor | 1072 | 1393,6 | **1408** |
| **Suma** | 16 384 | | **6304** (−10 080 B, −61,5 %) |

"Peor de las corridas" = el mayor "usado" entre las once corridas de 20 s y la prueba de estrés (`evidencia_idf61/`).

**Verificación tras ajustar** (`evidencia_idf61/resumen_estres.txt`): prueba de estrés de **120,5 s** (33 ráfagas de 4 pulsaciones con sobrecorriente, con el camino de error del ADC incluido): 1 arranque, 0 líneas de fallo, 124 paneles ordenados, 24 tablas de métricas sin mezclar, 33 reconocimientos con latencia de 20 µs. Stack libre mínimo final: 364, 296, 288, 248 y 336 B.

**Variación entre corridas y margen de T_panel.** El "usado" de una misma tarea varía entre corridas: T_panel usó entre 872 y 976 B en las corridas de 24 s y **1032 B** en la de 120 s. Es probable que influya que el procesador guarda el contexto de las interrupciones en el stack de la tarea interrumpida, y eso cambia con el momento en que cae cada interrupción. Con 1280 B asignados, a T_panel le quedaron 248 B libres: un margen del 24 % sobre lo usado, no del 30 %. Aplicar la fórmula al máximo observado (1032 B) daría **1344 B** (+64 B); no se aplicó porque ese valor no se pudo verificar en simulación (ver Limitaciones). El valor de 1280 B sí está verificado: 2 minutos de estrés sin desbordes.

## Predicción frente a medición, optimización por optimización

Cada una se activó **sola** sobre la línea base (stacks de la guía, `evidencia_idf61/resumen_*.txt`), con la misma prueba y 6 reconocimientos esperados (todas pasan `verificar_log.py`).

| Variante | Heap libre mínimo | Suma de stacks (T_*) | Imagen de firmware | Cola (máx. / descartadas en 20 s) | CPU de la tarea que cambia |
|---|---|---|---|---|---|
| Línea base | 284 036 B | 16 384 B | 164 895 B | 10 de 10 / 20 (temperatura) | T_corriente 13 909 µs |
| `OPT_TEMP_TIMER` | **284 684 B (+648)** | 13 312 B (−3072; el servicio de timers aporta 2048 B más) | 167 179 B (**+2284**) | 10 de 10 / 19 (corriente) | — |
| `OPT_COLA_CORTA` | **284 112 B (+76)** | 16 384 B | 164 895 B (0) | 4 de 4 / **120 + 20** | — |
| `OPT_LOG_WARN` | 284 036 B (0) | 16 384 B | 165 335 B (**+440**) | 10 de 10 / 20 | — |
| `OPT_CORRIENTE_200MS` | 284 036 B (0) | 16 384 B | 164 895 B (0) | **6 de 10 / 0** | T_corriente 7025 µs (**−49,5 %**) |
| Solo stacks ajustados | 294 084 B (+10 048) | 6304 B | 164 895 B (0) | 10 de 10 / 20 | — |
| Cola de 12 (extra) | 284 020 B (−16) | 16 384 B | 164 895 B (0) | 11 de 12 / **0** | — |

| Predicción (escrita antes) | Resultado |
|---|---|
| `OPT_TEMP_TIMER`: heap +3,3 a 3,6 kB; stacks −3072; CPU igual; firmware ±0,5 kB; callback con < 1 kB de stack | **Cumple** los stacks (−3072), el CPU (T_monitor 0,90 % frente a 0,91 %) y el callback (usa 596 B del stack de la tarea de timers). **No cumple el heap:** +648 B, no +3,4 kB. **No cumple el firmware:** +2284 B. Causa (ver el hallazgo de abajo): en v6.1 el servicio de timers no existe hasta que la aplicación usa un timer, así que esta optimización lo **crea**, y su stack y su cola casi compensan lo que se libera |
| `OPT_COLA_CORTA`: heap +72 B; ocupación 4; ≈ 7 descartadas por segundo, siempre la de temperatura | **Cumple**: +76 B, 4 de 4 y 140 descartadas en 20 s (7 por segundo) |
| `OPT_LOG_WARN`: sin efecto medible; firmware ±16 B | **No cumple en flash:** **+440 B** (se enlaza `esp_log_level_set` y el código de log sigue compilado). Heap y CPU sin cambio, como se predijo |
| `OPT_CORRIENTE_200MS`: CPU de T_corriente a la mitad; cola ≈ 6 y 0 descartadas; heap y firmware sin cambio | **Cumple por completo**: −49,5 % (13,9 ms a 7,0 ms), 6 de 10, 0 descartadas, 0 B de heap y 0 B de firmware |
| Stacks ajustados: suma de 8 a 10 kB | **No cumple:** 6304 B (−61,5 %). Con v6.1 el SDK consume bastante menos stack del que supuse |
| Línea base: T_panel la tarea con más CPU (1 a 2 %) | **No cumple:** la más pesada es **T_monitor (0,91 %)**; T_panel solo 0,41 % |
| Línea base: stacks más justos en T_panel y T_monitor (0,9 a 1,3 kB libres); T_alarma y T_corriente con 1,6 a 2,0 kB libres | **No cumple:** con v6.1 todas dejan más de 2,1 kB libres (2196, 2432, 2584, 2192 y 3144 B) |
| Línea base: cola llena y **una lectura de temperatura descartada por segundo** | **Cumple**: 10 de 10 y 20 descartadas de temperatura en 20 s (ver el hallazgo siguiente) |
| Línea base: heap mínimo de 270 a 285 kB | **Cumple** (284 036 B) |

### Hallazgo: con la cola de 10 elementos de la guía, el panel nunca actualiza la temperatura

Entre dos vaciados de T_panel (1 s) llegan 10 lecturas de corriente y 1 de temperatura; T_corriente (prioridad 3) llena la cola antes de que T_temperatura (2) escriba y T_panel (1) vacía después, así que **la lectura de temperatura se descarta en cada ciclo**: 20 en 20 s, 120 en la prueba de 120 s (`evidencia_idf61/resumen_estres.txt`). El relé sí funciona (T_temperatura lo controla antes de encolar), pero el panel mostraría una temperatura vieja. Tres formas de resolverlo, todas medidas:

- Cola de **12** elementos: ocupación 11 de 12 y 0 descartadas, a un costo de 16 B de heap (la más barata; no está en la Tabla 3).
- `OPT_CORRIENTE_200MS`: la cola solo llega a 6 y no se descarta nada, pero a costa de una respuesta del LED de hasta 200 ms.
- `OPT_TEMP_TIMER`: la lectura de temperatura pasa a hacerse después del vaciado y llega a la cola vacía; el descarte pasa a la corriente (19 en 20 s, una lectura por segundo de 100 ms de antigüedad: inofensivo).

`OPT_COLA_CORTA` lo empeora (120 de corriente y 20 de temperatura descartadas en 20 s).

### Hallazgo: en ESP-IDF v6.1, `OPT_TEMP_TIMER` casi no ahorra memoria

El código fuente de ESP-IDF (`freertos_tasks_c_additions.h`) lo dice: si la aplicación no llama a ninguna función de timers de FreeRTOS, `timers.c` no se enlaza y **la tarea de timers nunca se crea**. En esta línea base no existe; al activar la optimización se crea (stack de 2048 B, bloque de control y cola de 10 comandos). Se libera una tarea (3072 B de stack, antes de ajustar) y se crea otra: el neto medido es **+648 B de heap y +2284 B de firmware**. Y una vez ajustados los stacks la situación empeora: T_temperatura solo necesita 1216 B, así que la configuración con stacks ajustados **y** timer (292 876 B de heap mínimo) tiene **1208 B menos libres** que la de stacks ajustados sola (294 084 B). La conclusión práctica con v6.1 es que, con los stacks ajustados, el timer ya no compensa; sigue sirviendo para el orden de las lecturas (evita el descarte de temperatura), pero eso lo hacen mejor `OPT_CORRIENTE_200MS` o la cola de 12.

## Tabla 4 — Resultados antes y después de optimizar

**Después** = stacks ajustados + `OPT_TEMP_TIMER=1` + `OPT_CORRIENTE_200MS=1` (la configuración que se midió completa, `evidencia_idf61/resumen_v6_final.txt` y `resumen_v6b_final_error.txt`). Ver la nota al final: con los datos de v6.1 la configuración más conveniente sería sin el timer, pero esa combinación no se pudo medir.

| Métrica | Antes | Después | Optimización aplicada | Predicción | ¿Se cumplió? |
|---|---|---|---|---|---|
| Heap libre mínimo (B) | 284 036 | **292 876** (+8840) | Stacks ajustados y `OPT_TEMP_TIMER` | +4384 (stacks) y +3,3 a 3,6 kB (timer): ≈ +7,7 a +8,0 kB | **No.** Dos errores que se compensan casi: los stacks liberaron mucho más (10 080 B, no 4384) y el timer mucho menos (+648 B, no +3,4 kB) |
| Suma de stacks asignados (B) | 16 384 | **5088** (7136 contando los 2048 B de la tarea de timers; −56 %) | Stacks ajustados y `OPT_TEMP_TIMER` | 8 a 10 kB | **No** (resultó menor: 5,1 a 7,1 kB), por el menor consumo de stack de v6.1 |
| CPU de la tarea más pesada (%) | 0,91 (T_monitor); 0,41 (T_panel, la de la aplicación); T_corriente 0,07 | **0,88** (T_monitor); 0,40 (T_panel); T_corriente **0,03** | `OPT_CORRIENTE_200MS` | Sin cambio (la tarea más pesada no es T_corriente) | **Sí** en el cambio (−0,03 puntos, dentro del ruido; T_corriente −49,5 %); **no** en cuál es la más pesada (predije T_panel con 1 a 2 %) |
| Tamaño del firmware (B, `idf.py size`) | 164 895 | **167 175** (+2280) | `OPT_TEMP_TIMER` | ±0,5 kB | **No:** +2,3 kB, por el código y la tarea de timers que ahora se enlazan |

La imagen cabe con holgura: `clase3.bin` ocupa el 16 % de la partición de 1 MB (84 % libre).

El porcentaje de CPU que imprime `vTaskGetRunTimeStats` es entero y marca `<1%` para casi todas las tareas de este nodo; por eso `tests/resumen_metricas.py` calcula el porcentaje con el tiempo **absoluto** que imprime la misma función, dividido entre el tiempo desde el arranque. Es un acumulado desde el arranque (no un pico).

## Estimación de energía

Ecuaciones de la guía: **(1)** `I_prom = (I_activo · t_activo + I_reposo · t_reposo) / T` y **(2)** `Autonomía = C_batería / I_prom`, con batería de 2000 mAh (la del ejemplo de la guía).

**Corrientes (fuente):** *ESP32 Series Datasheet* v5.3, Espressif Systems, Table 4-2 "Power Consumption by Power Modes", p. 30 (https://documentation.espressif.com/esp32_datasheet_en.pdf): CPU encendida sin radio (modem-sleep), 160 MHz, chip de doble núcleo: **27 a 44 mA**; light-sleep: **0,8 mA** (deep-sleep con RTC: 10 µA). Se usa 160 MHz porque es la frecuencia por defecto del proyecto (`CONFIG_ESP_DEFAULT_CPU_FREQ_MHZ_160=y`). Son corrientes del **chip**: no incluyen el regulador ni el LED de la placa.

**t_activo** sale del CPU medido (`tests/energia.py`): tareas del nodo sin T_monitor (que es instrumentación) en la prueba de 24 s, que es más activa que el uso normal, así que es una cota superior. Antes: 5,10 ms por segundo (0,51 %); después: 4,70 ms por segundo (0,47 %).

| Caso (T = 1 s) | I_activo | I_prom | Autonomía |
|---|---|---|---|
| **A. Como está compilado** (el procesador no duerme: I_reposo ≈ I_activo) | 27 mA / 44 mA | 27 / 44 mA | **74 h (3,1 días) / 45 h (1,9 días)**, igual antes y después |
| **B. Con light-sleep entre ciclos**, antes | 27 mA / 44 mA | 0,934 / 1,021 mA | 2142 h (89,2 días) / 1960 h (81,7 días) |
| **B. Con light-sleep entre ciclos**, después | 27 mA / 44 mA | 0,923 / 1,003 mA | 2167 h (90,3 días) / 1994 h (83,1 días) |

**Qué optimización reduce cada término de la ecuación (1):**

- **I_activo · t_activo:** `OPT_CORRIENTE_200MS` (la mitad de activaciones de la tarea más frecuente), `OPT_TEMP_TIMER` (sin cambio de contexto de una tarea) y `OPT_LOG_WARN` (menos texto por la UART, casi nada en este nodo). `OPT_COLA_CORTA` solo ahorra RAM y no toca la energía.
- **I_reposo · t_reposo:** **ninguna de las cuatro.** Lo fija el modo de bajo consumo, no una constante de la aplicación.

**Conclusión.** Las optimizaciones mueven la autonomía alrededor de un 1 % (de 89,2 a 90,3 días en el caso B). Lo que decide la autonomía es dormir: pasar del caso A al B multiplica la autonomía por ≈ 30. La palanca real, que no está en la Tabla 3, es activar la gestión de energía de ESP-IDF (`CONFIG_PM_ENABLE` y `CONFIG_FREERTOS_USE_TICKLESS_IDLE`). Mi predicción de "un orden de magnitud más" con light-sleep se quedó corta: el ciclo de trabajo es solo del 0,5 %.

Límites de la estimación: el caso B es teórico (no está implementado: se ignora la energía y el tiempo de despertar, y la consola por UART puede impedir el light-sleep); el tiempo de CPU es el del simulador, no el de una placa real (la espera de `printf` por la UART pesaría más); no se midió consumo eléctrico (Wokwi no lo mide).

## Verificación (lista de la guía)

| Punto | Resultado |
|---|---|
| Con todas las optimizaciones desactivadas, el checklist de la Parte 2 se sigue cumpliendo | **Cumple en parte.** Con el build por defecto (stacks ajustados, opciones en 0): estrés de 120,5 s con 33 reconocimientos y la prueba de 24 s con 6 reconocimientos, ambas sin fallos. **Pendiente de repetir con este build:** el escenario funcional (LED, rearme) y el relé a 60 °C, que Wokwi CLI no pudo ejecutar por cuota agotada; ambos pasaron con el mismo código en v6.1 (con los stacks de la versión v5.3) |
| T_monitor imprime la tabla cada 5 s sin mezclarse con el panel | **Cumple**: 24 tablas en 120 s, 0 mezcladas con otra salida; 124 paneles ordenados |
| Cada optimización compila y funciona activada por separado | **Cumple**: las cuatro compilan sin advertencias y pasan la prueba (paneles ordenados, 6 de 6 reconocimientos, latencia máxima 21 µs, 1 arranque) |
| Tras ajustar los stacks, la prueba de estrés de 2 minutos termina sin reinicios | **Cumple** (120,5 s, 1 arranque, 0 fallos) |
| Cada cambio de la Tabla 4 tiene una predicción escrita antes de aplicarlo | **Cumple**: `predicciones.md`, comparada arriba, incluidos los aciertos y los errores |
| Stacks como constantes al inicio; handles guardados; búfer de `vTaskGetRunTimeStats` estático; contadores con un solo escritor | **Cumple** (`STACK_T_*`, `manejadores[]`, `bufer_cpu`, `descartadas_*` y `ocupacion_maxima_cola`) |
| Optimizaciones con `#define` todas en 0; el nodo imprime cuáles están activas | **Cumple** (`Opciones activas: ...` al arrancar) |
| `sdkconfig.defaults` con las estadísticas de FreeRTOS | **Cumple** (las tres opciones) |

## Cómo repetirlo

Requiere ESP-IDF v6.1 activado (`. "C:\Espressif\tools\Microsoft.v6.1.PowerShell_profile.ps1"`) y `WOKWI_CLI_TOKEN`. La carpeta `build/` es un enlace (junction) a una ruta corta (`C:\b\b3`) porque la ruta del vault supera el límite de 260 caracteres de Windows.

```powershell
.\compilar.ps1                                  # stacks ajustados, opciones en 0 (muestra idf.py size)
.\compilar.ps1 "-DOPT_TEMP_TIMER=1"             # una optimización
.\tests\correr_variantes_v61.ps1 nombre "BASE -DOPT_TEMP_TIMER=1"   # BASE = stacks de la guía; compila y mide 24 s
.\tests\final_v61.ps1                           # estrés de 2 minutos y pruebas de la Parte 2 con el build final
python -I tests/resumen_metricas.py evidencia_idf61/serial_nombre.log
python -I tests/genera_estres.py 33 tests/estres.test.yaml
python -I tests/verificar_log.py evidencia_idf61/serial_estres.log --acks 33
python -I tests/energia.py evidencia_idf61/serial_v0_base.log evidencia_idf61/serial_v6_final.log
```

Los resultados de cada variante están en `evidencia_idf61/resumen_*.txt` y los registros del puerto serie en `evidencia_idf61/serial_*.log`.

## Limitaciones

- Simulación en Wokwi: los tiempos de CPU no son los de una placa real; la proporción entre tareas es informativa, los milisegundos absolutos no.
- **Cuota de Wokwi CLI agotada durante la verificación final.** La repetición del escenario funcional y del relé a 60 °C con el build final no pudo ejecutarse (`You have used up your Free plan monthly CI minute quota`). Pendiente: repetirlas cuando haya cuota (`wokwi-cli . --scenario tests/escenario.test.yaml ...` y `tests/calentamiento.test.yaml`), y verificar T_panel en 1344 B (ver arriba).
- **Configuración final sin medir.** Con los datos de v6.1 la combinación más conveniente sería stacks ajustados + `OPT_CORRIENTE_200MS` **sin** `OPT_TEMP_TIMER` (más heap libre, 2280 B menos de firmware y 0 descartes). La Tabla 4 usa la combinación con timer porque es la que se midió completa; la otra se puede medir con `.\tests\correr_variantes_v61.ps1 final_sin_timer "-DOPT_CORRIENTE_200MS=1"`.
- La prueba de estrés es más activa que el uso normal; la estimación de energía es por eso una cota superior del tiempo activo.
- El CPU de T_monitor (0,9 a 1,2 %) es el costo de medir: en producción se retiraría o se imprimiría con menos frecuencia.
- `OPT_CORRIENTE_200MS` empeora la respuesta del LED a sobrecorriente de 100 a 200 ms, y la Parte 1 pedía menos de 100 ms. Si ese requisito manda, la alternativa medida es la cola de 12 elementos.
- El ajuste de stacks cubre el peor caso que se probó (con el camino de error del ADC forzado); la fórmula agrega un 30 % para lo no cubierto, y el uso varía entre corridas (hasta unos 160 B en T_panel).
- `OPT_LOG_WARN` se implementó con `esp_log_level_set` (en ejecución) como indica el prompt; el ahorro de flash que describe la Tabla 3 exigiría cambiar `CONFIG_LOG_DEFAULT_LEVEL` / `CONFIG_LOG_MAXIMUM_LEVEL`, y no se probó.

## Entregables de la guía

- Proyecto completo en un ZIP con el nombre del estudiante: **hecho** (`../entrega/Alvarado_Efrain_Practica_5.zip`, sin `build/` ni `sdkconfig`).
- Informe técnico en PDF con las tres partes: **hecho** (`../entrega/Informe_Practica_5.pdf`, fuente LaTeX en `../entrega/informe_fuente/`).

## Uso de IA

Código, pruebas, mediciones y análisis generados por un asistente de IA a partir de la guía de la Parte 3 y del código de la Parte 2, sin ediciones manuales posteriores. Las predicciones se escribieron antes de medir; los errores de predicción se dejan a la vista.

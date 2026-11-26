# 03 — Verificación en capas y catálogo de defectos

El enunciado recomienda: «primero el comportamiento en Wokwi, luego la búsqueda de palabras clave». Aquí se amplía a capas; cada defecto se anota con la **primera capa que lo detectó**.

## Capas

| # | Capa | Herramienta | Qué detecta en principio | Estado |
|---|---|---|---|---|
| # | Capa | Herramienta | Qué detecta en principio | v1 de la IA (2026-11-26) | Referencia (mismo día) |
|---|---|---|---|---|---|
| 1 | Compilación | `idf.py build` (con `-Wall -Wextra`) | APIs inexistentes, tipos, advertencias | ☑ 0 advertencias (`compilacion_v1_ia.txt`) | 0 advertencias |
| 2 | Análisis estático | `cppcheck` (`scripts/analisis_estatico.ps1`) | punteros, desbordes, variables sin usar | ☑ 0 hallazgos | 0 hallazgos |
| 3 | Análisis estático | `clang-tidy` (esp-clang) | patrones de error, legibilidad | ☑ 23, todos de legibilidad | 18, todos de legibilidad |
| 4 | MISRA C | complemento MISRA de cppcheck | incumplimiento de reglas | ☑ 78 (35 de la regla 17.7) | 60 (29 de la regla 17.7) |
| 5 | Simulación | simulador de VS Code + `capturar_serie.py` (guion de `01` §4) | comportamiento, salida serie, tiempos | ☑ PASA; el panel muestra la temperatura real (`evidencia/v1_ia/`); D4 confirmado en el arranque | PASA (`evidencia/referencia/`) |
| 6 | Depuración | GDB sobre Wokwi (puerto 3333) | causa de un fallo ya observado | — solo si la capa 5 falla | — |
| 7 | Revisión manual | lectura de cada línea contra R1–R11 y E1–E10 | lo que ninguna herramienta ve | ☑ primera pasada | — |

Archivos: `evidencia/{cppcheck,clang-tidy,misra,analisis}_{v1_ia,referencia}.txt`. Para analizar la referencia se copió su `main.c` a `main/`, se compiló y se analizó con la misma configuración; después se restauró la v1 (comprobado por hash).

**Lectura de las cifras.** Las capas 2–4 no encontraron ningún defecto de comportamiento ni en la IA ni en la referencia: cppcheck no ve nada, y clang-tidy y MISRA solo marcan estilo y reglas de codificación. La IA tiene **más** hallazgos de MISRA que la referencia (78 frente a 60), sobre todo porque escribe más código (479 líneas frente a 330) y más `xSemaphoreTake`/`printf` sin usar el valor de retorno.

**Estado de las herramientas (comprobado el 2026-11-26):**
- Capa 1: `.\scripts\compilar_v55.ps1` (ESP-IDF v5.5.6 nativo; el enunciado pide v5.x).
- Capas 2, 3 y 4: `.\scripts\analisis_estatico.ps1 -Etiqueta <versión>` corre cppcheck 2.22.0, clang-tidy con esp-clang (sin errores de cabeceras) y el complemento MISRA C 2012, y deja `cppcheck_`, `clang-tidy_`, `misra_` y `analisis_<etiqueta>.txt` en `docs/evidencia/`.
- Capa 5: el simulador de Wokwi para VS Code + `scripts/capturar_serie.py` (puerto RFC2217 4000), porque la cuota de Wokwi CLI está agotada hasta ≈ 7-dic. Probado con la Práctica 5: «PASA».
- Capa 6: GDB por el puerto 3333 (`gdbServerPort` en `wokwi.toml`), con *Wokwi: Start Simulator and Wait for Debugger*.

Notas por verificar antes de prometer nada en el informe:
- **MISRA C** es un estándar de pago. cppcheck libre trae el complemento pero no el texto de las reglas: habrá que acotar a un subconjunto y decirlo. TODO: qué subconjunto se pudo aplicar.
- **clang-tidy** sobre código de ESP32 (Xtensa) puede fallar con el clang del sistema por los indicadores del compilador cruzado. Se usa `build/compile_commands.json`. TODO: comprobar si funciona o si hay que limitarlo a verificar sintaxis genérica.
- **Variante (trazas):** la documentación de Wokwi consultada el 2026-11-07 **no menciona** SystemView ni Tracealyzer. Antes de comprometerse con la variante hay que probar si se pueden obtener trazas en el simulador; si no, justificar la alternativa (p. ej., trazas propias con marcas de tiempo por UART) y decirlo en la discusión. Wokwi sí documenta las opciones `--heap-interval` y `--heap-csv`, útiles para medir heap.

## Catálogo de defectos (se llena durante la verificación)

### Ronda 1 — código de la IA tal cual (`ia/main_v1_ia.c`)

Líneas referidas a `ia/main_v1_ia.c`. «Tipo» distingue un **defecto** (algo que habría que corregir), una **diferencia** (la IA hizo algo distinto de la referencia sin que sea un error) y un **defecto de la especificación** (la culpa es del prompt, no de la IA).

| ID | Tipo | Hallazgo | Dónde | Hipótesis previa (`01` §5) | Primera capa | Capas que no lo vieron | Corrección propuesta | Justificación |
|---|---|---|---|---|---|---|---|---|
| D1 | Defecto (leve) | Valores de retorno ignorados: `xSemaphoreTake` en 6 sitios, `printf`, `fflush`, `gpio_set_level` | 130, 210, 236, 279, 341, 427, … | **E8, acertada** | 4 MISRA (17.7, 35 casos) | 1, 2, 3 | `(void)` explícito en `printf`/`fflush`; comprobar `xSemaphoreTake` o justificar | Con `portMAX_DELAY` el `Take` no puede fallar (espera indefinida), así que el riesgo real es nulo; la regla pide dejar la intención escrita. La referencia tiene el mismo patrón (29 casos) |
| D2 | Defecto (estilo) | `if` sin llaves, puntero usado como condición (`if (s_cola_lecturas)`), precedencia sin paréntesis, desplazamiento sobre un `enum` | 287–288, 293, 367, 380, 446, 451–453, 472–474 | E9, en parte | 3 clang-tidy (llaves, paréntesis) | 1, 2 | Llaves, `!= NULL`, paréntesis | Reglas 15.6, 14.4, 12.1 y 10.1 de MISRA; sin efecto en el comportamiento |
| D3 | Diferencia no pedida | **Desfases de arranque** de 20/20/70 ms (`alinear_fase`) para que la temperatura llegue justo después del vaciado del panel y nunca se descarte | 62–73, 140–148, 228, 272, 321 | No prevista | 7 Manual | 1–4 | Ninguna por ahora; confirmar en la capa 5 | Ataca la limitación conocida de la cola de 10 (la referencia muestra 24,0 °C siempre). Pero es frágil: depende de que T_corriente y T_panel despierten en el **mismo tick** y de que la prioridad decida el orden; y descarta siempre 1 lectura de corriente por segundo. Rompe el criterio 4 («igual que la referencia») por ser mejor |
| D4 | Defecto previsible (consecuencia de D3) | El **primer panel** debe mostrar `Temperatura: 0.0 C`: el panel imprime a los 20 ms y la primera temperatura llega a los 70 ms | 319, 321 | No prevista | 7 Manual (predicción); **confirmado en la capa 5** | 1–4 | Inicializar con una primera lectura o no imprimir hasta tener temperatura | En la referencia no pasa: T_temperatura (prioridad 2) envía antes que T_panel (prioridad 1) en el primer instante. Confirmado el 2026-11-26: primer panel de la v1 con `0.0 C` (`evidencia/v1_ia/arranque-primer-panel.png`), primero de la referencia con `24.0 C`. La IA **no lo declaró** |
| D5 | Diferencia (posible mejora) | Mutex propio para el ADC, porque T_corriente y T_temperatura leen la misma unidad ADC1 | 104–109, 127–134 | No prevista | 7 Manual | 1–4 | Ninguna | La IA lo justifica con la documentación de ESP-IDF (las funciones *oneshot* sobre el mismo manejador no son seguras entre tareas). Si es así, la **referencia** tiene un defecto latente: lee el ADC desde dos tareas sin protección (`referencia/main/main.c:174` y `:208`). TODO: citar la sección exacta de la documentación |
| D6 | Defecto de la especificación | Mensajes de error con texto propio (`Error: lectura ADC de corriente fallida (%s)`), distinto del de la referencia | 237, 280 | — | 7 Manual (comparación con la referencia) | 1–5 | Fijar el texto en una v2 de la especificación, o aceptar | La especificación fijó al carácter el panel y la alarma, pero no los errores: la IA no tenía cómo acertar |
| D7 | Defecto (leve) | Si falla la creación de una tarea después de T_alarma, el sistema queda a medias (T_alarma e interrupción activas, sin las otras tareas) e imprime un mensaje que la especificación no pide | 422–434, 466–474 | — | 7 Manual | 1–4 | Crear todas las tareas y habilitar la interrupción al final, o reiniciar ante el fallo | Solo ocurre sin memoria; la referencia ni siquiera comprueba el retorno de `xTaskCreatePinnedToCore` (`referencia/main/main.c:322–325`) |

**Contraste con lo que la IA declaró** (`ia/main_v1_ia_supuestos.md`): D3 lo declara en el supuesto 1, D5 en el 3, y D6 y D7 en el 12 («mensajes extra»). **D4 no lo declara**: el efecto secundario de su propio cambio de diseño no aparece en la lista. D1 y D2 tampoco, porque la especificación no pidió MISRA. La IA dice además que **no compiló** el código, y lo que dice en el supuesto 10 sobre `REQUIRES` y el printf con float se cumple en este proyecto (compiló limpio). Su frase final, «no hay ningún requisito que haya quedado sin cumplir», es la afirmación que la capa 5 debe poner a prueba.

**Resultado de las hipótesis de la ronda 1:** E8/E9 **sí** (D1, D2); E1 **no** (usa `adc_oneshot` y `ADC_ATTEN_DB_12`, compila limpio); E2/E3 **no** (ISR mínima con `FromISR` y `portYIELD_FROM_ISR`); E4/E5 **no** (mutex en toda impresión, `vTaskDelayUntil` en las tres periódicas). Lo más interesante no estaba en ninguna hipótesis: la IA **cambió el diseño por su cuenta** (D3) para resolver un problema que no se le planteó, y ese cambio trae un efecto secundario (D4).

R1–R11 en la revisión manual: R1, R2, R5, R7, R8, R9, R11 cumplidos en el código; R3, R4, R6, R10 se confirman en la capa 5.

**Capa 5 (2026-11-26, 13:24, `evidencia/v1_ia/resumen.md`): PASA.** 149 paneles sin mezclas; LED solo en el cruce de 15 A y sin reencenderse tras reconocer la alarma (R3); relé encendido sobre 40 °C (R4); formato del panel exacto (R6); 13 alarmas con latencia de 19–39 µs (R9, R10); sin reinicios. **D3 confirmado en simulación:** el panel sigue a la NTC hasta 60,9 °C, mientras la referencia se queda en 24,0 °C. **D4 confirmado en el arranque** (13:35): el primer panel muestra `Temperatura: 0.0 C`, un dato falso durante el primer segundo. No incumple ningún requisito escrito, pero sí la idea de R6 (mostrar «la última temperatura»): todavía no hay ninguna. Es el hallazgo que mejor ilustra la tesis del tema: la IA declaró su cambio de diseño (D3) pero **no** su efecto secundario, y **solo la revisión manual lo predijo**; la simulación lo confirmó, pero solo porque se buscó a propósito en el arranque (una corrida larga capturada a mitad no lo habría visto).

Tabla resumen para el informe (rellenar al final):

| Capa | Defectos detectados primero | Defectos que dejó pasar |
|---|---|---|
| 1 Compilación | | |
| 2–3 Estático | | |
| 4 MISRA | | |
| 5 Simulación | | |
| 6 GDB | | |
| 7 Manual | | |

## Evidencia medida (Wokwi)

Guardar en `docs/evidencia/` (crear la carpeta): logs seriales con `--serial-log-file`, CSV de heap, capturas. Cada cifra del informe debe poder rastrearse a un archivo de esa carpeta.

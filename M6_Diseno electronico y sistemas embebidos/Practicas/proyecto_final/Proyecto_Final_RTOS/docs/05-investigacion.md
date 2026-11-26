# 05 — Investigación del Tema 6 y preguntas guía

> **Borrador redactado con ayuda de IA (Claude) el 2026-11-26, a partir de las fuentes de la lista final, leídas ese día.** Revísalo, reescríbelo con tus palabras donde no lo defenderías y decláralo en el informe. Esta investigación no es el diseño de la demostración: las decisiones de `01-diseno.md` siguen siendo tuyas y van antes del primer prompt.

Preguntas guía del enunciado (Tabla 1): «Errores típicos de la IA en embebidos; análisis estático (cppcheck, clang-tidy); MISRA C; depuración con GDB en Wokwi; pruebas con Wokwi CLI.»
Variante (solo si te toca como segundo estudiante del tema): trazas de ejecución (SystemView o Tracealyzer).

Los números entre corchetes remiten a la lista de fuentes del final.

## 1. ¿Qué errores son típicos del código de embebidos escrito por una IA y por qué los comete?

Un modelo de lenguaje predice el código más probable según lo que vio al entrenarse; no compila, no ejecuta y no conoce el estado real del hardware. Por eso sus errores típicos son de tres clases:

- **Alucinaciones de API:** funciones, parámetros o constantes que no existen, o que existían en otra versión. En embebidos pesa mucho, porque las APIs del fabricante cambian entre versiones (ESP-IDF 4 → 5 → 6) y hay menos ejemplos públicos. Un estudio en código automotriz encontró violaciones de sintaxis, referencias inválidas y conflictos con el conocimiento de la API en GPT-4.1, Codex y GPT-4o [11]. Otro estudio encontró alucinaciones en alrededor del 13 % de las llamadas a bibliotecas de terceros, pero en alrededor del 85 % de las llamadas a APIs propias de un proyecto [12]: el SDK de un fabricante se parece más al segundo caso.
- **Errores de concurrencia y tiempo real**, que compilan y a veces funcionan: llamar desde una interrupción a una función que no es la variante `FromISR` [2]; imprimir o bloquear dentro de una ISR; datos compartidos sin mutex; `vTaskDelay` donde hacía falta `vTaskDelayUntil` (el periodo se corre); stack demasiado pequeño; una tarea que nunca cede el procesador y dispara el *task watchdog* [3].
- **Errores de seguridad y robustez** clásicos de C: desbordes, valores de retorno ignorados, enteros con signo en operaciones de bits. En 89 escenarios y 1689 programas generados por Copilot, alrededor del 40 % tenía vulnerabilidades [9].

En sistemas embebidos, GPT-4 llegó a producir interfaces I2C funcionales en el 66 % de 50 intentos, pero los autores señalan alucinaciones y dificultad para representar el estado del sistema [10]. Conclusión para el proyecto: el código de la IA **parece** correcto; hay que verificarlo con herramientas y con el comportamiento, no con la lectura rápida.

## 2. ¿Qué detecta y qué no detecta el análisis estático (cppcheck, clang-tidy) en código FreeRTOS?

El análisis estático examina el código fuente **sin ejecutarlo**.

- **cppcheck** clasifica sus hallazgos en *error* (comportamiento indefinido, fugas), *warning*, *style*, *performance*, *portability* e *information*, y su objetivo declarado es reportar solo errores reales con la menor cantidad posible de falsos positivos [6]. Con `--project=compile_commands.json` usa las mismas rutas y definiciones que el compilador [6].
- **clang-tidy** es un *linter* basado en Clang con grupos de reglas: `bugprone-` (patrones propensos a errores), `cert-` (reglas de codificación segura CERT), `clang-analyzer-` (analizador simbólico de Clang), `misc-`, `readability-` y otros [7]. También lee `compile_commands.json` (opción `-p`) [7].

**Lo que sí ven:** variables sin iniciar, punteros nulos, desbordes de arreglos, código muerto, operaciones de bits con signo, retornos ignorados, conversiones peligrosas.
**Lo que no ven:** la semántica de FreeRTOS. No saben que una función se ejecuta en contexto de interrupción, ni que un periodo debía ser exacto, ni que un mutex falta: para ellos `xQueueSend` es una función como cualquier otra. Tampoco conocen el circuito. Esos errores solo aparecen al ejecutar (simulación) o con una revisión manual guiada por una lista de palabras clave (`FromISR`, `printf` dentro de la ISR, `vTaskDelay`, tamaños de stack).

**Comprobado en este equipo (2026-11-26)** sobre el `main.c` de la Práctica 5: cppcheck 2.22 no reportó nada en `main.c`; clang-tidy reportó 3 `bugprone-signed-bitwise` y 1 `bugprone-invalid-enum-default-initialization`, pero el clang estándar no trae el procesador Xtensa del ESP32 y dio 10 errores en cabeceras del sistema. **Resuelto el mismo día con ESP-IDF v5.5.6:** `idf.py clang-check` con `esp-clang` (el clang de Espressif, que sí conoce Xtensa) y `IDF_TOOLCHAIN=clang` analiza sin errores de compilación. El complemento MISRA de cppcheck (que el instalador de Windows no trae; se bajó del repositorio de cppcheck 2.22.0) reportó 87 incumplimientos en ese mismo `main.c`, sobre todo de la regla 17.7 (valor de retorno no usado, 39) y la 21.6 (uso de `printf`, 15). Todo queda automatizado en `scripts/analisis_estatico.ps1`.

## 3. ¿Qué es MISRA C, para qué sirve y qué parte es aplicable a ESP-IDF?

MISRA C es un conjunto de reglas para escribir C en sistemas donde importan la seguridad funcional, la seguridad informática y la calidad; su consorcio lo describe como el estándar *de facto* en ese campo [8]. Ediciones: MISRA C:2004, MISRA C:2012 (con una revisión de 2019 que integra la enmienda 1 y la corrección técnica 1), MISRA C:2023 y MISRA C:2025 [8]. Las reglas prohíben o restringen lo que en C lleva a comportamiento indefinido o ambiguo: conversiones implícitas, aritmética de punteros, `goto`, recursión, memoria dinámica, funciones sin prototipo, etc.

Aplicabilidad aquí:
- El texto de las reglas es de pago. El complemento `misra.py` de cppcheck verifica MISRA C 2012, pero **no incluye los textos** (se descargan aparte) y **cubre las reglas solo en parte** [6].
- ESP-IDF y FreeRTOS no están escritos para cumplir MISRA, así que solo tiene sentido aplicarlo al código propio (`main/`), no a las cabeceras del sistema.
- En el informe hay que decir qué subconjunto se aplicó y que no es una certificación de cumplimiento.

## 4. ¿Cómo se depura con GDB en Wokwi y qué se puede observar?

Wokwi abre un servidor GDB si en `wokwi.toml` se escribe `gdbServerPort = 3333`; sirve tanto para la extensión de VS Code como para la CLI [5]. En VS Code se usa una configuración `cppdbg` de `launch.json` que apunta al ELF del firmware y a `localhost:3333`, con el GDB del ESP32 (`xtensa-esp32-elf-gdb`); primero se arranca *Wokwi: Start Simulator and Wait for Debugger* y luego F5 [5]. Si sale «Remote 'g' packet reply is too long», el GDB es de otra arquitectura [5].

Con GDB se detiene el programa en un punto (breakpoint), se avanza línea a línea y se leen variables, la pila de llamadas y la tarea en curso. Sirve para encontrar la **causa** de un fallo que ya se vio en el log (por ejemplo, un reinicio por desborde de stack), no para descubrir fallos nuevos.

## 5. ¿Cómo automatiza Wokwi CLI una prueba?

`wokwi-cli` ejecuta la simulación sin interfaz gráfica, con la variable `WOKWI_CLI_TOKEN` [4]. Opciones útiles: `--expect-text` (la prueba pasa si aparece un texto), `--fail-text` (falla si aparece), `--timeout` en ms de simulación (30 000 por defecto), `--serial-log-file` (guarda la consola) y `--scenario` [4]. Un escenario es un YAML (en fase *alpha*) con pasos como `wait-serial`, `set-control` (mover un potenciómetro o pulsar un botón), `expect-pin` (comprobar el nivel de un pin), `delay` y `write-serial` [4]. Así una prueba completa —estímulo, espera de la respuesta, verificación— se repite igual cada vez y puede correr en integración continua.

**Limitación de este proyecto:** el plan gratuito da 50 min de simulación por ventana móvil de 30 días y 5 min por corrida (página de precios de Wokwi, leída el 2026-11-07), y la cuota está agotada hasta ≈ 7-dic. Por eso las pruebas se corren en el simulador de VS Code y la salida se captura por el puerto RFC2217 (`rfc2217ServerPort = 4000`, documentado en [5]) con `scripts/capturar_serie.py`, que reproduce `--expect-text`/`--fail-text`. Lo que se pierde es `set-control`: los estímulos se dan a mano o desde un modo de prueba del firmware.

## 6. (Variante) ¿Qué son las trazas de ejecución y qué aportan frente a un log?

Una traza registra cada evento del núcleo (cambio de tarea, entrada y salida de interrupciones, envío a una cola) con su marca de tiempo, y herramientas como SEGGER SystemView o Percepio Tracealyzer la dibujan como una línea de tiempo por tarea. Un log solo muestra lo que el programador decidió imprimir y, además, imprimir altera los tiempos. En el ESP32 las trazas salen por JTAG o por un canal de rastreo de la aplicación. **Por verificar:** si Wokwi permite obtenerlas (su documentación no lo menciona). Alternativa en simulación: marcas de tiempo propias (`esp_timer_get_time`) guardadas en RAM e impresas después, y `vTaskGetRunTimeStats`, como en la Práctica 5.

## 7. ¿Cómo se relaciona esto con el nodo de monitoreo del curso?

El nodo de la Práctica 5 (corriente, temperatura, pulsador con ISR, cola, mutex, relé y LED) reúne justo los puntos donde la IA suele fallar: ISR con `xTaskNotifyFromISR`, datos compartidos por cola, consola compartida con mutex, periodos con `vTaskDelayUntil` y tamaños de stack. Ese firmware ya se generó con IA y se verificó en las clases, así que sirve de **referencia**: la misma especificación entregada a una sesión nueva de IA permite comparar el código nuevo con uno conocido y contar qué defectos atrapa cada capa de verificación. En la Práctica 5 ya aparecieron dos lecciones que este tema formaliza: medir el peor caso (la ruta de error) y desconfiar de lo que «parece» funcionar.

## Lista de errores típicos (base para las hipótesis de `01-diseno.md` §5 y una posible inyección de defectos)

| # | Error típico | Qué capa debería detectarlo | Fuente |
|---|---|---|---|
| E1 | API inexistente o de otra versión de ESP-IDF (p. ej. `adc1_get_raw` del ADC antiguo) | Compilación | [11], [12] |
| E2 | Función sin `FromISR` llamada desde una ISR | Revisión manual / simulación (fallo en ejecución) | [2] |
| E3 | `printf` o `ESP_LOG` dentro de una ISR | Revisión manual | [2] |
| E4 | Recurso compartido sin mutex (consola mezclada) | Simulación (salida serie) | [1] |
| E5 | `vTaskDelay` en vez de `vTaskDelayUntil` (el periodo se corre) | Simulación con marcas de tiempo | [1] |
| E6 | Stack insuficiente | Simulación (`Stack canary`, reinicio) | [2], [3] |
| E7 | Tarea que nunca cede el procesador | Simulación (*task watchdog*) | [3] |
| E8 | Valor de retorno ignorado (`xQueueSend`, `xTaskCreate`) | Análisis estático / revisión manual | [6], [7] |
| E9 | Enteros con signo en operaciones de bits, conversiones implícitas | clang-tidy / MISRA | [7], [8] |
| E10 | Pull-up interno pedido en GPIO34–39 (que no lo tienen) | Revisión manual contra la hoja de datos | — (por citar: hoja de datos del ESP32) |

## Fuentes

Requisito: mínimo seis referencias, al menos tres primarias. Las 1–8 son documentación primaria (del fabricante, del autor del núcleo o del organismo que publica la norma); las 9–12 son artículos de investigación.

| # | Referencia (formato IEEE, por pulir en el informe) | Para |
|---|---|---|
| [1] | R. Barry, *Mastering the FreeRTOS Real Time Kernel: A Hands-On Tutorial Guide*. Real Time Engineers Ltd., 2016. | 1, 7 |
| [2] | Espressif Systems, «FreeRTOS (IDF)», *ESP-IDF Programming Guide v5.5*. [En línea]: https://docs.espressif.com/projects/esp-idf/en/v5.5/esp32/api-reference/system/freertos_idf.html | 1, 7 |
| [3] | Espressif Systems, «Watchdogs», *ESP-IDF Programming Guide v5.5*. [En línea]: https://docs.espressif.com/projects/esp-idf/en/v5.5/esp32/api-reference/system/wdts.html | 1 |
| [4] | Wokwi, «Wokwi CI: CLI usage» y «Automation scenarios». [En línea]: https://docs.wokwi.com/wokwi-ci/cli-usage, https://docs.wokwi.com/wokwi-ci/automation-scenarios | 5 |
| [5] | Wokwi, «Debugging» y «Project configuration» (Wokwi for VS Code). [En línea]: https://docs.wokwi.com/vscode/debugging, https://docs.wokwi.com/vscode/project-config | 4, 5 |
| [6] | Cppcheck, «Cppcheck manual». [En línea]: https://cppcheck.sourceforge.io/manual.html | 2, 3 |
| [7] | LLVM Project, «Clang-Tidy». [En línea]: https://clang.llvm.org/extra/clang-tidy/ | 2 |
| [8] | The MISRA Consortium, «MISRA C». [En línea]: https://misra.org.uk/misra-c/ (para el informe, citar la norma: *MISRA C:2012 — Guidelines for the use of the C language in critical systems*) | 3 |
| [9] | H. Pearce, B. Ahmad, B. Tan, B. Dolan-Gavitt y R. Karri, «Asleep at the keyboard? Assessing the security of GitHub Copilot's code contributions», en *Proc. IEEE Symp. Security and Privacy (SP)*, 2022. arXiv:2108.09293 | 1 |
| [10] | Z. Englhardt *et al.*, «Exploring and characterizing large language models for embedded system development and debugging», en *CHI EA '24*, 2024, doi: 10.1145/3613905.3650764. arXiv:2307.03817 | 1 |
| [11] | M. Pavel, N. Petrovic, L. Mazur, V. Zolfaghari, F. Pan y A. Knoll, «Hallucination in LLM-based code generation: An automotive case study», arXiv:2508.11257, 2025. | 1 |
| [12] | Y. Chen, M. Chen, C. Gao, Z. Jiang, Z. Li y Y. Ma, «Towards mitigating API hallucination in code generated by LLMs with hierarchical dependency aware», en *Proc. FSE 2025 (Industry Track)*, 2025. arXiv:2505.05057 | 1 |
| [13] | Espressif Systems, «Analog to Digital Converter (ADC) Oneshot Mode Driver», *ESP-IDF Programming Guide v5.5 (ESP32)*, secciones *Thread Safety* y *Read Conversion Result*. [En línea]: https://docs.espressif.com/projects/esp-idf/en/v5.5/esp32/api-reference/peripherals/adc_oneshot.html | D5 |

Autores de [11] y [12] completados el 2026-11-26 desde las páginas de arXiv; [13] añadida ese día para el defecto D5. Pendiente: decidir si se cita la hoja de datos del ESP32 para E10.

# 05 — Investigación del Tema 6 y preguntas guía

Preguntas guía del enunciado (Tabla 1): «Errores típicos de la IA en embebidos; análisis estático (cppcheck, clang-tidy); MISRA C; depuración con GDB en Wokwi; pruebas con Wokwi CLI.»
Variante: trazas de ejecución (SystemView o Tracealyzer).

## Preguntas a responder (con fuente)

| # | Pregunta | Respuesta propia (3-5 líneas) | Fuente |
|---|---|---|---|
| 1 | ¿Qué errores son típicos del código de embebidos escrito por una IA y por qué los comete? | TODO | |
| 2 | ¿Qué detecta y qué no detecta el análisis estático (cppcheck, clang-tidy) en código FreeRTOS? | TODO | |
| 3 | ¿Qué es MISRA C, para qué sirve y qué parte es aplicable a ESP-IDF? | TODO | |
| 4 | ¿Cómo se depura con GDB en Wokwi y qué se puede observar? | TODO | |
| 5 | ¿Cómo automatiza Wokwi CLI una prueba (escenarios, `--expect-text`)? | TODO | |
| 6 | (Variante) ¿Qué son las trazas de ejecución y qué aportan frente a un log? | TODO | |
| 7 | ¿Cómo se relaciona esto con el nodo de monitoreo del curso? | TODO | |

## Fuentes

Obligatorio: mínimo 6 referencias, al menos 3 primarias.

| Tipo | Fuente | Para qué pregunta |
|---|---|---|
| Sugerida por el enunciado | R. Barry, *Mastering the FreeRTOS Real Time Kernel* | 1, 2 |
| Sugerida por el enunciado | ESP-IDF Programming Guide (Espressif) | 1, 4 |
| Sugerida por el enunciado | Documentación de Wokwi (docs.wokwi.com): `wokwi-ci/automation-scenarios`, `wokwi-ci/cli-usage`, `vscode/debugging` | 4, 5 |
| TODO: buscar | Documentación de cppcheck y de clang-tidy | 2 |
| TODO: buscar | Documento oficial de MISRA C (o fuente secundaria declarada como tal) | 3 |
| TODO: buscar | Al menos un artículo sobre calidad o seguridad del código generado por modelos de lenguaje | 1 |

Sobre fuentes primarias: una guía de Espressif o de Wokwi es documentación primaria; un artículo de blog no lo es. Verifica cada cita antes de ponerla en el informe.

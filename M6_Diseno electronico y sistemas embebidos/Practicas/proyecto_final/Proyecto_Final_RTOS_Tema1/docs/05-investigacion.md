# 05 — Investigación del Tema 1 y preguntas guía

Preguntas guía del enunciado: «¿Cuándo un conjunto de tareas es planificable? ¿Qué establece la cota de Liu y Layland? ¿Por qué FreeRTOS usa prioridades fijas?» Variante: análisis de tiempo de respuesta (RTA). Punto de partida: `06-guia-teoria.md`.

## Preguntas a responder (con tus palabras y con fuente)

| # | Pregunta | Respuesta propia | Fuente |
|---|---|---|---|
| 1 | ¿Qué es una tarea periódica de tiempo real duro y qué significan C, T y D? | TODO | |
| 2 | ¿Cuándo un conjunto de tareas es planificable? | TODO | |
| 3 | ¿Qué dice la cota de Liu y Layland, para qué política, con qué supuestos y qué no garantiza? | TODO | |
| 4 | ¿Qué es Rate Monotonic y por qué es óptimo entre las prioridades fijas (con qué condiciones)? | TODO | |
| 5 | ¿Qué es el análisis de tiempo de respuesta y en qué se diferencia de la cota? | TODO | |
| 6 | ¿Por qué FreeRTOS usa prioridades fijas? ¿qué ventajas y qué costo frente a EDF? | TODO | |
| 7 | ¿Qué hace FreeRTOS entre tareas de igual prioridad y cómo afecta al análisis? | TODO | |
| 8 | ¿Qué cambia en un ESP32 de dos núcleos respecto al modelo teórico de un procesador? | TODO | |
| 9 | ¿Cómo se relaciona con el nodo de monitoreo del curso? | TODO | |

## Fuentes

Mínimo 6, al menos 3 primarias. Verifica cada dato bibliográfico antes de citar (los de abajo son los que conozco; no los comprobé contra la fuente).

| Tipo | Fuente | Para |
|---|---|---|
| Primaria | C. L. Liu y J. W. Layland, «Scheduling Algorithms for Multiprogramming in a Hard-Real-Time Environment», *Journal of the ACM*, vol. 20, n.º 1, 1973 (sugerida por el enunciado) | 2, 3, 4 |
| Primaria | M. Joseph y P. Pandya, «Finding Response Times in a Real-Time System», *The Computer Journal*, 1986 | 5 |
| Primaria | N. Audsley et al., «Applying new scheduling theory to static priority pre-emptive scheduling», *Software Engineering Journal*, 1993 | 5 |
| Libro (sugerido) | G. Buttazzo, *Hard Real-Time Computing Systems* | 1–6 |
| Libro (sugerido) | R. Barry, *Mastering the FreeRTOS Real Time Kernel* | 6, 7 |
| Documentación (sugerida) | ESP-IDF Programming Guide: FreeRTOS (SMP), temporizadores de alta resolución | 8 |
| Documentación | docs.wokwi.com | simulación |

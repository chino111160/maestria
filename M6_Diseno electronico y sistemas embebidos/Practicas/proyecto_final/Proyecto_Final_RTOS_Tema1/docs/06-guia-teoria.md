# 06 — Guía de teoría: planificación de tiempo real, en simple

Es una guía de estudio, no tu respuesta a las preguntas guía: cada cosa que cites en el informe debe salir de las fuentes de `05-investigacion.md`. El ejemplo numérico es el de `scripts/ejemplo_clasico.csv` y no es tu diseño.

## 1. El problema

Un sistema de tiempo real duro no solo debe dar la respuesta correcta: debe darla **antes de un plazo**. Una tarea periódica se describe con tres números:

- **C**: cuánto tiempo de procesador necesita cada vez, en el peor caso.
- **T**: cada cuánto se repite (el periodo).
- **D**: cuánto tiempo tiene para terminar desde que se «libera» (el plazo). Si no se dice, D = T.

Analogía con un semáforo: la fase verde tiene que cambiar a amarillo a tiempo; si el controlador se retrasa por estar ocupado con otra cosa, no hay «casi bien», es una falla.

## 2. Prioridades fijas y Rate Monotonic

Con **prioridades fijas**, cada tarea tiene su prioridad para siempre, y el planificador siempre ejecuta la lista de mayor prioridad; si llega una de mayor prioridad, interrumpe a la que está corriendo (**apropiación**). **Rate Monotonic (RM)** es la regla para repartir esas prioridades: *mientras más corto el periodo, mayor la prioridad*. En FreeRTOS un número mayor es una prioridad mayor.

## 3. Utilización y la cota de Liu y Layland

La **utilización** es la fracción del procesador que piden las tareas: U = C₁/T₁ + C₂/T₂ + … Si U > 1, no hay política que valga: el procesador no alcanza.

Liu y Layland (1973) demostraron que con RM, n tareas periódicas con D = T siempre cumplen sus plazos si

U ≤ n · (2^(1/n) − 1)

| n | 1 | 2 | 3 | 5 | muchas |
|---|---|---|---|---|---|
| cota | 1,000 | 0,828 | 0,780 | 0,743 | → 0,693 (ln 2) |

Dos puntos que se malinterpretan:
- Es una condición **suficiente**: si U está bajo la cota, hay garantía. No es **necesaria**: si U la supera, el conjunto *puede* cumplir igual.
- Vale para un procesador, RM, tareas independientes, D = T y sin costo del propio núcleo.

## 4. Análisis de tiempo de respuesta (RTA)

La cota es pesimista. El RTA calcula el **peor tiempo de respuesta** R de cada tarea: cuánto pasa desde que se libera hasta que termina, contando que las de mayor prioridad la interrumpen. Se resuelve por iteración:

R = C + (suma sobre las de mayor prioridad j) de  ⌈R / Tⱼ⌉ · Cⱼ

Se empieza con R = C y se repite hasta que R no cambie. La tarea es planificable si **R ≤ D**. Si se agrega un tiempo B de bloqueo por recursos compartidos, se suma a C.

### Ejemplo (tareas tA, tB, tC con C/T = 1/4, 2/6, 3/12)

- U = 0,25 + 0,333 + 0,25 = **0,833**, y la cota para n = 3 es **0,780**: la cota no garantiza nada.
- tA (la de mayor prioridad): R = 1 ≤ 4. Cumple.
- tB: R = 2 + ⌈R/4⌉·1 → 3. Cumple (3 ≤ 6).
- tC: empezamos en 3 → 3+1+2 = 6 → 3+2+2 = 7 → 3+2+4 = 9 → 3+3+4 = 10 → 10. R = **10 ≤ 12**. Cumple.

El conjunto es planificable aunque U supere la cota: eso muestra que la cota es suficiente pero no necesaria. `python scripts/rta.py scripts/ejemplo_clasico.csv` reproduce estos números; con `--barrido` se ve que el primer plazo se incumple al subir la carga un 25 %.

## 5. ¿Por qué FreeRTOS usa prioridades fijas? (para que lo investigues)

Ideas para buscar en las fuentes y confirmar, no para copiar: son sencillas de implementar y de bajo costo; el comportamiento es predecible y se puede analizar con las fórmulas de arriba; al sobrecargarse, fallan primero las de menor prioridad y las importantes se mantienen (con prioridades dinámicas como EDF la degradación puede ser más difícil de predecir); y el diseñador controla qué es importante. El costo: la utilización alcanzable con RM es menor que con EDF.

## 6. Tres trampas del ESP32 (por eso están en `01-diseno.md` §0)

1. **Dos núcleos.** La teoría supone un procesador. Hay que fijar las tareas a un núcleo, o usar un chip de un solo núcleo.
2. **Tick de 10 ms por defecto.** Con plazos cortos, la resolución es insuficiente.
3. **Igual prioridad = turnos.** FreeRTOS reparte el tiempo en rodajas entre tareas de igual prioridad; el análisis supone prioridades distintas.

## 7. Conexión con automatización, IA y tu tesis

- Un controlador de semáforo es un conjunto de tareas periódicas con plazos duros (cambios de fase) y otras tareas más lentas (comunicación). El análisis RTA es el que permite afirmar que el cambio de fase nunca se retrasa por culpa del resto.
- En SynchroCity la cadena cámara → detección → fusión → decisión tiene que caber en un presupuesto de tiempo. La idea de calcular un peor caso de respuesta y compararlo con un plazo se transfiere, aunque allí el procesador es una Jetson con Linux y no un ESP32 con FreeRTOS.
- Cuando un controlador sale de aprendizaje por refuerzo o de código generado, habría que demostrar también su tiempo de respuesta en el peor caso, no solo su desempeño medio.

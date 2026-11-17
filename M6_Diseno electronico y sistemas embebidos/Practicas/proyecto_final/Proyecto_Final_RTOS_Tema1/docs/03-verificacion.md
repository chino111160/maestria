# 03 — Verificación del firmware y de la medición

El enunciado recomienda verificar primero el comportamiento en Wokwi y luego buscar palabras clave. En este tema hay que verificar dos cosas distintas: que el **firmware** hace lo que dice la especificación y que la **medición** mide lo que crees medir.

## Puntos finos que la IA suele pasar por alto (verifica cada uno en el código generado)

1. **Núcleo y prioridades.** ¿Las tres tareas están fijadas al mismo núcleo (o el sistema es de un solo núcleo)? ¿Las prioridades son únicas y siguen Rate Monotonic? En FreeRTOS un número mayor significa mayor prioridad: es fácil que se invierta.
2. **Cómo se consume C.** Si la IA «gasta» el cómputo esperando hasta que pase cierto tiempo de reloj, el tiempo en que la tarea fue interrumpida por otra cuenta como cómputo propio, y el C efectivo sale menor que el pedido. Para fijar C hay que contar solo el tiempo en que la tarea realmente corre (por ejemplo, con un bucle calibrado). Comprueba midiendo cada tarea **sola**, sin las otras.
3. **Periodo sin deriva.** La liberación periódica correcta usa un retardo hasta un instante absoluto (`vTaskDelayUntil`); con un retardo relativo (`vTaskDelay`) el periodo real se alarga en lo que tarde la tarea.
4. **Resolución del tick.** Con tick de 100 Hz, un plazo de 20 ms solo se resuelve en pasos de 10 ms. Revisa `sdkconfig`.
5. **La medición no debe perturbar el sistema.** Imprimir por UART dentro de una tarea tarda y puede bloquearla. Lo correcto es guardar las marcas de tiempo en memoria y volcarlas después o desde la tarea de menor prioridad.
6. **Instante de liberación.** R se mide desde el instante en que la tarea **debía** iniciar, no desde cuando por fin ejecutó. Si la IA toma el inicio al arrancar la ejecución, R sale subestimado.
7. **Detección de incumplimiento.** Debe comparar R con D y dejar constancia; comprueba que lo haga también cuando la tarea acaba tarde, no solo cuando no acaba.
8. **Potenciómetro.** Lectura analógica sin ruido excesivo; el mapeo a la carga debe ser el de tu diseño, no uno inventado.

## Capas

| # | Capa | Herramienta | Estado |
|---|---|---|---|
| 1 | Compilación sin advertencias | `idf.py build` | ☐ |
| 2 | Lectura línea a línea (puntos 1 a 8) | tú | ☐ |
| 3 | Calibración de C por tarea, sola | log de Wokwi | ☐ |
| 4 | Corrida por niveles de carga | `wokwi-cli` + `tests/escenario.test.yaml` | ☐ |
| 5 | Comparación con la predicción de `rta.py` | tabla de abajo | ☐ |
| 6 | Depuración si algo no cuadra | GDB sobre Wokwi (puerto 3333) | ☐ |

Notas por comprobar antes de prometer nada en el informe:
- ¿Los tiempos de Wokwi son reproducibles? Corre la misma configuración dos veces y compara. Si varían, dilo en la discusión.
- Los nombres exactos del control del potenciómetro en los escenarios de Wokwi no los verifiqué en la documentación; revisa la página de la parte en docs.wokwi.com antes de escribir el escenario.

## Catálogo de defectos del firmware generado

| ID | Defecto | Dónde | Hipótesis previa (`01` §5) | Cómo se detectó | Corrección | Justificación |
|---|---|---|---|---|---|---|
| D1 | TODO | | | | | |

## Tabla de resultados (se llena con la simulación)

| Nivel de carga | U | R predicho (rta.py) | R medido | ¿Incumple medido? | ¿Coincide con la predicción? | Archivo de evidencia |
|---|---|---|---|---|---|---|
| TODO | | | | | | docs/evidencia/… |

Guardar en `docs/evidencia/` los logs seriales (`--serial-log-file`). Cada cifra del informe debe rastrearse a un archivo de esa carpeta.

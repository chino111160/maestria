# 02 — Especificación que se entrega a la IA

> Rúbrica de uso crítico de la IA (10 %): «errores de la IA detectados, corregidos y justificados». Cuanto más precisa la especificación, más claro será qué error es de la IA y cuál de tu especificación.

## Contexto fijo (se pega siempre al inicio del prompt)

- Lenguaje: C, ESP-IDF v5.x, FreeRTOS. Sin APIs de Arduino.
- Circuito: contenido de `hardware/diagram.json`.
- Compilación: `idf.py build`; salida por UART0 a 115200.
- Estilo: comentarios que expliquen cada decisión de planificación.

## Requisitos (numerados, verificables)

| ID | Requisito | Cómo se verifica |
|---|---|---|
| R1 | Tres tareas periódicas con los (C, T, D, prioridad) de `01-diseno.md` §2 | revisión + log |
| R2 | Todas las tareas en un solo núcleo: `CONFIG_FREERTOS_UNICORE=y` (decisión 0.2) | revisión + `sdkconfig` |
| R3 | Tick de 1 ms: `CONFIG_FREERTOS_HZ=1000` (decisión 0.3) | `sdkconfig` |
| R4 | Liberación con `vTaskDelayUntil`, sin deriva | revisión del código |
| R5 | C se consume con un bucle de iteraciones calibrado al arrancar, no con reloj de pared (decisión 0.4) | calibración medida |
| R6 | tSensor lee GPIO34 (ADC1_CH6) y fija factor = 0,5 + 1,5·pos para escalar el C de las tres tareas | log |
| R7 | Por tarea: R máximo, instancias e incumplimientos cada 1 s, impresos solo desde tLog (prioridad más baja) | log |

## Restricciones explícitas

- Prohibido imprimir dentro de las tareas de tiempo crítico.
- Prioridades únicas: tSensor 4, tControl 3, tReporte 2, tLog 1.
- Pila de 3072 B por tarea; sin memoria dinámica en ejecución tras el arranque.
- R se mide desde la liberación teórica `t0 + k·T`, no desde el inicio de la ejecución.

## Salida pedida

- Un `main.c` comentado. Pedir que liste sus supuestos al final.

## Versiones

| Versión | Fecha | Cambio y motivo |
|---|---|---|
| v1 | 2026-11-07 | primera (borrador asistido por IA; ver `main/main.c`) |

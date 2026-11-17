# 02 — Especificación que se entrega a la IA

> Rúbrica de uso crítico de la IA (10 %): «errores de la IA detectados, corregidos y justificados». La especificación determina la calidad del código; cuanto más precisa, más claro será cuál error es de la IA y cuál de la especificación.

## Contexto fijo (se pega siempre al inicio del prompt)

- Lenguaje: C, ESP-IDF v5.x, FreeRTOS. Sin APIs de Arduino.
- Placa y circuito: ver `hardware/diagram.json` (pegar el contenido).
- Compilación: `idf.py build`; salida por UART0 a 115200.
- TODO: estilo de código exigido (comentarios, nombres, MISRA C a qué nivel).

## Requisitos

Numerados, uno por línea, cada uno verificable. Formato sugerido:

| ID | Requisito | Cómo se verifica |
|---|---|---|
| R1 | TODO (copiar de `01-diseno.md` §2 y §3) | log / análisis estático / escenario |

## Restricciones explícitas

- TODO: p. ej., tamaño de pila por tarea, prohibición de `malloc` en tiempo de ejecución, API de interrupciones permitida. Cada restricción que se omita es un defecto que la IA puede cometer legítimamente.

## Formato de salida pedido a la IA

- Un solo `main.c` comentado, o los archivos que se indiquen.
- TODO: pedir que liste sus supuestos al final.

## Versiones de la especificación

| Versión | Fecha | Cambio y motivo |
|---|---|---|
| v1 | TODO | primera |

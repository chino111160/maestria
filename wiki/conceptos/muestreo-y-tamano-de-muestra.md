---
tipo: concepto
modulo: [M1]
tags: [muestreo, poblacion, tamano-de-muestra]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Población y muestreo

**Población**: conjunto de elementos/actores sobre los que se aplican los procedimientos de estudio. Como suele ser inaccesible en su totalidad, se trabaja con una **muestra** (subconjunto extrapolable) — el proceso de extrapolar de la muestra a la población se llama **inferencia**.

## Proceso de selección de una muestra (3 pasos)

1. **Definir sobre qué elementos se recolectarán los datos** — la unidad de análisis debe ser coherente con la pregunta de investigación. Ejemplo de error común: para "¿el acceso al medio inalámbrico incrementa el gasto de energía en los nodos?", la unidad de análisis **errónea** sería "cantidad de paquetes transmitidos por nodo"; la **correcta** es "porcentaje de energía residual en los nodos posterior a la transmisión".
2. **Delimitar la población** — evitar: desestimar casos que deberían estar, incluir casos que no forman parte de la población, seleccionar casos inelegibles.
3. **Seleccionar la muestra** — probabilística o no probabilística; el procedimiento no es mecánico, depende de decisiones del investigador.

## Muestra probabilística

Requiere: (a) calcular el tamaño representativo, (b) seleccionar elementos con igual probabilidad de ser elegidos (tómbola, números aleatorios).

**Fórmula (desviación estándar de la población desconocida)**:
```
n = N·Z²·p·q / [d²·(N-1) + Z²·p·q]
```
`N`=tamaño población, `Z`=constante según nivel de confianza (1.28→80%, 1.65→90%, 1.96→95%), `p`=proporción con la característica, `q`=1-p, `d`=error.

**Tipos**: simple (tómbola/números aleatorios), **estratificada** (población dividida en segmentos, útil para comparar resultados entre segmentos — género, tecnología, etc.), **por racimos/clusters** (cuando hay limitaciones de tamaño; la muestra está "encapsulada" en un escenario — ej. adolescentes→colegios, obreros→fábricas).

## Muestra no probabilística

Selecciona casos por uno o varios propósitos específicos; no pretende representatividad estadística.

## Tamaños óptimos de referencia

| Tipo de estudio | Tamaño recomendado |
|---|---|
| Económico/Médico (nacional) | 1000+ |
| Análisis de correlación | 64 por hipótesis |
| Análisis comparativo | 30 por grupo |

Con 100+ elementos, la muestra tiende a distribución normal (Teorema del Límite Central) — útil para estadística inferencial.

## Fuentes

- [`M1 Sistemas de Investigacion/C4_Tipos y Enfoques de Investigación.pdf`](<../../M1 Sistemas de Investigacion/C4_Tipos y Enfoques de Investigación.pdf>) (sesión 7)

## Ver también

[[enfoques-de-investigacion-y-recoleccion-de-datos]], [[estadistica-descriptiva-e-inferencial]]

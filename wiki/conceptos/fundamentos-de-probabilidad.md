---
tipo: concepto
modulo: [M2]
tags: [probabilidad, teorema-de-bayes, variables-aleatorias]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-12-03
fuentes: 1
estado: activo
---

# Fundamentos de probabilidad

Primera clase de M2 (profesor [[luis-ismael-minchala]], mismo profesor de M7), deck extenso (`01_Intro.pdf`) que construye la teoría de probabilidad desde cero hasta las distribuciones básicas. Dado el volumen (1775 páginas con overlays, ~237 slides únicos), se sintetiza la estructura y los resultados clave en vez de transcribir cada ejemplo/quiz.

## Teoría de conjuntos → probabilidad

Notación básica de conjuntos, operaciones (unión/intersección/complemento vía diagramas de Venn), identidades, conjuntos disjuntos y particiones → de ahí se derivan los axiomas de probabilidad.

## Modelos probabilísticos (axiomas de Kolmogorov)

Espacio muestral y eventos, leyes de probabilidad, axiomas de Kolmogorov, unión de dos eventos. Modelos discretos vs. continuos, con ejemplos resueltos.

## Independencia y probabilidad condicional

- **Eventos independientes**: regla del producto `P(A∩B)=P(A)P(B)`.
- **El problema del cumpleaños**: probabilidad de que todos tengan cumpleaños distintos vs. de que al menos dos coincidan.
- **Probabilidad condicional**: `P(A|B) = P(A∩B)/P(B)`, regla general del producto, interpretación geométrica, ejemplos discretos y continuos.
- **El problema de Monty Hall**: ejemplo clásico de por qué la intuición falla con probabilidad condicional.
- **Modelo de probabilidad secuencial** (diagramas de árbol): extracción de cartas.

## Teorema de Bayes

```
P(A|B) = P(B|A)·P(A) / P(B)
```

Motivación, intuición, fórmula, y — clave para el proyecto aplicado del módulo — un **ejemplo de detección de spam** trabajado directamente en la clase (prior/posterior, "¿cuál es la probabilidad de que un correo sea spam dado que contiene ciertas palabras?"). De ahí: **Naive Bayes** (asumir independencia condicional entre features para simplificar el cálculo con 2+ eventos), ley de probabilidad total, derivación formal de Bayes, y un ejemplo de diagnóstico de fallas (*fault diagnosis*) con insight de ingeniería.

Este es el puente directo hacia el [[proyecto-clasificador-spam-naive-bayes|proyecto de clasificación de spam]] del módulo.

## Técnicas de conteo

Principio fundamental de conteo, permutaciones, k-permutaciones, combinaciones (permutaciones vs. combinaciones), particiones de un conjunto — base para calcular probabilidades en espacios muestrales finitos grandes.

## De eventos a variables aleatorias

Por qué se necesitan variables aleatorias (ejemplo: lanzar una moneda 500 veces), variables aleatorias discretas vs. continuas vs. deterministas.

## Distribuciones discretas

- **Distribución binomial**: `P(X=k) = C(n,k)·pᵏ·(1-p)ⁿ⁻ᵏ`, coeficiente binomial, monedas justas vs. sesgadas (ejemplo: un dado es "una moneda sesgada" con 6 caras).
- **Distribución de Bernoulli**: caso especial `n=1`.

## Distribuciones continuas

- **Función de densidad de probabilidad (PDF)** y **función de distribución acumulada (CDF)** — definiciones formales, relación entre ambas.
- **Distribución uniforme**: motivación, modelo, PDF, CDF.
- **Distribución normal**: de la binomial con `n` grande a la forma de campana; notación, estandarización, cómputo de probabilidades, aplicaciones.
- **Distribución Chi-cuadrado**: motivación y definición.
- **Muestreo de una distribución**, incluyendo muestreo de una normal.

## Fuentes

- [`M2_Procesos Estocasticos/e-mails/01_Intro.pdf`](<../../M2_Procesos Estocasticos/e-mails/01_Intro.pdf>)

## Ver también

[[estadistica-descriptiva-y-momentos]], [[proyecto-clasificador-spam-naive-bayes]], [[luis-ismael-minchala]], [[metodo-de-maxima-verosimilitud]] (M1), [[fusion-bayesiana-de-datos]] (Bayes con gaussianas: la base del OE3 de la tesis), [[tarea-1-procesos-estocasticos]] (ejercicios resueltos y verificados: Bayes, binomial, TLC frente a grandes desviaciones, proceso de Bernoulli)

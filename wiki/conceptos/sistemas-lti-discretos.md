---
tipo: concepto
modulo: [M7]
tags: [lti, convolucion, senales-discretas, ecuaciones-en-diferencias]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Sistemas lineales e invariantes en el tiempo (LTI) discretos

Base matemática de tiempo discreto sobre la que se apoya toda [[identificacion-de-sistemas]]: cómo se describen señales y sistemas discretos antes de ajustarles un modelo.

## Secuencias básicas

- **Impulso unitario** `δ[n]`: 1 en `n=0`, 0 en el resto. Cualquier secuencia se puede expresar como suma de impulsos desplazados y escalados: `x[n] = Σ x[k]·δ[n-k]`.
- **Escalón unitario** `u[n]`: 1 para `n≥0`. `u[n] = Σ_{k≤n} δ[k]`.
- **Exponencial real** `x[n]=Aαⁿ`, **sinusoide** `x[n]=A·cos(ω₀n+φ)`.
- A diferencia del caso continuo, una sinusoide discreta con frecuencia `(ω₀+2πr)` es **indistinguible** de una con frecuencia `ω₀` — y aumentar la frecuencia no necesariamente reduce el periodo (aliasing conceptual incluso antes de muestrear).

## Propiedades de un sistema discreto `T{·}`

- **Sin memoria**: `y[n]` depende solo de `x[n]` (mismo instante).
- **Lineal**: cumple superposición — `T{a·x1[n]+b·x2[n]} = a·T{x1[n]}+b·T{x2[n]}`.
- **Invariante en el tiempo**: un corrimiento en la entrada produce el mismo corrimiento en la salida.
- **Causal**: `y[n]` para `n=n0` depende solo de `x[n]` para `n≤n0` (no es anticipativo).
- **Estable (BIBO)**: toda entrada acotada produce una salida acotada.

Un sistema es **LTI** si es lineal e invariante en el tiempo — la clase de sistemas para la que aplica toda la teoría de [[identificacion-de-sistemas]].

## Convolución

Para un sistema LTI con respuesta al impulso `h[n]`:

```
y[n] = Σ_{k=-∞}^{∞} x[k]·h[n-k] = x[n] * h[n]
```

La respuesta al impulso `h[n]` **caracteriza completamente** un sistema LTI. Propiedades: conmutativa (`x*h = h*x`), distributiva sobre la suma, cascada de dos LTI = convolución de sus `h`, paralelo de dos LTI = suma de sus `h`.

**Criterio de estabilidad**: un sistema LTI es estable si y solo si `h[n]` es absolutamente sumable (`Σ|h[k]| < ∞`). Los sistemas FIR (respuesta finita al impulso) son siempre estables; los IIR (respuesta infinita) hay que analizarlos caso a caso — esto conecta directo con por qué en [[identificacion-de-sistemas]] un modelo FIR es la opción "segura" cuando no se conoce la estabilidad del proceso real.

## Ecuaciones en diferencias lineales de coeficientes constantes (LCCDE)

Subclase importante de sistemas LTI:

```
Σ_{k=0}^{N} a_k·y[n-k] = Σ_{m=0}^{M} b_m·x[n-m]
```

Esta es exactamente la forma que toman los modelos ARX/ARMAX/etc. de [[modelos-lineales-de-series-temporales]] — la teoría de LCCDE es la contraparte determinística (sin ruido) de esos modelos estocásticos.

## Fuentes

- [`M7_Modelado e identificacion/02_LTI_systems.pdf`](<../../M7_Modelado e identificacion/02_LTI_systems.pdf>) (slides 1–37)

## Ver también

[[identificacion-de-sistemas]], [[respuesta-en-frecuencia-y-transformada-fourier]], [[modelos-lineales-de-series-temporales]], [[practica-choi2-lti-dsp]] (`convex.m`, animación de la convolución)

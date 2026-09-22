---
tipo: concepto
modulo: [M7]
tags: [sesgo, covarianza, diseno-experimental]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 2
estado: activo
---

# Calidad del modelo y diseño experimental

Analiza qué tan buena es la estimación `θ̂_N` de [[metodo-minimos-cuadrados]] y cómo diseñar el experimento (la señal de entrada `u`) para mejorarla.

## Insesgadez (unbiasedness)

Si los datos reales se generan como `y(t) = φ(t)ᵀθ₀ + e(t)` con `e(t)` ruido, entonces:

```
θ̂_N = θ₀ + R(N)⁻¹ Σ φ(t)e(t),   con R(N) = Σ φ(t)φ(t)ᵀ
```

Si `E{e(t)} = 0`, el error de estimación `θ̃_N = θ̂_N - θ₀` tiene esperanza cero → **el estimador LS es insesgado**.

## Matriz de covarianza del error de parámetros

Asumiendo ruido blanco (`E[e(t)e(s)] = λ·δ(t-s)`):

```
P_N = E{θ̃_N θ̃_Nᵀ} = λ · R(N)⁻¹
```

Definiendo `R̄ = lim_{N→∞} (1/N)·R(N)` (matriz de covarianza normalizada de la entrada), si `R̄` no es singular:

```
P_N ≈ (λ/N) · R̄⁻¹
```

- La covarianza decae como `1/N` (más datos → mejor estimación).
- Es proporcional a la relación ruido/señal: proporcional a la varianza del ruido `λ`, inversamente proporcional a la potencia de la entrada.

## Diseño del experimento

El objetivo al diseñar la señal de entrada `u` es hacer `R̄⁻¹` lo más pequeña posible — es decir, elegir una entrada con suficiente "excitación" (potencia/contenido espectral) para que el sistema revele su dinámica. Ver [[senales-de-excitacion-para-identificacion]] para las señales (PRBS) usadas en la práctica para lograr esto.

## Confirmación numérica (ejemplo de la resistencia)

`03_parametricModeling.pdf` confirma esta ley `1/N` con una simulación Monte Carlo real — ver el detalle en [[metodo-minimos-cuadrados]] (sección "Ejemplo: estimación de una resistencia"): 100,000 corridas para `N={10,100,1000,10000}` muestran `std(R̂)` decayendo por un factor `√10` en cada década de `N`, tal como predice `P_N ≈ (λ/N)·R̄⁻¹`.

## Fuentes

- [`M7_Modelado e identificacion/01_Intro.pdf`](<../../M7_Modelado e identificacion/01_Intro.pdf>) (slides 24–27)
- [`M7_Modelado e identificacion/03_parametricModeling.pdf`](<../../M7_Modelado e identificacion/03_parametricModeling.pdf>) (slides 10–15, ejemplo de la resistencia)

## Ver también

[[metodo-minimos-cuadrados]], [[identificacion-de-sistemas]], [[senales-de-excitacion-para-identificacion]]

---
tipo: concepto
modulo: [M7, M2]
tags: [procesos-estocasticos, ruido-blanco, series-temporales]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Procesos estocásticos y ruido blanco (base para modelos de series temporales)

Ningún fenómeno es totalmente determinístico. Un **modelo probabilístico/estocástico** permite calcular la probabilidad de que un valor futuro esté dentro de ciertos límites. Una **serie temporal** `[y1,...,yN]` es una muestra de una población infinita generada por un proceso estocástico; sus observaciones adyacentes típicamente son dependientes entre sí.

## Operadores básicos

- **Corrimiento hacia atrás** `B`: `B·zₜ = zₜ₋₁`, por lo tanto `Bᵐ·zₜ = zₜ₋ₘ`.
- **Corrimiento hacia adelante** `F = B⁻¹`: `F·zₜ = zₜ₊₁`.
- **Diferencia hacia atrás** `∇`: `∇zₜ = zₜ - zₜ₋₁ = (1-B)zₜ`.
- Transformada `z` (equivalente continuo de Laplace para sistemas discretos).

## Modelo de filtro lineal

Una serie observable `zₜ`, aunque sus valores sucesivos sean muy dependientes entre sí, puede modelarse como generada por una secuencia de "shocks" independientes `aₜ ~ N(0,σ²a)` (proceso de **ruido blanco**) transformados por un **filtro lineal** `ψ(B)`:

```
zₜ = μ + aₜ + ψ1·aₜ₋₁ + ψ2·aₜ₋₂ + ... = μ + ψ(B)·aₜ,   ψ(B) = 1 + ψ1B + ψ2B² + ...
```

El filtro es **estable** si `Σ|ψⱼ| < ∞` (absolutamente sumable).

Esta es la base generativa de la que se derivan AR, MA, ARMA y el resto de la [[modelos-lineales-de-series-temporales|familia de modelos lineales]].

## Ejemplo aplicado

Serie temporal de potencia de salida de una granja solar (24h) — ver [[luis-ismael-minchala]] (paper CoDIT 2023 sobre predicción de potencia fotovoltaica).

## Fuentes

- [`M7_Modelado e identificacion/01_Intro.pdf`](<../../M7_Modelado e identificacion/01_Intro.pdf>) (slides 28–31)

## Ver también

[[modelos-lineales-de-series-temporales]], [m2-procesos-estocasticos](../modulos/m2-procesos-estocasticos.md) — este módulo debería dar la base de probabilidad formal que aquí se usa aplicada a identificación

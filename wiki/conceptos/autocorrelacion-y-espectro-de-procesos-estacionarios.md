---
tipo: concepto
modulo: [M7, M2]
tags: [estacionariedad, autocorrelacion, periodograma]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Autocorrelación y espectro de procesos estacionarios

Herramientas para caracterizar una serie temporal como realización de un [[procesos-estocasticos-y-ruido-blanco|proceso estocástico]] — paso previo indispensable antes de ajustar un modelo de la [[modelos-lineales-de-series-temporales|familia AR/MA/ARMA]].

## Estacionariedad estricta

Un proceso es **estrictamente estacionario** si sus propiedades no cambian con un corrimiento del origen temporal: la distribución conjunta de cualquier conjunto de observaciones es la misma sin importar cuándo se tomen (con tal de mantener los mismos intervalos relativos).

## Media, varianza, autocovarianza, autocorrelación

- Media `μ = E[z_t]`, varianza `σ²_z = E[(z_t-μ)²]` — estimadas por la media y varianza muestral.
- **Autocovarianza** en el rezago (lag) `k`: `γ_k = Cov[z_t, z_{t+k}] = E[(z_t-μ)(z_{t+k}-μ)]` (constante para todo `t` bajo estacionariedad).
- **Autocorrelación** en el rezago `k`: `ρ_k = γ_k/γ_0` (con `ρ_0=1`).
- **Matriz de autocovarianza/autocorrelación**: simétrica, con elementos constantes en cada diagonal (matriz de Toeplitz).
- **Estimador**: `r_k = c_k/c_0`, con `c_k = (1/N)·Σ_{t=1}^{N-k}(z_t-z̄)(z_{t+k}-z̄)`.

En MATLAB/R: `acf()` (R) grafica la función de autocorrelación muestral — primer diagnóstico visual para saber si una serie está autocorrelacionada y qué orden de modelo AR/MA podría ser razonable.

## Periodograma

Alternativa de análisis: asumir que la serie es una suma de senos/cosenos de distintas frecuencias (Schuster, 1898). Se ajusta por mínimos cuadrados un modelo de Fourier `z_t = a0 + Σ(α_i·cos(2πf_i t) + β_i·sin(2πf_i t)) + e_t` con `f_i = i/N` (armónicos de la frecuencia fundamental). La **intensidad** en cada frecuencia es `I(f_i) = (N/2)(α_i² + β_i²)`. Ejemplo trabajado en clase: temperaturas mensuales de Inglaterra central (1964) — el periodograma revela un pico dominante en `f=1/12` (ciclo anual), consistente con lo que muestra la ACF.

## Conexión con diseño experimental

Este es el aparato formal detrás de la sección de [[calidad-del-modelo-y-diseno-experimental]] — la potencia espectral de la señal de entrada (vista aquí vía periodograma/ACF) es justamente lo que determina qué tan chica se puede hacer la covarianza del error de parámetros `R̄⁻¹`.

## Fuentes

- [`M7_Modelado e identificacion/02_LTI_systems.pdf`](<../../M7_Modelado e identificacion/02_LTI_systems.pdf>) (slides 78–95)

## Ver también

[[procesos-estocasticos-y-ruido-blanco]], [[modelos-lineales-de-series-temporales]], [[calidad-del-modelo-y-diseno-experimental]], [[practica-choi2-lti-dsp]] (`periodogram_ex1.m`, `exAnalysis.m`), [m2-procesos-estocasticos](../modulos/m2-procesos-estocasticos.md)

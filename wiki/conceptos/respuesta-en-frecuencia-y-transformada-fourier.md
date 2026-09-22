---
tipo: concepto
modulo: [M7]
tags: [transformada-de-fourier, respuesta-en-frecuencia, filtros]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Respuesta en frecuencia y transformada de Fourier (tiempo discreto)

Análisis de [[sistemas-lti-discretos]] en el dominio de la frecuencia — necesario para interpretar qué hace un modelo identificado (¿es pasa-bajos? ¿introduce retardo de fase?) más allá del ajuste numérico.

## Respuesta en frecuencia como eigenfunción

Las exponenciales complejas son **eigenfunciones** de los sistemas LTI: si la entrada es `x[n]=e^{jωn}`, la salida es `y[n] = H(e^{jω})·e^{jωn}`, donde:

```
H(e^{jω}) = Σ_{k=-∞}^{∞} h[k]·e^{-jωk}
```

es el **eigenvalor** — la respuesta en frecuencia del sistema (`|H|` = magnitud/ganancia, `∠H` = fase). A diferencia del caso continuo, `H(e^{jω})` es **siempre periódica con periodo 2π** (frecuencias "bajas" cerca de múltiplos pares de π, "altas" cerca de impares).

## Filtros ideales

Pasa-bajos, pasa-altos, rechaza-banda: ganancia 1 en la banda de paso, 0 fuera. Ejemplo trabajado: la **media móvil es un filtro pasa-bajos** — al estar construida solo de retardos y sumas, nunca puede amplificar ninguna frecuencia, solo atenuar las altas. Su forma cerrada usa la fórmula `sin(x)/sin(x)` (tipo Dirichlet).

> Nota de la clase: siempre que se derive una respuesta en frecuencia en forma cerrada a mano, conviene verificarla numéricamente con `freqz` (o con `ar`, `n4sid`, `compare` en el caso de los métodos de identificación paramétrica vistos más adelante en el curso) antes de confiar en ella — puente explícito entre esta teoría DSP y la validación de modelos de [[identificacion-de-sistemas]].

## Transformada de Fourier de tiempo discreto (DTFT)

```
X(e^{jω}) = Σ_{n=-∞}^{∞} x[n]·e^{-jωn}         (análisis)
x[n] = (1/2π)·∫_{-π}^{π} X(e^{jω})·e^{jωn}dω    (síntesis)
```

- **Condición suficiente de convergencia**: secuencia absolutamente sumable (`Σ|x[n]|<∞`) → todo sistema estable/FIR tiene DTFT bien definida.
- Secuencias no absolutamente sumables pero **sumables al cuadrado** (energía finita) también tienen DTFT, con convergencia en sentido de media cuadrática (ej.: el filtro pasa-bajos ideal, cuya `h[n]=sin(ωc·n)/(πn)` es no causal y no absolutamente sumable).
- Secuencias periódicas (ej. `x[n]=e^{jω0n}`) se representan con **trenes de impulsos** en frecuencia (extensión de Lighthill).

## Simetrías (para secuencias reales)

Si `x[n]` es real: `X(e^{jω}) = X*(e^{-jω})` → magnitud par, fase impar, parte real par, parte imaginaria impar. Toda secuencia se descompone en parte par (`xe`) + parte impar (`xo`).

## Teoremas útiles

Linealidad, corrimiento en el tiempo (`x[n-nd] ↔ e^{-jωnd}X(e^{jω})`), modulación, reversión temporal, diferenciación en frecuencia, **convolución en tiempo ↔ producto en frecuencia** (`x*h ↔ X·H` — la razón por la que el análisis en frecuencia simplifica el análisis de sistemas), producto en tiempo ↔ convolución en frecuencia, y el **teorema de Parseval** (conservación de energía entre dominios).

## Fuentes

- [`M7_Modelado e identificacion/02_LTI_systems.pdf`](<../../M7_Modelado e identificacion/02_LTI_systems.pdf>) (slides 38–77)

## Ver también

[[sistemas-lti-discretos]], [[identificacion-de-sistemas]], [[autocorrelacion-y-espectro-de-procesos-estacionarios]] (la versión estocástica de este análisis espectral), [[practica-choi2-lti-dsp]] (`movavg_v1.m`, `fourieraudio.m`)

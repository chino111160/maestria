---
tipo: concepto
modulo: [M7]
tags: [lti, convolucion, senales-discretas, ecuaciones-en-diferencias]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-22
fuentes: 2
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

## Assignment no. 1 resuelto (2026-09-22)

`Practicas/Assignment no. 1/matlab/assignment1.m` y `julia/assignment1.jl`, ambos probados de punta a punta, con verificación numérica cerrada-vs-directa en cada problema que lo permite (error ~1e-14/1e-15). Resumen de los 9 problemas:

- **P1** (autocorrelación manual, 39 temperaturas de reactor): `r1=0.467` (fuera de la banda `±2/√N=0.320`) → serie autocorrelacionada en el rezago 1; `r2=0.119`, `r3=-0.136`, ambos dentro de banda.
- **P2** (AR(2) simulado `zₜ=-0.35zₜ₋₁+0.20zₜ₋₂+aₜ`): **discrepancia del enunciado** — pide simular N=300 en (a) pero comparar con N=200 en (b) sin haberlo generado antes; se generaron N=70, N=200 y N=300. La ACF con N=70 es visiblemente más ruidosa (banda `±0.234`) que con N=200 (`±0.139`).
- **P3** (propiedades de 2 sistemas): (a) `T(x[n])=g[n]x[n]` — lineal, sin memoria, causal, estable sii `g[n]` acotada, **no** invariante en el tiempo salvo `g[n]` constante. (b) `T(x[n])=x[n]+3u[n+1]` — **no** lineal (viola `T(0)=0`, es afín), **no** invariante en el tiempo, sin memoria, causal, estable.
- **P4** (`h[n]=a⁻ⁿu[-n]`, respuesta al escalón): `s[n]=1/(1-a)` para `n≥0`, `s[n]=a⁻ⁿ/(1-a)` para `n<0` (derivación por suma geométrica; verificado con suma truncada).
- **P5** (LCCDE `y[n]-0.75y[n-1]+0.125y[n-2]=2x[n-1]`, `x[n]=δ[n]`): `y[n]=8(0.5ⁿ-0.25ⁿ)`, `n≥0` (fracciones parciales, raíces `z=0.5,0.25`).
- **P6** (periodicidad): `e^{jπn/6}` → periódica, `N=12`; `e^{j3πn/4}` → periódica, `N=8`.
- **P7** (`H(e^{jω})=(1-e^{-j2ω})/(1+0.5e^{-j4ω})`, `x[n]=sin(πn/4)`): `H(e^{jπ/4})=2+2j`, `|H|=2√2`, fase `π/4` → `y[n]=2√2·sin(πn/4+π/4)`.
- **P8** (ventana rectangular `r[n]`, `0≤n≤M`): `R(e^{jω})` = núcleo de Dirichlet, `e^{-jωM/2}·sin(ω(M+1)/2)/sin(ω/2)`.
- **P9** (ventana coseno-realzada/Hann `w[n]=0.5(1-cos(2πn/M))`): `W(e^{jω})=0.5R(e^{jω})-0.25R(e^{j(ω-2π/M)})-0.25R(e^{j(ω+2π/M)})` (vía Euler + propiedad de desplazamiento en frecuencia).

**Bug real encontrado y corregido** durante la verificación (P9, MATLAB): la función anónima `Rfun = @(w) arrayfun(@(wi) evalR(wi,M9), w9freq)` capturaba `w9freq` del scope exterior en vez de usar su propio argumento `w` — daba una diferencia de 5.0 en vez de ~1e-15 hasta corregirlo a `arrayfun(@(wi) evalR(wi,M9), w)`. Clásico error de captura de variable en funciones anónimas de MATLAB.

## Informe entregable (Word, 2026-09-22)

`Practicas/Assignment no. 1/Informe_Assignment1_LTI.docx` (13 páginas, mismo flujo de generación/verificación visual que el informe de Yule-Walker): portada, introducción, objetivos, marco teórico de 9 subsecciones (señales discretas básicas, autocovarianza/autocorrelación muestral, propiedades de sistemas, convolución y respuesta al impulso, LCCDE, periodicidad, respuesta en frecuencia, DTFT y ventanas espectrales, simulación AR(2)), metodología, resultados de los 9 problemas con las 11 figuras y todas las tablas de esta página, discusión/conclusiones, referencias y anexo.

Corrección de estilo aplicada tras la primera revisión visual: las fórmulas usaban notación tipo LaTeX cruda (`Σ_{k=0}^{N}`, `e^{jω}`) que se veía como código en vez de una fórmula tipeada; se reescribieron con Σ sin límites explícitos (rango descrito en el texto) y exponentes entre paréntesis (`e^(jω)`), mismo criterio ya usado en el informe de Yule-Walker.

### Versión en formato IEEE (mismo día)

`Practicas/Assignment no. 1/Informe_Assignment1_LTI_IEEE.docx` (4 páginas, doble columna) — mismo contenido reestructurado al formato IEEE, con datos de autor completos: **Efraín Adolfo Alvarado Plasencia**, `efrain.alvarado@ucuenca.edu.ec`. Escrito con la notación entre paréntesis desde el inicio (sin el paso de corrección de la versión Word), reutilizando las funciones auxiliares ya depuradas del informe IEEE de Yule-Walker.

### Versión en LaTeX real (2026-09-22)

`Practicas/Assignment no. 1/Informe_Assignment1_LTI.tex` (clase `IEEEtran`, compilado a `Informe_Assignment1_LTI.pdf`, 4 páginas), escrito directamente con matemática LaTeX real (`amsmath`, sin el paso de corrección de notación que hizo falta en la versión Word). Un solo ajuste tras la primera compilación: la ecuación de `W(e^{jω})` (ec. 6) producía un *overfull hbox* por ser muy larga para la columna angosta — se partió en dos líneas con el entorno `multline`. Segunda compilación limpia, sin warnings.

**Misma nota sobre el `.docx` original**: `Informe_Assignment1_LTI.docx` (versión larga no-IEEE) tampoco está ya en la carpeta — apareció `Informe_Assignment1_LTI.odt` en su lugar, mismo patrón que en Yule-Walker (ver esa página) — el usuario abrió y guardó el `.docx` en LibreOffice Writer.

## Fuentes

- [`M7_Modelado e identificacion/02_LTI_systems.pdf`](<../../M7_Modelado e identificacion/02_LTI_systems.pdf>) (slides 1–37)
- [`M7_Modelado e identificacion/Practicas/Assignment no. 1/matlab/assignment1.m`](<../../M7_Modelado e identificacion/Practicas/Assignment no. 1/matlab/assignment1.m>), [`julia/assignment1.jl`](<../../M7_Modelado e identificacion/Practicas/Assignment no. 1/julia/assignment1.jl>)

## Ver también

[[identificacion-de-sistemas]], [[respuesta-en-frecuencia-y-transformada-fourier]], [[modelos-lineales-de-series-temporales]], [[practica-choi2-lti-dsp]] (`convex.m`, animación de la convolución), [[practica-rlc-espacio-de-estados]] (discretización exacta por ZOH contra Euler en un RLC)

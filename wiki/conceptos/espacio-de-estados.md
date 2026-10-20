---
tipo: concepto
modulo: [M7]
tags: [espacio-de-estados, formas-canonicas, control]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Modelado en espacio de estados

Representación alternativa a la función de transferencia / [[modelos-lineales-de-series-temporales|modelos entrada-salida]]: describe un sistema dinámico mediante un vector de **estado** `x(t)` (el conjunto más pequeño de variables cuyo valor en `t0` más la entrada futura determinan todo el comportamiento futuro), no necesariamente medible.

## Ecuaciones de estado y salida

```
ẋ(t) = f(x,u,t)      (ecuación de estado)
y(t) = g(x,u,t)      (ecuación de salida)
```

Linealizando alrededor de un punto de operación (caso invariante en el tiempo):

```
ẋ(t) = A·x(t) + B·u(t)
y(t) = C·x(t) + D·u(t)
```

`A` (matriz de estado), `B` (matriz de entrada), `C` (matriz de salida), `D` (transmisión directa).

## Ejemplo: sistema masa-resorte-amortiguador

`m·ÿ + b·ẏ + k·y = u`, con `x1=y, x2=ẏ`:

```
ẋ1 = x2
ẋ2 = -(k/m)x1 - (b/m)x2 + (1/m)u
y = x1
```

## Función de transferencia matricial desde espacio de estados

Aplicando Laplace con `x(0)=0`:

```
G(s) = C(sI-A)⁻¹B + D
```

**Los eigenvalores de `A` son idénticos a los polos de `G(s)`** — el vínculo clave entre estabilidad en espacio de estados y estabilidad clásica de polos.

## Representación en tiempo discreto

```
x(k+1) = G·x(k) + H·u(k)
y(k) = C·x(k) + D·u(k)
```

Condición de estabilidad: `|λ(G)| < 1` (todos los eigenvalores de `G` dentro del círculo unitario). Transferencia: `G(z) = C(zI-G)⁻¹H + D`.

## Ejemplo resuelto en el vault: circuito RLC

`choi3 simulaciones/rlc_diffEq.m` es **directamente el ejemplo de código de esta clase** (slide 13, función `rlcDiffEq()` con `ode45`), adaptado con parámetros propios (`R=30, L=0.1, Cap=220e-6` en vez de `R=30, L=5, Cap=2000e-6` del original) y una entrada modificada (senoidal conmutada en `t>0.1s`, en vez de escalón constante).

## Formas canónicas (a partir de la función de transferencia en pulsos)

De `Y(z)/U(z) = (b0zⁿ+b1zⁿ⁻¹+...+bn)/(zⁿ+a1zⁿ⁻¹+...+an)` se obtienen representaciones de estado equivalentes:

- **Forma canónica controlable**: matriz `A` tipo compañera, `B=[0,...,0,1]ᵀ`.
- **Forma canónica observable**: transpuesta/dual de la controlable.
- **Forma canónica diagonal**: si los polos son distintos, `A=diag(p1,...,pn)` — cada estado evoluciona de forma desacoplada.
- **Forma canónica de Jordan**: si hay polos repetidos, bloques de Jordan con 1's en la superdiagonal.

## No unicidad de la representación

Para cualquier matriz no singular `P`, el cambio de variables `x=P·x̂` da una representación equivalente con `Â=P⁻¹GP`, `Ĥ=P⁻¹H`, `Ĉ=CP`, `D̂=D` — mismas entradas/salidas, distinto "sistema de coordenadas" interno. Es la base de por qué existen infinitas realizaciones en espacio de estados para la misma función de transferencia.

## Solución de las ecuaciones de estado discretas

```
x(k) = Gᵏx(0) + Σ_{j=0}^{k-1} G^{k-j-1}Hu(j)
y(k) = CGᵏx(0) + Σ_{j=0}^{k-1} CG^{k-j-1}Hu(j) + Du(k)
```

`Φ(k)=Gᵏ` es la **matriz de transición de estados** (matriz fundamental), que satisface `Φ(k+1)=G·Φ(k)`, `Φ(0)=I`. Se puede obtener también vía transformada `z`: `Gᵏ = Z⁻¹[(zI-G)⁻¹z]`.

## Ejemplo resuelto de punta a punta: el RLC

El RLC de la clase se trabajó completo en [[practica-rlc-espacio-de-estados]] (2026-10-20): modelo con `x = [vc; i]`, polos `−100 ± 188.3j` (ζ = 0.469), solución exacta `x(t) = e^(At)x(0) + ∫e^(A(t−τ))Bu dτ` (respuesta libre + forzada), cambio de base `x = P·x'` (conserva autovalores, traza, determinante y salida; la base `(vc, dvc/dt)` da la ecuación de 2.º orden), discretización por retenedor de orden cero `G = e^(AT)`, `H = A⁻¹(G−I)B` (idéntica a `c2d`; Euler `I + AT` pierde la estabilidad desde T ≈ 4.4 ms para este circuito, el ZOH nunca), y función de transferencia `C(sI−A)⁻¹B = (1/LC)/(s² + (R/L)s + 1/LC)`. Reglas útiles: polos discretos `z = e^(λT)` (estable si `|z| < 1`); como mínimo 10–20 muestras por periodo de la oscilación más rápida.

## Fuentes

- [`M7_Modelado e identificacion/04_StateSpace.pdf`](<../../M7_Modelado e identificacion/04_StateSpace.pdf>) (slides 1–27)
- [`choi3 simulaciones/rlc_diffEq.m`](<../../M7_Modelado e identificacion/choi3 simulaciones/rlc_diffEq.m>)

## Ver también

[[controlabilidad-y-observabilidad]], [[identificacion-de-sistemas]], [[sistemas-lti-discretos]], [[practica-rlc-espacio-de-estados]], [[control-por-realimentacion-de-estados]], [[deteccion-de-fallas-basada-en-modelo]]

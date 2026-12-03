---
tipo: concepto
modulo: [M7, M6]
tags: [control, espacio-de-estados, asignacion-de-polos, ackermann, saturacion]
fecha_creacion: 2026-10-20
fecha_actualizacion: 2026-10-20
fuentes: 2
estado: activo
---

# Control por realimentación de estados (asignación de polos)

En lugar de recibir `u` como dato, el controlador la calcula con el estado medido o estimado:

```
u(k) = Nbar·r(k) − K·x(k)        →     x(k+1) = (G − H·K)·x(k) + H·Nbar·r(k)
```

Los polos del lazo cerrado son los autovalores de `G − H·K` (continuo: `A − B·K`) y se pueden colocar donde se quiera **si y solo si** el sistema es controlable, `rank [H GH … Gⁿ⁻¹H] = n` ([[controlabilidad-y-observabilidad]]). Es el mismo trabajo del observador, por dualidad: el observador pone polos en `G − K_e·C` ([[observadores-de-estado]]), el controlador en `G − H·K`, y el principio de separación permite diseñarlos por separado.

## Cómo se calcula K

- **A mano, en continuo, para el RLC.** Con `K = [k₁ k₂]`, `A − B·K` tiene polinomio `s² + ((R+k₂)/L)·s + (1+k₁)/(L·C)`. Igualando a los polos deseados `s² + a₁s + a₀`: `k₂ = L·a₁ − R`, `k₁ = L·C·a₀ − 1`.
- **Discreto, Ackermann:** `K = [0 … 0 1]·[H GH … Gⁿ⁻¹H]⁻¹·φ(G)`, con `φ(z)` el polinomio característico deseado; los polos discretos se obtienen de los continuos con `z = e^(λT)`. En MATLAB, `acker(G, H, polos)` o `place`.
- **Interpretación física (RLC).** `k₂` es una **resistencia virtual** que se suma a `R` (más amortiguamiento) y `k₁` endurece el capacitor (`C_efectiva = C/(1+k₁)`, más frecuencia propia). Con polos en −200 ± 200j: `K = [0.76 20]`, `R_efectiva = 40 Ω`, `C_efectiva = 125 µF`.

## Seguir una referencia: Nbar

Con `u = −K·x` el estado va a cero. `Nbar = 1/(C·(I − G + H·K)⁻¹·H)` (continuo: `1 + k₁` en el RLC) hace que la ganancia en continua de referencia a salida sea 1. Supone un modelo exacto; ante perturbaciones o parámetros que cambian hace falta acción integral.

## Compromiso rapidez–esfuerzo

Polos más rápidos asientan antes pero exigen mucha más `u`. En el RLC con referencia de 10 V:

| Polos | `u(0)` | Asentamiento (2 %) |
|---|---|---|
| −100 ± 100j | 4.4 V | 42 ms |
| −200 ± 200j | 17.4 V | 21 ms |
| −400 ± 400j | 68 V | 10.6 ms |
| −800 ± 800j | 263 V | 5.3 ms |

El sobreimpulso es el mismo (4.3 %, ζ = 0.707). Duplicar la rapidez cuadruplica la tensión inicial. Con un actuador limitado (por ejemplo ±25 V) hay que **verificar `u`**, no solo la salida; la saturación con acción integral produce *wind-up* (ver [[sintonia-pid]], anti-windup).

## Llevar el estado a un punto: trayectoria planificada + corrección

Para pasar de `x(0)` a `x_f` en N pasos hay infinitas secuencias `u`; la de **mínima energía** es `u = Cnᵀ·(Cn·Cnᵀ)⁻¹·(x_f − Gᴺx(0))` con `Cn = [Gᴺ⁻¹H … GH H]`. Es lazo abierto: solo vale si el modelo es exacto. Con un parámetro mal conocido, se agrega una corrección sobre el error de seguimiento, `u = u_ff − K·(x − x_ref)`. En el RLC (llegar a 8 V y 0.1 A en 20 ms con R real = 50 Ω en vez de 20 Ω): el error final es 3.17 sin corrección, 2.19 con polos de corrección en −200 ± 200j y 0.19 con −800 ± 800j, con `|u|` máximo de 15 V.

## Con observador: principio de separación

Si el estado no se mide, el controlador usa el estimado, `u = Nbar·r − K·x̂`. Con `e = x − x̂` y modelo exacto, el sistema aumentado es triangular por bloques: `x(k+1) = (G − HK)·x + HK·e`, `e(k+1) = (G − Ke'C)·e`, así que sus autovalores son la **unión** de los de `G − HK` y `G − Ke'C` y los dos diseños se hacen por separado. Se comprobó numéricamente en el RLC ([[practica-observer-rlc-simscape]]): autovalores del sistema completo `0.5 ± 0.6j` (observador) y `0.8024 ± 0.1627j` (controlador, polos continuos −100 ± 100j con T = 2 ms). Regla práctica: el observador debe ser más rápido que el controlador (`|z|` 0.781 contra 0.819 aquí), pero no tanto como para amplificar el ruido.

Con la planta imperfecta (`R·0.9, L·1.5, C·1.1`) y ruido de 0.05 V, el lazo cerrado con estado estimado bajó el sobreimpulso de `vc` de 29.6 % (lazo abierto) a 12.0 % y el asentamiento de 65.5 a 51.0 ms, con `|u|` máximo de 10.6 V. En el modelo discreto sin ruido, el control con estado estimado dio 11.9 % y con el estado real 13.4 %: la diferencia máxima en `vc` fue de 0.55 V, debida al error inicial del observador. En implementación con Simulink hay que evitar el lazo algebraico: el estado estimado va en un `Unit Delay`, de modo que `u(k)` solo depende de `x̂(k)`.

## Conexión con automatización + IA

Es la base de los controladores de las prácticas de M7 (motor DC, intercambiador de calor, RLC) y de lo que M6 llama lazo digital en un microcontrolador. La versión «óptima» (LQR) y la estimación del estado con [[filtro-de-kalman]] (LQG) son las extensiones naturales; el control por aprendizaje por refuerzo reemplaza `K` por una política aprendida, con la misma estructura estado → acción.

## Fuentes

- [`M7_Modelado e identificacion/04_StateSpace.pdf`](<../../M7_Modelado e identificacion/04_StateSpace.pdf>) y [`06_Observers.pdf`](<../../M7_Modelado e identificacion/06_Observers.pdf>) (marco teórico).
- Lección 7 de [[practica-rlc-espacio-de-estados]]: [`RLC_L7_control_de_estados.m`](<../../M7_Modelado e identificacion/Practicas/RLC/RLC_L7_control_de_estados.m>) y `modeloRLC_control_8_01.m`.

## Ver también

[[pendulo-qube-servo-swingup]]: ejemplo con hardware (péndulo rotatorio Quanser con QUARC a 2 ms), con balanceo u = −K(x_ref − x) y cambio desde el levantamiento por energía.

[[espacio-de-estados]], [[controlabilidad-y-observabilidad]], [[observadores-de-estado]], [[sistemas-lti-discretos]], [[deteccion-de-fallas-basada-en-modelo]]

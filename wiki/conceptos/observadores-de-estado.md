---
tipo: concepto
modulo: [M7]
tags: [observadores, ackermann, pendulo-invertido]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-10-06
fuentes: 1
estado: activo
---

# Observadores de estado

Subsistema que estima las variables de estado que no se pueden medir directamente, a partir de la salida y la entrada medidas — alternativa determinística (sin modelo estocástico de ruido) al [[filtro-de-kalman]]. Solo se puede diseñar si el sistema es **observable** (ver [[controlabilidad-y-observabilidad]]) — condición necesaria y suficiente, demostrada formalmente invirtiendo la ecuación de estado hacia atrás `n` pasos y mostrando que `x(k+1)` es reconstruible solo si la matriz de observabilidad tiene rango `n`.

## Observador de orden completo

```
x̃(k+1) = G·x̃(k) + H·u(k) + Ke·[y(k) - C·x̃(k)]
```

Estructura: una copia del modelo de la planta, corregida con la ganancia `Ke` proporcional al error de predicción de la salida.

## Dinámica del error

Restando la ecuación real de la del observador:

```
e(k+1) = [G - Ke·C]·e(k)
```

El error converge a cero (para cualquier condición inicial) si y solo si `G-KeC` es estable — se puede elegir `Ke` para ubicar los eigenvalores de `G-KeC` donde se quiera (tan rápido como se necesite), exactamente igual que la asignación de polos en control por realimentación de estado, pero aplicada a la estimación.

## Fórmula de Ackermann

```
Ke = α(G)·N⁻¹·Jn
```

con `α(z)=(z-μ1)(z-μ2)...(z-μn)` el polinomio característico deseado para `G-KeC`, `N` la matriz de observabilidad, `Jn=[0,...,0,1]ᵀ`. En MATLAB, `acker(G',C',polos)'` — la transposición explota la **dualidad control↔estimación**: diseñar el observador de `(G,C)` es el mismo problema matemático que diseñar realimentación de estado para `(Gᵀ,Cᵀ)`.

## Ejemplo trabajado: motor DC (posición angular)

Sistema discretizado (`T=0.1s`): `G=[1, 0.0952; 0, 0.9048]`, `H=[0.0048; 0.0952]`, `C=[1,0]`. Con polos deseados de Bessel normalizados para `Ts=1s` (`z=0.6486±j0.1546`): `Ke=[0.6076, 0.9544]`. Con polos *deadbeat* (`z=0,0`, convergencia en tiempo mínimo): `Ke=[1.9049, 8.5994]` — verificado numéricamente con `acker`.

## Actividad de clase (resuelta 2026-10-06)

Diseñar un sistema de control por asignación de polos con observador de estado para un motor DC con `T_s=50ms` y `H·Gp(z) = (26.29z⁻¹+31.58z⁻²)/(1-1.245z⁻¹+0.3448z⁻²)`. Ver [estudio/pendientes.md](../estudio/pendientes.md).

Resolución en `Practicas/Class activity observadores/` (MATLAB y Julia idénticos; informe `Informe_Control_Polos_Observador.tex`/`.pdf`). La planta tiene polos reales 0.829 y 0.416, ganancia estática 579.9 y un **cero en z=−1.20** (fase no mínima discreta: no se cancela, la realimentación de estado solo mueve polos). Realización controlable `G=[0 1; −0.3448 1.245]`, `H=[0;1]`, `C=[31.58 26.29]`, rangos de controlabilidad y observabilidad 2. Ley `u=−K·x̃+N̄·r`. Especificaciones propias: controlador ζ=0.7, ts=0.4 s (polos `0.5293±0.2961j`), observador ζ=0.7, ts=0.15 s (`0.0551±0.2578j`) y variante deadbeat. Ganancias: `K=[0.02308, 0.18637]`, `Ke=[0.01898, 0.02036]ᵀ` (deadbeat `[0.02132, 0.02175]ᵀ`), `N̄=0.005344`; el principio de separación se verifica con los autovalores de `[G−HK, HK; 0, G−KeC]`.

Resultados: con el estado real, sobreimpulso 4.5 % y ts 0.45 s; con observador arrancando con error, sobreimpulso 17.5 % — **no** es el cero de la planta sino el error de estimación inicial (la entrada arranca ~30 % más alta); el error de estimación se anula en 2 pasos (deadbeat) o en ~11 pasos (<1e-7, ζ=0.7). Con ruido de medición (σ=0.02, uniforme con LCG fijo) ambos observadores rinden casi igual: aquí el deadbeat no es notablemente más sensible, porque las ganancias de ambos son del mismo orden. Con ganancia de planta +20 % queda un error de régimen de 7.7 %: el prefiltro estático `N̄` no rechaza error de modelo, hace falta acción integral.

## Caso de estudio: péndulo invertido (cart-pole)

```
ẋ1=x2,  ẋ2 = -(g/L)sin(x1) - (u/L)cos(x1) - kL·x2|x2| - kR·sgn(x2)
ẋ3=x4,  ẋ4=u
```

Linealizado alrededor de un punto de equilibrio (`x_eq=[(2k+1)π,0,0,0]`, péndulo hacia arriba/abajo). Ejemplo clave de **observabilidad condicionada por qué se mide**:

- Midiendo **solo el ángulo** (`C=[1,0,0,0]`): `rank(N)=2` de 4 → **no observable** (no se puede reconstruir la posición/velocidad del carro solo viendo el ángulo).
- Midiendo **ángulo + posición del carro** (`C=[1,0,0,0; 0,0,1,0]`): `rank(N)=4` → **observable**.

Ilustra por qué la selección de sensores (qué variables medir, no solo cuántas) es una decisión de diseño de control, no un detalle de instrumentación — directamente relevante para cualquier sistema de control de automatización con sensores limitados.

## Ejemplo con ruido y planta imperfecta: el RLC en Simscape

En [[practica-observer-rlc-simscape]] (2026-10-21) el observador de orden completo estima la corriente de un RLC desde `vc` medido con ruido (T = 2 ms, `Ke = acker(G', C', [0.5 ± 0.6j]) = [0.5227 0.0350]`). Con una planta con `R·0.9, L·1.5, C·1.1`, la dinámica del error ya no es solo `e(k+1) = (G − Ke'C)·e(k)`: aparecen el desajuste del modelo y el ruido, `e(k+1) = (G − Ke'C)e + (G_p − G)x + (H_p − H)u − Ke'v`, y el error queda acotado en lugar de tender a cero (RMS de 0.112 V en `vc` y 4.5 mA en `i` tras 30 ms, frente a 0.046 V y 3.0 mA con el modelo exacto). Un `Ke` leído mal (`1.5227`) habría dado autovalores `0.03 ± 1.59j`: conviene siempre calcular `eig(G − Ke'C)` antes de simular.

Con el controlador cerrado sobre `x̂` los polos del sistema completo son la unión de los del controlador y los del observador (principio de separación; ver [[control-por-realimentacion-de-estados]]).

## Fuentes

- [`M7_Modelado e identificacion/06_Observers.pdf`](<../../M7_Modelado e identificacion/06_Observers.pdf>)

## Ver también

[[pendulo-qube-servo-swingup]]: el péndulo rotatorio real, donde las velocidades se estiman con un derivador filtrado 50s/(s+50) que un observador podría reemplazar.

[[controlabilidad-y-observabilidad]], [[filtro-de-kalman]], [[espacio-de-estados]], [[practica-observer-rlc-simscape]], [[control-por-realimentacion-de-estados]] (el mismo diseño por Ackermann, aplicado al controlador), [[deteccion-de-fallas-basada-en-modelo]] (el residuo de un observador es el indicador de falla)

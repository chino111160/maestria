---
tipo: concepto
modulo: [M7]
tags: [minimos-cuadrados, estimacion-de-parametros]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-10-06
fuentes: 4
estado: activo
---

# Método de Mínimos Cuadrados (LS)

Técnica de estimación de parámetros de [[identificacion-de-sistemas]]: minimiza el error cuadrático entre la salida medida `y(t)` y la salida predicha `ŷ(t|θ) = φ(t)ᵀθ`.

## Función de costo

```
V_N(θ, Z^N) = (1/N) · Σ_{t=1}^{N} [y(t) - φ(t)ᵀθ]²
```

donde `Z^N = {u(1),y(1),...,u(N),y(N)}` es el conjunto de datos.

## Solución (ecuaciones normales)

Derivando e igualando a cero:

```
θ̂_N = [ Σ φ(t)φ(t)ᵀ ]⁻¹ Σ φ(t)y(t)
```

Es la solución cerrada de mínimos cuadrados — matriz de covarianza de regresores invertida por el vector de correlación cruzada regresor-salida.

## Ejemplo: modelo ARX de primer orden

`y(t) = -a·y(t-1) + b·u(t-1)` con `φ(t) = [-y(t-1), u(t-1)]ᵀ`, `θ = [a, b]ᵀ` → arquetipo de identificación de sistemas con LS.

## Ejemplo: calentador por inmersión (modelado físico → forma LS)

Sistema: voltaje aplicado `v(t)`, temperatura del líquido `r(t)` → temperatura del serpentín `y(t)`. La variación de `y(t)` es proporcional a la potencia eléctrica (∝ `v²(t)`) menos la pérdida de calor al líquido (∝ `y(t)-r(t)`):

```
y(t) = y(t-1) + θ2·v²(t-1) - θ3·[y(t-1) - r(t-1)]
```

que se reordena a la forma `y(t) + θ1·y(t-1) = θ2·v²(t-1) + θ3·r(t-1)` — muestra cómo un modelo físico (caja gris) se lleva a la forma lineal-en-parámetros que requiere LS.

## Formulación completa para un modelo ARX

`03_parametricModeling.pdf` formaliza el caso general aplicado a un modelo ARX (`y_k = a1·y_{k-1}+...+ana·y_{k-na} + b1·u_{k-1-d}+...+bnb·u_{k-nb-d} + e_k`):

```
Y_N = Φ_N·θ_N + e_N
```

con `Y_N` las salidas medidas, `Φ_N` la matriz de regresores (filas `φ_kᵀ`), `θ_N` los parámetros a estimar. Minimizando `J = e_Nᵀe_N` se llega a la misma solución cerrada de mínimos cuadrados:

```
θ̂_N = (Φ_Nᵀ·Φ_N)⁻¹·Φ_Nᵀ·Y_N
```

**Interpretación geométrica**: `θ̂_N` es la proyección de `Y_N` sobre el espacio columna de `Φ_N` — el vector de error `e_N` es ortogonal a ese espacio (es la distancia mínima posible entre el dato real y cualquier combinación lineal que el modelo pueda representar).

## Mínimos cuadrados ponderados (weighted LS)

Si no todos los errores deben pesar igual (p.ej. para dar más peso a datos recientes):

```
J = e_Nᵀ·W_N·e_N,   con w_k = (1-λ)·λ^{N-k},  0<λ<1
θ̂_N = (Φ_Nᵀ·W_N·Φ_N)⁻¹·Φ_Nᵀ·W_N·Y_N
```

Es el puente directo hacia [[minimos-cuadrados-recursivos]] (RLS), que es exactamente esta misma ponderación calculada de forma incremental en vez de recalculando la matriz completa en cada paso.

## Ejemplo: modelo no lineal en la variable, lineal en los parámetros — Actividad no. 2 (resuelta)

`idEx.m` (`choi3 simulaciones/`) prefigura la **Activity no. 2** de `03_parametricModeling.pdf` (slides 26–27), resuelta en detalle en [`Practicas/actividad 2/`](<../../M7_Modelado e identificacion/Practicas/actividad 2/>) (scripts en `matlab/` y `julia/`, informe IEEE en LaTeX `Informe_Actividad2_MinimosCuadrados.tex`/`.pdf`): dado `y0 = tan(u0·0.9·π/2)` con `u0 = linspace(0,1,N=100)` (no lineal en `u0`), se ajusta `ŷ(t) = Σθᵢ·u0(t)ⁱ` (polinomio de grado `n`) — el modelo es no lineal en la entrada `u0` pero **lineal en los parámetros `θ`**, así que sigue resolviéndose con LS ordinario (`θ_N = Φ_N\Y_N` vía QR, con `Φ_N` las potencias de `u0`). Ilustra que la aplicabilidad de LS depende de la linealidad en los parámetros, no en las variables — la misma idea que permite ajustar modelos de caja gris no lineales (ver [[identificacion-de-sistemas]]).

**Resultados** (n resaltados en el enunciado, `2,3,5`, más un barrido `n=1..8`):

| n | ECM |
|---|---|
| 1 | 0.4384 |
| 2 | 0.1314 |
| 3 | 0.03678 |
| 4 | 0.01039 |
| 5 | 0.00290 |
| 6 | 0.00081 |
| 7 | 0.00022 |
| 8 | 0.0000618 |

El ECM decae de forma prácticamente **geométrica** (casi lineal en escala log) al aumentar `n`, sin estancamiento — a diferencia de [[ecuaciones-yule-walker]] (sistema con ruido, donde más parámetros que el orden verdadero produce sobreajuste), aquí `y0` es determinística: cada término adicional solo reduce sesgo de aproximación, sin costo de varianza. La explicación de fondo es que `tan(x)` es analítica en el dominio evaluado (`x∈[0, 1.414]` rad, lejos de la asíntota en `π/2`) y admite serie de Taylor convergente — el polinomio LS actúa como un truncamiento reajustado de esa serie. El error se concentra sistemáticamente cerca de `u0≈1` (mayor curvatura local de `tan` ahí). Verificado de forma cruzada MATLAB/Julia: coeficientes `θ̂` y ECM idénticos hasta la precisión reportada, figuras coincidentes.

Nota de entorno: en este equipo, Julia no puede compilar paquetes gráficos externos (`Plots.jl`) por una política de *Windows Smart App Control*; el script de Julia usa solo biblioteca estándar y exporta CSV, graficado aparte con un script en Python — el cálculo numérico (que es lo que se verifica) no se ve afectado.

## Ejemplo: ARX sobre la válvula de control (Assignment no. 2, ítem 3)

`Practicas/Assignment no. 2/` aplica la formulación ARX a `valveProp.csv` (`u`=voltaje, `q`=flujo, `x`=posición, `Ts=1 s`) con `y_k = a1·y_{k-1} + b1·u_{k-1-d} (+ c)`. Dos variantes: **A** (ARX estricto, condiciones iniciales cero) y **B** (con constante `c` que absorbe el offset de la válvula, arrancando del estacionario a 2 V). El retardo `d` se eligió por mínimo de `J` (`d=1` para `x`, `d=5` para `q`, aunque en `q` la curva de `J` es casi plana: 2.19–2.31).

| Salida | Modelo | `a1` | `b1` | `c` | FIT sim. libre |
|---|---|---|---|---|---|
| Posición `x` (d=1) | A | 0.9291 | 0.0701 | – | 70.8 % |
| Posición `x` (d=1) | B | 0.9352 | 0.0733 | −0.041 | 76.2 % |
| Flujo `q` (d=5) | A | 0.9754 | 0.0145 | – | −30.9 % |
| Flujo `q` (d=5) | B | 0.8839 | 0.0254 | 0.175 | 67.4 % |

Lectura: en `x`, `Kdc = b1/(1−a1) ≈ 0.99 rad/V` y `τ ≈ −Ts/ln(a1) ≈ 13–15 s` coinciden con la identificación gráfica (Miller: 0.987 rad/V, 13.3 s). En `q` el modelo estricto falla porque la ganancia estática no pasa por el origen (el flujo solo varía entre ~2 y 2.8 l/min para 2–6 V): la constante `c` es indispensable. La senoidal pedida llega a 7.5 V, fuera del rango de los datos (2–6 V), así que esa síntesis es extrapolación. Verificado idéntico en MATLAB y Julia.

## Ejemplo: estimación de una resistencia (validación del error 1/N)

Ejercicio de `03_parametricModeling.pdf`: estimar `R` en `u(t)=R·i(t)` (Ley de Ohm) a partir de mediciones ruidosas de voltaje. Una simulación Monte Carlo (100,000 corridas) para `N={10,100,1000,10000}` mediciones confirma numéricamente la ley de decaimiento `σ(R̂) ∝ 1/√N` de [[calidad-del-modelo-y-diseno-experimental]]: cada aumento ×10 en `N` reduce `std(R̂)` en factor `√10≈3.16` casi exacto (31.36 → 9.94 → 3.15 → 1.01).

## Fuentes

- [`M7_Modelado e identificacion/01_Intro.pdf`](<../../M7_Modelado e identificacion/01_Intro.pdf>) (slides 9–12)
- [`M7_Modelado e identificacion/03_parametricModeling.pdf`](<../../M7_Modelado e identificacion/03_parametricModeling.pdf>) (slides 9–29)

## Ver también

[[identificacion-de-sistemas]], [[calidad-del-modelo-y-diseno-experimental]] (sesgo/covarianza del estimador LS), [[identificacion-grafica]] (alternativa no basada en LS para sistemas FOPDT), [[minimos-cuadrados-recursivos]], [[ecuaciones-yule-walker]]

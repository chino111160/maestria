---
tipo: entidad
modulo: [M7]
tags: [practica, espacio-de-estados, rlc, discretizacion, control, diagnostico-de-fallas, matlab]
fecha_creacion: 2026-10-20
fecha_actualizacion: 2026-10-20
fuentes: 4
estado: activo
---

# Práctica RLC: del circuito al control por realimentación de estados (M7)

Práctica propia de [[m7-modelado-identificacion]] construida sobre el circuito RLC serie, que es el ejemplo de la clase 4 de espacio de estados (`rlcDiffEq()` con `ode45`, ver [[espacio-de-estados]]). Parte de los apuntes manuscritos de Efraín (hojas 1–3: modelo de estado, solución con `e^(At)`, cambio de base, Laplace, estabilidad; hojas 4–5: matriz de falla y script discreto) y del borrador `modeloRLC.m`. Se resolvió y explicó entre el 17 y el 20 de octubre de 2026, y terminó como un mini-curso de 7 lecciones, una por mensaje, con un script de MATLAB por lección. No tiene fecha de entrega: es práctica de estudio, no una tarea de ENOVA.

Carpeta: [`M7_Modelado e identificacion/Practicas/RLC/`](<../../M7_Modelado e identificacion/Practicas/RLC/>) (scripts `.m` y `figs/`).

## El circuito y el modelo

Fuente `u(t)` en serie con `R = 20 Ω`, `L = 0.1 H`, `C = 220 µF`. Estados `x₁ = vc`, `x₂ = i` (un estado por cada elemento que almacena energía):

```
ẋ = A·x + B·u,   A = [0 1/C; −1/L −R/L],   B = [0; 1/L],   y = [1 0]·x = vc
```

Polos `−100 ± 188.3j` (ω_n = 213 rad/s, ζ = 0.469, periodo de oscilación 33 ms). Reposo con `u = 10 V`: `vc = 10 V`, `i = 0`.

## Las 7 lecciones y lo que dejó cada una

| # | Tema | Script | Resultado clave |
|---|---|---|---|
| 1 | Circuito → modelo de estado | `RLC_L1_modelo_de_estado.m` | Kirchhoff se cumple (2e-3 V); la energía final del capacitor es `½·C·u² = 0.011 J`; dos almacenadores → dos estados. |
| 2 | Simulación con `ode45`, ζ y plano de fase | `RLC_L2_simulacion_continua.m` | Con R = 5 / 20 / 42.6 / 80 Ω: sobreimpulso 69 % / 18.9 % / 0 / 0 y asentamiento 151 / 39 / 27 / 65 ms. Fórmulas `Mp = e^(−πζ/√(1−ζ²))`, `t_p = π/ω_d` coinciden con la simulación. `ode45` con tolerancia por defecto: 1.2e-3 V de error; con fina, 2e-9. Hay que partir la integración en cada salto de `u` o `R`. |
| 3 | `e^(At)` y cambio de base | `RLC_L3_exponencial_y_cambio_de_base.m` | Serie de `e^(At)` converge (20 términos, error 5e-15); respuesta libre + forzada = `ode45` (2e-10 V); el cambio de base conserva autovalores, traza (−200), determinante (45454.5) y la salida `y`; la base `(vc, dvc/dt)` da `A' = [0 1; −1/LC −R/L]`. |
| 4 | Tiempo discreto | `RLC_L4_tiempo_discreto.m` | `G = e^(AT)`, `H = A⁻¹(G−I)B` (T = 0.1 ms: `G = [0.99977 0.45; −0.00099 0.97997]`), idéntico a `c2d` (≤ 5e-17) y exacto frente a `ode45` en las muestras. Euler pierde la estabilidad desde T ≈ 4.4 ms; el retenedor de orden cero es estable con cualquier T. Con 0.7 muestras por periodo la oscilación desaparece. |
| 5 | Laplace y función de transferencia | `RLC_L5_laplace_funcion_de_transferencia.m` | `G_v(s) = (1/LC)/(s² + (R/L)s + 1/LC)`; `(sI−A)⁻¹` es la transformada de `e^(At)` (verificado por integración numérica, 1e-6); escalón por residuos = `ode45` (2e-10 V); pico de resonancia 1.207 en 159 rad/s para R = 20 Ω. |
| 6 | Falla de resistencia y residuo | `RLC_L6_falla_y_residuo.m` | Ver [[deteccion-de-fallas-basada-en-modelo]]: una falla `ΔR` es invisible con `i = 0`; detector por muestra a 3σ = 100 % de falsas alarmas, media móvil de 20 muestras = 9 %; mínimos cuadrados recuperan R = 20.04 → 35.10 Ω con ruido. |
| 7 | Control `u` y llegar a (8 V, 0.1 A) | `RLC_L7_control_de_estados.m` | Ver [[control-por-realimentacion-de-estados]]: `K = [0.76 20]` coloca polos en −200 ± 200j (= 20 Ω de resistencia virtual); polos más rápidos cuestan `u(0)` cuadrático; la trayectoria planificada más corrección rápida baja el error final de 3.17 a 0.19 con R real = 50 Ω. |

## Scripts previos a las lecciones (misma carpeta)

- `modeloRLC.m` — borrador de Efraín corregido (sintaxis, `y = x*c'`, `Cap`, `B` con corchetes, `if t>0.1` con cambio real de R y de u; tiempo final 0.3 s para ver el cambio).
- `modeloRLC_completo.m` — hojas 1–3: `ode45`, exacta con `expm`, cambio de base, discreto, Laplace y estabilidad. Solo MATLAB base.
- `modeloRLC_discreto.m` — hojas 4–5 tal cual (`ss`, `c2d`, lazo `x(:,k+1) = G*x(:,k) + H*u(k)`), más la `u` y la `y` que faltaban en el apunte y el `t` con una muestra de más corregido.
- `modeloRLC_discreto1.m` — terminar el plano de fase exactamente en (8, 0.1) con un escalón de `u = 7.597 V` y t\* = 0.01174 s (117 muestras más un paso parcial).
- `modeloRLC_falla.m`, `modeloRLC_falla_control.m` — falla `ΔR` en lazo abierto y en lazo cerrado (el control oculta gran parte de la falla, pero el residuo calculado con la `u` aplicada sigue detectándola: 0.0013 s después con ΔR = −15 Ω).
- `modeloRLC_control_8_01.m` — `u` de mínima energía que lleva (0, 0) a (8, 0.1) en N pasos (exacto, error 1.6e-14). Compromiso: 244 V en 2 ms, 36.7 V en 5 ms, 10 V en 10 ms, 9 V en 20 ms.

## Qué conecta con el resto del módulo

- Es el ejemplo mínimo de todo el bloque `04_StateSpace` → `06_Observers`: estados, discretización, controlabilidad, polos, y (lo que falta aquí) observador si solo se mide `vc`. Ver [[espacio-de-estados]], [[controlabilidad-y-observabilidad]], [[observadores-de-estado]].
- El modelo discreto de la lección 4 es la misma forma `x(k+1) = G·x(k) + H·u(k)` de la Class activity del motor DC y del intercambiador de calor (Actividad 1 de `04_StateSpace`): [[sistemas-lti-discretos]].
- Estimar `R` por mínimos cuadrados con `L·di/dt = u − vc − R·i` (lección 6) usa el mismo método de [[metodo-minimos-cuadrados]]; con un `R` que deriva en el tiempo, la versión con factor de olvido es [[minimos-cuadrados-recursivos]].
- El residuo con umbral y ventana es el patrón que se reutiliza en detección de anomalías (M5, tesis): ver [[deteccion-de-fallas-basada-en-modelo]].

## Advertencias

- Las 7 lecciones y `modeloRLC_completo.m` usan MATLAB base (en las lecciones 4 y 7, `G`, `H` y la fórmula de Ackermann se calculan a mano con `expm`, y solo se comparan con `c2d`/`acker` si existen). `modeloRLC_discreto*.m`, `modeloRLC_falla*.m` y `modeloRLC_control_8_01.m` usan `ss`/`c2d`/`acker`, del Control System Toolbox. Todo se probó con MATLAB R2026a; la R2026b que queda primero en el PATH no tiene Simulink y puede no traer el toolbox (si sale «Undefined function ss», es esa versión).
- Los parámetros (R, L, C) son los de la clase adaptada, no un circuito medido. Las cifras de falsas alarmas y sensibilidad (lección 6) dependen del ruido supuesto (0.05 V en `vc`, 1 mA en `i`) y de la entrada elegida; sirven como orden de magnitud y no como especificación.
- En los apuntes de la hoja 1, `x₁ = ∫i dt` y `x₁ = (1/C)∫i dt = vc` aparecen juntos: la primera expresión es la carga, la segunda es el voltaje. Las matrices que se usan son las de `x₁ = vc`.

## Fuentes

- Apuntes manuscritos de Efraín (fotos, 2026-10-17 y 2026-10-20): hojas 1–3 (modelo de estado, `e^(At)`, cambio de base, Laplace, estabilidad), hojas 4–5 (matriz de falla `Ψ f(t)`, script discreto con `c2d`) y su continuación (subplots del plano de fase).
- [`M7_Modelado e identificacion/Practicas/RLC/modeloRLC.m`](<../../M7_Modelado e identificacion/Practicas/RLC/modeloRLC.m>) (borrador original de Efraín, corregido en la sesión).
- [`M7_Modelado e identificacion/04_StateSpace.pdf`](<../../M7_Modelado e identificacion/04_StateSpace.pdf>) y [`06_Observers.pdf`](<../../M7_Modelado e identificacion/06_Observers.pdf>), como marco teórico.
- [`choi3 simulaciones/rlc_diffEq.m`](<../../M7_Modelado e identificacion/choi3 simulaciones/rlc_diffEq.m>), ejemplo de clase del que parte el borrador.

## Ver también

[[espacio-de-estados]], [[control-por-realimentacion-de-estados]], [[deteccion-de-fallas-basada-en-modelo]], [[controlabilidad-y-observabilidad]], [[observadores-de-estado]], [[sistemas-lti-discretos]], [[proyecto-identificacion-valvula-control]], [[practica-observer-rlc-simscape]] (continuación: el mismo circuito en Simscape, con ADC, ruido, observador y lazo cerrado)

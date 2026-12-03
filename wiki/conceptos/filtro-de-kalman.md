---
tipo: concepto
modulo: [M7]
tags: [filtro-de-kalman, estimacion-de-estado, ekf]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-12-03
fuentes: 1
estado: activo
---

# Filtro de Kalman (KF)

Estimador recursivo óptimo (mínimo error cuadrático medio) del estado de un proceso lineal con ruido gaussiano — el punto de encuentro entre [[espacio-de-estados]] y estimación de parámetros ([[minimos-cuadrados-recursivos]]). Publicado por R.E. Kalman en 1960.

## Modelo del sistema

```
x(k+1) = A·x(k) + B·u(k) + w(k)     (ruido de proceso w ~ N(0,Qw))
y(k) = C·x(k) + v(k)                (ruido de medición v ~ N(0,Qv))
```

## Estimaciones a priori / a posteriori

`x̂⁻(k)` = estimación a priori (antes de usar `y(k)`); `x̂(k)` = estimación a posteriori (después). Igual para las covarianzas de error `P⁻(k)`, `P(k)`. La actualización:

```
x̂(k) = x̂⁻(k) + K(k)·[y(k) - C·x̂⁻(k)]
```

tiene la forma de un observador — **el KF es, de hecho, el observador óptimo**. `K(k)` (ganancia de Kalman / *blending factor*) minimiza `P(k)`.

## Algoritmo (ciclo predicción-actualización)

**Predicción (time update)**:
```
x̂⁻(k) = A·x̂(k-1) + B·u(k)
P⁻(k) = A·P(k-1)·Aᵀ + Qw
```

**Actualización (measurement update)**, al llegar `y(k)`:
```
K(k) = P⁻(k)·Cᵀ·[C·P⁻(k)·Cᵀ + Qv]⁻¹
x̂(k) = x̂⁻(k) + K(k)·[y(k) - C·x̂⁻(k)]
P(k) = [I - K(k)·C]·P⁻(k)
```

Solo se necesita la estimación y covarianza del paso anterior (no el historial completo de mediciones) — por eso es un estimador **recursivo**, igual que RLS.

## Conexión con mínimos cuadrados recursivos (RLS)

`03_parametricModeling.pdf` (Lecture 3) y este capítulo se cierran formalmente: el modelo estático de regresión `y(k)=φ(k)ᵀθ+e(k)` se puede escribir en espacio de estados tratando los parámetros desconocidos como un estado constante (`θ(k+1)=θ(k)`, `A=I`, `B=0`, `C=φ(k)ᵀ`, `Qw=0`, `Qv=λ`) — con esa identificación, **la recursión del KF colapsa exactamente en la actualización de RLS** de [[minimos-cuadrados-recursivos]], con `P(k)` = matriz de covarianza de RLS y `K(k)` = vector de ganancia de RLS (Ljung, cap. 11.3).

- El factor de olvido `λ<1` de RLS equivale a agregar un pequeño ruido de proceso `Qw≠0` (deja "derivar" a los parámetros).
- Cuando el estado a estimar es genuinamente dinámico (no una constante desconocida), se necesita el KF completo — solo su término `Qw` propaga correctamente la incertidumbre propia del estado entre mediciones.

## Ejemplo resuelto: estimar una constante desde mediciones ruidosas

Caso escalar (`A=C=1`, `Qw=0`, `R=Qv=0.01`): estimar un voltaje constante desconocido. Con 10 mediciones (`y=[1.02, 0.94, 1.10, ...]`), el filtro converge a `x̂(10)=1.0080` con `P(10)=0.00100` (dos órdenes de magnitud menor que `P(0)=1`) — `K(k)` decrece y `P(k)` decae monótonamente conforme el filtro gana confianza, igual que la covarianza de RLS.

```matlab
function [xhat, P] = kf_step(xhat, P, y, u, A, B, C, Qw, Qv)
    xhat_ = A*xhat + B*u;              % predicción
    P_ = A*P*A' + Qw;
    K = P_*C'/(C*P_*C' + Qv);          % ganancia
    xhat = xhat_ + K*(y - C*xhat_);    % actualización
    P = (eye(size(P)) - K*C)*P_;
end
```

## Interpretación de la sintonía

Cuando `Qv→0`, se confía cada vez más en la medición real (menos en la predicción). Cuando `P⁻(k)→0`, se confía cada vez menos en la medición nueva (el modelo ya está muy seguro). Es el mismo compromiso predicción-vs-dato que aparece en [[minimos-cuadrados-recursivos]] vía el factor de olvido.

## Extensión no lineal: EKF

Si `f(·)` y/o `h(·)` son no lineales, el **Extended Kalman Filter** aplica la misma lógica predicción-actualización tras linealizar alrededor de la estimación actual (vía jacobianos de `f` y `h`) en cada paso.

> La clase referencia un ejemplo práctico de EKF en su propia carpeta (`battmodel.m` + `ekf.m`, estimación de estado de carga de una batería a partir de voltaje ruidoso) que **no está presente en este vault** — pendiente de conseguir con el profesor o en la plataforma del curso. Ver [estudio/pendientes.md](../estudio/pendientes.md).

## Fuentes

- [`M7_Modelado e identificacion/05_Kalman_Filter.pdf`](<../../M7_Modelado e identificacion/05_Kalman_Filter.pdf>)

## Ver también

[[minimos-cuadrados-recursivos]], [[espacio-de-estados]], [[controlabilidad-y-observabilidad]], [[fusion-bayesiana-de-datos]] (la Ecuación 1 de la tesis es un paso de actualización de Kalman)

---
tipo: entidad
modulo: [M7]
tags: [proyecto, identificacion-grafica, pid, fopdt]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 2
estado: activo
---

# Proyecto: identificación de una válvula de control proporcional

Resolución completa (dos veces, en paralelo) del ejercicio guía de [[identificacion-grafica]] del curso M7 (*"Example. Graphical identification of a control valve"*, `01_Intro.pdf` slides 22–23): identificar el flujo de salida y la posición de una válvula de control a partir de `valveProp.txt/xlsx`, y diseñar el lazo de control PID de la posición.

- **Implementación MATLAB**: [`M7_Modelado e identificacion/Practicas/Valve/valve_id_matlab/`](<../../M7_Modelado e identificacion/Practicas/Valve/valve_id_matlab/>) — con informe, presentación y resumen ejecutivo (`Informe_valvula_control_MATLAB.docx`, `Presentacion_valvula_control.pptx`, `Resumen_ejecutivo_valvula_control.docx`), corre también en GNU Octave.
- **Implementación Julia**: [`M7_Modelado e identificacion/Practicas/Valve/valve_id_julia/`](<../../M7_Modelado e identificacion/Practicas/Valve/valve_id_julia/>) — mismo pipeline en Julia/VSCode.
- **Versión previa/inicial**: `M7_Modelado e identificacion/choi1 simulaciones/` (`modeloValvula_v2.m`, `modelos_valvulaProporcional.mat`).

Ambas implementaciones (MATLAB y Julia) llegan a **resultados numéricos casi idénticos** — sirve como validación cruzada independiente del método.

## Datos

501 muestras, `Ts = 1 s`, voltaje de control en escalones {2,3,4,5,6} V (10 escalones en total). Se usa el escalón #3 (`t=130 s`, 2V→6V) por venir precedido de un tramo estacionario largo y limpio. La señal de flujo es ruidosa (σ≈0.04 l/min) → se suaviza con media móvil de 9 muestras antes de estimar pendientes.

## Resultados — Flujo de salida (K = 0.2259 (l/min)/V)

| Método | τ [s] | θ [s] | FIT % | R² |
|---|---|---|---|---|
| **Miller** | 8.52 | 4.59 | **56.6** | 0.812 |
| Analítico | 8.06 | 5.05 | 56.5 | 0.811 |
| Ziegler-Nichols | 12.66 | 4.59 | 54.0 | 0.788 |

## Resultados — Posición de la válvula (K = 0.9872 rad/V)

| Método | τ [s] | θ [s] | FIT % | R² |
|---|---|---|---|---|
| **Miller** | 13.32 | 3.00 | **72.2** | 0.923 |
| Analítico | 11.27 | 5.06 | 71.4 | 0.918 |
| Ziegler-Nichols | 21.08 | 3.00 | 52.1 | 0.771 |

**Miller gana en ambos casos** — consistente con lo esperado en [[identificacion-grafica]]: ZN sobreestima τ cuando la tangente no captura bien la forma real de la curva.

## Modelo de diseño (posición, método Miller)

```
Gx(s) = 0.9872·e^(-3.00s) / (13.32s + 1)      [rad/V]
```

## Sintonía PID en lazo cerrado (ver [[sintonia-pid]])

| Sintonía | Kc | Ti [s] | Td [s] | OS % | ts 2% [s] | IAE |
|---|---|---|---|---|---|---|
| **IMC-PID** (λ=2.66) | **2.65** | **14.82** | **1.35** | **3.9** | **33** | **15.1** |
| IMC-PI (λ=2.66) | 2.38 | 13.32 | – | 12.5 | 20 | 15.5 |
| ZN-PID | 5.39 | 6.01 | 1.50 | 19.7 | 62 | 17.9 |
| ZN-PI | 4.05 | 10.00 | – | 48.1 | 47 | 22.0 |
| Cohen-Coon | 6.34 | 6.91 | 1.06 | 21.7 | 109 | 31.8 |

**IMC-PID gana claramente** (menor sobreimpulso e IAE). Simulación con saturación de actuador (0–10 V), filtro derivativo (N=10), derivada sobre la medida (evita *derivative kick*), anti-windup por *back-calculation*.

## Hallazgos que van más allá del ajuste numérico (útiles para el informe/tesis)

1. **La válvula es no lineal**: la ganancia entre 2-3V (≈0.51) es más del doble que entre 2-6V (≈0.23) — la característica satura. Un FOPDT solo vale alrededor del punto de operación donde se identificó.
2. **Hay histéresis**: a 4V el flujo se estabiliza en 2.45 l/min subiendo desde 2V, pero en 2.57 l/min bajando desde 6V.
3. **El servomecanismo está limitado en velocidad (*slew rate* ≈0.18 rad/s constante)**, no en constante de tiempo exponencial — por eso ZN (que asume forma exponencial) sobreestima τ. El FOPDT sigue sirviendo para diseñar el PID, pero no se le puede exigir al lazo cerrado más velocidad que la que el actuador físico puede dar.
4. **ZN y Cohen-Coon quedan demasiado agresivos** para este `Ts=1s, θ=3s` — oscilan y saturan el actuador; IMC/λ-tuning da una respuesta limpia. Buen punto de discusión metodológica, no un error del código.

## Por qué importa para el enfoque de automatización+IA del usuario

Caso de estudio completo y autocontenido de todo el pipeline clásico de control: identificación → modelo → sintonía → simulación en lazo cerrado, con hallazgos de no linealidad/histéresis que son exactamente el tipo de limitación que después justifica pasar a modelos no lineales o basados en datos (ML) — punto de partida natural para comparar contra un enfoque de identificación con IA en un trabajo futuro o en la tesis.

## Ver también

[[identificacion-grafica]], [[sintonia-pid]], [[metodo-minimos-cuadrados]], [m7-modelado-identificacion](../modulos/m7-modelado-identificacion.md)

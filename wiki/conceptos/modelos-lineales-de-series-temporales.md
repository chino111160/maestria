---
tipo: concepto
modulo: [M7, M2]
tags: [ar, ma, arma, arx, armax, box-jenkins, series-temporales]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 2
estado: activo
---

# Familia de modelos lineales de series temporales (AR, MA, ARMA, ARX, ARMAX, OE, Box-Jenkins)

Familia de estructuras de modelo para [[identificacion-de-sistemas]], todas expresables con los operadores polinomiales `a(z)`, `b(z)`, `c(z)`, `d(z)`, `f(z)` en el operador de retardo `z⁻¹` (equivalente al operador de corrimiento hacia atrás `B`, ver [[procesos-estocasticos-y-ruido-blanco]]). Se diferencian en cómo entra el ruido `εₖ` y si hay entrada exógena `u`.

| Modelo | Ecuación | Componentes | Nota |
|---|---|---|---|
| **AR** (autorregresivo) | `a(z)·yₖ = εₖ` | solo salidas pasadas | orden `n` = cuántos rezagos de `y` |
| **MA** (media móvil) | `yₖ = c(z)·εₖ` | solo ruido pasado | pesos no necesariamente suman 1 ni son positivos, pese al nombre |
| **ARMA** | `a(z)·yₖ = c(z)·εₖ` | AR + MA | sin entrada exógena — más flexible que AR o MA solos |
| **ARX** | `a(z)·yₖ = b(z)·uₖ + εₖ` | AR + entrada exógena `u` | el ruido pasa **por** la dinámica del sistema (mismo denominador `a(z)`) |
| **ARMAX** | `a(z)·yₖ = b(z)·uₖ + c(z)·εₖ` | AR + MA + exógena | AR = efecto de `y` pasado; MA = efecto de "ruido conformado"; X = entrada |
| **OE** (output-error) | `yₖ = [b(z)/f(z)]·uₖ + εₖ` | dinámica y ruido **independientes** | el ruido se suma directo a la salida, sin pasar por la dinámica — a diferencia de ARX/ARMAX el predictor a un paso solo depende de entradas pasadas, no de salidas pasadas |
| **Box-Jenkins** | `yₖ = [b(z)/f(z)]·uₖ + [c(z)/d(z)]·εₖ` | el más general | parametrización independiente de la dinámica entrada→salida y del modelo de ruido |
| ARARX | `a(z)·yₖ = b(z)·uₖ + [c(z)/d(z)]·εₖ` | caso intermedio | — |
| DARMA (determinístico) | `a(z)·yₖ = c(z)·uₖ` | sin ruido | caso límite determinístico |

## Cómo elegir

- ¿Solo salida, sin entrada medible? → AR/MA/ARMA (típico en series de tiempo puras, p.ej. potencia solar, precio de acción).
- ¿Hay entrada de control `u` y el ruido es parte de la planta? → ARX/ARMAX.
- ¿El ruido de medición es independiente de la dinámica de la planta? → OE o Box-Jenkins (más realista para instrumentación con ruido de sensor).

## Ejemplos aplicados (MATLAB)

- `sys = ar(z9,5)` — ajusta un modelo AR de orden 5 sobre datos `iddata9`, comparado con `compare(z9,sys)`.
- Medias móviles (simple/exponencial/triangular) sobre precio de acción Disney con `tsmovavg`.

## Formalización: pesos ψ y π, e invertibilidad

`02_LTI_systems.pdf` formaliza el marco general (notación Box-Jenkins) del que AR/MA/ARMA son casos particulares:

- **Representación ψ (filtro lineal)**: `z̃_t = a_t + Σ ψ_j·a_{t-j} = ψ(B)·a_t`, con `ψ(B) = 1 + ψ1B + ψ2B² + ...`. Estacionaria si `Σ|ψ_j| < ∞`.
- **Representación π (autorregresiva infinita)**: `z̃_t = Σ π_j·z̃_{t-j} + a_t`, o `π(B)·z̃_t = a_t`, con `π(B) = 1 - Σπ_jB^j`.
- Como `ψ(B)π(B) = 1`, cada representación es la inversa de la otra: `π(B) = ψ⁻¹(B)`.
- **AR(p)**: caso donde solo los primeros `p` pesos π son distintos de cero → `π(B)z̃_t = a_t`.
- **MA(q)**: caso donde solo los primeros `q` pesos ψ son distintos de cero → `z̃_t = ψ(B)a_t`.
- **ARMA(p,q)**: `φ(B)z̃_t = θ(B)a_t` (mezcla de ambos).
- **Invertibilidad**: un modelo MA es invertible si se puede reescribir como un AR de orden infinito convergente (`|ψ raíces| < 1`, dentro del círculo unitario) — condición análoga a la estabilidad de un AR, pero para el lado MA.
- **Función generadora de autocovarianza**: `γ(B) = Σγ_k·B^k = σ²_a·ψ(B)·ψ(B⁻¹)`; sustituyendo `B=e^{-jω}` se obtiene el **espectro de potencia** del proceso — conexión directa con [[autocorrelacion-y-espectro-de-procesos-estacionarios]].

## Fuentes

- [`M7_Modelado e identificacion/01_Intro.pdf`](<../../M7_Modelado e identificacion/01_Intro.pdf>) (slides 30–41)
- [`M7_Modelado e identificacion/02_LTI_systems.pdf`](<../../M7_Modelado e identificacion/02_LTI_systems.pdf>) (slides 96–111, formalización π/ψ e invertibilidad)

## Ver también

[[identificacion-de-sistemas]], [[procesos-estocasticos-y-ruido-blanco]], [[metodo-minimos-cuadrados]] (cómo se estiman los parámetros `a,b,c,d,f` en la práctica), [[autocorrelacion-y-espectro-de-procesos-estacionarios]], [[sistemas-lti-discretos]], [m2-procesos-estocasticos](../modulos/m2-procesos-estocasticos.md)

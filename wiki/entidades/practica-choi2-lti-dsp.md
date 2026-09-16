---
tipo: entidad
modulo: [M7]
tags: [practica, dsp, periodograma, convolucion]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Práctica resuelta: `choi2 simulaciones/` (DSP de `02_LTI_systems.pdf`)

Conjunto de scripts MATLAB de práctica, correspondientes a [[sistemas-lti-discretos]], [[respuesta-en-frecuencia-y-transformada-fourier]] y [[autocorrelacion-y-espectro-de-procesos-estacionarios]] — no a mínimos cuadrados recursivos como se anotó erróneamente en una sesión anterior (corregido en [m7-modelado-identificacion](../modulos/m7-modelado-identificacion.md)). Duplicado idéntico en `choi3/` (la carpeta, distinta de `choi3 simulaciones/`).

| Script | Qué hace | Slide de referencia |
|---|---|---|
| `convex.m` | Anima paso a paso la suma de convolución `y[n]=Σx[k]h[n-k]` para `x[k]=0.25^k·u[k]` y `h[k]` un pulso rectangular de largo 4 | Ejemplo de convolución, `02_LTI_systems.pdf` slide 25 |
| `movavg_v1.m` | Filtro de media móvil genérico (`filter()` con ceros/polos explícitos) — **coautoría real del profesor** (Minchala & Reinoso-Avecillas, 2015), reusado como material de curso | Filtro de media móvil como pasa-bajos, slides 48–51 |
| `periodogram_ex1.m` | Reproduce el ejemplo de temperaturas mensuales de Inglaterra central (los mismos 12 valores `zt` del slide) — regresión de Fourier, periodograma, ACF | Periodograma, slides 92–94 |
| `exAnalysis.m` | Generaliza el periodograma a una función reutilizable y compara dos procesos MA(1) sintéticos con signo de correlación opuesto (`z1=10+aₜ+aₜ₋₁` vs `z2=10+aₜ-aₜ₋₁`) — muestra cómo el signo del coeficiente MA cambia la forma del periodograma (pasa-bajos vs. pasa-altos) | Extiende el ejemplo de periodograma + [[modelos-lineales-de-series-temporales]] (MA) |
| `fourieraudio.m` | Lee un `.wav` (diapasón/DTMF), reproduce el audio, calcula y grafica su espectro de magnitud vía FFT | Adquisición de datos y análisis en frecuencia, slide 7 |
| `audio_rec.m` | Grabación de audio con `audiorecorder` (2 seg) | Adquisición de datos con MATLAB, slide 7 |

Ruta absoluta hardcodeada en `fourieraudio.m` (`/Users/ismaelminchala/...`) — es una copia del material del profesor, no ejecuta tal cual sin ajustar la ruta al archivo `.wav` local.

## Ver también

[[sistemas-lti-discretos]], [[respuesta-en-frecuencia-y-transformada-fourier]], [[autocorrelacion-y-espectro-de-procesos-estacionarios]], [[modelos-lineales-de-series-temporales]]

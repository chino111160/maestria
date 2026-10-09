---
tipo: concepto
modulo: [M7]
tags: [prbs, excitacion-persistente, diseno-experimental]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-10-09
fuentes: 1
estado: activo
---

# Señales de excitación para identificación (PRBS)

La calidad del modelo identificado depende tanto del método de estimación como de **qué tan bien la señal de entrada excita la dinámica del sistema** — complementa el análisis formal de [[calidad-del-modelo-y-diseno-experimental]].

## Condición de excitación persistente

Una señal de entrada debe tener contenido espectral suficientemente rico para excitar todos los modos relevantes del sistema. Si no se cumple, la dinámica crítica no observada queda fuera del modelo, sin importar qué tan bueno sea el estimador.

## Tipos de señal de excitación

- **Sinusoidales**: fáciles de analizar, pero contenido de frecuencia limitado salvo que se apliquen varias en secuencia.
- **Escalón/impulso**: revelan el transitorio (base de [[identificacion-grafica]]) pero excitan mal el rango completo de frecuencias.
- **Ruido aleatorio**: excitación de espectro ancho, pero poco repetible y con más post-procesamiento.
- **Secuencias pseudo-aleatorias (PRBS)**: combinan ancho de banda amplio con repetibilidad y baja complejidad de generación — la opción preferida en la práctica.

## PRBS (Pseudorandom Binary Sequence)

Señal de dos niveles (±1), periódica y determinística, que se ve como ruido pero es reproducible. Se genera con un **registro de desplazamiento con realimentación lineal (LFSR)**: `s_k = s_{k-p} ⊕ s_{k-q}` (XOR entre dos posiciones de derivación). Su densidad espectral es aproximadamente plana (como ruido blanco) hasta una frecuencia de corte determinada por el *dwell time* (tiempo que se mantiene cada nivel).

| Nº de celdas del LFSR | Longitud `L=2ⁿ-1` |
|---|---|
| 4 | 15 |
| 6 | 63 |
| 8 | 255 |
| 10 | 1023 |

## Uso en el vault

`choi3 simulaciones/minimos_recursivos.m` usa una PRBS de **63 muestras** (registro de desplazamiento de 6 bits, `2⁶−1=63`; está guardada en `data.txt`), repetida 5 veces y truncada a 255, para excitar 3 plantas ARX conocidas antes de aplicar [[minimos-cuadrados-recursivos|RLS]] — ejemplo directo de por qué una buena señal de excitación es indispensable para que RLS converja rápido y de forma estable a los parámetros verdaderos.

## Fuentes

- [`M7_Modelado e identificacion/03_parametricModeling.pdf`](<../../M7_Modelado e identificacion/03_parametricModeling.pdf>) (slides 44–53)

## Ver también

[[calidad-del-modelo-y-diseno-experimental]], [[minimos-cuadrados-recursivos]], [[identificacion-de-sistemas]]

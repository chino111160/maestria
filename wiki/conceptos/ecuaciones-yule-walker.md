---
tipo: concepto
modulo: [M7]
tags: [yule-walker, procesos-ar, estimacion-de-parametros]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-22
fuentes: 2
estado: activo
---

# Ecuaciones de Yule-Walker

Método para estimar los parámetros `φ1,...,φp` de un proceso [[modelos-lineales-de-series-temporales|AR(p)]] a partir de su función de autocorrelación, en vez de usar directamente [[metodo-minimos-cuadrados]] sobre los datos crudos.

## Derivación

Partiendo de `z̃_t = φ1·z̃_{t-1} + ... + φp·z̃_{t-p} + a_t`, multiplicando por `z̃_{t-k}` y tomando esperanza, se obtiene la relación de recurrencia para la autocovarianza:

```
γ_k = φ1·γ_{k-1} + φ2·γ_{k-2} + ... + φp·γ_{k-p}
```

que, dividida por `γ_0`, da la misma ecuación en términos de autocorrelación `ρ_k`. Sustituyendo `k=1,...,p` se obtiene un sistema lineal (las **ecuaciones de Yule-Walker**):

```
ρ = P·φ   →   φ̂ = P⁻¹·ρ
```

donde `P` es la matriz de Toeplitz de autocorrelaciones y `ρ=[ρ1,...,ρp]ᵀ`. En la práctica se reemplaza `ρ_k` por su estimador `r_k` (ver [[autocorrelacion-y-espectro-de-procesos-estacionarios]]).

## Varianza y espectro del proceso AR estimado

```
σ²_z = σ²_a / (1 - φ1·ρ1 - φ2·ρ2 - ... - φp·ρp)
p(f) = σ²_a / |1 - φ1·e^{-i2πf} - ... - φp·e^{-i2πpf}|²,   0 ≤ f ≤ 1/2
```

## Ejemplo resuelto en el vault (1er y 2º orden)

`M7_Modelado e identificacion/choi3 simulaciones/yuleWalker_fo.m` y `yuleWalker_so.m` implementan exactamente este método (código casi idéntico al de las slides 6-7):

- **`yuleWalker_fo.m`**: simula dos procesos AR(1) sintéticos — uno de "baja frecuencia" (`φ=0.8`) y otro de "alta frecuencia" (`φ=-0.8`) — estima `φ` vía Yule-Walker de orden 1 a partir de la ACF, reconstruye la serie y compara.
- **`yuleWalker_so.m`**: generaliza a orden `n` arbitrario (pide `n` al usuario), simula un AR(2) verdadero (`φ1=0.75, φ2=-0.5`), resuelve el sistema Yule-Walker por inversión de matriz, calcula el error cuadrático medio entre la serie real y la sintetizada, y grafica el diagnóstico normal de residuos (`normplot`).

**Activity no. 1 resuelta (2026-09-22)**: `Practicas/Actividad 1 Yule Walker/matlab/actividad1_yulewalker.m` y `julia/actividad1_yulewalker.jl`, **ambos probados contra el `ar.txt` real** (el `.jl` se verificó el mismo día, tras instalar Julia 1.13.0 vía VSCode). Añade selección de orden `p` por PACF vía recursión de Levinson-Durbin (banda de confianza 95%, ±1.96/√N) en vez de asumir un orden fijo — la slide no especifica `p`. Sobre `ar.txt` (N=100): selecciona `p=2`, `φ=[0.898,-0.614]` (estacionario, raíces complejas con |raíz|≈1.28>1), `σ²_a≈0.00915` — **idéntico en ambos lenguajes** (la parte determinística del modelo coincide exactamente; las estadísticas del error y el MSE por horizonte difieren porque cada lenguaje usa su propio generador de números aleatorios para el ruido sintético). Implementa las 5 partes de la actividad: estimación, varianza/espectro teóricos del modelo, síntesis con condiciones iniciales iguales/distintas, análisis del error (estadística descriptiva/ACF/espectro), y barrido de horizontes N=5,10,15.

## Hallazgo al revisar las figuras: el "error de síntesis" no debe salir blanco

Al inspeccionar las 6 figuras generadas por `actividad1_yulewalker.m`/`.jl` (2026-09-22, mismo resultado en ambos lenguajes con RNG distinto): la ACF del error `e_t = z_t - ze_t` sale **significativamente fuera de la banda de 95%** en el rezago 1 (≈0.5-0.6) y de nuevo en los rezagos 3-4, en ambas condiciones iniciales. Esto no es un fallo del ajuste: como `z_t` y `ze_t` son dos realizaciones **independientes del mismo proceso AR(2)** (comparten `φ`, difieren solo en el ruido blanco que las excita), su diferencia obedece la misma recurrencia lineal — `e_t` hereda la estructura AR(2), no es ruido blanco por construcción. Distinto es el caso del **error de predicción a un paso** (el que pide [[validacion-de-modelos|`07_ModelValidation.pdf`]]), que sí debería salir blanco si el modelo es bueno. Punto a explicitar en el informe de la actividad para no interpretar la autocorrelación del error como un mal ajuste.

También se observó que el MSE por horizonte de predicción (N=5,10,15) **no crece monótonamente** con N en ninguno de los dos lenguajes — artefacto esperado de promediar sobre pocos puntos (5, 10) de una sola realización aleatoria, no evidencia de que el modelo "mejore" con horizontes más largos.

## Fuentes

- [`M7_Modelado e identificacion/03_parametricModeling.pdf`](<../../M7_Modelado e identificacion/03_parametricModeling.pdf>) (slides 3–8)
- [`M7_Modelado e identificacion/choi3 simulaciones/yuleWalker_fo.m`](<../../M7_Modelado e identificacion/choi3 simulaciones/yuleWalker_fo.m>), [`yuleWalker_so.m`](<../../M7_Modelado e identificacion/choi3 simulaciones/yuleWalker_so.m>)
- [`M7_Modelado e identificacion/Practicas/Actividad 1 Yule Walker/matlab/actividad1_yulewalker.m`](<../../M7_Modelado e identificacion/Practicas/Actividad 1 Yule Walker/matlab/actividad1_yulewalker.m>), [`julia/actividad1_yulewalker.jl`](<../../M7_Modelado e identificacion/Practicas/Actividad 1 Yule Walker/julia/actividad1_yulewalker.jl>) (cada uno con su propia copia de `ar.txt`)

## Ver también

[[modelos-lineales-de-series-temporales]], [[autocorrelacion-y-espectro-de-procesos-estacionarios]], [[metodo-minimos-cuadrados]]

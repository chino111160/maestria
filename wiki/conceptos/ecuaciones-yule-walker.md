---
tipo: concepto
modulo: [M7]
tags: [yule-walker, procesos-ar, estimacion-de-parametros]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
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

Nota: la **Activity no. 1** de `03_parametricModeling.pdf` pide explícitamente usar el archivo `ar.txt` (presente en la misma carpeta) en vez de datos sintéticos — los scripts actuales generan sus propios datos con `randn`, así que **queda pendiente re-ejecutar el método sobre `ar.txt` real** para completar formalmente la actividad tal como se pidió. Ver [estudio/pendientes.md](../estudio/pendientes.md).

## Fuentes

- [`M7_Modelado e identificacion/03_parametricModeling.pdf`](<../../M7_Modelado e identificacion/03_parametricModeling.pdf>) (slides 3–8)
- [`M7_Modelado e identificacion/choi3 simulaciones/yuleWalker_fo.m`](<../../M7_Modelado e identificacion/choi3 simulaciones/yuleWalker_fo.m>), [`yuleWalker_so.m`](<../../M7_Modelado e identificacion/choi3 simulaciones/yuleWalker_so.m>)

## Ver también

[[modelos-lineales-de-series-temporales]], [[autocorrelacion-y-espectro-de-procesos-estacionarios]], [[metodo-minimos-cuadrados]]

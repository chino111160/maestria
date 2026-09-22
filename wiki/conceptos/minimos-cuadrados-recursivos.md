---
tipo: concepto
modulo: [M7]
tags: [rls, estimacion-recursiva, factor-de-olvido]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Mínimos cuadrados recursivos (RLS)

Versión en línea de [[metodo-minimos-cuadrados]]: en vez de recalcular `θ̂` desde cero cada vez que llega un dato nuevo, se actualiza la estimación anterior — imprescindible para identificación en tiempo real / control adaptativo.

## Derivación (lema de inversión de matrices)

Partiendo de `P_k = (Φ_kᵀΦ_k)⁻¹` y aplicando el lema de inversión de matrices `(A+BCD)⁻¹ = A⁻¹ - A⁻¹B(C⁻¹+DA⁻¹B)⁻¹DA⁻¹`, se llega a la actualización recursiva de la covarianza y la ganancia:

```
K_{k+1} = P_k·φ_{k+1} / (1 + φ_{k+1}ᵀ·P_k·φ_{k+1})
θ̂_{k+1} = θ̂_k + K_{k+1}·(y_{k+1} - φ_{k+1}ᵀ·θ̂_k)
P_{k+1} = P_k - P_k·φ_{k+1}·φ_{k+1}ᵀ·P_k / (1 + φ_{k+1}ᵀ·P_k·φ_{k+1})
```

Es decir: **estimación nueva = estimación anterior + ganancia × error de predicción**. La ganancia `K` pondera cuánto confiar en el dato nuevo según la incertidumbre acumulada `P_k`.

## Factor de olvido (forgetting factor) λ∈(0,1]

Para dar más peso a los datos recientes (útil si el sistema varía lentamente en el tiempo):

```
P_{k+1} = (1/λ)·[P_k - K_{k+1}·φ_{k+1}ᵀ·P_k]
```

`λ=1` = memoria infinita (todos los datos pesan igual); `λ` más chico = memoria más corta, más capacidad de adaptación pero más sensible al ruido.

## Algoritmo (pseudocódigo)

1. Inicializar `θ̂_0`, `P_0`, `λ`.
2. Con cada dato nuevo: formar el regresor `φ_k = [-y_{k-1},...,-y_{k-na}, u_{k-1},...,u_{k-nb}]`.
3. Calcular ganancia `K_k`, actualizar `θ̂_k`, actualizar `P_k` (con `λ`).
4. Repetir.

## Variantes para ruido coloreado: RELS y RAML

Si el ruido no es blanco, ARX (`A(q⁻¹)y=B(q⁻¹)u+e`) da estimaciones **sesgadas**. Se extiende a un modelo ARMAX (`A(q⁻¹)y=B(q⁻¹)u+C(q⁻¹)e`):

- **RELS** (Recursive Extended LS): agrega los errores pasados `ε_{k-1},...,ε_{k-nc}` al regresor, calculados como `ε_k = y_k - φ_kᵀθ̂_{k-1}`.
- **RAML** (Recursive Approximate Maximum Likelihood): igual pero con `ε_k = y_k - φ_kᵀθ̂_k` (usa la estimación actualizada, no la anterior).

## Implementaciones resueltas en el vault

- `M7_Modelado e identificacion/choi3 simulaciones/minimos_recursivos.m`: **implementación completa y autocontenida** del algoritmo RLS con factor de olvido (`γ=0.8`) — genera datos sintéticos excitando 3 funciones de transferencia ARX(2,2) conocidas con una secuencia PRBS de 255 muestras (ver [[senales-de-excitacion-para-identificacion]]), corre RLS sobre ellas y grafica la convergencia de `a1,a2,b1,b2` hacia los valores verdaderos — buena demostración de que el algoritmo converge correctamente.
- `choi3 simulaciones/ler.m`: variante que hace LS por lotes primero y luego RLS a partir de ahí, leyendo datos de una prueba PRBS — **el código referencia `data2.txt`, que no existe en la carpeta** (solo hay `data.txt`); revisar/corregir la ruta antes de reusar este script.

## Fuentes

- [`M7_Modelado e identificacion/03_parametricModeling.pdf`](<../../M7_Modelado e identificacion/03_parametricModeling.pdf>) (slides 16–43)
- [`choi3 simulaciones/minimos_recursivos.m`](<../../M7_Modelado e identificacion/choi3 simulaciones/minimos_recursivos.m>), [`ler.m`](<../../M7_Modelado e identificacion/choi3 simulaciones/ler.m>)

## Ver también

[[metodo-minimos-cuadrados]], [[senales-de-excitacion-para-identificacion]], [[ecuaciones-yule-walker]], [[proyecto-identificacion-valvula-control]] (candidato para re-identificar en línea con RLS en vez de solo gráficamente)

---
tipo: concepto
modulo: [M7]
tags: [validacion, residuos, fit, whiteness-test]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Validación de modelos

Cierra el ciclo de [[identificacion-de-sistemas]]: LS/RLS siempre devuelve *algún* `θ̂`, pero la optimización no sabe si el modelo resultante sirve — eso solo lo dice la validación.

## Tres preguntas (Ljung, cap. 16)

1. ¿El modelo concuerda suficientemente bien con los datos observados?
2. ¿Es suficientemente bueno **para el propósito** (¿control? ¿predicción? ¿simulación?)?
3. ¿Describe el "sistema verdadero"?

La pregunta 3 es filosóficamente irrespondible (ver la idea de [[identificacion-de-sistemas|"modelo suficientemente bueno, nunca verdadero"]]). En la práctica importa la 2, y la 1 es lo máximo que se puede chequear formalmente — es el foco de esta clase.

## Selección de estructura *antes* de ajustar

- **Estimación no paramétrica (ETFE/análisis espectral)**: da una primera vista de `G(e^jω)` sin asumir estructura — picos de resonancia sugieren cuántos polos complejos hacen falta; el roll-off en alta frecuencia sugiere orden y retardo. Si la estimación se ve errática, probablemente la entrada no tuvo suficiente [[senales-de-excitacion-para-identificacion|excitación persistente]] — arreglar el experimento antes de ajustar nada.
- **Orden vía matriz de covarianza de regresores**: para un orden de prueba `s`, `R̂_s(N)` es no singular para `s<n` y (casi) singular para `s≥n+1` — el orden verdadero `n` aparece como el punto donde `det(R̂_s(N))` colapsa (con datos reales, buscar un "codo" en vez de un cero exacto).

## El porcentaje FIT

```
FIT(%) = 100·(1 - ‖y-ŷ‖ / ‖y-ȳ‖)
```

`FIT=100%` reproducción perfecta; `FIT=0%` el modelo no es mejor que predecir la media muestral; `FIT<0%` peor que eso. **Siempre aclarar cuál FIT**: simulación libre (solo usa `u`) es una prueba mucho más dura que predicción a un paso (que también usa `y` pasado). Esta es exactamente la métrica ya usada en [[proyecto-identificacion-valvula-control]].

## Validación cruzada

**Nunca validar con los mismos datos usados para estimar** `θ̂` — LS siempre mejora en la muestra de entrenamiento a medida que se agregan parámetros. Se divide `Z^N` en conjunto de estimación y de validación (disjuntos); si el FIT es alto en estimación pero colapsa en validación, el modelo está **sobreajustado** (aprendió el ruido particular, no el sistema).

## Análisis de residuos

Los residuos `ε(t) = y(t) - ŷ(t|θ̂)` deben verse como ruido blanco si el modelo capturó bien la dinámica. Dos pruebas:

1. **Blancura**: `ε(t)` no debe estar autocorrelacionado. Banda de confianza 95% para "sin correlación significativa": `|ρ̂(τ)| < 1.96/√N`. Prueba formal agregada (estadístico de Ljung-Box): `L_{M,N} = N·Σ_{τ=1}^{M} ρ̂(τ)²`, asintóticamente `χ²(M)` bajo blancura.
2. **Correlación cruzada residuo-entrada**: `R̂_{εu}(τ)` debe ser pequeña para todos los rezagos relevantes — si no, el modelo dejó sin capturar parte del efecto de la entrada (dinámica mal especificada).

### Diagnóstico según qué prueba falla

- Residuos autocorrelacionados → el modelo de ruido es muy simple (ARX→ARMAX, ver [[modelos-lineales-de-series-temporales]]).
- Residuos correlacionados con la entrada pasada → la dinámica es muy simple (aumentar `na, nb` o revisar el retardo `nk`).
- Residuos limpios pero FIT malo → el sistema simplemente no es muy predecible; ninguna estructura lo va a arreglar.

## Tarea (reutiliza `valve.txt` de la clase 3)

1. Dividir `valve.txt` en 70% estimación / 30% validación.
2. Reajustar el ARX solo en estimación; reportar FIT en ambos conjuntos, en simulación y en predicción a un paso (4 números).
3. Graficar `ρ̂(τ)` y `R̂_{εu}(τ)` para τ=1..20 con sus bandas de 95%. ¿Pasa las pruebas de blancura y correlación cruzada?
4. Si no pasa, proponer y justificar un cambio estructural (¿mayor orden? ¿término `C(z)`? ¿otro retardo?) y mostrar que mejora el test de residuos.

Esta tarea es la **continuación directa** del ítem 3 del Assignment no. 2 de `03_parametricModeling.pdf` (aplicar LS a `valve.txt`), que quedó abierto — ver [estudio/pendientes.md](../estudio/pendientes.md).

## Fuentes

- [`M7_Modelado e identificacion/07_ModelValidation.pdf`](<../../M7_Modelado e identificacion/07_ModelValidation.pdf>)

## Ver también

[[identificacion-de-sistemas]], [[metodo-minimos-cuadrados]], [[proyecto-identificacion-valvula-control]], [[modelos-lineales-de-series-temporales]]

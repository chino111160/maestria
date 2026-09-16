---
tipo: concepto
modulo: [M1]
tags: [maxima-verosimilitud, estimacion-puntual, inferencia-estadistica]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Método de máxima verosimilitud (MLE)

Segundo método constructivo de estimación puntual de [[estadistica-descriptiva-e-inferencial]] (junto al método de momentos), investigado y presentado por el propio usuario como Trabajo 3 de M1 (`Metodo_Maxima_Verosimilitud.pptx` / `Alvarado_Efrain_SI_T3.pdf`, 10 pts, entrega 28-ene-2026).

## Idea intuitiva

Los datos observados ya ocurrieron. En vez de preguntar "¿cuáles son los datos posibles?", se pregunta **"¿para qué valor del parámetro son estos datos más probables?"** — ese valor es el estimador de máxima verosimilitud.

## Función de verosimilitud

Se construye a partir de la función de densidad/probabilidad del modelo. Para una muestra `x1,...,xn` i.i.d.:

```
L(θ) = f(x1;θ)·f(x2;θ)·...·f(xn;θ) = Π f(xi;θ)
```

## Procedimiento (4 pasos)

1. Definir `L(θ)`.
2. Calcular la log-verosimilitud `ln L(θ)` (simplifica los cálculos: convierte el producto en suma).
3. Derivar respecto al parámetro.
4. Igualar a cero y resolver.

## Ejemplo resuelto (distribución exponencial)

`X ~ Exponencial(θ)`, `f(x;θ) = (1/θ)e^(-x/θ)`, con `E(X)=θ`. Muestra observada: `{2,4,1,3,5}`, `n=5`, `Σxᵢ=15`.

```
L(θ) = Π(1/θ)e^(-xi/θ)
ln L(θ) = -5·ln(θ) - (1/θ)·15
```

Derivando e igualando a cero: `-5/θ + 15/θ² = 0` → **θ̂ = 3** (coincide con la media muestral `x̄=15/5=3`, como se espera para la exponencial dado que `E(X)=θ`).

## Propiedades del estimador MV

- **Consistente**: converge al valor real del parámetro cuando `n→∞` (bajo condiciones generales).
- **Eficiente**: si tiene la menor varianza posible entre los estimadores insesgados; en muchos modelos clásicos el estimador MV alcanza el **límite de Cramér-Rao** (la cota mínima teórica de varianza).

## Fuentes

- [`M1 Sistemas de Investigacion/Alvarado_Efrain_SI_T3.pdf`](<../../M1 Sistemas de Investigacion/Alvarado_Efrain_SI_T3.pdf>) (entrega del usuario, 12 slides)
- [`M1 Sistemas de Investigacion/Metodo_Maxima_Verosimilitud.pptx`](<../../M1 Sistemas de Investigacion/Metodo_Maxima_Verosimilitud.pptx>) (fuente editable)

## Ver también

[[estadistica-descriptiva-e-inferencial]], [[metodo-minimos-cuadrados]] (M7 — mínimos cuadrados como caso particular de MV bajo ruido gaussiano), [[evaluaciones-si-eval1-eval2]]

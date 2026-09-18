---
tipo: estudio
tags: [repaso]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-17
estado: activo
---

# Repaso

Conceptos marcados durante alguna conversación como "hay que repasar esto". Lista simple, se retira una entrada cuando el usuario confirma que ya lo repasó.

| Fecha marcado | Concepto | Motivo |
| ------------- | ---------------------------------- | ------ |
| 2026-09-17 | [[../conceptos/filtro-de-kalman\|Derivación de la ganancia de Kalman K(k)]] | El material no presenta la derivación completa (deriva la traza de la covarianza e iguala a cero); vale la pena repasarla a mano una vez, en vez de solo memorizar la fórmula |
| 2026-09-17 | [[../conceptos/minimos-cuadrados-recursivos\|RLS como caso particular del filtro de Kalman]] | Conexión conceptual clave entre M7 clase 3 y clase 5 (A=I, Qw=0, C=regresor variable) — fácil de perder de vista si se estudian las dos clases por separado |
| 2026-09-17 | [[../conceptos/observadores-de-estado\|Dualidad control/observación (fórmula de Ackermann transpuesta)]] | El truco `acker(G',C',polos)'` en MATLAB es fácil de aplicar mecánicamente sin entender por qué observar (G,C) equivale a controlar (Gᵀ,Cᵀ) |
| 2026-09-17 | [[../conceptos/validacion-de-modelos\|FIT% en simulación vs. predicción a un paso]] | Son pruebas de exigencia muy distinta (la simulación acumula error, la predicción se "reinicia" con el dato real en cada paso) y es común confundirlas al leer un reporte de `compare()` |
| 2026-09-17 | [[../conceptos/calidad-del-modelo-y-diseno-experimental\|Por qué la varianza del estimador LS decae como 1/N (√N en la desviación estándar)]] | Resultado abstracto (Pₙ≈λR̄⁻¹/N) que conviene reconciliar con la simulación Monte Carlo de la estimación de resistencia (M7 clase 3) para que deje de sentirse "solo álgebra" |
| 2026-09-17 | [[../conceptos/sistemas-lti-discretos\|Por qué la frecuencia discreta se "enrolla" cada 2π]] | Diferencia contraintuitiva entre tiempo continuo y discreto (ω y ω+2π son indistinguibles) que sostiene por qué H(e^jω) siempre es periódica — fácil de aceptar sin entender de verdad |

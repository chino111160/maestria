---
tipo: concepto
modulo: [M7, M5]
tags: [diagnostico, residuo, fallas, deteccion-de-anomalias, minimos-cuadrados]
fecha_creacion: 2026-10-20
fecha_actualizacion: 2026-10-20
fuentes: 2
estado: activo
---

# Detección de fallas basada en modelo (residuos)

Se compara el sistema real con un **modelo del sistema sano** que recibe **la misma entrada `u`**:

```
r(k) = y_medida(k) − y_modelo_sano(k)
```

Sin falla, `r ≈ 0` (solo ruido); con falla, se aleja de cero. La decisión es un umbral sobre `r` (o sobre una versión filtrada). Es la misma idea del análisis de residuos de [[validacion-de-modelos]] (si el modelo ya no explica los datos, algo cambió), pero usada en línea para vigilar.

## Cómo se modela una falla

En espacio de estados ([[espacio-de-estados]]): `ẋ = A·x + B·u + Ψ·f(t)`, con `Ψ` la matriz de falla.

- **Paramétrica** (cambia un parámetro; ejemplo: resistencia `R + ΔR`): `Ψ·f = [0; −(ΔR/L)·x₂]`, es decir, la falla multiplica a un estado. Equivale a una `A` modificada.
- **Aditiva** (un sesgo en el sensor o en el actuador): se suma a la salida o a `u`.

## Lo que se aprendió en el RLC

(Lección 6 de [[practica-rlc-espacio-de-estados]]; cifras con R = 20 Ω, `u` = 10 V y ruido de 0.05 V en `vc`.)

- **Hay que excitar.** Una falla paramétrica que multiplica un estado es invisible si ese estado es cero: con `ΔR = +15 Ω` aparecida en reposo (`i = 0`) el residuo se queda en 1e-4 V hasta que la entrada vuelve a mover el circuito, 52 ms después. La misma falla en pleno transitorio se detecta en 1 ms.
- **En lazo cerrado, usar la `u` realmente aplicada.** El control compensa parte de la falla (el sobreimpulso con falla baja de ≈ 30 % a 7.5 %), así que mirar solo la salida la oculta. Si el modelo sano se alimenta con la `u` que recibió la planta, el residuo sigue siendo sensible: 4.1 V de pico frente a 2.25 V de diferencia visible en `vc`.
- **El umbral es una decisión de diseño.** Con 300 simulaciones sin falla: el umbral `|r| > 3σ` por muestra da al menos una falsa alarma en el **100 %** de las corridas (3 000 muestras por corrida); una media móvil de 20 muestras con umbral `4σ/√20` baja eso a **9 %**, a cambio de un retardo pequeño.
- **Sensibilidad.** Con el detector filtrado, fallas de ±0.2 Ω (1 % de R) se detectaron en las 100 corridas, pero solo cuando llegó la segunda excitación (≈ 150 ms); fallas de ±5 Ω o más, en 2–3 ms. Depende de que la señal excite bien y de la relación señal/ruido.
- **Estimar el parámetro en lugar de solo detectar.** Como `L·di/dt = u − vc − R·i` es lineal en `R`, mínimos cuadrados ([[metodo-minimos-cuadrados]]) la estiman: 20.08 Ω antes y 35.02 Ω después de la falla sin ruido; 20.04 y 35.10 Ω con ruido. Detalle práctico: la derivada se debe centrar en el punto medio del intervalo (con la derivada hacia adelante salió 21.9 Ω en lugar de 20). Si el parámetro deriva lentamente, la versión con factor de olvido es [[minimos-cuadrados-recursivos]].

## Qué hay que fijar para usarlo

1. Un modelo validado del sistema sano.
2. Una entrada que excite los modos donde puede aparecer la falla ([[senales-de-excitacion-para-identificacion]]).
3. Un umbral y una ventana elegidos con datos sin falla (falsas alarmas) y con fallas simuladas (retardo de detección).
4. Un estimador del parámetro si se quiere aislar el tipo de falla, no solo detectarla.

## Conexión con automatización + IA

Es el esqueleto del mantenimiento predictivo en procesos industriales (bobinados, válvulas, sensores que se degradan). La detección de anomalías de M5 y la fusión de datos de SynchroCity (tesis) siguen la misma lógica con otro tipo de «modelo»: un residuo contra lo que se espera y un umbral que balancea falsas alarmas y fallas perdidas. Con un modelo aprendido (redes, procesos gaussianos) en lugar de uno físico, el esquema se mantiene.

## Fuentes

- Apuntes manuscritos de Efraín (hoja 4: `ẋ = A·x + B·u + Ψ·f(t)`, «matriz de falla») y [`RLC_L6_falla_y_residuo.m`](<../../M7_Modelado e identificacion/Practicas/RLC/RLC_L6_falla_y_residuo.m>), `modeloRLC_falla.m`, `modeloRLC_falla_control.m` de [[practica-rlc-espacio-de-estados]].

## Ver también

[[validacion-de-modelos]], [[espacio-de-estados]], [[control-por-realimentacion-de-estados]], [[metodo-minimos-cuadrados]], [[minimos-cuadrados-recursivos]], [[observadores-de-estado]]

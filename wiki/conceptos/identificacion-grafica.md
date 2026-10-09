---
tipo: concepto
modulo: [M7]
tags: [identificacion-grafica, fopdt, ziegler-nichols]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 2
estado: activo
---

# Identificación gráfica (sistemas FOPDT)

Métodos gráficos para estimar los parámetros de un sistema de **primer orden con tiempo muerto (FOPDT)** a partir de su respuesta a un escalón, sin pasar por [[metodo-minimos-cuadrados]].

```
Gp(s) = Y(s)/U(s) = K·e^(-θs) / (τs + 1)
```

Tres parámetros a estimar: ganancia `K`, tiempo muerto `θ` (dead time), constante de tiempo `τ`.

- **Ganancia `K`** — igual en los tres métodos: `K = ΔY / ΔU` (cambio total en salida / cambio total en entrada).
- **Tiempo muerto `θ`** — tiempo desde el inicio del experimento hasta que la línea base intersecta la tangente en el punto de inflexión.

## Método de Ziegler-Nichols

`τ` = tiempo desde el inicio hasta que la tangente intersecta la línea del 100% (menos `θ`).

## Método de Miller

`τ` = tiempo desde el inicio hasta que la respuesta alcanza 63.2% de su cambio total (menos `θ`).

## Método analítico

Usa dos puntos de la curva de respuesta: al 63.2% (`θ+τ`) y al 28.4% (`θ+τ/3`). Con las dos ecuaciones se resuelve el sistema para `θ` y `τ` sin depender de trazar tangentes a mano — más preciso/reproducible que ZN o Miller.

## Ejemplo aplicado: válvula de control proporcional

Ejercicio guía del curso (slide 22–23, `01_Intro.pdf`): dado `valveProp.txt` (voltaje de control, flujo de salida, posición de válvula, muestreo 1s):

1. Usar voltaje de control como entrada, flujo de salida como salida.
2. Obtener modelos con los tres métodos gráficos (Miller, Analítico, ZN).
3. Validar gráficamente contra la serie completa.
4. Diseñar un lazo cerrado de control del servomecanismo para regular la posición de la válvula (repetir 1/3/4 usando posición de válvula como salida).

**Este ejercicio ya está resuelto en el vault** — ver [[proyecto-identificacion-valvula-control]] para el detalle completo (datos, resultados numéricos de los 3 métodos sobre flujo y posición, modelo de diseño, sintonía PID y hallazgos de no linealidad/histéresis). Resumen: sobre este sistema, **Miller da el mejor ajuste** (FIT 56.6% en flujo, 72.2% en posición) y **Ziegler-Nichols el peor** (sobreestima τ porque asume una respuesta puramente exponencial, cuando en realidad el servomecanismo está limitado en velocidad — responde como una rampa, no una exponencial).

## Fuentes

- [`M7_Modelado e identificacion/01_Intro.pdf`](<../../M7_Modelado e identificacion/01_Intro.pdf>) (slides 13–23)
- [`M7_Modelado e identificacion/Practicas/Valve/valve_id_matlab/`](<../../M7_Modelado e identificacion/Practicas/Valve/valve_id_matlab/>), [`valve_id_julia/`](<../../M7_Modelado e identificacion/Practicas/Valve/valve_id_julia/>) (READMEs, resultados del ejercicio resuelto)

## Ver también

[[identificacion-de-sistemas]], [[metodo-minimos-cuadrados]], [[proyecto-identificacion-valvula-control]], [[sintonia-pid]], [m7-modelado-identificacion](../modulos/m7-modelado-identificacion.md)

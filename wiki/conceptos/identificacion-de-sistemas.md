---
tipo: concepto
modulo: [M7]
tags: [identificacion-de-sistemas, control]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Identificación de sistemas

Construcción de modelos matemáticos de sistemas dinámicos a partir de datos observados (entrada/salida), en vez de derivarlos analíticamente desde primeros principios. Profesor: [[luis-ismael-minchala]].

## Proceso (4 pasos, enfoque experimental)

1. **Adquirir datos** de entrada/salida bajo un protocolo experimental.
2. **Seleccionar la estructura del modelo** — la parte más importante y más difícil del proceso.
3. **Estimar los parámetros** del modelo (ver [[metodo-minimos-cuadrados]]).
4. **Validar el modelo** identificado.

Si la validación falla, se revisa (dato, estructura o criterio) y se repite — es un ciclo, no un proceso lineal: *Datos → Selección de modelo → Estimación de parámetros → Validación → ¿Modelo preciso? → Sí: usar (diseño de control / pronóstico) / No: revisar.*

## Formulación base (regresión lineal en los parámetros)

Para un modelo lineal genérico:

```
y(t) = -a1·y(t-1) - ... - an·y(t-n) + b1·u(t-1) + ... + bm·u(t-m)
```

se reescribe como `y(t) = φ(t)ᵀ·θ`, con `θ = [a1...an b1...bm]ᵀ` el vector de parámetros y `φ(t)` el vector de regresores (valores pasados de `y` y `u`). El valor calculado se llama `ŷ(t|θ)` para enfatizar que depende de la elección de `θ`. Esta es la formulación que subyace a [[metodo-minimos-cuadrados]] y a toda la [[modelos-lineales-de-series-temporales|familia de modelos lineales]].

## Caja negra vs. caja gris

- **Caja negra (black box):** los parámetros del modelo son solo "perillas de ajuste" sin interpretación física.
- **Caja gris (gray box):** los parámetros tienen interpretación física directa (p.ej. ganancia, constante de tiempo).

## Idea clave (Ljung)

> Un modelo nunca puede aceptarse como descripción final del sistema. Se lo considera "suficientemente bueno" para los aspectos de interés, no como la verdad.

Un modelo puede ser deficiente porque: el procedimiento numérico no encontró el óptimo, el criterio elegido no era el adecuado, la estructura elegida no contenía ninguna descripción "suficientemente buena", o los datos no eran suficientemente informativos.

## Fuentes

- [`M7_Modelado e identificacion/01_Intro.pdf`](<../../M7_Modelado e identificacion/01_Intro.pdf>) (slides 1–9, 53–54)

## Ver también

[[metodo-minimos-cuadrados]], [[identificacion-grafica]], [[modelos-lineales-de-series-temporales]], [[calidad-del-modelo-y-diseno-experimental]], [m7-modelado-identificacion](../modulos/m7-modelado-identificacion.md)

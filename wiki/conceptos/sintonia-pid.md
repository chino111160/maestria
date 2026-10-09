---
tipo: concepto
modulo: [M7]
tags: [pid, control, sintonia, imc]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Sintonía de controladores PID (a partir de un modelo FOPDT)

Una vez identificado un modelo FOPDT (`K`, `τ`, `θ`, ver [[identificacion-grafica]]), estas reglas convierten esos tres parámetros en las ganancias de un PID (`Kc`, `Ti`, `Td`).

## Reglas de sintonía

- **IMC-PID / IMC-PI** (Internal Model Control / λ-tuning): parametrizadas por `λ`, la constante de tiempo deseada en lazo cerrado. `λ` grande → respuesta más lenta y robusta; `λ` chico → más rápida pero más oscilatoria. En la práctica es la regla más fácil de ajustar a un compromiso velocidad/robustez deseado.
- **Ziegler-Nichols (ZN-PID / ZN-PI)**: reglas clásicas basadas directamente en `K`, `τ`, `θ`. Tienden a ser agresivas — buena ganancia pero poco margen, especialmente cuando `θ/τ` no es pequeño o el actuador está limitado.
- **Cohen-Coon**: similar a ZN pero pensada para procesos con `θ/τ` relativamente grande; en la práctica también puede quedar agresiva si el actuador tiene limitaciones no capturadas por el modelo (ver ejemplo en [[proyecto-identificacion-valvula-control]]).

## Índices de desempeño en lazo cerrado

- **OS** (overshoot / sobreimpulso, %)
- **tr** (tiempo de subida)
- **ts** (tiempo de asentamiento, típicamente al 2%)
- **ess** (error en estado estacionario)
- **IAE** (integral del error absoluto) — métrica agregada para comparar sintonías entre sí

## Detalles prácticos de implementación de un PID discreto

- **Saturación del actuador**: límites físicos (p.ej. 0–10 V) deben simularse explícitamente, no solo el PID ideal.
- **Filtro derivativo** (parámetro `N`): la acción derivativa pura amplifica ruido de alta frecuencia; se filtra con un polo adicional.
- **Derivada sobre la medida, no sobre el error**: evita el *derivative kick* (pico espurio en la salida del controlador cuando cambia el setpoint).
- **Anti-windup por back-calculation**: cuando el actuador satura, el término integral se "recalcula hacia atrás" para no seguir acumulando error — sin esto el sistema se vuelve muy lento en recuperar el control tras una saturación prolongada.

## Ejemplo aplicado

Ver [[proyecto-identificacion-valvula-control]] — comparación numérica completa de las 5 reglas sobre el mismo modelo FOPDT, donde IMC-PID resulta claramente superior (menor sobreimpulso e IAE) frente a ZN y Cohen-Coon, que saturan el actuador.

## Fuentes

- [`M7_Modelado e identificacion/Practicas/Valve/valve_id_matlab/`](<../../M7_Modelado e identificacion/Practicas/Valve/valve_id_matlab/>) y [`valve_id_julia/`](<../../M7_Modelado e identificacion/Practicas/Valve/valve_id_julia/>) (`s04_posicion_y_control.m` / `04_posicion_y_control.jl`)

## Ver también

[[identificacion-grafica]], [[proyecto-identificacion-valvula-control]], [[identificacion-de-sistemas]]

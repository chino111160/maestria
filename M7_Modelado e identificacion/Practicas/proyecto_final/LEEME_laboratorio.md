# Proyecto final (plataforma A: EPC + myDAQ, motor DC) — guía para el laboratorio

Variable a estimar: **velocidad** (con mejor resolución que el conteo directo) y **carga mecánica** (freno), modelada como
una perturbación equivalente en la entrada `d` (voltios; un freno quita voltaje, `d < 0`).

## Cableado (distinto al de las Prácticas 2–5: el encoder va al contador `ctr0`)

| myDAQ | EPC |
|---|---|
| `AO0` | MOTOR DC IN |
| **`ctr0`** (terminal del contador 0; se muestra al correr `pf_io_hardware`) | ENCODER MDC |
| `AGND` | **GND** del EPC (cable aparte, obligatorio) |

Motor **libre** (sin freno) salvo cuando el programa lo indique. Fuente de 12 V al final; terminar siempre con 0 V en `ao0`.

## Orden de trabajo (MATLAB en la carpeta `proyecto_final`)

1. `pf_prueba_hardware` — 8 s. Con 0 V deben salir ~0 pulsos por ventana y con 2 V ~25; el periodo debe ser ~20 ms.
   Si los pulsos no cambian con el voltaje, revisar AGND–GND y el cable del encoder al terminal de `ctr0`.
2. `pf_calibracion` — 14 s a 2 V, motor libre. Guarda `pf_calibracion.mat` (w0 y R).
3. `pf_escenario_en_linea` — 60 s. Avisa con texto y pitido cuándo aplicar el freno (suave a 16–20 s, **fuerte** a 46–50 s;
   gradual, máx. 5 s). Guarda `epc_pf_escenario.mat`. Repetirlo 2–3 veces si el freno salió mal (el archivo se sobrescribe:
   renombrar el bueno).
4. `pf_analisis_escenario` — sin equipo: temporización, RMSE, NIS, blancura, d estimada, barrido de Q y figuras.

Para el video de respaldo (máx. 3 min): mostrar el equipo, la pantalla de MATLAB y el reloj.

## Qué se puede hacer sin equipo

- `pf_avance_offline` — Kalman aumentado sobre los datos reales de las Prácticas 4 y 5 (hito del avance).
- `pf_probar_simulado` — prueba del código contra un motor **simulado** (~1 min). Esos datos **no** son del proyecto y no
  deben presentarse como resultados experimentales.
- `pf_validacion_motor` — validación consolidada del modelo identificado (Prácticas 3–5).

## Archivos

`pf_modelo_aumentado` (modelo y ganancia estacionaria) · `kf_paso` (un paso del filtro, el mismo en línea y fuera de línea) ·
`kf_offline` · `pf_kf_lazo` (lazo en tiempo real) · `pf_io_hardware` / `pf_io_simulado` · `pf_perfil` (escenario) ·
`pf_referencia` (referencia fuera de línea) · `pf_metricas` (RMSE, NIS, blancura).

Requiere: System Identification, Control System, Data Acquisition Toolbox (y Signal Processing, opcional).

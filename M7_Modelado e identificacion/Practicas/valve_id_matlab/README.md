# Identificación gráfica de una válvula de control — MATLAB

Resolución completa del ejercicio *"Example. Graphical identification of a control valve"*
(Introduction to system identification, L. I. Minchala) en **MATLAB**.
No necesita ningún toolbox: todo está resuelto con MATLAB base.

```
valve_id_matlab/
├── +valveid/                     paquete con toda la logica reutilizable
│   ├── cargar_datos.m            lectura del archivo
│   ├── indices_escalon.m         deteccion de los escalones
│   ├── segmento_escalon.m
│   ├── media_movil.m             suavizado
│   ├── derivada.m
│   ├── analizar_escalon.m        construccion grafica (tangente, 28.3 %, 63.2 %)
│   ├── modelos_fopdt.m           Miller / Analitico / Ziegler-Nichols
│   ├── simular.m                 simulacion FOPDT (ecuacion en diferencias)
│   ├── metricas.m                RMSE, MAE, FIT %, R2
│   ├── tabla_metricas.m
│   ├── tf_continua.m, tf_discreta.m
│   ├── sintonizar.m              reglas de sintonia PID
│   ├── simular_lazo_cerrado.m    PID discreto + saturacion + anti-windup
│   ├── indices_desempeno.m       OS, tr, ts, ess, IAE
│   └── fopdt_tf.m                OPCIONAL (Control System Toolbox)
├── data/valveProp.xlsx           datos de respuesta al escalon
├── data/valveProp.csv            el mismo archivo en CSV (por si tu MATLAB
│                                 no lee Excel, o si usas GNU Octave)
├── s01_datos.m                   inciso 1 y 2  — lectura y exploracion
├── s02_identificacion_flujo.m    inciso 3      — Miller, Analitico, ZN
├── s03_validacion_flujo.m        inciso 4      — validacion con la serie completa
├── s04_posicion_y_control.m      inciso 5      — servomecanismo + PID
├── run_all.m                     ejecuta todo de corrido
└── figs/                         figuras generadas (.png)
```

---

## 1. Cómo ejecutarlo

1. Descomprime la carpeta y ábrela en MATLAB (*Current Folder* → esa carpeta).
2. Ejecuta cualquiera de estas opciones:

   ```matlab
   >> run_all                    % los cuatro incisos de corrido
   ```

   o abre `s01_datos.m` y pulsa **Run** (F5). Cada script se puede ejecutar por
   secciones con **Ctrl+Enter** (`%%` separa las secciones), que es la forma
   cómoda de ir viendo cada gráfica.

3. Las figuras se guardan automáticamente en `figs/`.

> El paquete `+valveid` se resuelve solo con que la carpeta del proyecto esté en
> el path; cada script hace `addpath` de su propia carpeta, así que funciona
> aunque lo ejecutes desde otro sitio.
>
> Si tu MATLAB no logra abrir el `.xlsx`, cambia en los scripts
> `valveProp.xlsx` por `valveProp.csv` y listo. **Este proyecto también corre
> tal cual en GNU Octave** (probado en Octave 8.4) usando el `.csv`.

---

## 2. Qué hace cada inciso

### Inciso 1 — Lectura del archivo (`s01_datos.m`)

`valveid.cargar_datos` devuelve las tres señales ya identificadas:

| Columna | Variable | Símbolo | Unidad |
|---|---|---|---|
| 1 | Voltaje de control (entrada) | `u` | V |
| 2 | Flujo de salida (respuesta, incisos 2–4) | `q` | l/min |
| 3 | Posición de la válvula (respuesta, inciso 5) | `x` | rad |

El registro tiene **501 muestras** con `Ts = 1 s` (0 … 500 s) y el voltaje toma
los niveles 2, 3, 4, 5 y 6 V. El script lista los 10 escalones del experimento.

### Incisos 2 y 3 — Identificación gráfica (`s02_identificacion_flujo.m`)

Se usa el **escalón #3** (`k = 132`, aplicado en `t = 130 s`, 2 V → 6 V) porque
viene precedido de un tramo estacionario largo y limpio. Como el flujo es
ruidoso (σ ≈ 0.04 l/min), la pendiente se estima sobre la señal suavizada con
una media móvil de 9 muestras (parámetro `VENTANA`).

Los tres métodos, tal como están implementados en `valveid.modelos_fopdt`:

| Método | θ (tiempo muerto) | τ (constante de tiempo) |
|---|---|---|
| **Ziegler–Nichols** (tangente) | corte de la tangente con la línea base | entre los dos cortes de la tangente (base y valor final) |
| **Miller** | igual que ZN | `t(63.2 %) − θ` |
| **Analítico** (dos puntos, Smith) | `t(63.2 %) − τ` | `1.5·(t(63.2 %) − t(28.3 %))` |

La ganancia es siempre `K = Δy/Δu`.

> Si tu docente define alguno distinto, solo hay que editar
> `+valveid/modelos_fopdt.m`; el resto del código no cambia.

### Inciso 4 — Validación gráfica (`s03_validacion_flujo.m`)

Cada FOPDT se simula con el **voltaje real completo** (las 501 muestras) usando
la discretización exacta con retenedor de orden cero:

```
a = exp(-Ts/tau);   d = round(theta/Ts);
y(k+1) = a*y(k) + (1-a)*( y0 + K*(u(k-d) - u0) );
```

y se compara contra el flujo medido con RMSE, MAE, FIT (%) y R².

### Inciso 5 — Servomecanismo y lazo cerrado (`s04_posicion_y_control.m`)

Repite pasos 1, 3 y 4 con la **posición** como salida, escoge el modelo de mejor
ajuste y sintoniza el PID con cinco reglas (IMC-PID, IMC-PI, ZN-PID, ZN-PI,
Cohen–Coon). El lazo cerrado se simula con:

* saturación del actuador **0 – 10 V**,
* filtro derivativo (`N = 10`),
* derivada sobre la medida (evita el *derivative kick*),
* anti-windup por *back-calculation*.

Al final del script hay un bloque comentado con el equivalente en **Control
System Toolbox** (`tf`, `pid`, `feedback`, `step`, `margin`) por si lo tienes y
quieres contrastar.

---

## 3. Resultados que deberías obtener

Estos números salieron de ejecutar el proyecto sobre tu archivo.

**Flujo de salida** — escalón 2 V → 6 V aplicado en t = 130 s
`y0 = 1.8379 l/min`, `yinf = 2.7416 l/min`, **`K = 0.2259 (l/min)/V`**,
`t(28.3 %) = 7.74 s`, `t(63.2 %) = 13.11 s`, pendiente máxima `0.0714 (l/min)/s`.

| Método | K | τ [s] | θ [s] | RMSE | FIT % | R² |
|---|---|---|---|---|---|---|
| Miller | 0.2259 | 8.522 | 4.590 | 0.1659 | **56.59** | 0.8116 |
| Analítico | 0.2259 | 8.059 | 5.053 | 0.1664 | 56.46 | 0.8105 |
| Ziegler–Nichols | 0.2259 | 12.662 | 4.590 | 0.1758 | 54.00 | 0.7884 |

**Posición de la válvula** — mismo escalón
`x0 = 1.9246 rad`, `xinf = 5.8734 rad`, **`K = 0.9872 rad/V`**,
`t(28.3 %) = 8.81 s`, `t(63.2 %) = 16.32 s`, pendiente máxima `0.1873 rad/s`.

| Método | K | τ [s] | θ [s] | RMSE | FIT % | R² |
|---|---|---|---|---|---|---|
| Miller | 0.9872 | 13.321 | 3.003 | 0.4152 | **72.15** | 0.9225 |
| Analítico | 0.9872 | 11.265 | 5.059 | 0.4260 | 71.43 | 0.9184 |
| Ziegler–Nichols | 0.9872 | 21.080 | 3.003 | 0.7136 | 52.14 | 0.7710 |

Modelo de diseño (Miller):

```
          0.9872 * exp(-3.003 s)
Gx(s) = --------------------------      [rad / V]
             13.321 s + 1
```

Desempeño en lazo cerrado (escalón de 1.92 → 4.00 rad, actuador 0–10 V):

| Sintonía | Kc | Ti [s] | Td [s] | OS [%] | ts 2 % [s] | IAE |
|---|---|---|---|---|---|---|
| **IMC-PID** (λ = 2.66) | **2.650** | **14.82** | **1.35** | **3.9** | **33** | **15.1** |
| IMC-PI (λ = 2.66) | 2.381 | 13.32 | – | 12.5 | 20 | 15.5 |
| ZN-PID | 5.393 | 6.01 | 1.50 | 19.7 | 62 | 17.9 |
| ZN-PI | 4.045 | 10.00 | – | 48.1 | 47 | 22.0 |
| Cohen–Coon | 6.340 | 6.91 | 1.06 | 21.7 | 109 | 31.8 |

*(Los números pueden variar en la última cifra si cambias `VENTANA`,
`N_ESCALON` o `frac_ss`; el script imprime siempre los valores exactos.)*

---

## 4. Cuatro cosas que conviene comentar en el informe

1. **La válvula es no lineal.** Los valores estacionarios del flujo son
   1.87 (2 V), 2.38 (3 V), 2.45–2.57 (4 V), 2.61 (5 V) y 2.75 l/min (6 V):
   la característica satura. La ganancia entre 2 y 3 V es ≈ 0.51, mientras que
   entre 2 y 6 V es ≈ 0.23. Un solo FOPDT solo vale alrededor del punto de
   operación en el que se identificó.

2. **Hay histéresis.** A 4 V el flujo se estabiliza en 2.45 l/min si se llega
   subiendo desde 2 V, y en 2.57 l/min si se llega bajando desde 6 V.

3. **El servomecanismo está limitado en velocidad (*slew rate*).** La posición
   sube con pendiente casi constante ≈ 0.18 rad/s, independientemente del tamaño
   del escalón. Por eso el método de la tangente (ZN) sobreestima τ: la respuesta
   real es una rampa, no una exponencial. El FOPDT sirve para diseñar el PID,
   pero no se le puede exigir al lazo cerrado más velocidad de la que el actuador
   puede entregar.

4. **ZN y Cohen–Coon quedan demasiado agresivos aquí.** Con `Ts = 1 s` y
   `θ = 3 s` la relación θ/τ y el muestreo limitan cuánta ganancia se puede
   meter: en la simulación esas dos sintonías quedan muy oscilatorias y saturan
   el actuador, mientras que IMC/λ-tuning da una respuesta limpia. Es un buen
   punto de discusión, no un error del código.

---

## 5. Parámetros que puedes tocar

| Dónde | Qué | Efecto |
|---|---|---|
| `N_ESCALON` (s02–s04) | cuál de los 10 escalones se usa | identifica en otro punto de operación |
| `VENTANA` | ancho de la media móvil | 9–15 para el flujo (ruidoso), 3–5 para la posición |
| `frac_ss` en `analizar_escalon` | fracción final del tramo usada como `yinf` | robustez del valor estacionario |
| `lambda` (3er argumento de `sintonizar`) | constante de tiempo deseada en lazo cerrado | ↑ λ = más lento y robusto, ↓ λ = más rápido y oscilatorio |
| `UMIN`, `UMAX` (s04) | límites del actuador | activa/desactiva la saturación |
| `ref` (s04) | perfil de referencia de posición | prueba otros escalones o una rampa |

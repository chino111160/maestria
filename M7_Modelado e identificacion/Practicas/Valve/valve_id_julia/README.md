# Identificación gráfica de una válvula de control — Julia + VSCode

Resolución completa del ejercicio *"Example. Graphical identification of a control valve"*
(Introduction to system identification, L. I. Minchala) usando **Julia**.

```
valve_id_julia/
├── Project.toml                  entorno y dependencias
├── data/valveProp.xlsx           datos de respuesta al escalón
├── src/ValveID.jl                módulo con toda la lógica reutilizable
├── scripts/
│   ├── 01_datos.jl               inciso 1 y 2  — lectura y exploración
│   ├── 02_identificacion_flujo.jl inciso 3     — Miller, Analítico, ZN
│   ├── 03_validacion_flujo.jl    inciso 4      — validación con la serie completa
│   ├── 04_posicion_y_control.jl  inciso 5      — servomecanismo + PID
│   └── run_all.jl                ejecuta todo de corrido
└── figs/                         figuras generadas (.png)
```

---

## 1. Puesta en marcha en VSCode

1. Instala **Julia** (https://julialang.org/downloads/) y la extensión
   **Julia** de julialang en VSCode.
2. Abre la carpeta `valve_id_julia` en VSCode (`Archivo → Abrir carpeta…`).
   El archivo `.vscode/settings.json` ya apunta el entorno de Julia a esta carpeta.
3. Abre la terminal de Julia integrada (`Ctrl+Shift+P` → `Julia: Start REPL`,
   o `Alt+J Alt+O`) y la primera vez ejecuta:

   ```julia
   ] activate .          # entra al modo Pkg con ']' y activa el proyecto
   ] instantiate         # descarga XLSX, Plots, etc. (tarda unos minutos)
   ```

   (`Retroceso` sale del modo Pkg.)

4. Ejecuta los scripts. Tres formas equivalentes:

   * Abre `scripts/01_datos.jl` y pulsa **`Ctrl+F5`** (ejecutar archivo), o
   * ejecuta bloque por bloque con **`Shift+Enter`** (así ves cada gráfica), o
   * desde el REPL:

     ```julia
     include("scripts/run_all.jl")
     ```

> La primera ejecución es lenta porque Julia precompila `Plots`. A partir de la
> segunda, todo corre en un par de segundos. Mantén el REPL abierto.

---

## 2. Qué hace cada inciso

### Inciso 1 — Lectura del archivo (`01_datos.jl`)

`cargar_datos` lee el `.xlsx` (también acepta `.txt`/`.csv` con `readdlm`) y
devuelve las tres señales ya identificadas:

| Columna | Variable | Símbolo | Unidad |
|---|---|---|---|
| 1 | Voltaje de control (entrada) | `u` | V |
| 2 | Flujo de salida (respuesta, incisos 2–4) | `q` | l/min |
| 3 | Posición de la válvula (respuesta, inciso 5) | `x` | rad |

El registro tiene **501 muestras** con `Ts = 1 s` (0 … 500 s) y el voltaje toma
los niveles 2, 3, 4, 5 y 6 V. El script lista los 10 escalones del experimento.

### Incisos 2 y 3 — Identificación gráfica (`02_identificacion_flujo.jl`)

Se usa el **escalón #3** (`k = 132`, aplicado en `t = 130 s`, 2 V → 6 V) porque está
precedido por un tramo estacionario largo y limpio. Como el flujo es ruidoso
(σ ≈ 0.04 l/min), la pendiente se estima sobre la señal suavizada con una media
móvil de 9 muestras (parámetro `VENTANA`).

Los tres métodos, tal como están implementados en `modelos_fopdt`:

| Método | θ (tiempo muerto) | τ (constante de tiempo) |
|---|---|---|
| **Ziegler–Nichols** (tangente) | corte de la tangente con la línea base | entre los dos cortes de la tangente (base y valor final) |
| **Miller** | igual que ZN | `t(63.2 %) − θ` |
| **Analítico** (dos puntos, Smith) | `t(63.2 %) − τ` | `1.5·(t(63.2 %) − t(28.3 %))` |

La ganancia es siempre `K = Δy/Δu`.

> Si tu docente define alguno distinto, solo hay que editar `modelos_fopdt`
> en `src/ValveID.jl`; el resto del código no cambia.

### Inciso 4 — Validación gráfica (`03_validacion_flujo.jl`)

Cada FOPDT se simula con el **voltaje real completo** (los 501 datos) usando la
discretización exacta con retenedor de orden cero:

```
a = exp(−Ts/τ),  d = round(θ/Ts)
y[k+1] = a·y[k] + (1 − a)·( y₀ + K·(u[k−d] − u₀) )
```

y se compara contra el flujo medido con RMSE, MAE, FIT (%) y R².

### Inciso 5 — Servomecanismo y lazo cerrado (`04_posicion_y_control.jl`)

Repite pasos 1, 3 y 4 con la **posición** como salida, escoge el modelo de mejor
ajuste y sintoniza el PID con cinco reglas (IMC-PID, IMC-PI, ZN-PID, ZN-PI,
Cohen–Coon). El lazo cerrado se simula con:

* saturación del actuador **0 – 10 V**,
* filtro derivativo (`N = 10`),
* derivada sobre la medida (evita el *derivative kick*),
* anti-windup por *back-calculation*.

---

## 3. Resultados que deberías obtener

**Flujo de salida** — escalón 2 V → 6 V aplicado en t = 130 s
`y₀ = 1.838 l/min`, `y∞ = 2.742 l/min`, **`K = 0.2259 (l/min)/V`**,
`t(28.3 %) = 7.74 s`, `t(63.2 %) = 13.11 s`.

| Método | K | τ [s] | θ [s] | RMSE | FIT % | R² |
|---|---|---|---|---|---|---|
| Miller | 0.2259 | 8.52 | 4.59 | 0.166 | **56.6** | 0.812 |
| Analítico | 0.2259 | 8.06 | 5.05 | 0.166 | 56.5 | 0.811 |
| Ziegler–Nichols | 0.2259 | 12.66 | 4.59 | 0.176 | 54.0 | 0.788 |

**Posición de la válvula** — mismo escalón
`x₀ = 1.925 rad`, `x∞ = 5.873 rad`, **`K = 0.9872 rad/V`**,
`t(28.3 %) = 8.81 s`, `t(63.2 %) = 16.32 s`.

| Método | K | τ [s] | θ [s] | RMSE | FIT % | R² |
|---|---|---|---|---|---|---|
| Miller | 0.9872 | 13.32 | 3.00 | 0.415 | **72.2** | 0.923 |
| Analítico | 0.9872 | 11.27 | 5.06 | 0.426 | 71.4 | 0.918 |
| Ziegler–Nichols | 0.9872 | 21.08 | 3.00 | 0.714 | 52.1 | 0.771 |

Modelo de diseño (Miller):

```
            0.9872 · e^(−3.00 s)
Gx(s) = ───────────────────────────      [rad / V]
              13.32 s + 1
```

Sintonía recomendada (IMC-PID con λ = 2.66 s): **Kc ≈ 2.65, Ti ≈ 14.8 s, Td ≈ 1.35 s**,
sobreimpulso ≈ 4 %, error estacionario nulo.

*(Los números pueden variar en la última cifra si cambias `VENTANA`, `N_ESCALON`
o `frac_ss`; el script imprime siempre los valores exactos.)*

---

## 4. Tres cosas que conviene comentar en el informe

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
   real es una rampa, no una exponencial. El FOPDT sigue sirviendo para diseñar
   el PID, pero no se le puede exigir al lazo cerrado más velocidad de la que el
   actuador puede entregar.

---

## 5. Parámetros que puedes tocar

| Dónde | Qué | Efecto |
|---|---|---|
| `N_ESCALON` (scripts 02–04) | cuál de los 10 escalones se usa | identifica en otro punto de operación |
| `VENTANA` | ancho de la media móvil | 9–15 para el flujo (ruidoso), 3–5 para la posición |
| `frac_ss` en `analizar_escalon` | fracción final del tramo usada como `y∞` | robustez del valor estacionario |
| `lambda` en `sintonizar` | constante de tiempo deseada en lazo cerrado | ↑ λ = más lento y robusto, ↓ λ = más rápido y oscilatorio |
| `UMIN`, `UMAX` (script 04) | límites del actuador | activa/desactiva la saturación |

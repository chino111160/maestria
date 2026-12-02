# Módulo I — Modelamiento básico de procesos y datos industriales

> **Fuente:** temario del módulo I del folleto de Escuela Global (`curso.pdf`, pág. 5; `curso0.pdf`). Los 7 temas siguen el orden del folleto.
> **Cómo leer este documento:** cada tema tiene (1) teoría, (2) un ejemplo de código **ejecutado** — el código y su salida real se insertan automáticamente al generar el documento (`build.py`) — y (3) cómo interpretar la salida.
> **Caso guía de todo el programa:** una línea de embotellado de cinco estaciones (Lavado → Llenado → Tapado → Etiquetado → Empaque) con los datos de `datos/linea_botellas.csv`. Los datos son **sintéticos** (inventados con semilla fija) porque el folleto no entrega datos de planta.

**Objetivo del módulo:** pasar de “una planta que produce” a **una tabla de parámetros y un archivo CSV** que un simulador pueda leer. Sin esos datos limpios no hay gemelo digital.

**Duración sugerida:** semanas 1–2 (4 clases en vivo + estudio propio).

| Semana | Temas del folleto | Entregable |
|---|---|---|
| 1 | 1 Representación de procesos · 2 Estaciones y recursos · 3 Tiempos de producción | Diagrama de flujo con tiempos y recursos |
| 2 | 4 Capacidad · 5 Datos en hojas de cálculo · 6 Preparación de datos · 7 Taller | CSV limpio + tabla de parámetros estocásticos |

---

## 1. Representación básica de procesos productivos

### 1.1 Teoría

**Proceso productivo.** Es una secuencia ordenada de **operaciones** que transforman entradas (materia prima, información) en un producto. Representarlo significa decidir tres cosas: *qué etapas existen*, *en qué orden ocurren* y *cuánto tarda cada una*.

**Identificación de las etapas.** Una etapa es una operación que ocupa un recurso y tiene un tiempo medible. Regla práctica: si no puedes ponerle un cronómetro (o un registro del sistema), todavía no es una etapa sino una agrupación de varias. En nuestra línea: Lavado, Llenado, Tapado, Etiquetado y Empaque.

**Secuencia desde la entrada hasta el producto final.** Dos formas básicas:
- **Flujo en línea (flow shop):** todas las piezas siguen la misma ruta. Es nuestro caso base.
- **Taller (job shop):** cada producto tiene su propia ruta (se verá en el módulo III).

**Diagramas de flujo.** Un diagrama de bloques (etapa → flecha → etapa) con el tiempo de cada etapa es suficiente para empezar. Se interpretan de izquierda a derecha; el bloque con el tiempo mayor es el candidato a restricción. Herramientas: diagrams.net, Mermaid o, como en este documento, `matplotlib`.

**Tiempo de ciclo.** Hay dos significados que conviene no mezclar:
1. *Tiempo de ciclo de una etapa* (cycle time, $t_i$): lo que tarda esa etapa en procesar una unidad.
2. *Tiempo de ciclo de la línea*: cada cuánto sale una unidad terminada. En una línea en serie con una máquina por etapa es el **máximo** de los $t_i$:

$$ C = \max_i t_i \qquad \text{tasa de salida} = \frac{60}{C}\ \text{u/h} $$

No es la suma de los tiempos: la suma es el **tiempo de flujo** (cuánto tarda *una* unidad en cruzar toda la línea sin esperar). Mientras una unidad se etiqueta, la siguiente ya se está tapando: las etapas trabajan en paralelo sobre unidades distintas.

**Takt time.** Es el ritmo que exige el cliente:

$$ T_{takt} = \frac{\text{tiempo disponible}}{\text{demanda}} $$

La línea cumple la demanda si $C \le T_{takt}$. Si $C > T_{takt}$ la producción no alcanza aunque nadie falle.

**Tiempos de preparación (setups) y SMED.** El *setup* es el tiempo no productivo para cambiar de un producto/formato a otro (limpieza, ajustes de guías, cambio de rollo de etiquetas). *SMED* (Single-Minute Exchange of Die) es la técnica de reducirlos separando las tareas que se pueden hacer con la máquina en marcha (setup externo) de las que exigen pararla (interno). Si el setup es $S$ y se produce en lotes de $n$ unidades, el tiempo efectivo por unidad es $C + S/n$.

**Disponibilidad de máquina y tasas de salida.** Una máquina no trabaja todo el tiempo: se descompone y se repara. Con $MTBF$ (tiempo medio entre fallas) y $MTTR$ (tiempo medio de reparación):

$$ A = \frac{MTBF}{MTBF + MTTR} \qquad \text{tasa real} = \frac{60}{C}\cdot A $$

### 1.2 Ejemplo ejecutado

**Código** (`modulo1/m1_1_flujo_ciclo.py`)

```python
# Representacion de un proceso: etapas, secuencia, tiempos de ciclo, setup (SMED) y tasa de salida
import math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

etapas = [("Lavado", 1.2), ("Llenado", 1.8), ("Tapado", 1.5), ("Etiquetado", 2.4), ("Empaque", 1.4)]
print("Secuencia:", " -> ".join(n for n, _ in etapas))
print(f"Suma de tiempos de proceso (tiempo de flujo sin esperas): {sum(t for _, t in etapas):.1f} min/unidad")

ciclo_linea = max(t for _, t in etapas)          # una unidad sale cada 'ciclo' (la etapa mas lenta manda)
print(f"Tiempo de ciclo de la linea = etapa mas lenta = {ciclo_linea} min  -> {60/ciclo_linea:.1f} u/h")

demanda, tiempo_disp = 200, 480
takt = tiempo_disp / demanda
print(f"Takt time = {tiempo_disp}/{demanda} = {takt:.2f} min  -> {'CUMPLE' if ciclo_linea <= takt else 'NO CUMPLE'} la demanda")

# SMED: setup en Etiquetado = 8 min cada cambio de formato, lotes de 50 unidades
for setup in (8, 4):
    t_lote = 50 * ciclo_linea + setup
    print(f"Setup {setup} min: tiempo efectivo/unidad = {t_lote/50:.3f} min, tasa = {50/t_lote*60:.2f} u/h")

# Disponibilidad de maquina y tasa de salida
mtbf, mttr = 360, 25
A = mtbf / (mtbf + mttr)
print(f"Disponibilidad Etiquetado = {mtbf}/({mtbf}+{mttr}) = {A:.3f} -> tasa de salida real = {60/ciclo_linea*A:.2f} u/h")

fig, ax = plt.subplots(figsize=(9, 1.8))
for i, (n, t) in enumerate(etapas):
    ax.add_patch(plt.Rectangle((i * 1.8, 0), 1.4, 1, fc="#4c78a8" if t < ciclo_linea else "#e45756", ec="k"))
    ax.text(i * 1.8 + 0.7, 0.62, n, ha="center", color="w", fontsize=9, weight="bold")
    ax.text(i * 1.8 + 0.7, 0.25, f"{t} min", ha="center", color="w", fontsize=9)
    if i < len(etapas) - 1:
        ax.annotate("", xy=((i + 1) * 1.8, .5), xytext=(i * 1.8 + 1.4, .5), arrowprops=dict(arrowstyle="->"))
ax.set_xlim(-.1, 9.2); ax.set_ylim(-.1, 1.1); ax.axis("off")
plt.savefig("figs/m1_flujo.png", dpi=130, bbox_inches="tight")
```

**Salida real**

```text
Secuencia: Lavado -> Llenado -> Tapado -> Etiquetado -> Empaque
Suma de tiempos de proceso (tiempo de flujo sin esperas): 8.3 min/unidad
Tiempo de ciclo de la linea = etapa mas lenta = 2.4 min  -> 25.0 u/h
Takt time = 480/200 = 2.40 min  -> CUMPLE la demanda
Setup 8 min: tiempo efectivo/unidad = 2.560 min, tasa = 23.44 u/h
Setup 4 min: tiempo efectivo/unidad = 2.480 min, tasa = 24.19 u/h
Disponibilidad Etiquetado = 360/(360+25) = 0.935 -> tasa de salida real = 23.38 u/h
```

![m1_flujo](figs/m1_flujo.png)

**Cómo leer la salida**
- La suma (8.3 min) es lo que tarda *una* unidad en cruzar; el ciclo de la línea (2.4 min) lo fija la etapa más lenta, Etiquetado (bloque rojo en la figura): 25 u/h.
- Con una demanda de 200 u en 480 min el takt es exactamente 2.40 min: la línea “cumple” **sin ningún margen**. Cualquier parada la hace fallar.
- Un setup de 8 min cada 50 unidades baja la tasa de 25 a 23.44 u/h; al reducirlo a la mitad (SMED) se recupera hasta 24.19 u/h.
- Con $A = 0.935$ la tasa real de la etiquetadora es 23.38 u/h, menor que el takt exige (25 u/h).

---

## 2. Identificación de estaciones y recursos

### 2.1 Teoría

**Máquinas, equipos y operarios.** Un *recurso* es todo lo que una operación necesita para ejecutarse y que puede estar ocupado. Se clasifican en:
- **Máquinas y equipos:** lavadora, llenadora, etiquetadora…
- **Operarios:** una persona puede atender media máquina (0.5) o varias.
- **Herramental, montacargas, técnicos de mantenimiento:** recursos auxiliares.

**Función de cada estación.** Escribe en una frase qué transforma la estación (“dosifica el líquido”). Si no puedes, la estación probablemente es dos operaciones distintas.

**Recursos compartidos y recursos limitados.**
- *Limitado*: hay menos unidades que las que se necesitarían a la vez (4 operarios para una línea que pide 5).
- *Compartido*: un mismo recurso atiende a varias estaciones (un técnico de setup para Llenado y Etiquetado). Genera **competencia**: si dos estaciones lo piden a la vez, una espera. Esto es justo lo que SimPy modela con `Resource` en el módulo II.

**Cuántas máquinas hacen falta.** Para una demanda $D$ en un tiempo $T$, la estación $i$ necesita

$$ n_i = \left\lceil \frac{D\,t_i}{T} \right\rceil $$

máquinas (sin considerar fallas). Es el primer chequeo de cordura de un diseño.

### 2.2 Ejemplo ejecutado

**Código** (`modulo1/m1_2_estaciones_recursos.py`)

```python
# Estaciones, funciones y recursos (maquinas, operarios, recursos compartidos y limitados)
import math
import pandas as pd

est = pd.DataFrame({
    "estacion":   ["Lavado", "Llenado", "Tapado", "Etiquetado", "Empaque"],
    "maquina":    ["Lavadora L1", "Llenadora LL1", "Tapadora T1", "Etiquetadora E1", "Mesa de empaque"],
    "funcion":    ["Higienizar envase", "Dosificar liquido", "Sellar", "Identificar producto", "Agrupar en cajas"],
    "t_min":      [1.2, 1.8, 1.5, 2.4, 1.4],
    "maquinas":   [1, 1, 1, 1, 2],
    "operarios_por_maq": [0.5, 1, 0.5, 1, 1],
})
est["operarios_totales"] = est.maquinas * est.operarios_por_maq
print(est.to_string(index=False))

print("\nOperarios totales requeridos:", est.operarios_totales.sum())
disponibles = 4
print(f"Operarios disponibles: {disponibles}  -> recurso LIMITADO: faltan {est.operarios_totales.sum()-disponibles:.1f}")

# Recurso compartido: un tecnico de mantenimiento / setup atiende a Llenado y Etiquetado
print("\nRecurso compartido: 1 tecnico de setup atiende Llenado (5 min) y Etiquetado (8 min)")
cambios_por_turno = 6
print(f"Tiempo de tecnico requerido por turno = {cambios_por_turno}*(5+8) = {cambios_por_turno*13} min de 480 ({cambios_por_turno*13/480:.1%})")

# Cuantas maquinas hacen falta para una demanda de 200 u / 480 min (sin considerar fallas)
print("\nMaquinas necesarias para 200 u/turno:")
for r in est.itertuples():
    n = math.ceil(200 * r.t_min / 480)
    print(f"  {r.estacion:<11} {200*r.t_min:6.0f} min de trabajo / 480 -> {n} maquina(s) (tiene {r.maquinas})")
```

**Salida real**

```text
  estacion         maquina              funcion  t_min  maquinas  operarios_por_maq  operarios_totales
    Lavado     Lavadora L1    Higienizar envase    1.2         1                0.5                0.5
   Llenado   Llenadora LL1    Dosificar liquido    1.8         1                1.0                1.0
    Tapado     Tapadora T1               Sellar    1.5         1                0.5                0.5
Etiquetado Etiquetadora E1 Identificar producto    2.4         1                1.0                1.0
   Empaque Mesa de empaque     Agrupar en cajas    1.4         2                1.0                2.0

Operarios totales requeridos: 5.0
Operarios disponibles: 4  -> recurso LIMITADO: faltan 1.0

Recurso compartido: 1 tecnico de setup atiende Llenado (5 min) y Etiquetado (8 min)
Tiempo de tecnico requerido por turno = 6*(5+8) = 78 min de 480 (16.2%)

Maquinas necesarias para 200 u/turno:
  Lavado         240 min de trabajo / 480 -> 1 maquina(s) (tiene 1)
  Llenado        360 min de trabajo / 480 -> 1 maquina(s) (tiene 1)
  Tapado         300 min de trabajo / 480 -> 1 maquina(s) (tiene 1)
  Etiquetado     480 min de trabajo / 480 -> 1 maquina(s) (tiene 1)
  Empaque        280 min de trabajo / 480 -> 1 maquina(s) (tiene 2)
```

**Cómo leer la salida**
- La línea requiere 5 operarios y hay 4: recurso **limitado**, falta 1. Antes de simular ya sabes que algún operario tendrá que “saltar” entre estaciones.
- El técnico compartido pasaría 16.2 % del turno en setups: cualquier retraso suyo se propaga a dos estaciones.
- Etiquetado necesita 480 min de trabajo para 200 u en 480 min disponibles: **100 % de ocupación teórica**. Es la restricción; las demás tienen holgura.

---

## 3. Comprensión de los tiempos de producción

### 3.1 Teoría

**Tiempo de procesamiento por operación** ($t_{proc}$). Tiempo en que el recurso está *transformando* la unidad. Es la parte que agrega valor.

**Tiempo de espera entre estaciones** ($t_{esp}$). Tiempo que la unidad pasa en cola o en tránsito. Es la parte que no agrega valor y suele ser la mayor.

**Tiempo total aproximado del proceso** (tiempo de flujo, *lead time*):

$$ L = \sum_i \left( t_{proc,i} + t_{esp,i} + t_{transp,i} \right) $$

**Eficiencia del flujo** $= \dfrac{\sum t_{proc}}{L}$. Valores de 5–10 % son comunes en plantas sin mejora continua; 50 % es muy bueno.

**Ley de Little** (relaciona tres magnitudes que sí puedes medir):

$$ WIP = \lambda \cdot L $$

con $\lambda$ la tasa de salida (u/min) y $L$ el tiempo de flujo. Es la base de las verificaciones del módulo V.

**Ejercicios con datos proporcionados.** Una orden de $n$ unidades en una línea sin esperas tarda

$$ T_{orden} = \sum_i t_i + (n-1)\max_i t_i $$

(la primera unidad cruza toda la línea; las siguientes salen una cada ciclo).

### 3.2 Ejemplo ejecutado

**Código** (`modulo1/m1_3_tiempos.py`)

```python
# Tiempos de produccion: procesamiento, espera entre estaciones y tiempo total aproximado
import pandas as pd

df = pd.DataFrame({
    "estacion": ["Lavado", "Llenado", "Tapado", "Etiquetado", "Empaque"],
    "t_proceso": [1.2, 1.8, 1.5, 2.4, 1.4],
    "espera_antes": [0.0, 0.6, 0.3, 4.5, 0.4],      # promedio medido en piso (min)
    "transporte": [0.0, 0.2, 0.2, 0.2, 0.3],
})
df["t_total_etapa"] = df.t_proceso + df.espera_antes + df.transporte
print(df.to_string(index=False))

va = df.t_proceso.sum(); total = df.t_total_etapa.sum()
print(f"\nTiempo de procesamiento (valor agregado): {va:.1f} min")
print(f"Tiempo total aproximado (flujo): {total:.1f} min")
print(f"Eficiencia del flujo = {va/total:.1%}  (el resto es espera y transporte)")
print(f"Mayor espera: {df.loc[df.espera_antes.idxmax(), 'estacion']} ({df.espera_antes.max()} min) -> sintoma de cuello de botella")

# Ley de Little: WIP = tasa de salida x tiempo en el sistema
tasa = 60 / 2.4 / 60                      # u/min (limitada por la etapa mas lenta)
print(f"\nLey de Little: WIP = {tasa:.3f} u/min x {total:.1f} min = {tasa*total:.1f} unidades en proceso")

# Ejercicio sencillo con datos proporcionados: orden de 120 unidades
n = 120
t_orden = df.t_proceso.sum() + (n - 1) * df.t_proceso.max()
print(f"\nOrden de {n} unidades sin esperas: {df.t_proceso.sum():.1f} + {n-1}*{df.t_proceso.max()} = {t_orden:.1f} min = {t_orden/60:.2f} h")
```

**Salida real**

```text
  estacion  t_proceso  espera_antes  transporte  t_total_etapa
    Lavado        1.2           0.0         0.0            1.2
   Llenado        1.8           0.6         0.2            2.6
    Tapado        1.5           0.3         0.2            2.0
Etiquetado        2.4           4.5         0.2            7.1
   Empaque        1.4           0.4         0.3            2.1

Tiempo de procesamiento (valor agregado): 8.3 min
Tiempo total aproximado (flujo): 15.0 min
Eficiencia del flujo = 55.3%  (el resto es espera y transporte)
Mayor espera: Etiquetado (4.5 min) -> sintoma de cuello de botella

Ley de Little: WIP = 0.417 u/min x 15.0 min = 6.2 unidades en proceso

Orden de 120 unidades sin esperas: 8.3 + 119*2.4 = 293.9 min = 4.90 h
```

**Cómo leer la salida**
- Solo 55.3 % del tiempo total es proceso; el resto (6.7 min) es espera y transporte. **4.5 de esos minutos se esperan antes de Etiquetado**: la cola delante de la restricción.
- Little: con 0.417 u/min saliendo y 15 min de flujo hay unas 6.2 unidades en proceso.
- Una orden de 120 u tarda 293.9 min (4.9 h) aun sin ninguna falla.

---

## 4. Introducción a la capacidad productiva

### 4.1 Teoría

**Unidades por hora o por turno.** Capacidad *nominal* de una estación con $r$ máquinas iguales:

$$ K_i = \frac{60}{t_i}\, r_i \quad [\text{u/h}] \qquad K_i^{turno} = K_i \cdot \frac{480}{60} $$

**Capacidad efectiva.** Descuenta lo que la máquina pierde por fallas y rechazos:

$$ K_i^{ef} = K_i \cdot A_i \cdot Q_i $$

con $A_i$ la disponibilidad y $Q_i$ la fracción de piezas buenas.

**Comparación entre estaciones.** La capacidad de la línea es la mínima:

$$ K_{linea} = \min_i K_i^{ef} $$

**Identificación inicial de cuellos de botella.** La estación de menor capacidad efectiva es el cuello. Dos advertencias: (1) el cuello nominal y el efectivo pueden ser estaciones distintas; (2) al mejorar el cuello, el “siguiente” (el segundo menor) pasa a mandar — por eso mira siempre el ranking completo, no solo el mínimo.

### 4.2 Ejemplo ejecutado

**Código** (`modulo1/m1_4_capacidad.py`)

```python
# Capacidad productiva: u/h y u/turno por estacion, comparacion y cuello de botella inicial
import pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

p = pd.read_csv("datos/linea_botellas.csv")
TURNO = 480
p["cap_h_nominal"] = 60 / p.tiempo_proceso_min * p.recursos
p["disp"] = p.mtbf_min / (p.mtbf_min + p.mttr_min)
p["cap_h_efectiva"] = p.cap_h_nominal * p.disp * p.calidad
p["cap_turno"] = p.cap_h_efectiva * TURNO / 60
print(p[["estacion", "recursos", "cap_h_nominal", "disp", "calidad", "cap_h_efectiva", "cap_turno"]].round(2).to_string(index=False))

nom = p.loc[p.cap_h_nominal.idxmin(), "estacion"]
efe = p.loc[p.cap_h_efectiva.idxmin(), "estacion"]
print(f"\nCuello nominal: {nom} | cuello efectivo: {efe} | capacidad de la linea = {p.cap_turno.min():.0f} u/turno")
orden = p.sort_values("cap_h_efectiva")
print("Ranking de restriccion:", " < ".join(orden.estacion))
print("Holgura de cada estacion frente al cuello:",
      {r.estacion: f"{r.cap_h_efectiva/orden.cap_h_efectiva.iloc[0]-1:+.0%}" for r in p.itertuples()})

ax = p.set_index("estacion")[["cap_h_nominal", "cap_h_efectiva"]].plot.bar(figsize=(7, 3.5), rot=0)
ax.set_ylabel("unidades por hora"); plt.tight_layout(); plt.savefig("figs/m1_capacidad.png", dpi=130)
```

**Salida real**

```text
  estacion  recursos  cap_h_nominal  disp  calidad  cap_h_efectiva  cap_turno
    Lavado         1          50.00  0.97     0.99           47.90     383.23
   Llenado         1          33.33  0.95     0.97           30.79     246.35
    Tapado         1          40.00  0.98     0.98           38.40     307.20
Etiquetado         1          25.00  0.94     0.96           22.44     179.53
   Empaque         2          85.71  0.98     1.00           83.89     671.10

Cuello nominal: Etiquetado | cuello efectivo: Etiquetado | capacidad de la linea = 180 u/turno
Ranking de restriccion: Etiquetado < Llenado < Tapado < Lavado < Empaque
Holgura de cada estacion frente al cuello: {'Lavado': '+113%', 'Llenado': '+37%', 'Tapado': '+71%', 'Etiquetado': '+0%', 'Empaque': '+274%'}
```

![m1_capacidad](figs/m1_capacidad.png)

**Cómo leer la salida**
- Etiquetado tiene 25 u/h nominales pero **22.44 u/h efectivas**: son 180 u/turno, por debajo de las 200 que pedía el takt del tema 1. Con datos efectivos la línea **no** cumple.
- Ranking: Etiquetado < Llenado < Tapado < Lavado < Empaque. Llenado tiene solo 37 % más capacidad: será el siguiente cuello.
- Empaque tiene dos máquinas y +274 % de holgura: invertir ahí no aumenta la producción.

---

## 5. Organización de datos industriales en hojas de cálculo

### 5.1 Teoría

**Registro de productos, cantidades y tiempos.** Un dato industrial útil responde *qué, cuánto, cuándo y con qué*: producto, cantidad, fecha/turno, estación, minutos.

**Organización en filas y columnas.** La regla de oro (“datos ordenados”, *tidy data*):
1. Cada **fila** es una observación (un lote, un turno).
2. Cada **columna** es una variable (cantidad, minutos…).
3. Una sola tabla por tipo de observación; nada de celdas combinadas ni totales mezclados con los datos.

**Fórmulas básicas.** Equivalentes entre Excel y Pandas:

| Excel | Pandas |
|---|---|
| `=SUMA(C:C)` | `df.cantidad.sum()` |
| `=PROMEDIO(D:D)` | `df.minutos.mean()` |
| `=SUMAR.SI(B:B,"A",C:C)` | `df.loc[df.producto=="A","cantidad"].sum()` |
| `=D2/C2` (arrastrar) | `df.minutos / df.cantidad` |
| Tabla dinámica | `df.groupby(...).agg(...)` |

**Tabla de parámetros del proceso.** Una hoja aparte con una fila por estación y las columnas que el simulador leerá (tiempo medio, desviación, setup, recursos). Es la “ficha técnica” del gemelo.

### 5.2 Ejemplo ejecutado

**Código** (`modulo1/m1_5_datos_hojas.py`)

```python
# Organizacion de datos industriales como en una hoja de calculo (filas = registros, columnas = variables)
import pandas as pd

h = pd.DataFrame({
    "fecha": ["2026-11-02"] * 3 + ["2026-11-03"] * 3,
    "producto": ["A_500ml", "B_1L", "C_sin_etiqueta"] * 2,
    "cantidad": [320, 210, 140, 300, 190, 160],
    "minutos": [155, 128, 80, 148, 118, 91],
})
print(h.to_string(index=False))

# Equivalentes a formulas de Excel
h["min_por_unidad"] = h.minutos / h.cantidad                      # =D2/C2
print("\n=SUMA(C:C)       ->", h.cantidad.sum())
print("=PROMEDIO(D:D)   ->", round(h.minutos.mean(), 1))
print("=SUMAR.SI(B:B,\"A_500ml\",C:C) ->", h.loc[h.producto == "A_500ml", "cantidad"].sum())
print("=MAX(E:E) / =MIN(E:E) ->", round(h.min_por_unidad.max(), 3), "/", round(h.min_por_unidad.min(), 3))

print("\nTabla dinamica (cantidad y tiempo por producto):")
tp = h.groupby("producto").agg(cantidad=("cantidad", "sum"), minutos=("minutos", "sum"), dias=("fecha", "nunique"))
tp["min_por_unidad"] = (tp.minutos / tp.cantidad).round(3)
print(tp)

params = pd.read_csv("datos/linea_botellas.csv")[["estacion", "tiempo_proceso_min", "desv_min", "setup_min", "recursos"]]
print("\nTabla de parametros del proceso (lista para simular):")
print(params.to_string(index=False))
```

**Salida real**

```text
     fecha       producto  cantidad  minutos
2026-11-02        A_500ml       320      155
2026-11-02           B_1L       210      128
2026-11-02 C_sin_etiqueta       140       80
2026-11-03        A_500ml       300      148
2026-11-03           B_1L       190      118
2026-11-03 C_sin_etiqueta       160       91

=SUMA(C:C)       -> 1320
=PROMEDIO(D:D)   -> 120.0
=SUMAR.SI(B:B,"A_500ml",C:C) -> 620
=MAX(E:E) / =MIN(E:E) -> 0.621 / 0.484

Tabla dinamica (cantidad y tiempo por producto):
                cantidad  minutos  dias  min_por_unidad
producto                                               
A_500ml              620      303     2           0.489
B_1L                 400      246     2           0.615
C_sin_etiqueta       300      171     2           0.570

Tabla de parametros del proceso (lista para simular):
  estacion  tiempo_proceso_min  desv_min  setup_min  recursos
    Lavado                 1.2      0.15          0         1
   Llenado                 1.8      0.30          5         1
    Tapado                 1.5      0.20          0         1
Etiquetado                 2.4      0.40          8         1
   Empaque                 1.4      0.20          0         2
```

**Cómo leer la salida**
- Cada línea `=…` imprime el valor que daría la fórmula equivalente en Excel; la tabla dinámica resume cantidad y minutos por producto.
- El producto A tarda 0.489 min/u y B 0.615 min/u en este registro (tiempos de llenado de lote, no de línea completa): B es 26 % más lento, coherente con el factor 1.25 que se usará en el módulo III.
- La última tabla es literalmente la entrada del simulador de los módulos II a VI.

---

## 6. Preparación de datos para el futuro gemelo digital

### 6.1 Teoría

Un modelo es tan bueno como sus datos. Cinco pasos mínimos antes de simular:

1. **Revisión de datos faltantes.** Decidir por cada columna: ¿se descarta la fila (si falta lo esencial, como la cantidad), se imputa (mediana, para tiempos), o se recupera de otra fuente? **Documenta cada decisión**.
2. **Inconsistencias sencillas.** Tiempos negativos, paradas mayores que el turno, nombres escritos de distinta forma (`" llenado "` vs `"Llenado"`), duplicados.
3. **Organización de tiempos, cantidades y recursos** con unidades explícitas (minutos, unidades, máquinas).
4. **Archivo CSV o de hoja de cálculo** reproducible: el limpiador debe ser un *script*, no clics manuales, para que mañana puedas limpiar el siguiente mes de datos igual.
5. **Definición de los datos que se usarán.** Lista exacta de columnas que entran al modelo y de dónde sale cada una.

**Imputar con la mediana** y no con la media evita que un valor extremo (una parada de 700 min) contamine la estimación.

### 6.2 Ejemplo ejecutado

**Código** (`modulo1/m1_6_limpieza.py`)

```python
# Preparacion de datos: faltantes, inconsistencias sencillas y archivo CSV limpio
import numpy as np
import pandas as pd

df = pd.read_csv("datos/registro_turnos.csv")
print(f"Filas leidas: {len(df)}\n")
print("Valores faltantes por columna:\n", df.isna().sum().to_string(), sep="")
print("\nFilas duplicadas:", df.duplicated().sum())
print("Tiempos de turno no positivos:", (df.tiempo_turno_min <= 0).sum())
print("Paradas mayores que el turno:", (df.parada_min > df.tiempo_turno_min.abs()).sum())
print("Nombres de estacion distintos:", sorted(df.estacion.unique()))

# Limpieza
c = df.drop_duplicates().copy()
c["estacion"] = c.estacion.str.strip().str.capitalize()
c.loc[c.tiempo_turno_min <= 0, "tiempo_turno_min"] = np.nan
mal = c.parada_min > 480
c.loc[mal, "parada_min"] = np.nan
c["tiempo_turno_min"] = c.tiempo_turno_min.fillna(c.tiempo_turno_min.median())
c["parada_min"] = c.parada_min.fillna(c.parada_min.median())
antes = len(c); c = c.dropna(subset=["cantidad"])          # sin cantidad no hay registro util
c["cantidad"] = c.cantidad.astype(int)
print(f"\nSe descartaron {antes-len(c)} filas sin cantidad; quedan {len(c)} de {len(df)}")
print("Nombres de estacion tras limpiar:", sorted(c.estacion.unique()))
print("Imputaciones: tiempo_turno (mediana) y parada (mediana), documentadas aqui.")
c.to_csv("datos/registro_turnos_limpio.csv", index=False)
print("\nGuardado datos/registro_turnos_limpio.csv")
print(c.describe().loc[["mean", "min", "max"]].round(1).to_string())
```

**Salida real**

```text
Filas leidas: 17

Valores faltantes por columna:
fecha               0
turno               0
estacion            0
producto            0
cantidad            2
tiempo_turno_min    0
parada_min          0

Filas duplicadas: 1
Tiempos de turno no positivos: 1
Paradas mayores que el turno: 1
Nombres de estacion distintos: [' llenado ', 'ETIQUETADO', 'Empaque', 'Etiquetado', 'Lavado', 'Llenado', 'Tapado']

Se descartaron 2 filas sin cantidad; quedan 14 de 17
Nombres de estacion tras limpiar: ['Empaque', 'Etiquetado', 'Lavado', 'Llenado', 'Tapado']
Imputaciones: tiempo_turno (mediana) y parada (mediana), documentadas aqui.

Guardado datos/registro_turnos_limpio.csv
      cantidad  tiempo_turno_min  parada_min
mean     212.1             480.3        18.3
min      158.0             470.9         0.0
max      248.0             490.2        39.0
```

**Cómo leer la salida**
- El registro original (17 filas) traía: 2 cantidades faltantes, 1 fila duplicada, 1 tiempo de turno negativo, 1 parada mayor que el turno y 2 estaciones mal escritas (`" llenado "` y `"ETIQUETADO"`).
- Se descartan las filas sin cantidad (sin ella no hay dato útil), se normalizan nombres, y los valores imposibles se reemplazan por la mediana. Quedan 14 filas válidas y el archivo `registro_turnos_limpio.csv`.
- Lo importante no es el resultado numérico sino la **trazabilidad**: cada corrección está en el código.

---

## 7. Taller práctico: modelamiento de un proceso industrial

### 7.1 Qué pide el folleto
Construir el diagrama del proceso de varias etapas; registrar estaciones, recursos y tiempos en una hoja de cálculo; calcular la capacidad aproximada de cada estación; identificar una restricción para los siguientes módulos; y construir la **tabla de parámetros estocásticos y capacidades** a partir de datos reales de operación.

### 7.2 Teoría necesaria: parámetros estocásticos
Un tiempo de proceso no es un número, es una **variable aleatoria**. Con $n$ cronometrajes se estiman:
- media $\bar t$ y desviación $s$;
- intervalo de confianza de la media (95 %): $\bar t \pm t_{0.975,n-1}\, s/\sqrt n$;
- coeficiente de variación $CV = s/\bar t$ (qué tan variable es la estación);
- ¿sigue una distribución normal? (prueba de Shapiro-Wilk: $p>0.05$ → no hay evidencia en contra).

La media y la desviación son los parámetros con los que el simulador del módulo II sortea tiempos con `random.gauss(media, desv)`.

### 7.3 Ejemplo ejecutado: de cronometrajes a tabla de parámetros

**Código** (`modulo1/m1_7_taller.py`)

```python
# TALLER: modelamiento de un proceso industrial -> tabla de parametros estocasticos y capacidad
import pandas as pd
from scipy import stats

obs = pd.read_csv("datos/tiempos_observados.csv")       # 40 cronometrajes por estacion
tabla = obs.groupby("estacion", sort=False).tiempo_min.agg(n="count", media="mean", desv="std", minimo="min", maximo="max")
tabla["ic95"] = [stats.t.ppf(.975, n - 1) * s / n ** .5 for n, s in zip(tabla.n, tabla.desv)]
tabla["cv"] = tabla.desv / tabla.media
tabla["normal_p"] = [stats.shapiro(g.tiempo_min).pvalue for _, g in obs.groupby("estacion", sort=False)]
tabla["cap_h"] = 60 / tabla.media
print(tabla.round(3).to_string())

rec = pd.read_csv("datos/linea_botellas.csv").set_index("estacion").recursos
tabla["recursos"] = rec
tabla["cap_h_aprox"] = tabla.cap_h * tabla.recursos
restr = tabla.cap_h_aprox.idxmin()
print(f"\nCapacidad aproximada de la linea: {tabla.cap_h_aprox.min():.1f} u/h ({tabla.cap_h_aprox.min()*8:.0f} u/turno)")
print(f"Restriccion a analizar en los siguientes modulos: {restr}")
print(f"Segunda restriccion: {tabla.cap_h_aprox.nsmallest(2).index[1]} ({tabla.cap_h_aprox.nsmallest(2).iloc[1]:.1f} u/h)")

out = tabla[["media", "desv", "recursos"]].rename(columns={"media": "tiempo_medio_min", "desv": "desv_min"})
out.to_csv("datos/parametros_estimados.csv")
print("\nGuardado datos/parametros_estimados.csv (entrada para el modulo 2 y 3)")
```

**Salida real**

```text
             n  media   desv  minimo  maximo   ic95     cv  normal_p   cap_h
estacion                                                                    
Lavado      40  1.188  0.128    0.91    1.43  0.041  0.108     0.634  50.516
Llenado     40  1.834  0.264    1.27    2.34  0.085  0.144     0.108  32.706
Tapado      40  1.515  0.223    1.14    2.01  0.071  0.147     0.393  39.597
Etiquetado  40  2.426  0.393    1.54    3.25  0.126  0.162     0.853  24.727
Empaque     40  1.381  0.155    1.09    1.76  0.050  0.112     0.492  43.447

Capacidad aproximada de la linea: 24.7 u/h (198 u/turno)
Restriccion a analizar en los siguientes modulos: Etiquetado
Segunda restriccion: Llenado (32.7 u/h)

Guardado datos/parametros_estimados.csv (entrada para el modulo 2 y 3)
```

**Cómo leer la salida**
- Con 40 mediciones por estación, la media estimada es muy cercana a los valores de diseño (por ejemplo Etiquetado 2.426 vs 2.4) y el IC95 es de unos ±0.13 min.
- Los CV están entre 0.11 y 0.16: variabilidad moderada. Todos los $p$ de Shapiro son mayores que 0.05 → la hipótesis de normalidad es razonable.
- Capacidad aproximada: **24.7 u/h (≈198 u/turno)**, restricción Etiquetado; segunda restricción Llenado (32.7 u/h).
- `parametros_estimados.csv` es el archivo de entrada del taller del módulo II.

---

## Ejercicios propuestos (sin resolver, para practicar)

1. Agrega una sexta estación “Inspección” (1.0 min, 1 máquina) al CSV y recalcula el cuello con `m1_4_capacidad.py`.
2. Cambia la demanda a 230 u/turno: ¿cuál es el nuevo takt y cuántas máquinas necesitas por estación (`m1_2`)?
3. En `m1_6_limpieza.py`, cambia la imputación de la mediana a la media: ¿cambian los resultados? ¿Por qué la mediana es más robusta?
4. Repite `m1_7_taller.py` con solo 10 mediciones por estación y compara el ancho del IC95.

## Lista de comprobación del módulo
- [ ] Sé calcular el tiempo de ciclo, el takt y decir si la línea cumple.
- [ ] Distingo tiempo de ciclo, tiempo de flujo y tiempo de espera.
- [ ] Calculo capacidad nominal y efectiva y encuentro el cuello.
- [ ] Mis datos están en formato “una fila = una observación”.
- [ ] Mi script de limpieza es reproducible y documenta cada decisión.
- [ ] Tengo una tabla de parámetros (media, desviación, recursos) lista para simular.

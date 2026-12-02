# Módulo VI — Integración de demanda, costos y optimización en el gemelo digital

> **Fuente:** temario del módulo VI del folleto (`curso.pdf`, págs. 10–11; `curso0.pdf`) y los objetivos del programa (dashboards interactivos con Streamlit y toma de decisiones). Los 11 temas siguen el orden del folleto; el tema 12 cubre el dashboard.
> Usa `gd.py` (anexo del módulo III), con las funciones económicas `economia` y `evaluar`. **Los precios, costos e inversiones son supuestos ilustrativos** (`datos/costos.csv`, `datos/productos.csv`), no datos de una empresa.

**Objetivo del módulo:** pasar del “qué pasa si” (módulo V) al **“qué conviene”**: agregar costos y demanda al gemelo, formular el problema de optimización con SciPy, comprobar el plan óptimo **dentro del gemelo** y presentar todo en un dashboard.

**Duración sugerida:** semanas 14–16.

| Semana | Temas del folleto | Entregable |
|---|---|---|
| 14 | 1 Modelo económico · 2 Demanda · 3 Escenarios de demanda · 4 Costos operativos | Estado de resultados por turno y pronóstico de demanda |
| 15 | 5 Evaluación económica · 6 Alternativas de producción · 7 Fundamentos de optimización · 8 Optimización con SciPy | Modelo de optimización formulado y resuelto |
| 16 | 9 Integración optimización–simulación · 10 Sensibilidad · 11 Taller · 12 Dashboard | **Proyecto integrador:** gemelo + plan óptimo verificado + dashboard |

---

## 1. Modelo económico del gemelo digital

### 1.1 Teoría

El gemelo ya mide unidades y minutos; el modelo económico los convierte en **dinero**. Cuatro componentes (los del folleto):

| Componente | Cómo se calcula |
|---|---|
| **Costo hora-máquina** | (depreciación + energía + mantenimiento) por hora × horas del turno × número de máquinas |
| **Mano de obra directa** | operarios por máquina × costo/hora × horas × máquinas |
| **Almacenamiento de WIP** | WIP promedio × horas × costo de mantener una unidad-hora |
| **Penalización por retraso** | piezas con ciclo mayor que el plazo × penalización por pieza |

**Ingreso.** Se usa el **margen de contribución** de cada unidad buena: precio menos materiales y otros costos variables. Las piezas defectuosas no generan ingreso pero sí consumieron tiempo de máquina.

$$ \text{Utilidad del turno}=\sum_{p}m_p\,q_p^{buenas}-C_{maq}-C_{mo}-C_{WIP}-C_{pen}, \qquad c_u=\frac{C_{total}}{q^{buenas}} $$

**Punto clave.** Los costos de máquina y personal son **fijos en el turno**: se pagan trabaje o no la máquina. Por eso la utilidad depende de **cuánto valor se extrae de una capacidad ya pagada**.

### 1.2 Ejemplo ejecutado

**Código** (`modulo6/m6_1_modelo_economico.py`)

```python
# Modelo economico del gemelo: costo hora-maquina, mano de obra directa, almacenamiento de WIP y penalizacion por retraso
import pandas as pd
from gd import cargar_parametros, cargar_productos, cargar_costos, Linea, economia

p, pr, c = cargar_parametros(), cargar_productos(), cargar_costos()
print("Costos por estacion (USD/h):")
print(c.assign(mo_por_maquina_h=c.operarios_por_maq * c.costo_operario_h).to_string(index=False))
print("\nMargen de contribucion (precio - materiales) por producto:", dict(zip(pr.producto, pr.margen_usd)))
print("Supuestos: almacenar 1 unidad en proceso cuesta 0.05 USD/h; una pieza que tarda mas de 60 min en salir paga 1.00 USD de penalizacion.\n")

l = Linea(p, pr, ia_min=2.4, plazo_min=60, semilla=5)
r = l.correr()
e = economia(l, r, c, pr)
print(f"Turno de 8 h con {r['terminadas']} terminadas ({e['buenas']} buenas), {r['tardias']} tardias, WIP prom {r['wip_prom']:.1f}\n")
filas = [("Ingreso (margen de piezas buenas)", e["ingreso"]), ("(-) Costo hora-maquina", -e["c_maquina"]),
         ("(-) Mano de obra directa", -e["c_mo"]), ("(-) Almacenamiento de WIP", -e["c_wip"]),
         ("(-) Penalizacion por retraso", -e["c_pen"]), ("UTILIDAD DEL TURNO", e["utilidad"])]
for n, v in filas:
    print(f"  {n:<36}{v:10.2f} USD")
print(f"\nCosto total {e['costo_total']:.2f} USD / {e['buenas']} buenas = {e['costo_unitario']:.2f} USD por unidad buena")
print(f"Peso de cada costo: maquina {e['c_maquina']/e['costo_total']:.0%}, mano de obra {e['c_mo']/e['costo_total']:.0%}, WIP {e['c_wip']/e['costo_total']:.1%}, penalizacion {e['c_pen']/e['costo_total']:.1%}")
```

**Salida real**

```text
Costos por estacion (USD/h):
  estacion  costo_maquina_h  operarios_por_maq  costo_operario_h  mo_por_maquina_h
    Lavado                8                0.5                 5               2.5
   Llenado               14                1.0                 5               5.0
    Tapado                9                0.5                 5               2.5
Etiquetado               16                1.0                 5               5.0
   Empaque                5                1.0                 5               5.0

Margen de contribucion (precio - materiales) por producto: {'A_500ml': 6.0, 'B_1L': 9.5, 'C_sin_etiqueta': 4.5}
Supuestos: almacenar 1 unidad en proceso cuesta 0.05 USD/h; una pieza que tarda mas de 60 min en salir paga 1.00 USD de penalizacion.

Turno de 8 h con 203 terminadas (186 buenas), 0 tardias, WIP prom 8.8

  Ingreso (margen de piezas buenas)      1255.50 USD
  (-) Costo hora-maquina                 -456.00 USD
  (-) Mano de obra directa               -200.00 USD
  (-) Almacenamiento de WIP                -3.51 USD
  (-) Penalizacion por retraso             -0.00 USD
  UTILIDAD DEL TURNO                      595.99 USD

Costo total 659.51 USD / 186 buenas = 3.55 USD por unidad buena
Peso de cada costo: maquina 69%, mano de obra 30%, WIP 0.5%, penalizacion 0.0%
```

**Cómo leer la salida**
- En un turno de 8 h: 203 terminadas, 186 buenas, ingreso por margen 1 255.50 USD.
- Costos: máquinas 456.00 (69 % del total) + mano de obra 200.00 (30 %) + WIP 3.51 (0.5 %) + penalizaciones 0 ⇒ **utilidad 595.99 USD**, **3.55 USD por unidad buena**.
- Los costos fijos dominan; el inventario en proceso y las penalizaciones pesan poco *en este caso* (el ciclo es corto). Cambiarán de peso cuando haya sobrecarga (tema 4).

---

## 2. Integración de la demanda en el modelo digital

### 2.1 Teoría

**Uso de datos históricos o pronósticos disponibles.** La demanda semanal de 52 semanas (`demanda_historica.csv`) tiene **tendencia** (crece) y **estacionalidad**. Métodos básicos de pronóstico:

| Método | Idea | Cuándo sirve |
|---|---|---|
| Media móvil ($k$) | promedio de las últimas $k$ semanas | serie estable |
| Suavizado exponencial | promedio ponderado con pesos decrecientes ($\alpha$) | serie estable con ruido |
| Regresión lineal | recta ajustada a todo el historial | tendencia constante, sin estacionalidad |
| **Holt** (nivel + tendencia) | suavizado exponencial del nivel y de la pendiente | tendencia cambiante |

Se **evalúan** con error de pronóstico a un paso (MAE y MAPE) sobre las últimas semanas: se entrena con el pasado, se predice la semana siguiente y se compara con lo ocurrido.

**Conversión de demanda en requerimientos productivos.** Demanda semanal ÷ días laborables = unidades por día; × mezcla × tiempo por unidad = minutos requeridos por estación.

**Evaluación de la demanda frente a la capacidad simulada.** La capacidad real **no** es la nominal: se mide en el gemelo con demanda muy alta (que sature la línea) y se cuentan unidades *buenas*.

### 2.2 Ejemplo ejecutado

**Código** (`modulo6/m6_2_demanda_pronostico.py`)

```python
# Integracion de la demanda: historicos y pronosticos; conversion de demanda en requerimientos productivos; demanda vs capacidad simulada
import numpy as np
import pandas as pd
from gd import cargar_parametros, cargar_productos, replicar

h = pd.read_csv("datos/demanda_historica.csv")
y = h.demanda_u.values
print(f"Historico: {len(y)} semanas | media {y.mean():.0f} u | min {y.min()} | max {y.max()}")
print("Primeras y ultimas semanas:", y[:3].tolist(), "...", y[-3:].tolist())

# Cuatro metodos de pronostico; cada uno devuelve h pronosticos hacia adelante
def media_movil(x, h, k=4): return np.full(h, x[-k:].mean())
def suavizado(x, h, a=0.3):
    s = x[0]
    for v in x[1:]: s = a * v + (1 - a) * s
    return np.full(h, s)
def regresion(x, h):
    t = np.arange(len(x)); b, a = np.polyfit(t, x, 1); return a + b * (len(x) + np.arange(h))
def holt(x, h, a=0.4, b=0.2):                      # suavizado exponencial con tendencia
    nivel, tend = x[0], x[1] - x[0]
    for v in x[1:]:
        previo = nivel; nivel = a * v + (1 - a) * (nivel + tend); tend = b * (nivel - previo) + (1 - b) * tend
    return nivel + tend * np.arange(1, h + 1)
metodos = {"media movil (4)": media_movil, "suavizado exp. (0.3)": suavizado, "regresion lineal": regresion, "Holt (nivel+tendencia)": holt}
corte = len(y) - 8
filas = []
for n, f in metodos.items():                         # evaluacion un paso adelante en las ultimas 8 semanas
    pred = [f(y[:k], 1)[0] for k in range(corte, len(y))]
    err = np.abs(np.array(pred) - y[corte:])
    filas.append({"metodo": n, "MAE": err.mean(), "MAPE_%": (err / y[corte:]).mean() * 100})
tab = pd.DataFrame(filas).set_index("metodo")
print("\nError de pronostico un paso adelante (ultimas 8 semanas):\n", tab.round(1).to_string())
mejor = tab.MAE.idxmin()
print("Mejor metodo:", mejor)
fut = metodos[mejor](y, 4)
print(f"Pronostico semanas 53-56 con '{mejor}': {fut.round(0).astype(int).tolist()}")

# Conversion de demanda semanal en requerimiento de minutos de maquina y comparacion con capacidad SIMULADA
p, pr = cargar_parametros(), cargar_productos()
mix = pr.set_index("producto").prob
tp = p.set_index("estacion").tiempo_proceso_min
min_Etiq = sum(mix[r.producto] * tp["Etiquetado"] * r.factor_tiempo for r in pr.itertuples() if "Etiquetado" in r.ruta)
print(f"\nMinutos de Etiquetado por unidad (segun mezcla) = {min_Etiq:.2f} min")
df, _ = replicar(p, 10, productos=pr, ia_min=1.2)                  # demanda muy alta: mide capacidad real del turno
cap_turno = df.buenas.mean()
print(f"Capacidad simulada de la linea = {cap_turno:.0f} u/turno buenas (con fallas, variabilidad y defectos)")
dias = 5
for k, f in enumerate(fut, start=53):
    por_dia = f / dias
    print(f"  Semana {k}: {f:.0f} u -> {por_dia:.0f} u/dia vs capacidad {cap_turno:.0f} -> {'FALTA capacidad' if por_dia > cap_turno else 'alcanza'} ({por_dia/cap_turno:.0%} de ocupacion)")
```

**Salida real**

```text
Historico: 52 semanas | media 831 u | min 697 | max 1062
Primeras y ultimas semanas: [883, 834, 868] ... [1062, 1038, 1047]

Error de pronostico un paso adelante (ultimas 8 semanas):
                           MAE  MAPE_%
metodo                               
media movil (4)          36.6     3.6
suavizado exp. (0.3)     49.7     4.9
regresion lineal        142.2    13.9
Holt (nivel+tendencia)   18.0     1.8
Mejor metodo: Holt (nivel+tendencia)
Pronostico semanas 53-56 con 'Holt (nivel+tendencia)': [1074, 1086, 1099, 1111]

Minutos de Etiquetado por unidad (segun mezcla) = 2.10 min
Capacidad simulada de la linea = 192 u/turno buenas (con fallas, variabilidad y defectos)
  Semana 53: 1074 u -> 215 u/dia vs capacidad 192 -> FALTA capacidad (112% de ocupacion)
  Semana 54: 1086 u -> 217 u/dia vs capacidad 192 -> FALTA capacidad (113% de ocupacion)
  Semana 55: 1099 u -> 220 u/dia vs capacidad 192 -> FALTA capacidad (114% de ocupacion)
  Semana 56: 1111 u -> 222 u/dia vs capacidad 192 -> FALTA capacidad (116% de ocupacion)
```

**Cómo leer la salida**
- El historial pasa de ~850 u/semana al inicio a más de 1 000 al final.
- Holt tiene el menor error (MAE 18 u, MAPE 1.8 %) frente a la media móvil (3.6 %), el suavizado simple (4.9 %) y la regresión lineal (13.9 %, que **no** captura la estacionalidad ni los cambios de pendiente).
- Pronóstico de las semanas 53–56: 1 074 → 1 111 u. Equivale a 215–222 u/día contra una **capacidad simulada de 192 u/día buenas**: la planta necesitará entre 112 % y 116 % de lo que puede producir → **falta capacidad** y es hora de evaluar alternativas.

---

## 3. Construcción de escenarios de demanda

### 3.1 Teoría

**Escenarios de demanda baja, media y alta** (aquí 140, 175 y 220 u/día). **Modificación de cantidades por producto:** además del volumen, cambia la **mezcla**; un producto más lento o con otra ruta cambia el cuello.

**Análisis de los efectos sobre el proceso:** cumplimiento, ciclo, utilidad. Dos productos con el mismo volumen pueden consumir cantidades muy distintas de la estación restrictiva.

### 3.2 Ejemplo ejecutado

**Código** (`modulo6/m6_3_escenarios_demanda.py`)

```python
# Construccion de escenarios de demanda: baja, media y alta; cambio de cantidades por producto; efectos sobre el proceso
import pandas as pd
from gd import cargar_parametros, cargar_productos, cargar_costos, evaluar

p, pr, c = cargar_parametros(), cargar_productos(), cargar_costos()
ESC = {"Baja (140 u/dia)": 140, "Media (175 u/dia)": 175, "Alta (220 u/dia)": 220}
MIX = {"mezcla actual 50/30/20": [0.5, 0.3, 0.2], "mas B (30/50/20)": [0.3, 0.5, 0.2], "mas C (30/20/50)": [0.3, 0.2, 0.5]}
filas = []
for mn, pesos in MIX.items():
    q = pr.copy(); q["prob"] = pesos
    for en, dia in ESC.items():
        d = evaluar(p, q, c, n=10, semilla0=300, ia_min=480 / dia, plazo_min=60)
        filas.append({"mezcla": mn, "demanda": en, "pedidas": d.ingresadas.mean(), "terminadas": d.terminadas.mean(),
                      "cumple_%": d.terminadas.mean() / d.ingresadas.mean() * 100, "ciclo": d.ciclo_medio.mean(), "utilidad": d.utilidad.mean()})
t = pd.DataFrame(filas)
print(t.round(1).to_string(index=False))
print("\nEfecto de la mezcla a demanda alta (utilidad USD/turno):")
print(t[t.demanda.str.startswith("Alta")].set_index("mezcla").utilidad.round(0).to_dict())
print("Mas producto B (mayor margen) mejora la utilidad, pero B consume mas minutos de cuello: el cumplimiento cae.")
```

**Salida real**

```text
                mezcla           demanda  pedidas  terminadas  cumple_%  ciclo  utilidad
mezcla actual 50/30/20  Baja (140 u/dia)    135.8       130.9      96.4   23.7     132.5
mezcla actual 50/30/20 Media (175 u/dia)    173.9       159.1      91.5   36.4     297.7
mezcla actual 50/30/20  Alta (220 u/dia)    214.9       186.7      86.9   47.7     414.9
      mas B (30/50/20)  Baja (140 u/dia)    139.0       134.1      96.5   20.2     237.8
      mas B (30/50/20) Media (175 u/dia)    175.4       162.5      92.6   35.6     412.9
      mas B (30/50/20)  Alta (220 u/dia)    216.4       180.9      83.6   55.4     471.6
      mas C (30/20/50)  Baja (140 u/dia)    142.4       138.8      97.5   15.5      94.8
      mas C (30/20/50) Media (175 u/dia)    171.8       165.1      96.1   20.9     221.0
      mas C (30/20/50)  Alta (220 u/dia)    221.4       200.9      90.7   29.7     408.7

Efecto de la mezcla a demanda alta (utilidad USD/turno):
{'mezcla actual 50/30/20': 415.0, 'mas B (30/50/20)': 472.0, 'mas C (30/20/50)': 409.0}
Mas producto B (mayor margen) mejora la utilidad, pero B consume mas minutos de cuello: el cumplimiento cae.
```

**Cómo leer la salida**
- Con la mezcla actual la utilidad va de 133 (demanda baja) a 297 y a 415 USD/turno (alta), mientras el cumplimiento baja de 96 % a 87 %.
- Más producto **B** (más margen: 9.5 USD) lleva la utilidad con demanda alta a 472 USD, pero el cumplimiento cae a 83.6 % porque B consume 25 % más tiempo de cuello.
- Más producto **C** (no pasa por Etiquetado) da el mejor cumplimiento (90.7 %) y el menor ciclo (29.7 min), aunque con menos utilidad (409 USD) por su bajo margen.

---

## 4. Incorporación de costos operativos

### 4.1 Teoría

**Costos por unidad y por operación.** Costo de una estación en el turno ÷ piezas procesadas por ella. Una estación cara con pocas piezas (Etiquetado, Empaque) tiene el mayor costo por pieza.

**Costos asociados a tiempos improductivos.** Costo de la estación × (1 − utilización): lo que se paga por máquinas paradas. Es la medida económica de la **holgura**.

**Relación entre capacidad utilizada y costo unitario.** Como los costos son fijos, el costo unitario **baja** al aumentar la utilización: $c_u \approx \dfrac{C_{fijo}}{q}$. Pero cerca del 100 % aparecen colas, retrasos y penalizaciones que levantan de nuevo el costo: existe un **punto de operación económico** por debajo de la saturación total.

### 4.2 Ejemplo ejecutado

**Código** (`modulo6/m6_4_costos_operativos.py`)

```python
# Incorporacion de costos operativos: costo por unidad y por operacion, costo de tiempos improductivos, capacidad utilizada vs costo unitario
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from gd import cargar_parametros, cargar_productos, cargar_costos, Linea, economia

p, pr, c = cargar_parametros(), cargar_productos(), cargar_costos()
l = Linea(p, pr, ia_min=2.6, semilla=9); r = l.correr()
e = r["estaciones"].set_index("estacion")
cc = c.set_index("estacion")
costo_h = cc.costo_maquina_h + cc.operarios_por_maq * cc.costo_operario_h            # por maquina-hora (sin recursos)
rec = p.set_index("estacion").recursos
horas = 8
tab = pd.DataFrame({"costo_turno": costo_h * rec * horas, "piezas": e.piezas, "util": e.util})
tab["costo_por_pieza"] = tab.costo_turno / tab.piezas
tab["costo_improductivo"] = tab.costo_turno * (1 - tab.util)
print("Costo por operacion (un turno de 8 h):")
print(tab.round(2).to_string())
print(f"\nCosto improductivo total (maquinas pagadas sin trabajar): {tab.costo_improductivo.sum():.0f} USD de {tab.costo_turno.sum():.0f} ({tab.costo_improductivo.sum()/tab.costo_turno.sum():.0%})")
print(f"Costo de conversion por pieza terminada: {tab.costo_turno.sum()/r['terminadas']:.2f} USD")

print("\nCapacidad utilizada vs costo unitario (barrido de demanda, 10 replicas):")
filas = []
for ia in (4.0, 3.2, 2.8, 2.6, 2.4, 2.2, 2.0):
    us, cu, ut, bu = [], [], [], []
    for k in range(10):
        l = Linea(p, pr, ia_min=ia, semilla=11 + k, plazo_min=60); r = l.correr()
        ec = economia(l, r, c, pr)
        us.append(r["estaciones"].set_index("estacion").util.max()); cu.append(ec["costo_unitario"]); ut.append(ec["utilidad"]); bu.append(ec["buenas"])
    filas.append({"ia_min": ia, "u_buenas_turno": sum(bu) / 10, "util_maxima": sum(us) / 10, "costo_unitario": sum(cu) / 10, "utilidad": sum(ut) / 10})
t = pd.DataFrame(filas)
print(t.round(2).to_string(index=False))
plt.figure(figsize=(6, 3)); plt.plot(t.util_maxima * 100, t.costo_unitario, "o-"); plt.xlabel("utilizacion de la estacion mas cargada (%)"); plt.ylabel("USD por unidad buena")
plt.title("El costo unitario baja al usar mas la capacidad"); plt.tight_layout(); plt.savefig("figs/m6_costo_unitario.png", dpi=130)
```

**Salida real**

```text
Costo por operacion (un turno de 8 h):
            costo_turno  piezas  util  costo_por_pieza  costo_improductivo
estacion                                                                  
Lavado             84.0     197  0.54             0.43               39.06
Llenado           152.0     193  0.80             0.79               30.65
Tapado             92.0     192  0.65             0.48               31.75
Etiquetado        168.0     129  0.71             1.30               49.35
Empaque           160.0     156  0.25             1.03              120.59

Costo improductivo total (maquinas pagadas sin trabajar): 271 USD de 656 (41%)
Costo de conversion por pieza terminada: 4.21 USD

Capacidad utilizada vs costo unitario (barrido de demanda, 10 replicas):
 ia_min  u_buenas_turno  util_maxima  costo_unitario  utilidad
    4.0           108.3         0.52            6.21     64.55
    3.2           137.7         0.66            4.81    264.99
    2.8           147.6         0.71            4.68    296.33
    2.6           160.5         0.79            4.30    389.08
    2.4           162.1         0.79            4.34    382.85
    2.2           181.1         0.88            3.75    526.31
    2.0           186.2         0.92            3.91    517.64
```

![m6_costo_unitario](figs/m6_costo_unitario.png)

**Cómo leer la salida**
- Por operación: Etiquetado cuesta 1.30 USD/pieza y Empaque 1.03 USD/pieza (mucha capacidad poco usada: 25 %); Lavado, la más barata, 0.43 USD.
- **El 41 % del costo de conversión (271 de 656 USD) se paga por máquinas paradas**; Empaque es la mayor parte (121 USD).
- Barrido de demanda: al pasar de 108 a 186 unidades buenas por turno el costo unitario baja de 6.21 a 3.91 USD y la utilidad sube de 65 a 518 USD. Fíjate en el último tramo (ia 2.2 → 2.0): el costo unitario sube de 3.75 a 3.91 — los primeros síntomas de saturación (más ciclo y penalizaciones).

---

## 5. Evaluación económica de escenarios

### 5.1 Teoría

**Comparación de costos entre alternativas.** Se comparan **utilidad**, costo total y costo unitario; la producción por sí sola no decide.

**Análisis de recursos adicionales.** Una máquina nueva suma costo fijo (hora-máquina + operario) y, además, **inversión**. Retorno simple: $\text{retorno (años)}=\dfrac{\text{inversión}}{\Delta U_{turno}\cdot \text{turnos/año}}$.

**Evaluación del costo de incumplir la demanda.** Cada unidad pedida y no entregada es **margen perdido** (y quizá penalización o cliente perdido). Una alternativa puede aumentar el costo total y aun así ser rentable si captura margen que antes se perdía.

### 5.2 Ejemplo ejecutado

**Código** (`modulo6/m6_5_evaluacion_economica.py`)

```python
# Evaluacion economica de escenarios: costos entre alternativas, recursos adicionales y costo de incumplir la demanda
import pandas as pd
from gd import cargar_parametros, cargar_productos, cargar_costos, modificar, evaluar

p, pr, c = cargar_parametros(), cargar_productos(), cargar_costos()
margen_prom = (pr.margen_usd * pr.prob).sum()
print(f"Margen promedio por unidad = {margen_prom:.2f} USD -> cada unidad NO entregada pierde ese margen")
ALT = {"Base": (p, 0),
       "2a etiquetadora": (modificar(p, {("Etiquetado", "recursos"): 2}), 18000),
       "2a llenadora": (modificar(p, {("Llenado", "recursos"): 2}), 15000),
       "Llenado -15 % tiempo": (modificar(p, {("Llenado", "tiempo_proceso_min"): 1.53}), 9000),
       "2a etiq. + 2a llenadora": (modificar(p, {("Etiquetado", "recursos"): 2, ("Llenado", "recursos"): 2}), 33000)}
print("Inversion (supuesto): 2a etiquetadora 18 000 USD, 2a llenadora 15 000, modernizar Llenado 9 000; 250 turnos/ano; demanda alta (ia = 1.8)\n")
filas, base_u = [], None
for n, (q, inv) in ALT.items():
    d = evaluar(q, pr, c, n=15, semilla0=400, ia_min=1.8, plazo_min=60)
    perdida = (d.ingresadas.mean() - d.terminadas.mean()) * margen_prom       # margen que NO se capturo
    f = {"alternativa": n, "buenas": d.buenas.mean(), "ingreso": d.ingreso.mean(), "costo": d.costo_total.mean(),
         "utilidad": d.utilidad.mean(), "costo_unit": d.costo_unitario.mean(), "margen_perdido": perdida}
    base_u = f["utilidad"] if base_u is None else base_u
    f["d_utilidad"] = f["utilidad"] - base_u
    f["retorno_anos"] = inv / (f["d_utilidad"] * 250) if f["d_utilidad"] > 0 else float("nan")
    filas.append(f)
t = pd.DataFrame(filas).set_index("alternativa")
print(t.round(2).to_string())
mejor = t.utilidad.idxmax()
print(f"\nMayor utilidad: '{mejor}' ({t.d_utilidad[mejor]:+.0f} USD/turno frente al base).")
print(f"Menor costo unitario: '{t.costo_unit.idxmin()}' ({t.costo_unit.min():.2f} USD/u). Menor costo total: '{t.costo.idxmin()}' ({t.costo.min():.0f} USD).")
print("Una alternativa mas cara puede NO rendir si el margen que captura no compensa su costo: se decide por utilidad, no por produccion.")
```

**Salida real**

```text
Margen promedio por unidad = 6.75 USD -> cada unidad NO entregada pierde ese margen
Inversion (supuesto): 2a etiquetadora 18 000 USD, 2a llenadora 15 000, modernizar Llenado 9 000; 250 turnos/ano; demanda alta (ia = 1.8)

                         buenas  ingreso   costo  utilidad  costo_unit  margen_perdido  d_utilidad  retorno_anos
alternativa                                                                                                     
Base                     186.13  1234.17  744.69    489.48        4.06          359.10        0.00           NaN
2a etiquetadora          204.47  1381.60  902.67    478.93        4.43          258.75      -10.55           NaN
2a llenadora             199.93  1327.00  884.24    442.76        4.46          271.35      -46.72           NaN
Llenado -15 % tiempo     197.13  1303.47  770.26    533.21        3.92          355.95       43.72          0.82
2a etiq. + 2a llenadora  219.00  1474.43  994.08    480.36        4.56          121.50       -9.12           NaN

Mayor utilidad: 'Llenado -15 % tiempo' (+44 USD/turno frente al base).
Menor costo unitario: 'Llenado -15 % tiempo' (3.92 USD/u). Menor costo total: 'Base' (745 USD).
Una alternativa mas cara puede NO rendir si el margen que captura no compensa su costo: se decide por utilidad, no por produccion.
```

**Cómo leer la salida**
- Con demanda alta, el margen que se pierde por no entregar es de ~359 USD/turno en el base.
- **2.ª etiquetadora:** produce más (+18 u buenas) pero su costo adicional (+158 USD) **supera** el margen capturado: utilidad −10.5 USD/turno. **2.ª llenadora:** −46.7 USD. **Ambas:** −9.1 USD.
- **Modernizar Llenado (−15 % de tiempo):** +43.7 USD/turno con solo 9 000 USD de inversión → retorno ≈ 0.8 años. Es la alternativa de **mayor utilidad y menor costo unitario**.
- Contraste con el módulo V: la 2.ª etiquetadora parecía la mejor por producción; con **mezcla realista y costos**, el cuello es Llenado y comprar más etiquetadoras no se paga. *Decidir por producción lleva a la alternativa equivocada.*

---

## 6. Análisis de alternativas de producción

### 6.1 Teoría

**Asignación de cantidades por producto.** Qué parte del pedido se produce de cada producto; criterio básico: priorizar el de **mayor margen por minuto del recurso restrictivo** (no el de mayor margen unitario).

**Comparación de turnos y recursos disponibles.** Un turno adicional suma horas de máquina pero también costo laboral (con recargo nocturno); un recurso adicional suma capacidad en paralelo.

**Identificación de restricciones operativas.** Después de cada alternativa, anotar **qué estación queda como restricción**: ahí estará la siguiente decisión.

### 6.2 Ejemplo ejecutado

**Código** (`modulo6/m6_6_alternativas_produccion.py`)

```python
# Analisis de alternativas de produccion: asignacion de cantidades por producto, comparacion de turnos y recursos, restricciones operativas
import pandas as pd
from gd import cargar_parametros, cargar_productos, cargar_costos, modificar, Linea, economia, evaluar

p, pr, c = cargar_parametros(), cargar_productos(), cargar_costos()
DEMANDA = 300                                              # unidades a entregar en el dia
print(f"Pedido del dia: {DEMANDA} unidades (mezcla 50/30/20). Alternativas:\n")
alts = [("1 turno (8 h)", p, 480), ("1 turno + 2a llenadora", modificar(p, {("Llenado", "recursos"): 2}), 480),
        ("2 turnos (16 h), 1 maquina", p, 960),
        ("1 turno + 2a etiq. + 2a llen.", modificar(p, {("Etiquetado", "recursos"): 2, ("Llenado", "recursos"): 2}), 480)]
RECARGO_2T = 1.125          # con 2 turnos la mano de obra del dia cuesta 12.5 % mas (el 2o turno paga +25 %)
filas = []
for n, q, T in alts:
    cc = c.copy(); cc["costo_operario_h"] = cc.costo_operario_h * (RECARGO_2T if T > 480 else 1.0)
    d = evaluar(q, pr, cc, n=12, semilla0=500, ia_min=T / DEMANDA, t_sim=T, plazo_min=90)
    est = Linea(q, pr, ia_min=T / DEMANDA, t_sim=T, semilla=500).correr()["estaciones"].set_index("estacion")
    filas.append({"alternativa": n, "entregadas": d.terminadas.mean(), "cumple_%": d.terminadas.mean() / d.ingresadas.mean() * 100,
                  "ciclo": d.ciclo_medio.mean(), "utilidad_dia": d.utilidad.mean(), "restriccion": est.util.idxmax(), "util_max": est.util.max()})
print(pd.DataFrame(filas).round(1).to_string(index=False))
t = pd.DataFrame(filas).set_index("alternativa")
print(f"\nRestriccion operativa: {t.restriccion.to_dict()}")
print(f"Mayor cumplimiento: '{t['cumple_%'].idxmax()}' ({t['cumple_%'].max():.0f} %) | mayor utilidad diaria: '{t.utilidad_dia.idxmax()}' ({t.utilidad_dia.max():.0f} USD).")
print("La estacion con mayor utilizacion limita cada alternativa; al aliviarla, la restriccion se traslada a otra estacion.")
```

**Salida real**

```text
Pedido del dia: 300 unidades (mezcla 50/30/20). Alternativas:

                  alternativa  entregadas  cumple_%  ciclo  utilidad_dia restriccion  util_max
                1 turno (8 h)       198.6      66.0   89.5         378.2     Llenado       1.0
       1 turno + 2a llenadora       216.9      74.6   64.2         397.0  Etiquetado       1.0
   2 turnos (16 h), 1 maquina       288.2      97.4   20.2         388.7  Etiquetado       0.7
1 turno + 2a etiq. + 2a llen.       273.7      91.3   28.0         679.2      Tapado       1.0

Restriccion operativa: {'1 turno (8 h)': 'Llenado', '1 turno + 2a llenadora': 'Etiquetado', '2 turnos (16 h), 1 maquina': 'Etiquetado', '1 turno + 2a etiq. + 2a llen.': 'Tapado'}
Mayor cumplimiento: '2 turnos (16 h), 1 maquina' (97 %) | mayor utilidad diaria: '1 turno + 2a etiq. + 2a llen.' (679 USD).
La estacion con mayor utilizacion limita cada alternativa; al aliviarla, la restriccion se traslada a otra estacion.
```

**Cómo leer la salida**
- Pedido de 300 u/día: 1 turno cumple solo 66 % (Llenado saturada). 2 turnos cumplen **97 %** pero con ciclo 20 min y utilidad diaria 389 USD.
- 1 turno con 2.ª etiquetadora y 2.ª llenadora: cumple 91 %, **utilidad diaria 679 USD** (la mayor) y la restricción pasa a Tapado.
- Un 2.º turno cumple mejor pero **no es la alternativa más rentable** (paga horas extra de todas las máquinas y el operario con recargo).

---

## 7. Fundamentos de optimización productiva

### 7.1 Teoría

Un problema de optimización tiene tres ingredientes:

1. **Variables de decisión:** lo que puedes elegir — aquí, unidades por turno de cada producto $x_A,x_B,x_C$.
2. **Función objetivo:** lo que quieres maximizar/minimizar — $\max\ \sum_p m_p x_p$ (margen).
3. **Restricciones:** lo que no puedes violar — capacidad de cada estación $\sum_p a_{ip}x_p\le K_i$ (con $a_{ip}$ los minutos de la estación $i$ por unidad del producto $p$) y demanda $0\le x_p\le D_p$.

**Diferencias entre soluciones factibles y óptimas.** *Factible*: cumple todas las restricciones. *Óptima*: además tiene el mejor valor del objetivo entre las factibles. El plan “producir todo lo pedido” puede ser **no factible** si excede la capacidad; un plan conservador puede ser factible pero lejos del óptimo.

**Programación lineal (PL).** Si objetivo y restricciones son lineales, el óptimo está en un vértice de la región factible y se encuentra de forma exacta y rápida (método simplex o *HiGHS*).

### 7.2 Ejemplo ejecutado

**Código** (`modulo6/m6_7_optimizacion_fundamentos.py`)

```python
# Fundamentos de optimizacion: variables de decision, funcion objetivo, restricciones; soluciones factibles vs optimas
import itertools
import numpy as np
import pandas as pd
from scipy.optimize import linprog
from gd import cargar_parametros, cargar_productos

p, pr = cargar_parametros(), cargar_productos()
tp = p.set_index("estacion").tiempo_proceso_min
disp = (p.mtbf_min / (p.mtbf_min + p.mttr_min)).values
prods = pr.producto.tolist()
# Restriccion del cuello (Etiquetado): minutos por unidad de cada producto y minutos disponibles por turno
a = np.array([tp["Etiquetado"] * r.factor_tiempo if "Etiquetado" in r.ruta else 0.0 for r in pr.itertuples()])
cap = 480 * disp[list(p.estacion).index("Etiquetado")]
m = pr.margen_usd.values; dmax = pr.demanda_dia.values
print("MODELO (simplificado al cuello Etiquetado):")
print("  variables de decision : x_A, x_B, x_C = unidades por turno de cada producto")
print(f"  funcion objetivo      : max {m[0]}*x_A + {m[1]}*x_B + {m[2]}*x_C   (USD de margen)")
print(f"  restriccion capacidad : {a[0]:.2f}*x_A + {a[1]:.2f}*x_B + 0*x_C <= {cap:.0f} min de Etiquetado")
print(f"  restricciones demanda : x <= {dmax.tolist()}   |   x >= 0\n")

# 1) Enumeracion en una rejilla de pasos de 10 unidades: factibles, y cual es la mejor
fact = []
for x in itertools.product(range(0, dmax[0] + 1, 10), range(0, dmax[1] + 1, 10), range(0, dmax[2] + 1, 10)):
    x = np.array(x)
    if a @ x <= cap: fact.append((x, m @ x))
mejor = max(fact, key=lambda t: t[1])
print(f"Soluciones factibles en la rejilla: {len(fact)} de {len(range(0,111,10))*len(range(0,71,10))*len(range(0,51,10))}")
print(f"Mejor en la rejilla : x = {mejor[0].tolist()}  margen = {mejor[1]:.1f} USD")
ing = np.array([110, 70, 50])
print(f"'Producir todo lo pedido' {ing.tolist()}: {'FACTIBLE' if a @ ing <= cap else 'NO factible'} (usa {a@ing:.0f} min de {cap:.0f})")
prop = np.array([60, 40, 50])
print(f"Un plan factible no optimo {prop.tolist()}: margen = {m @ prop:.1f} USD, usa {a@prop:.0f} min")

# 2) Solucion exacta con programacion lineal
r = linprog(-m, A_ub=[a], b_ub=[cap], bounds=list(zip([0] * 3, dmax)))
print(f"\nlinprog (optimo exacto): x = {r.x.round(1).tolist()}  margen = {-r.fun:.1f} USD  | minutos usados {a@r.x:.0f} de {cap:.0f}")
print(f"La rejilla (pasos de 10) se queda a {(-r.fun - mejor[1]):.1f} USD del optimo; factible != optimo.")
print("\nMargen por minuto de cuello:", {pr.producto[k]: (round(float(m[k] / a[k]), 2) if a[k] else 'sin cuello') for k in range(3)})
```

**Salida real**

```text
MODELO (simplificado al cuello Etiquetado):
  variables de decision : x_A, x_B, x_C = unidades por turno de cada producto
  funcion objetivo      : max 6.0*x_A + 9.5*x_B + 4.5*x_C   (USD de margen)
  restriccion capacidad : 2.40*x_A + 3.00*x_B + 0*x_C <= 449 min de Etiquetado
  restricciones demanda : x <= [110, 70, 50]   |   x >= 0

Soluciones factibles en la rejilla: 564 de 576
Mejor en la rejilla : x = [110, 60, 50]  margen = 1455.0 USD
'Producir todo lo pedido' [110, 70, 50]: NO factible (usa 474 min de 449)
Un plan factible no optimo [60, 40, 50]: margen = 965.0 USD, usa 264 min

linprog (optimo exacto): x = [99.5, 70.0, 50.0]  margen = 1487.1 USD  | minutos usados 449 de 449
La rejilla (pasos de 10) se queda a 32.1 USD del optimo; factible != optimo.

Margen por minuto de cuello: {'A_500ml': 2.5, 'B_1L': 3.17, 'C_sin_etiqueta': 'sin cuello'}
```

**Cómo leer la salida**
- El modelo (solo con el cuello Etiquetado) tiene 3 variables y capacidad de 449 min/turno.
- “Producir todo lo pedido” (110/70/50) usa **474 min de 449: no es factible**. En una rejilla de pasos de 10 hay 564 planes factibles de 576; el mejor de la rejilla deja 1 455 USD.
- El óptimo exacto de `linprog` es A = 99.5, B = 70, C = 50 con **1 487.1 USD**: 32 USD más que la mejor solución de la rejilla. Un plan factible cualquiera (60/40/50) deja solo 965 USD.
- Margen por minuto de cuello: B 3.17 USD/min > A 2.50 USD/min; C no consume cuello, por eso se produce completo.

---

## 8. Modelamiento de problemas de optimización con SciPy

### 8.1 Teoría

**Preparación de los datos del problema.** Matriz $A$ (estaciones × productos) con los minutos por unidad; vector de capacidades $K_i=480\cdot A_i\cdot r_i$ (disponibilidad × recursos); vectores de margen y de demanda máxima.

**Definición de objetivos de costo o producción.** `scipy.optimize.linprog(c, A_ub, b_ub, bounds)` **minimiza** $c^Tx$; para maximizar se pasa $-m$. Otros objetivos: maximizar unidades totales, minimizar costo.

**Formulación de restricciones operativas.** Cada estación es una fila de `A_ub`; los límites de demanda van en `bounds`.

**Precios sombra.** Valor dual de cada restricción: USD adicionales por cada minuto extra de esa estación. Distinto de cero solo en las restricciones **activas** (el cuello).

**Programación entera mixta.** `scipy.optimize.milp` permite variables enteras (número de máquinas) junto con continuas (unidades): sirve para decidir cuántas máquinas conviene tener.

### 8.2 Ejemplo ejecutado

**Código** (`modulo6/m6_8_scipy_modelos.py`)

```python
# Modelamiento de problemas de optimizacion con SciPy: datos, objetivos de costo/produccion y restricciones operativas
import numpy as np
import pandas as pd
from scipy.optimize import linprog, milp, LinearConstraint, Bounds
from gd import cargar_parametros, cargar_productos, cargar_costos

p, pr, c = cargar_parametros(), cargar_productos(), cargar_costos()
est = list(p.estacion); P = len(pr)
disp = (p.mtbf_min / (p.mtbf_min + p.mttr_min)).values
# Matriz A[e, p] = minutos de la estacion e por unidad del producto p (0 si no pasa por ella)
A = np.array([[p.tiempo_proceso_min[i] * r.factor_tiempo if est[i] in r.ruta else 0.0 for r in pr.itertuples()] for i in range(len(est))])
cap = 480 * disp * p.recursos.values
print("1) PREPARACION DE DATOS: minutos por unidad (filas = estaciones, columnas = productos)")
print(pd.DataFrame(A, index=est, columns=pr.producto).round(2).to_string())
print("Capacidad (min/turno):", dict(zip(est, cap.round(0).tolist())))

# 2) PL: maximizar margen con TODAS las estaciones como restricciones
m = pr.margen_usd.values
r = linprog(-m, A_ub=A, b_ub=cap, bounds=list(zip([0] * P, pr.demanda_dia)), method="highs")
print(f"\n2) PROGRAMACION LINEAL (max margen): x = {dict(zip(pr.producto, r.x.round(1).tolist()))}  margen = {-r.fun:.1f} USD/turno")
print(f"   uso de capacidad: {dict(zip(est, (A @ r.x / cap).round(2).tolist()))}")
print("   precios sombra (USD ganados por cada minuto extra de capacidad):", dict(zip(est, (-r.ineqlin.marginals).round(2).tolist())))

# 3) Objetivo de produccion: maximizar unidades totales (en lugar de margen)
r2 = linprog(-np.ones(P), A_ub=A, b_ub=cap, bounds=list(zip([0] * P, pr.demanda_dia)), method="highs")
print(f"\n3) Max unidades: x = {dict(zip(pr.producto, r2.x.round(1).tolist()))} total {r2.x.sum():.0f} u | margen {m@r2.x:.1f} USD (menor que {-r.fun:.1f})")

# 4) Entera mixta: cuantas etiquetadoras (1..3) y llenadoras (1..3) conviene tener, con su costo
cc = c.set_index("estacion"); costo_h = (cc.costo_maquina_h + cc.operarios_por_maq * cc.costo_operario_h).values
ie, il = est.index("Etiquetado"), est.index("Llenado")
# variables: x_A,x_B,x_C, n_etiq, n_llen
cobj = np.r_[-m, costo_h[ie] * 8, costo_h[il] * 8]
filas, lb, ub = [], [], []
for i in range(len(est)):
    fila = np.r_[A[i], 0, 0]
    if i == ie: fila[P] = -480 * disp[i]
    elif i == il: fila[P + 1] = -480 * disp[i]
    filas.append(fila); lb.append(-np.inf); ub.append(0 if i in (ie, il) else cap[i])
res = milp(cobj, constraints=LinearConstraint(np.array(filas), lb, ub), integrality=[0] * P + [1, 1],
           bounds=Bounds([0] * P + [1, 1], list(pr.demanda_dia) + [3, 3]))
x = res.x
print(f"\n4) ENTERA MIXTA (margen - costo de maquinas adicionales): etiquetadoras = {x[P]:.0f}, llenadoras = {x[P+1]:.0f}")
print(f"   plan x = {dict(zip(pr.producto, x[:P].round(1).tolist()))}  utilidad (solo margen - esas maquinas) = {-res.fun:.1f} USD/turno")
```

**Salida real**

```text
1) PREPARACION DE DATOS: minutos por unidad (filas = estaciones, columnas = productos)
producto    A_500ml  B_1L  C_sin_etiqueta
Lavado          1.2  1.50            1.32
Llenado         1.8  2.25            1.98
Tapado          1.5  1.88            1.65
Etiquetado      2.4  3.00            0.00
Empaque         1.4  1.75            1.54
Capacidad (min/turno): {'Lavado': 465.0, 'Llenado': 457.0, 'Tapado': 470.0, 'Etiquetado': 449.0, 'Empaque': 944.0}

2) PROGRAMACION LINEAL (max margen): x = {'A_500ml': 99.5, 'B_1L': 70.0, 'C_sin_etiqueta': 50.0}  margen = 1487.1 USD/turno
   uso de capacidad: {'Lavado': 0.63, 'Llenado': 0.95, 'Tapado': 0.77, 'Etiquetado': 1.0, 'Empaque': 0.36}
   precios sombra (USD ganados por cada minuto extra de capacidad): {'Lavado': 0.0, 'Llenado': 0.0, 'Tapado': 0.0, 'Etiquetado': 2.5, 'Empaque': 0.0}

3) Max unidades: x = {'A_500ml': 110.0, 'B_1L': 61.6, 'C_sin_etiqueta': 50.0} total 222 u | margen 1470.3 USD (menor que 1487.1)

4) ENTERA MIXTA (margen - costo de maquinas adicionales): etiquetadoras = 1, llenadoras = 1
   plan x = {'A_500ml': 99.5, 'B_1L': 70.0, 'C_sin_etiqueta': 50.0}  utilidad (solo margen - esas maquinas) = 1167.1 USD/turno
```

**Cómo leer la salida**
- **PL (máx. margen):** A = 99.5, B = 70, C = 50 → 1 487.1 USD/turno. Uso de capacidad: Etiquetado 100 %, Llenado 95 %, Tapado 77 %, Lavado 63 %, Empaque 36 %.
- **Precio sombra:** solo Etiquetado es distinto de cero (**2.50 USD por minuto adicional**): es la restricción activa y dice cuánto vale ampliarla.
- **Objetivo de producción (máx. unidades):** 222 u pero margen 1 470.3 USD < 1 487.1: *producir más unidades no es producir con más rentabilidad.*
- **Entera mixta:** con los costos de máquinas, lo óptimo es **1 etiquetadora y 1 llenadora** (utilidad 1 167.1 USD, descontando solo el costo de esas máquinas): coincide con la evaluación económica del tema 5.

---

## 9. Integración de resultados de optimización y simulación

### 9.1 Teoría

**Evaluación del plan recomendado en el gemelo.** La optimización usa un modelo *estático* (tiempos fijos, 100 % de calidad); el gemelo agrega **variabilidad, fallas, defectos y colas**. Se alimenta al gemelo con las cantidades del plan (volumen total → intervalo entre llegadas; proporciones → mezcla de productos) y se mide lo que realmente se entrega.

**Comparación con el escenario base** y **análisis de diferencias entre la solución matemática y el comportamiento simulado.** La brecha entre el ingreso del modelo y el simulado mide cuánto “optimismo” tiene el modelo. Se reduce **planificando con holgura** (p. ej. usar solo 90 % de la capacidad).

### 9.2 Ejemplo ejecutado

**Código** (`modulo6/m6_9_integracion_opt_sim.py`)

```python
# Integracion de resultados de optimizacion y simulacion: evaluar el plan recomendado y comparar solucion matematica vs comportamiento simulado
import numpy as np
import pandas as pd
from scipy.optimize import linprog
from gd import cargar_parametros, cargar_productos, cargar_costos, Linea, economia

p, pr, c = cargar_parametros(), cargar_productos(), cargar_costos()
est = list(p.estacion)
disp = (p.mtbf_min / (p.mtbf_min + p.mttr_min)).values
A = np.array([[p.tiempo_proceso_min[i] * r.factor_tiempo if est[i] in r.ruta else 0.0 for r in pr.itertuples()] for i in range(len(est))])
cap = 480 * disp * p.recursos.values
m = pr.margen_usd.values
def plan(factor):
    r = linprog(-m, A_ub=A, b_ub=cap * factor, bounds=list(zip([0] * 3, pr.demanda_dia)), method="highs")
    return r.x
planes = {"PL optimo (100 % de capacidad)": plan(1.0), "PL con holgura (90 %)": plan(0.9), "Producir todo lo pedido": pr.demanda_dia.values.astype(float)}

filas = []
for nombre, x in planes.items():
    q = pr.copy(); q["prob"] = x / x.sum()
    res = []
    for s in range(15):
        l = Linea(p, q, ia_min=480 / x.sum(), semilla=600 + s, plazo_min=60); r = l.correr()
        pz = pd.DataFrame(l.piezas); b = pz[pz.t_sal.notna() & ~pz.defecto]
        por_prod = b.producto.value_counts().reindex(pr.producto, fill_value=0).values
        e = economia(l, r, c, pr)
        res.append([*por_prod, e["ingreso"], e["utilidad"], r["ciclo_medio"], r["wip_prom"]])
    mu = np.mean(res, axis=0)
    filas.append({"plan": nombre, "planeadas": x.sum(), "entregadas_buenas": mu[:3].sum(),
                  "margen_modelo": m @ x, "ingreso_simulado": mu[3], "brecha_%": (mu[3] / (m @ x) - 1) * 100,
                  "utilidad_sim": mu[4], "ciclo": mu[5], "wip": mu[6]})
d = pd.DataFrame(filas).set_index("plan")
print(d.round(1).to_string())
print("\nPlan optimo del modelo:", dict(zip(pr.producto, planes["PL optimo (100 % de capacidad)"].round(1).tolist())))
print("La solucion matematica asume tiempos fijos y 100 % de calidad; el gemelo agrega variabilidad, fallas y defectos: el ingreso simulado queda por debajo del modelo.")
mejor = d.utilidad_sim.idxmax()
print(f"Mayor utilidad simulada: '{mejor}'")
```

**Salida real**

```text
                                planeadas  entregadas_buenas  margen_modelo  ingreso_simulado  brecha_%  utilidad_sim  ciclo   wip
plan                                                                                                                              
PL optimo (100 % de capacidad)      219.5              184.9         1487.1            1234.8     -17.0         543.5   32.9  15.6
PL con holgura (90 %)               200.8              172.8         1374.9            1171.8     -14.8         496.2   24.8  10.2
Producir todo lo pedido             230.0              187.8         1550.0            1253.0     -19.2         531.1   43.3  21.1

Plan optimo del modelo: {'A_500ml': 99.5, 'B_1L': 70.0, 'C_sin_etiqueta': 50.0}
La solucion matematica asume tiempos fijos y 100 % de calidad; el gemelo agrega variabilidad, fallas y defectos: el ingreso simulado queda por debajo del modelo.
Mayor utilidad simulada: 'PL optimo (100 % de capacidad)'
```

**Cómo leer la salida**
- El plan óptimo promete 1 487 USD de margen, pero el gemelo entrega **1 235 USD (−17 %)**: el modelo ignoraba defectos (~10 %) y la variabilidad.
- “Producir todo lo pedido” promete 1 550 USD y entrega 1 253 (−19.2 %) con el **mayor ciclo** (43 min) y WIP 21.
- La planificación con holgura (90 %) tiene menos brecha (−14.8 %), ciclo de 25 min y WIP de 10 pero menos utilidad.
- La **mayor utilidad simulada** corresponde al plan óptimo (544 USD/turno). La optimización sirve para **ordenar** las alternativas; los números absolutos hay que validarlos en el gemelo.

---

## 10. Análisis de sensibilidad de parámetros

### 10.1 Teoría

**Cambios en demanda, costos y recursos.** Se mueve cada parámetro ±20 % (uno a la vez) y se mide el cambio de la utilidad. El resultado se muestra en un **diagrama de tornado**.

**Identificación de variables con mayor efecto.** La barra más larga es la que más conviene medir bien y vigilar.

**Evaluación de la estabilidad de las alternativas.** Una decisión es **robusta** si la alternativa ganadora lo sigue siendo al variar los supuestos inciertos (demanda, calidad del mantenimiento). Si cambia de ganadora, la decisión depende del escenario y hay que decidir con más cuidado.

### 10.2 Ejemplo ejecutado

**Código** (`modulo6/m6_10_sensibilidad.py`)

```python
# Analisis de sensibilidad: cambios en demanda, costos y recursos; variables de mayor efecto; estabilidad de las alternativas
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from gd import cargar_parametros, cargar_productos, cargar_costos, evaluar, modificar

p, pr, c = cargar_parametros(), cargar_productos(), cargar_costos()
N = 10
def utilidad(params=p, prod=pr, cost=c, ia=2.2):
    return evaluar(params, prod, cost, n=N, semilla0=800, ia_min=ia, plazo_min=60).utilidad.mean()

base = utilidad()
print(f"Utilidad base: {base:.1f} USD/turno\n")
def escala(df, col, f): d = df.copy(); d[col] = d[col] * f; return d
casos = {
    "Demanda (ritmo de pedidos)":  lambda f: utilidad(ia=2.2 / f),
    "Margen de los productos":     lambda f: utilidad(prod=escala(pr, "margen_usd", f)),
    "Tiempo de Etiquetado":        lambda f: utilidad(params=modificar(p, {("Etiquetado", "tiempo_proceso_min"): 2.4 * f})),
    "Tiempo de Llenado":           lambda f: utilidad(params=modificar(p, {("Llenado", "tiempo_proceso_min"): 1.8 * f})),
    "MTTR de todas las maquinas":  lambda f: utilidad(params=p.assign(mttr_min=p.mttr_min * f)),
    "Costo hora-maquina":          lambda f: utilidad(cost=escala(c, "costo_maquina_h", f)),
    "Costo de mano de obra":       lambda f: utilidad(cost=escala(c, "costo_operario_h", f)),
}
filas = []
for n, fn in casos.items():
    lo, hi = fn(0.8), fn(1.2)
    filas.append({"parametro": n, "utilidad_-20%": lo, "utilidad_+20%": hi, "rango": abs(hi - lo)})
t = pd.DataFrame(filas).sort_values("rango", ascending=False).set_index("parametro")
print(t.round(1).to_string())
print("\nVariables con mayor efecto:", list(t.index[:3]))

ax = plt.figure(figsize=(7, 3.2)).gca()
for k, (n, r) in enumerate(t[::-1].iterrows()):
    ax.barh(k, r["utilidad_+20%"] - base, left=base, color="#4c78a8"); ax.barh(k, r["utilidad_-20%"] - base, left=base, color="#e45756")
ax.set_yticks(range(len(t))); ax.set_yticklabels(t.index[::-1]); ax.axvline(base, c="k", lw=.8); ax.set_xlabel("utilidad USD/turno (azul: +20 %, rojo: -20 %)")
plt.tight_layout(); plt.savefig("figs/m6_tornado.png", dpi=130)

print("\nESTABILIDAD DE LAS ALTERNATIVAS (utilidad USD/turno) segun demanda y mantenimiento:")
alt = {"2a etiquetadora": modificar(p, {("Etiquetado", "recursos"): 2}), "Etiquetado -15 % tiempo": modificar(p, {("Etiquetado", "tiempo_proceso_min"): 2.04})}
filas = []
for dem in (0.8, 1.0, 1.2):
    for mt in (0.5, 1.0, 2.0):
        fila = {"demanda": f"x{dem}", "MTTR": f"x{mt}", "base": utilidad(params=p.assign(mttr_min=p.mttr_min * mt), ia=2.2 / dem)}
        for n, q in alt.items(): fila[n] = utilidad(params=q.assign(mttr_min=q.mttr_min * mt), ia=2.2 / dem)
        fila["ganadora"] = max(("base", *alt), key=lambda k: fila[k])
        filas.append(fila)
print(pd.DataFrame(filas).round(0).to_string(index=False))
```

**Salida real**

```text
Utilidad base: 483.6 USD/turno

                            utilidad_-20%  utilidad_+20%  rango
parametro                                                      
Margen de los productos             246.6          720.6  474.0
Tiempo de Etiquetado                537.7          302.5  235.2
Costo hora-maquina                  574.8          392.4  182.4
Tiempo de Llenado                   467.4          339.4  128.0
MTTR de todas las maquinas          478.5          391.8   86.8
Costo de mano de obra               523.6          443.6   80.0
Demanda (ritmo de pedidos)          382.5          449.2   66.7

Variables con mayor efecto: ['Margen de los productos', 'Tiempo de Etiquetado', 'Costo hora-maquina']

ESTABILIDAD DE LAS ALTERNATIVAS (utilidad USD/turno) segun demanda y mantenimiento:
demanda MTTR  base  2a etiquetadora  Etiquetado -15 % tiempo                ganadora
   x0.8 x0.5 375.0            191.0                    372.0                    base
   x0.8 x1.0 382.0            196.0                    334.0                    base
   x0.8 x2.0 238.0            155.0                    204.0                    base
   x1.0 x0.5 569.0            459.0                    608.0 Etiquetado -15 % tiempo
   x1.0 x1.0 484.0            439.0                    552.0 Etiquetado -15 % tiempo
   x1.0 x2.0 343.0            271.0                    373.0 Etiquetado -15 % tiempo
   x1.2 x0.5 509.0            522.0                    662.0 Etiquetado -15 % tiempo
   x1.2 x1.0 449.0            417.0                    623.0 Etiquetado -15 % tiempo
   x1.2 x2.0 222.0            356.0                    504.0 Etiquetado -15 % tiempo
```

![m6_tornado](figs/m6_tornado.png)

**Cómo leer la salida**
- Utilidad base 483.6 USD/turno. Parámetros por efecto (rango entre −20 % y +20 %): **margen de los productos** (474 USD), **tiempo de Etiquetado** (235), **costo hora-máquina** (182), tiempo de Llenado (128), MTTR (87), mano de obra (80) y demanda (67).
- Estabilidad: “Etiquetado −15 % de tiempo” gana en 6 de las 9 combinaciones; con **demanda baja (×0.8)** gana el escenario *sin* inversión; la segunda etiquetadora **no gana en ninguna**. La decisión de modernizar es robusta mientras la demanda no baje; la de comprar una segunda etiquetadora no lo es.
- El precio de venta (margen) pesa más que cualquier mejora técnica: el análisis de sensibilidad **dirige qué dato vale la pena conocer mejor**.

---

## 11. Taller práctico: evaluación de un plan productivo

### 11.1 Qué pide el folleto
Formular un caso industrial, ejecutar el modelo de optimización, evaluar el plan mediante el gemelo digital y seleccionar y justificar una alternativa.

### 11.2 Ejemplo ejecutado

**Código** (`modulo6/m6_11_taller_plan.py`)

```python
# TALLER: formular un caso industrial, ejecutar la optimizacion, evaluar el plan en el gemelo y seleccionar una alternativa
import numpy as np
import pandas as pd
from scipy.optimize import linprog
from gd import cargar_parametros, cargar_productos, cargar_costos, evaluar

p, pr, c = cargar_parametros(), cargar_productos(), cargar_costos()
print("CASO: pedido semanal de la linea de embotellado. Demandas (u/dia): A=110, B=70, C=50. Se puede trabajar 1 turno de 8 h.")
print("Pregunta: que plan diario conviene y si la linea puede cumplirlo?\n")

est = list(p.estacion)
disp = (p.mtbf_min / (p.mtbf_min + p.mttr_min)).values
A = np.array([[p.tiempo_proceso_min[i] * r.factor_tiempo if est[i] in r.ruta else 0.0 for r in pr.itertuples()] for i in range(len(est))])
cap = 480 * disp * p.recursos.values
m = pr.margen_usd.values
def pl(f): return linprog(-m, A_ub=A, b_ub=cap * f, bounds=list(zip([0] * 3, pr.demanda_dia)), method="highs").x

planes = {"P1 Pedido completo": pr.demanda_dia.values.astype(float), "P2 PL optimo": pl(1.0), "P3 PL con holgura 90 %": pl(0.9)}
print("Planes (unidades por dia):")
for n, x in planes.items(): print(f"  {n:<24} {dict(zip(pr.producto, x.round(0).tolist()))}  total {x.sum():.0f}  | margen del modelo {m@x:.0f} USD")

filas = []
for n, x in planes.items():
    q = pr.copy(); q["prob"] = x / x.sum()
    d = evaluar(p, q, c, n=20, semilla0=1200, ia_min=480 / x.sum(), plazo_min=60)
    filas.append({"plan": n, "planeadas": d.ingresadas.mean(), "buenas": d.buenas.mean(), "tardias": d.tardias.mean(),
                  "ciclo": d.ciclo_medio.mean(), "ingreso": d.ingreso.mean(), "costo": d.costo_total.mean(), "utilidad": d.utilidad.mean(),
                  "ic95_util": 2.09 * d.utilidad.std() / 20 ** .5})
t = pd.DataFrame(filas).set_index("plan")
print("\nEVALUACION EN EL GEMELO DIGITAL (20 replicas):")
print(t.round(1).to_string())
sel = t.utilidad.idxmax()
print(f"\nAlternativa seleccionada: {sel} (utilidad {t.utilidad[sel]:.0f} +/- {t.ic95_util[sel]:.0f} USD/turno)")
print(f"Justificacion: frente al pedido completo mejora {t.utilidad[sel]-t.utilidad.iloc[0]:+.0f} USD/turno y reduce el ciclo de {t.ciclo.iloc[0]:.0f} a {t.ciclo[sel]:.0f} min.")
otro = t.drop(sel).utilidad.idxmax()
dif, ic = t.utilidad[sel] - t.utilidad[otro], t.ic95_util[sel] + t.ic95_util[otro]
print(f"Cuidado: frente a '{otro}' la diferencia es {dif:+.0f} USD y los IC95 suman {ic:.0f}: {'NO es concluyente' if abs(dif) < ic else 'es significativa'}.")
print(f"Desempate por riesgo: tardias {t.tardias[sel]:.0f} (seleccionado) vs {t.tardias[otro]:.0f} ('{otro}'); variabilidad (IC95) {t.ic95_util[sel]:.0f} vs {t.ic95_util[otro]:.0f}.")
```

**Salida real**

```text
CASO: pedido semanal de la linea de embotellado. Demandas (u/dia): A=110, B=70, C=50. Se puede trabajar 1 turno de 8 h.
Pregunta: que plan diario conviene y si la linea puede cumplirlo?

Planes (unidades por dia):
  P1 Pedido completo       {'A_500ml': 110.0, 'B_1L': 70.0, 'C_sin_etiqueta': 50.0}  total 230  | margen del modelo 1550 USD
  P2 PL optimo             {'A_500ml': 100.0, 'B_1L': 70.0, 'C_sin_etiqueta': 50.0}  total 220  | margen del modelo 1487 USD
  P3 PL con holgura 90 %   {'A_500ml': 81.0, 'B_1L': 70.0, 'C_sin_etiqueta': 50.0}  total 201  | margen del modelo 1375 USD

EVALUACION EN EL GEMELO DIGITAL (20 replicas):
                        planeadas  buenas  tardias  ciclo  ingreso  costo  utilidad  ic95_util
plan                                                                                          
P1 Pedido completo          227.1   176.4     60.8   45.4   1168.0  725.6     442.5       80.5
P2 PL optimo                221.6   174.6     46.8   39.5   1171.1  710.1     461.1       57.0
P3 PL con holgura 90 %      199.4   166.6     19.4   28.3   1134.1  680.1     454.0       40.1

Alternativa seleccionada: P2 PL optimo (utilidad 461 +/- 57 USD/turno)
Justificacion: frente al pedido completo mejora +19 USD/turno y reduce el ciclo de 45 a 40 min.
Cuidado: frente a 'P3 PL con holgura 90 %' la diferencia es +7 USD y los IC95 suman 97: NO es concluyente.
Desempate por riesgo: tardias 47 (seleccionado) vs 19 ('P3 PL con holgura 90 %'); variabilidad (IC95) 57 vs 40.
```

**Cómo leer la salida**
- Tres planes: P1 (pedido completo, 230 u/día), P2 (óptimo de PL, 220 u/día) y P3 (PL con holgura 90 %, 201 u/día).
- En el gemelo: P2 tiene la mayor utilidad media (461 USD/turno), pero **los IC95 de los tres planes se traslapan**; P3 destaca por **tener muchas menos piezas tardías (19 vs 47–61)** y un ciclo de 28 min.
- Conclusión honesta: P2 maximiza la utilidad esperada y P3 minimiza el riesgo de incumplir plazos; el taller pide *seleccionar y justificar*, y la justificación debe decir **cuál criterio** se prioriza (rentabilidad o servicio) y reconocer cuando la diferencia no es concluyente.

---

## 12. Dashboard interactivo con Streamlit

### 12.1 Teoría

Un dashboard convierte el gemelo en una herramienta que un gerente puede usar sin programar:
- **Controles** (barras, selectores) = entradas del escenario.
- **Indicadores** (`st.metric`) = resultados clave: unidades buenas, ciclo, utilidad, costo unitario.
- **Gráficos y tablas** = utilización, WIP, detalle por estación.

Streamlit reejecuta el script completo cada vez que cambia un control. Se ejecuta con `PYTHONPATH=. streamlit run modulo6/app_streamlit.py` desde `programa/`. En Colab se expone con un túnel (`pyngrok` o `localtunnel`).

### 12.2 Código de la aplicación

```python
# modulo6/app_streamlit.py
"""Dashboard del gemelo digital de la linea de embotellado.
Ejecutar desde la carpeta programa/ :   PYTHONPATH=. streamlit run modulo6/app_streamlit.py"""
import pandas as pd
import streamlit as st
from gd import Linea, cargar_costos, cargar_parametros, cargar_productos, economia, modificar

st.set_page_config(page_title="Gemelo digital - linea de embotellado", layout="wide")
st.title("Gemelo digital - linea de embotellado")

p, pr, c = cargar_parametros(), cargar_productos(), cargar_costos()
with st.sidebar:
    st.header("Escenario")
    demanda = st.slider("Demanda (unidades por turno)", 100, 300, 200, 10)
    etiq = st.selectbox("Etiquetadoras", [1, 2], index=0)
    llen = st.selectbox("Llenadoras", [1, 2], index=0)
    mttr = st.slider("MTTR (min) de todas las maquinas", 5, 40, 20, 5)
    pa, pb = st.slider("% de producto A", 0, 100, 50, 5), st.slider("% de producto B", 0, 100, 30, 5)
    n = st.slider("Replicas", 1, 10, 3)
if pa + pb > 100:
    st.error("A + B no puede superar 100 %"); st.stop()

q = modificar(p, {("Etiquetado", "recursos"): etiq, ("Llenado", "recursos"): llen})
q["mttr_min"] = float(mttr)
mix = pr.copy(); mix["prob"] = [pa / 100, pb / 100, (100 - pa - pb) / 100]

filas, ult = [], None
for k in range(n):
    l = Linea(q, mix, ia_min=480 / demanda, semilla=1000 + k, plazo_min=60)
    r = l.correr(); e = economia(l, r, c, mix)
    filas.append({"terminadas": r["terminadas"], "buenas": e["buenas"], "ciclo": r["ciclo_medio"], "wip": r["wip_prom"],
                  "utilidad": e["utilidad"], "costo_unit": e["costo_unitario"], "tardias": r["tardias"]})
    ult = (l, r)
d = pd.DataFrame(filas).mean()

a, b, c3, d4 = st.columns(4)
a.metric("Unidades buenas / turno", f"{d.buenas:.0f}")
b.metric("Ciclo medio (min)", f"{d.ciclo:.1f}")
c3.metric("Utilidad / turno (USD)", f"{d.utilidad:.0f}")
d4.metric("Costo por unidad (USD)", f"{d.costo_unit:.2f}")

l, r = ult
col1, col2 = st.columns(2)
col1.subheader("Utilizacion por estacion")
col1.bar_chart(r["estaciones"].set_index("estacion").util)
col2.subheader("Unidades en proceso (ultima replica)")
col2.line_chart(pd.DataFrame({"WIP": [s[1] for s in l.serie]}, index=[s[0] for s in l.serie]))
st.subheader("Indicadores por estacion")
st.dataframe(r["estaciones"].round(3), use_container_width=True)
```

### 12.3 Prueba ejecutada de la aplicación

La app se prueba en modo *headless* (sin navegador): se carga, se cambian controles y se leen las métricas que muestra.

**Código** (`modulo6/m6_12_dashboard.py`)

```python
# Dashboard interactivo (Streamlit): se prueba en modo 'headless' cambiando controles y leyendo las metricas
import warnings; warnings.filterwarnings("ignore")
import logging; logging.disable(logging.CRITICAL)
from streamlit.testing.v1 import AppTest

at = AppTest.from_file("app_streamlit.py", default_timeout=120).run()
def metricas(at): return {m.label: m.value for m in at.metric}
print("Excepciones al cargar:", len(at.exception))
print("Controles:", [s.label for s in at.slider], "+", [s.label for s in at.selectbox])
print("\nEscenario inicial (200 u/turno, 1 etiquetadora, 1 llenadora):")
for k, v in metricas(at).items(): print(f"  {k:<28}{v}")

at.selectbox[0].set_value(2).run()                       # segunda etiquetadora
print("\nCon 2 etiquetadoras:")
for k, v in metricas(at).items(): print(f"  {k:<28}{v}")
at.selectbox[1].set_value(2).run()                       # segunda llenadora
print("\nCon 2 etiquetadoras y 2 llenadoras:")
for k, v in metricas(at).items(): print(f"  {k:<28}{v}")
print("\nTablas en pantalla:", len(at.dataframe), "| graficos:", len(at.get('arrow_bar_chart')) + len(at.get('arrow_line_chart')))
```

**Salida real**

```text
Excepciones al cargar: 0
Controles: ['Demanda (unidades por turno)', 'MTTR (min) de todas las maquinas', '% de producto A', '% de producto B', 'Replicas'] + ['Etiquetadoras', 'Llenadoras']

Escenario inicial (200 u/turno, 1 etiquetadora, 1 llenadora):
  Unidades buenas / turno     145
  Ciclo medio (min)           40.8
  Utilidad / turno (USD)      279
  Costo por unidad (USD)      4.99

Con 2 etiquetadoras:
  Unidades buenas / turno     158
  Ciclo medio (min)           14.9
  Utilidad / turno (USD)      242
  Costo por unidad (USD)      5.22

Con 2 etiquetadoras y 2 llenadoras:
  Unidades buenas / turno     173
  Ciclo medio (min)           23.2
  Utilidad / turno (USD)      192
  Costo por unidad (USD)      5.74

Tablas en pantalla: 1 | graficos: 0
```

**Cómo leer la salida**
- La app carga sin excepciones y expone los controles esperados.
- Con el escenario inicial (200 u/turno) entrega 145 u buenas, ciclo 40.8 min, utilidad 279 USD. Al añadir una 2.ª etiquetadora sube a 158 u y el ciclo cae a 14.9 min **pero la utilidad baja a 242 USD**; con las dos máquinas adicionales llega a 173 u y 192 USD.
- Es el mismo mensaje del tema 5 visto desde el dashboard: *más capacidad sube la producción pero no necesariamente la utilidad.* (Nota: aquí el MTTR del control aplica a todas las máquinas por igual, por eso los números difieren de los demás ejemplos.)

---

## Proyecto integrador (semanas 15–16)

Reúne todo lo anterior en un único entregable:

1. **Datos de entrada** en CSV (estaciones, productos, costos, demanda histórica).
2. **Gemelo** de la línea con fallas y calidad, **verificado** (módulo III–V) y **calibrado** contra datos reales (módulo IV–V).
3. **Tres escenarios operativos** comparados con réplicas, semillas comunes e IC95 (módulo V).
4. **Modelo económico** y **plan óptimo con SciPy**, evaluado dentro del gemelo (temas 1–9).
5. **Sensibilidad** de la decisión (tema 10).
6. **Dashboard** con 4 indicadores (tema 12) y un informe de 3–5 páginas con la recomendación, los supuestos y lo que el modelo no cubre.

## Ejercicios propuestos (sin resolver)

1. En `m6_8` agrega una restricción de turno extra de 2 h y compara el margen.
2. En `m6_5` cambia la demanda (`ia_min`) a 2.4 y vuelve a decidir: ¿sigue siendo “Llenado −15 %” la mejor?
3. En `m6_9` usa un factor de holgura de 95 % y compara con el de 90 %.
4. En la app de Streamlit agrega un control para el costo de la hora-máquina y una tabla de costos por estación.

## Lista de comprobación del módulo
- [ ] Calculo utilidad y costo unitario por turno desde el gemelo.
- [ ] Pronostico demanda con Holt/regresión y la comparo con la capacidad simulada.
- [ ] Decido alternativas por utilidad (no solo por producción) y calculo el retorno.
- [ ] Formulo y resuelvo un PL con SciPy e interpreto los precios sombra.
- [ ] Compruebo el plan óptimo en el gemelo y explico la brecha.
- [ ] Hago un tornado de sensibilidad y evalúo la estabilidad de la decisión.
- [ ] Mi dashboard carga sin errores y responde a los controles.

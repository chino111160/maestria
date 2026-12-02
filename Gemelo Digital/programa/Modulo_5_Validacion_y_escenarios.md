# Módulo V — Validación y simulación de escenarios con gemelos digitales

> **Fuente:** temario del módulo V del folleto (`curso.pdf`, págs. 9–10; `curso0.pdf`). Los 11 temas siguen el orden del folleto.
> Usa `gd.py` (anexo del módulo III). Todas las comparaciones usan **réplicas**, **semillas comunes** e **IC95**; los datos son sintéticos y las salidas son las reales.

**Objetivo del módulo:** que tus conclusiones **resistan una crítica**. Se aprende a (a) balancear contra el takt, (b) verificar y validar el modelo, (c) diseñar escenarios comparables, (d) correr experimentos automáticamente y (e) comunicar resultados con evidencia estadística.

**Duración sugerida:** semanas 11–13.

| Semana | Temas del folleto | Entregable |
|---|---|---|
| 11 | 1 Balanceo y takt · 2 Validación · 3 Preparación de escenarios · 4 Demanda | Línea balanceada y modelo verificado/validado |
| 12 | 5 Tiempos · 6 Recursos y turnos · 7 Paradas y disponibilidad · 8 Experimentos | Tabla de resultados por escenario (CSV) |
| 13 | 9 Análisis comparativo · 10 Interpretación y comunicación · 11 Taller | Tabla comparativa + gráficos + recomendación |

---

## 1. Balanceo de líneas y takt time

### 1.1 Teoría

**Comparación del tiempo de ciclo frente al takt time.** El takt es el ritmo del cliente (módulo I). La línea cumple si el ciclo ≤ takt. Con una demanda de 220 u en 480 min: $T_{takt}=480/220=2.18$ min.

**Contenido de trabajo y número mínimo de estaciones.** Si el trabajo total de una unidad es $W=\sum t_k$ (suma de las tareas elementales), el mínimo teórico de estaciones es $N_{min}=\lceil W/T_{takt}\rceil$.

**Redistribución de cargas de trabajo (balanceo).** Se asignan las tareas a las estaciones respetando la **precedencia** (el orden tecnológico) para minimizar el ciclo $C=\max_i(\text{carga}_i)$. Medidas de calidad del balance:

$$ \text{Eficiencia de balanceo}=\frac{W}{N\cdot C},\qquad \text{Retraso por balanceo}=1-\text{eficiencia} $$

Cuando las tareas forman una cadena (cada una depende de la anterior) basta probar los puntos de corte posibles: cada estación toma un tramo contiguo. Para redes de precedencia generales se usan heurísticas (peso posicional, ramificación y poda).

### 1.2 Ejemplo ejecutado

**Código** (`modulo5/m5_1_takt_balanceo.py`)

```python
# Balanceo de lineas y takt time: comparar tiempo de ciclo con el takt y redistribuir cargas de trabajo
import itertools, math
import pandas as pd
from gd import cargar_parametros, replicar

# Tareas elementales en el orden de precedencia (cadena) y su estacion actual
tareas = [("T1 enjuagar", .5, "Lavado"), ("T2 secar", .7, "Lavado"), ("T3 posicionar", .4, "Llenado"),
          ("T4 dosificar", 1.0, "Llenado"), ("T5 verificar nivel", .4, "Llenado"), ("T6 colocar tapa", .6, "Tapado"),
          ("T7 sellar", .9, "Tapado"), ("T8 aplicar etiqueta", 1.2, "Etiquetado"), ("T9 alinear", .7, "Etiquetado"),
          ("T10 verificar codigo", .5, "Etiquetado"), ("T11 agrupar", .8, "Empaque"), ("T12 encajonar", .6, "Empaque")]
t = [x[1] for x in tareas]
total = sum(t)
demanda, disp = 220, 480
takt = disp / demanda
print(f"Contenido total de trabajo = {total:.1f} min | demanda {demanda} u en {disp} min -> takt = {takt:.2f} min")
print(f"Estaciones minimas teoricas = ceil({total:.1f}/{takt:.2f}) = {math.ceil(total / takt)}")

actual = pd.Series({n: sum(x[1] for x in tareas if x[2] == n) for n in dict.fromkeys(x[2] for x in tareas)})
ciclo_a = actual.max()
print(f"\nASIGNACION ACTUAL: {actual.to_dict()}")
print(f"  ciclo = {ciclo_a} min vs takt {takt:.2f} -> {'cumple' if ciclo_a <= takt else 'NO cumple'}")
print(f"  eficiencia de balanceo = {total:.1f}/(5*{ciclo_a}) = {total/(5*ciclo_a):.1%} | retraso por balanceo = {1-total/(5*ciclo_a):.1%}")

# Mejor reparticion en 5 estaciones respetando la secuencia: probar todos los puntos de corte
mejor = None
for cortes in itertools.combinations(range(1, len(t)), 4):
    lim = (0, *cortes, len(t))
    cargas = [sum(t[lim[i]:lim[i + 1]]) for i in range(5)]
    if mejor is None or max(cargas) < max(mejor[0]) - 1e-9:
        mejor = (cargas, lim)
cargas, lim = mejor
print("\nASIGNACION BALANCEADA (5 estaciones, misma secuencia):")
for i in range(5):
    print(f"  Estacion {i+1}: {[tareas[k][0] for k in range(lim[i], lim[i+1])]} = {cargas[i]:.1f} min")
print(f"  ciclo = {max(cargas):.1f} min | eficiencia = {total/(5*max(cargas)):.1%} | capacidad {60/max(cargas):.1f} u/h (antes {60/ciclo_a:.1f})")

# Verificacion con el gemelo: mismos MTBF/MTTR/calidad, tiempos = suma de las nuevas cargas
p = cargar_parametros()
q = p.copy()
q["tiempo_proceso_min"] = cargas
q["tiempo_ideal_min"] = [c * 0.9 for c in cargas]
q["desv_min"] = [c * 0.15 for c in cargas]; q["recursos"] = 1
p2 = p.copy(); p2["recursos"] = 1
a, _ = replicar(p2, 15, ia_min=2.2, fallas=False)
b, _ = replicar(q, 15, ia_min=2.2, fallas=False)
print(f"\nSimulacion (15 replicas, ia=2.2, sin fallas, 1 maquina por estacion):")
print(f"  actual     : terminadas {a.terminadas.mean():6.1f} | ciclo {a.ciclo_medio.mean():6.1f} min")
print(f"  balanceada : terminadas {b.terminadas.mean():6.1f} | ciclo {b.ciclo_medio.mean():6.1f} min")
```

**Salida real**

```text
Contenido total de trabajo = 8.3 min | demanda 220 u en 480 min -> takt = 2.18 min
Estaciones minimas teoricas = ceil(8.3/2.18) = 4

ASIGNACION ACTUAL: {'Lavado': 1.2, 'Llenado': 1.8, 'Tapado': 1.5, 'Etiquetado': 2.4, 'Empaque': 1.4}
  ciclo = 2.4 min vs takt 2.18 -> NO cumple
  eficiencia de balanceo = 8.3/(5*2.4) = 69.2% | retraso por balanceo = 30.8%

ASIGNACION BALANCEADA (5 estaciones, misma secuencia):
  Estacion 1: ['T1 enjuagar', 'T2 secar'] = 1.2 min
  Estacion 2: ['T3 posicionar', 'T4 dosificar'] = 1.4 min
  Estacion 3: ['T5 verificar nivel', 'T6 colocar tapa', 'T7 sellar'] = 1.9 min
  Estacion 4: ['T8 aplicar etiqueta', 'T9 alinear'] = 1.9 min
  Estacion 5: ['T10 verificar codigo', 'T11 agrupar', 'T12 encajonar'] = 1.9 min
  ciclo = 1.9 min | eficiencia = 87.4% | capacidad 31.6 u/h (antes 25.0)

Simulacion (15 replicas, ia=2.2, sin fallas, 1 maquina por estacion):
  actual     : terminadas  192.1 | ciclo   32.6 min
  balanceada : terminadas  206.6 | ciclo   17.3 min
```

**Cómo leer la salida**
- Takt = 2.18 min → mínimo teórico de 4 estaciones. La asignación actual tiene ciclo 2.4 > takt: **no cumple** y su eficiencia de balanceo es 69.2 % (casi 31 % del tiempo de las estaciones se desperdicia).
- La mejor repartición de las mismas 12 tareas en 5 estaciones da cargas 1.2 / 1.4 / 1.9 / 1.9 / 1.9 min: ciclo **1.9 min (31.6 u/h)** y eficiencia 87.4 %. Ahora sí cumple el takt.
- La simulación lo confirma: sin tocar máquinas, la línea balanceada produce 207 u/turno (vs 192) y su ciclo baja de 33 a 17 min. **Balancear es mover trabajo entre estaciones, no comprar equipo.**

---

## 2. Fundamentos de validación de modelos de simulación

### 2.1 Teoría

**Verificación vs. validación** — la distinción más importante del módulo:

| | Pregunta | Cómo se responde |
|---|---|---|
| **Verificación** | ¿Construí bien el modelo? (el código hace lo que quise) | casos con respuesta conocida: D/D/1, M/M/c (Erlang C), Ley de Little, conservación del flujo |
| **Validación** | ¿Construí el modelo correcto? (se parece a la planta real) | comparar indicadores simulados con datos reales: error %, pruebas estadísticas |

**Revisión de la lógica del proceso.** Seguir la historia de una pieza; inspeccionar la animación/bitácora; pruebas de cordura (módulo IV).

**Definición de resultados de referencia.** Antes de validar hay que fijar **contra qué** se compara (producción por turno, tiempo de ciclo) y con **cuántos** datos reales (aquí, 20 turnos).

**Prueba estadística de validación (Welch).** Se compara la media simulada con la real; $p>0.05$ significa que *no hay evidencia* de diferencia (no que sean iguales). Con pocos datos reales la prueba tiene poca potencia: complementa siempre con el **error %**.

**Fórmula de Erlang C** (verificación de una estación con $c$ servidores y llegadas Poisson): con $a=\lambda/\mu$, $\rho=a/c$,

$$ P_w=\frac{\frac{a^c}{c!(1-\rho)}}{\sum_{k=0}^{c-1}\frac{a^k}{k!}+\frac{a^c}{c!(1-\rho)}},\qquad W_q=\frac{P_w}{c\mu-\lambda} $$

### 2.2 Ejemplo ejecutado

**Código** (`modulo5/m5_2_verificacion_validacion.py`)

```python
# Fundamentos de validacion: verificacion (el codigo hace lo que quise) vs validacion (se parece a la realidad)
import math, random, simpy
import numpy as np
import pandas as pd
from scipy import stats
from gd import Linea, cargar_parametros, replicar

print("== VERIFICACION ==")
# 1) Caso determinista D/D/1: llegada cada 3.0, servicio 2.4 -> nunca hay espera
p1 = cargar_parametros().query("estacion == 'Etiquetado'").copy(); p1["desv_min"] = 0
l = Linea(p1, ia_min=3.0, llegadas="fija", fallas=False, semilla=1); l.correr(); v, _ = l.tablas()
print(f"1) D/D/1: espera maxima = {v.t_cola.max():.3f} min (esperado 0) | proceso = {v.t_proceso.mean():.2f} (esperado 2.4)")

# 2) M/M/c con formula de Erlang C (c=2, lambda=0.7, mu=0.4)
def erlang_wq(lam, mu, c):
    a = lam / mu; rho = a / c
    s = sum(a**k / math.factorial(k) for k in range(c)) + a**c / (math.factorial(c) * (1 - rho))
    pw = (a**c / (math.factorial(c) * (1 - rho))) / s
    return pw / (c * mu - lam)
def mmc(c, lam, mu, T=60000, semilla=0):
    random.seed(semilla); env = simpy.Environment(); r = simpy.Resource(env, capacity=c); w = []
    def u():
        t0 = env.now
        with r.request() as q:
            yield q; w.append(env.now - t0); yield env.timeout(random.expovariate(mu))
    def f():
        while True:
            yield env.timeout(random.expovariate(lam)); env.process(u())
    env.process(f()); env.run(until=T); return np.mean(w)
sims = [mmc(2, 0.7, 0.4, semilla=s) for s in range(10)]
ic = stats.t.ppf(.975, 9) * np.std(sims, ddof=1) / 10 ** .5
print(f"2) M/M/2: Wq teorico (Erlang C) = {erlang_wq(0.7, 0.4, 2):.3f} | simulado = {np.mean(sims):.3f} +/- {ic:.3f}")

# 3) Ley de Little sobre el modelo completo: WIP = tasa x ciclo
r = Linea(cargar_parametros(), ia_min=2.6, semilla=4, t_sim=4800).correr()
print(f"3) Little: WIP prom = {r['wip_prom']:.2f} | tasa x ciclo = {r['terminadas']/4800:.3f} x {r['ciclo_medio']:.1f} = {r['terminadas']/4800*r['ciclo_medio']:.2f}")

print("\n== VALIDACION contra datos reales (20 turnos de produccion_real.csv) ==")
real = pd.read_csv("datos/produccion_real.csv")
p = cargar_parametros()
cal = p.copy()
cal.loc[cal.estacion == "Etiquetado", "tiempo_proceso_min"] = 2.5             # parametro ajustado en el modulo 4
cal.loc[cal.estacion == "Llenado", "mtbf_min"] = 270
for nombre, q in [("modelo con parametros iniciales", p), ("modelo calibrado", cal)]:
    df, _ = replicar(q, 20, semilla0=2000, ia_min=2.0)
    t1 = stats.ttest_ind(df.terminadas, real.terminadas, equal_var=False)
    t2 = stats.ttest_ind(df.ciclo_medio, real.ciclo_medio_min, equal_var=False)
    err = (df.terminadas.mean() - real.terminadas.mean()) / real.terminadas.mean() * 100
    print(f"{nombre}:")
    print(f"  terminadas  real {real.terminadas.mean():6.1f} | sim {df.terminadas.mean():6.1f} | error {err:+.1f}% | Welch p = {t1.pvalue:.3f}")
    print(f"  ciclo medio real {real.ciclo_medio_min.mean():6.1f} | sim {df.ciclo_medio.mean():6.1f} | Welch p = {t2.pvalue:.3f}")
print("\nCriterio: p > 0.05 -> no hay evidencia de diferencia entre modelo y realidad en ese indicador.")
```

**Salida real**

```text
== VERIFICACION ==
1) D/D/1: espera maxima = 0.000 min (esperado 0) | proceso = 2.40 (esperado 2.4)
2) M/M/2: Wq teorico (Erlang C) = 8.167 | simulado = 8.409 +/- 0.819
3) Little: WIP prom = 30.84 | tasa x ciclo = 0.377 x 81.7 = 30.82

== VALIDACION contra datos reales (20 turnos de produccion_real.csv) ==
modelo con parametros iniciales:
  terminadas  real  173.2 | sim  180.8 | error +4.4% | Welch p = 0.072
  ciclo medio real   72.7 | sim   64.2 | Welch p = 0.260
modelo calibrado:
  terminadas  real  173.2 | sim  177.8 | error +2.7% | Welch p = 0.279
  ciclo medio real   72.7 | sim   65.8 | Welch p = 0.293

Criterio: p > 0.05 -> no hay evidencia de diferencia entre modelo y realidad en ese indicador.
```

**Cómo leer la salida**
- *Verificación 1:* en un caso determinista la espera es exactamente 0. *Verificación 2:* M/M/2 simulado 8.409 ± 0.819 vs Erlang C 8.167 (dentro del IC). *Verificación 3:* Little cuadra (30.84 vs 30.82).
- *Validación:* contra 20 turnos “reales” (173.2 u, ciclo 72.7 min) el modelo inicial tiene error +4.4 % ($p=0.072$ en producción); el calibrado (tiempo de Etiquetado 2.5 y MTBF de Llenado 270) baja a +2.7 % ($p=0.279$) y también acerca el ciclo ($p=0.293$).
- **Lección:** ambos modelos “pasan” con $p>0.05$ pero el calibrado es mejor; un $p$ alto con **pocos datos** no prueba que el modelo sea bueno. Por eso se reporta también el error porcentual.

---

## 3. Preparación de escenarios experimentales

### 3.1 Teoría

**Definición del escenario base** (módulo III): parámetros, demanda, horizonte, número de réplicas.

**Selección de variables que serán modificadas.** Se cambia **una variable a la vez** respecto del base (*one-factor-at-a-time*) para atribuir el efecto; para ver **interacciones** se hace un diseño factorial (tema 8).

**Establecimiento de indicadores comparables.** Mismos indicadores, mismo horizonte, **mismas semillas** en todos los escenarios. Así la diferencia entre escenarios no se contamina con el azar de los números aleatorios (técnica de *números aleatorios comunes*).

**Convención útil:** nombrar los escenarios con un código y una frase (`E3 2.ª etiquetadora`) y guardar la tabla de cambios.

### 3.2 Ejemplo ejecutado

**Código** (`modulo5/m5_3_escenarios_base.py`)

```python
# Preparacion de escenarios experimentales: escenario base, variables a modificar e indicadores comparables
import pandas as pd
from gd import cargar_parametros, replicar, resumen, modificar

p = cargar_parametros()

con = lambda c: modificar(p, c)          # copia de la tabla con cambios {(estacion, columna): valor}

ESCENARIOS = {
    "E0 base":                  dict(params=p, kw=dict(ia_min=2.2)),
    "E1 demanda +25 %":         dict(params=p, kw=dict(ia_min=1.76)),
    "E2 Etiquetado -15 % t":    dict(params=con({("Etiquetado", "tiempo_proceso_min"): 2.04}), kw=dict(ia_min=2.2)),
    "E3 2a etiquetadora":       dict(params=con({("Etiquetado", "recursos"): 2}), kw=dict(ia_min=2.2)),
    "E4 MTTR Etiquetado 25->12": dict(params=con({("Etiquetado", "mttr_min"): 12}), kw=dict(ia_min=2.2)),
}
print("Definicion de escenarios (una variable por escenario respecto del base):")
for n, e in ESCENARIOS.items():
    cambio = "ninguno" if n == "E0 base" else ("demanda: ia 2.2 -> 1.76" if "demanda" in n else
             " ; ".join(f"{c}: {p.loc[p.estacion==k,c].iloc[0]} -> {e['params'].loc[e['params'].estacion==k,c].iloc[0]}"
                        for k in p.estacion for c in p.columns[1:] if p.loc[p.estacion == k, c].iloc[0] != e["params"].loc[e["params"].estacion == k, c].iloc[0]))
    print(f"  {n:<27} -> {cambio}")
print("\nIndicadores comparables: terminadas, ciclo_medio, espera_media, wip_prom (mismas 20 semillas en todos)\n")
filas = {}
for n, e in ESCENARIOS.items():
    df, _ = replicar(e["params"], 20, semilla0=3000, **e["kw"])
    r = resumen(df)
    filas[n] = {"terminadas": f"{r.media.terminadas:.1f} +/-{r.ic95.terminadas:.1f}", "ciclo": f"{r.media.ciclo_medio:.1f} +/-{r.ic95.ciclo_medio:.1f}",
                "espera": f"{r.media.espera_media:.1f}", "wip": f"{r.media.wip_prom:.1f}"}
print(pd.DataFrame(filas).T.to_string())
```

**Salida real**

```text
Definicion de escenarios (una variable por escenario respecto del base):
  E0 base                     -> ninguno
  E1 demanda +25 %            -> demanda: ia 2.2 -> 1.76
  E2 Etiquetado -15 % t       -> tiempo_proceso_min: 2.4 -> 2.04
  E3 2a etiquetadora          -> recursos: 1 -> 2.0
  E4 MTTR Etiquetado 25->12   -> mttr_min: 25 -> 12.0

Indicadores comparables: terminadas, ciclo_medio, espera_media, wip_prom (mismas 20 semillas en todos)

                              terminadas         ciclo espera   wip
E0 base                     175.8 +/-7.6  52.8 +/-10.2   44.2  23.4
E1 demanda +25 %            187.5 +/-4.9   77.0 +/-7.5   68.2  41.6
E2 Etiquetado -15 % t      189.8 +/-11.3  39.6 +/-15.0   31.2  17.0
E3 2a etiquetadora          205.8 +/-6.2   17.5 +/-3.5    9.0   7.7
E4 MTTR Etiquetado 25->12   180.4 +/-5.3   42.5 +/-6.8   33.9  18.7
```

**Cómo leer la salida**
- La definición lista exactamente **qué cambia** en cada escenario.
- El base (ia = 2.2) produce 175.8 ± 7.6 u con ciclo 52.8 min. Duplicar Etiquetado (E3) lleva a 205.8 u y 17.5 min; acelerar 15 % (E2) a 189.8 u y 39.6 min; reducir el MTTR (E4) tiene un efecto menor (180.4 u).
- E1 (+25 % de demanda) **sube poco la producción** (187.5) pero casi **duplica el WIP** (23 → 42) y empeora el ciclo a 77 min.

---

## 4. Simulación de cambios en la demanda

### 4.1 Teoría

**Incrementos y reducciones en las cantidades solicitadas.** Se modifica el ritmo de llegada: demanda $\times(1+\delta)$ ⇒ intervalo entre llegadas $ia/(1+\delta)$.

**Efectos sobre producción y tiempos.** Mientras la demanda esté por debajo de la capacidad la producción la sigue; al superarla se aplana (la capacidad manda) y lo que aumenta es la espera.

**Identificación de brechas entre demanda y capacidad.**

$$ \text{brecha}=\text{pedidas}-\text{terminadas},\qquad \text{cumplimiento}=\frac{\text{terminadas}}{\text{pedidas}} $$

### 4.2 Ejemplo ejecutado

**Código** (`modulo5/m5_4_demanda.py`)

```python
# Simulacion de cambios en la demanda: efectos sobre produccion y tiempos; brechas entre demanda y capacidad
import pandas as pd
from gd import cargar_parametros, replicar

p = cargar_parametros()
base_ia = 2.6
filas = []
for delta in (-20, 0, 20, 40, 60):
    ia = base_ia / (1 + delta / 100)
    df, res = replicar(p, 20, semilla0=4000, ia_min=ia)
    ing = sum(r["ingresadas"] for r in res) / 20
    filas.append({"demanda": f"{delta:+d}%", "ia_min": round(ia, 2), "pedidas": ing, "terminadas": df.terminadas.mean(),
                  "brecha_u": ing - df.terminadas.mean(), "cumplimiento_%": df.terminadas.mean() / ing * 100,
                  "ciclo": df.ciclo_medio.mean(), "wip": df.wip_prom.mean()})
print(pd.DataFrame(filas).round(1).to_string(index=False))
cap = 60 / 2.4 * 0.935 * 0.96 * 8
print(f"\nCapacidad efectiva del cuello (Etiquetado) ~ {cap:.0f} u/turno (modulo 1).")
print("Mientras la demanda esta por debajo de la capacidad, cumple; al superarla la produccion se aplana y la brecha y el ciclo crecen.")
```

**Salida real**

```text
demanda  ia_min  pedidas  terminadas  brecha_u  cumplimiento_%  ciclo  wip
   -20%     3.2    146.8       136.5      10.3            93.0   25.8  8.0
    +0%     2.6    180.4       164.3      16.1            91.1   29.7 11.1
   +20%     2.2    219.8       176.7      43.1            80.4   54.4 24.2
   +40%     1.9    265.5       175.7      89.8            66.2   86.1 46.8
   +60%     1.6    297.4       178.8     118.6            60.1  107.1 63.3

Capacidad efectiva del cuello (Etiquetado) ~ 180 u/turno (modulo 1).
Mientras la demanda esta por debajo de la capacidad, cumple; al superarla la produccion se aplana y la brecha y el ciclo crecen.
```

**Cómo leer la salida**
- Demanda −20 %: se cumple 93 % de lo pedido, ciclo 26 min. Base: 91 %, 30 min. **+20 %: cumplimiento 80 %**, ciclo 54 min. +60 %: 60 % de cumplimiento y 107 min de ciclo.
- La producción terminada se **estabiliza entre 176 y 179 u** desde +20 %: es la capacidad del cuello (≈180 u/turno del módulo I). Todo lo demás se convierte en brecha (hasta 119 u) y en WIP.

---

## 5. Simulación de cambios en los tiempos de procesamiento

### 5.1 Teoría

**Reducción e incremento de tiempos por estación.** Se escala la media (y la desviación) de **una** estación y se mide el efecto global.

**Efectos sobre el tiempo de ciclo.** Mejorar una estación que no es cuello apenas mueve la producción; empeorar una estación con holgura tampoco. Solo el cuello (y las estaciones cercanas a serlo) son sensibles.

**Identificación de operaciones críticas.** La estación cuya mejora del 20 % da la mayor ganancia es la crítica. Atención a la **significancia**: diferencias menores que el IC95 de las réplicas (≈ ±8–10 u) son ruido.

### 5.2 Ejemplo ejecutado

**Código** (`modulo5/m5_5_tiempos_proceso.py`)

```python
# Cambios en los tiempos de procesamiento: reduccion/incremento por estacion, efectos en el ciclo y operaciones criticas
import pandas as pd
from gd import cargar_parametros, replicar

p = cargar_parametros()
N = 12
base, _ = replicar(p, N, semilla0=5000, ia_min=2.0)
print(f"Base (ia=2.0): terminadas {base.terminadas.mean():.1f} | ciclo {base.ciclo_medio.mean():.1f}\n")
filas = []
for e in p.estacion:
    fila = {"estacion": e}
    for cambio in (-20, +20):
        q = p.copy(); f = 1 + cambio / 100
        q.loc[q.estacion == e, ["tiempo_proceso_min", "desv_min"]] *= f
        df, _ = replicar(q, N, semilla0=5000, ia_min=2.0)
        fila[f"term_{cambio:+d}%"] = df.terminadas.mean() - base.terminadas.mean()
        fila[f"ciclo_{cambio:+d}%"] = df.ciclo_medio.mean() - base.ciclo_medio.mean()
    filas.append(fila)
d = pd.DataFrame(filas).set_index("estacion")
print("Variacion respecto al base (unidades por turno y minutos de ciclo):")
print(d.round(1).to_string())
crit = d["term_-20%"].sort_values(ascending=False)
print("\nOperaciones criticas (mas produccion ganada al reducir 20 % su tiempo):", list(crit.index[:2]))
print("Reducir el tiempo de una estacion que NO es cuello apenas cambia la produccion.")
```

**Salida real**

```text
Base (ia=2.0): terminadas 177.1 | ciclo 70.5

Variacion respecto al base (unidades por turno y minutos de ciclo):
            term_-20%  ciclo_-20%  term_+20%  ciclo_+20%
estacion                                                
Lavado            5.4        -4.0        5.0        -2.8
Llenado           2.2        -2.4       -7.6         8.0
Tapado            0.8        -3.0        2.6         0.5
Etiquetado       36.2       -32.5      -24.6        23.8
Empaque         -14.1        12.3        3.0         3.4

Operaciones criticas (mas produccion ganada al reducir 20 % su tiempo): ['Etiquetado', 'Lavado']
Reducir el tiempo de una estacion que NO es cuello apenas cambia la produccion.
```

**Cómo leer la salida**
- Reducir 20 % el tiempo de **Etiquetado**: +36.2 u/turno y −32.5 min de ciclo; aumentarlo 20 %: −24.6 u y +23.8 min. Es, con diferencia, la operación crítica.
- **Llenado** es sensible a empeorar (+20 % → −7.6 u, +8 min) pero poco a mejorar (+2.2 u): está justo detrás del cuello (segunda restricción).
- Los valores de Lavado, Tapado y Empaque (|Δ| ≲ 14 u, con signos incoherentes: Empaque −20 % da −14 u) están dentro del ruido de 12 réplicas: **no son efectos reales**. Interpreta solo lo que supera el IC95.

---

## 6. Simulación de cambios en recursos y turnos

### 6.1 Teoría

**Incorporación de recursos adicionales.** Más máquinas en la estación restrictiva (capacidad ×2) o más operarios.

**Variación de la disponibilidad operativa.** Cambiar la duración del turno (10 h, 2 turnos) o la disponibilidad de las máquinas.

**Comparación de alternativas de asignación.** Se evalúa producción **por hora** (para comparar turnos de distinta duración), ciclo y utilización máxima. Un turno más largo suma producción pero **no reduce el ciclo** (la cola es la misma); un recurso adicional en el cuello sí lo reduce.

### 6.2 Ejemplo ejecutado

**Código** (`modulo5/m5_6_recursos_turnos.py`)

```python
# Simulacion de cambios en recursos y turnos: recursos adicionales, variacion de disponibilidad y alternativas de asignacion
import pandas as pd
from gd import cargar_parametros, replicar, modificar

p = cargar_parametros()
def con(q, e, col, v): return modificar(q, {(e, col): v})

alts = {
    "Base (1 turno de 8 h)":                (p, dict(t_sim=480)),
    "2a etiquetadora":                      (con(p, "Etiquetado", "recursos", 2), dict(t_sim=480)),
    "2a llenadora":                         (con(p, "Llenado", "recursos", 2), dict(t_sim=480)),
    "2a etiquetadora + 2a llenadora":       (con(con(p, "Etiquetado", "recursos", 2), "Llenado", "recursos", 2), dict(t_sim=480)),
    "Turno extendido (10 h)":               (p, dict(t_sim=600)),
    "Dos turnos (16 h)":                    (p, dict(t_sim=960)),
}
filas = []
for n, (q, kw) in alts.items():
    df, res = replicar(q, 12, semilla0=6000, ia_min=1.9, **kw)
    horas = kw["t_sim"] / 60
    u = pd.concat([r["estaciones"].set_index("estacion").util for r in res], axis=1).mean(axis=1)
    filas.append({"alternativa": n, "terminadas": df.terminadas.mean(), "u_por_hora": df.terminadas.mean() / horas,
                  "ciclo": df.ciclo_medio.mean(), "util_max": u.max(), "util_Etiq": u["Etiquetado"], "util_Llen": u["Llenado"]})
print("Demanda alta (ia=1.9), 12 replicas\n")
print(pd.DataFrame(filas).round(2).to_string(index=False))

print("\nVariacion de la disponibilidad operativa: MTBF de Etiquetado")
for mtbf in (720, 360, 180, 90):
    q = con(p, "Etiquetado", "mtbf_min", mtbf)
    df, _ = replicar(q, 12, semilla0=6000, ia_min=2.4)
    print(f"  MTBF {mtbf:4d} (A teorica {mtbf/(mtbf+25):.3f}): terminadas {df.terminadas.mean():6.1f} | ciclo {df.ciclo_medio.mean():6.1f}")
print("\nUn turno mas largo no reduce el ciclo (solo suma produccion); un recurso extra en el cuello si lo reduce.")
```

**Salida real**

```text
Demanda alta (ia=1.9), 12 replicas

                   alternativa  terminadas  u_por_hora  ciclo  util_max  util_Etiq  util_Llen
         Base (1 turno de 8 h)      181.75       22.72  74.02      0.91       0.91       0.86
               2a etiquetadora      235.42       29.43  30.22      0.90       0.59       0.90
                  2a llenadora      179.33       22.42  67.14      0.90       0.90       0.47
2a etiquetadora + 2a llenadora      248.50       31.06  14.77      0.78       0.62       0.48
        Turno extendido (10 h)      228.08       22.81  88.12      0.91       0.91       0.87
             Dos turnos (16 h)      366.75       22.92 134.41      0.92       0.92       0.88

Variacion de la disponibilidad operativa: MTBF de Etiquetado
  MTBF  720 (A teorica 0.966): terminadas  170.8 | ciclo   37.9
  MTBF  360 (A teorica 0.935): terminadas  170.7 | ciclo   41.0
  MTBF  180 (A teorica 0.878): terminadas  159.8 | ciclo   58.2
  MTBF   90 (A teorica 0.783): terminadas  146.2 | ciclo   70.9

Un turno mas largo no reduce el ciclo (solo suma produccion); un recurso extra en el cuello si lo reduce.
```

**Cómo leer la salida**
- Con demanda alta (ia = 1.9): la **2.ª etiquetadora** lleva la producción de 182 a 235 u (29.4 u/h) y el ciclo de 74 a 30 min. Una **2.ª llenadora** casi no ayuda (179 u): no era el cuello.
- Etiquetadora + llenadora: 249 u y ciclo de 15 min, utilización máxima 0.78.
- Turno extendido (10 h) y dos turnos: **la producción por hora no cambia** (22.8–22.9 u/h) y el ciclo sube (88 y 134 min): más horas con la misma restricción no mejoran el servicio.
- Variación de la disponibilidad de Etiquetado: de MTBF 720 a 90 la producción baja de 171 a 146 u y el ciclo sube de 38 a 71 min.

---

## 7. Evaluación de paradas y disponibilidad de equipos

### 7.1 Teoría

**Simulación de escenarios con interrupciones.** Se fija una reparación (MTTR 30 min) y se varía el MTBF para obtener una disponibilidad objetivo: $MTBF = MTTR\cdot A/(1-A)$.

**Análisis del efecto en la producción** y **comparación de condiciones de disponibilidad.** Se construye una *curva* disponibilidad → producción y ciclo para ver dónde la pérdida se acelera.

### 7.2 Ejemplo ejecutado

**Código** (`modulo5/m5_7_paradas_disponibilidad.py`)

```python
# Evaluacion de paradas y disponibilidad de equipos: escenarios con interrupciones y comparacion de condiciones de disponibilidad
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from gd import cargar_parametros, replicar

p = cargar_parametros()
filas = []
for A in (0.99, 0.95, 0.90, 0.85, 0.80, 0.70):
    q = p.astype({"mtbf_min": float, "mttr_min": float}); i = q.estacion == "Etiquetado"
    q.loc[i, "mttr_min"] = 30                                # reparacion fija de 30 min
    q.loc[i, "mtbf_min"] = 30 * A / (1 - A)                  # MTBF que produce esa disponibilidad
    df, res = replicar(q, 15, semilla0=7000, ia_min=2.6)
    paro = sum(r["estaciones"].set_index("estacion").paro_min["Etiquetado"] for r in res) / 15
    filas.append({"A_objetivo": A, "mtbf": round(q.loc[i, "mtbf_min"].iloc[0]), "paro_min_turno": paro, "terminadas": df.terminadas.mean(),
                  "ciclo": df.ciclo_medio.mean(), "espera": df.espera_media.mean()})
d = pd.DataFrame(filas)
print(d.round({"A_objetivo": 2, "mtbf": 0, "paro_min_turno": 1, "terminadas": 1, "ciclo": 1, "espera": 1}).to_string(index=False))
print(f"\nPerder 10 puntos de disponibilidad (0.99 -> 0.90) cuesta {d.terminadas.iloc[0]-d.terminadas.iloc[2]:.0f} u/turno y sube el ciclo {d.ciclo.iloc[2]/d.ciclo.iloc[0]-1:+.0%}")
fig, ax = plt.subplots(1, 2, figsize=(8, 3))
ax[0].plot(d.A_objetivo, d.terminadas, "o-"); ax[0].set_xlabel("disponibilidad Etiquetado"); ax[0].set_ylabel("terminadas")
ax[1].plot(d.A_objetivo, d.ciclo, "o-", c="#e45756"); ax[1].set_xlabel("disponibilidad Etiquetado"); ax[1].set_ylabel("ciclo medio (min)")
plt.tight_layout(); plt.savefig("figs/m5_disponibilidad.png", dpi=130)
```

**Salida real**

```text
 A_objetivo  mtbf  paro_min_turno  terminadas  ciclo  espera
       0.99  2970            15.4       170.0   29.0    20.4
       0.95   570            30.8       167.3   29.1    20.5
       0.90   270            50.7       159.7   38.9    30.0
       0.85   170            62.4       160.8   42.9    33.8
       0.80   120           103.7       145.5   56.9    47.3
       0.70    70           155.9       128.3   68.4    58.5

Perder 10 puntos de disponibilidad (0.99 -> 0.90) cuesta 10 u/turno y sube el ciclo +34%
```

![m5_disponibilidad](figs/m5_disponibilidad.png)

**Cómo leer la salida**
- De A = 0.99 a 0.90 la producción baja unas 10 u/turno y el ciclo sube **34 %**; de 0.90 a 0.70 cae a 128 u y el ciclo llega a 68 min.
- El paro por turno pasa de 15 a 156 min. **La pérdida se acelera**: los primeros 9 puntos de disponibilidad (0.99 → 0.90) cuestan 10 u y 10 min de ciclo; los 20 siguientes (0.90 → 0.70) cuestan 31 u y 30 min.

---

## 8. Ejecución de experimentos con Python y SimPy

### 8.1 Teoría

**Automatización de ejecuciones para distintos parámetros.** Un **diseño factorial** prueba todas las combinaciones de los niveles de los factores: `itertools.product(*niveles)`. Con 3 niveles de demanda × 2 de recursos × 2 de MTTR hay 12 combinaciones; con 5 réplicas, 60 corridas.

**Registro de resultados por escenario.** Cada corrida agrega una fila con *factores* (entradas) y *respuestas* (salidas) a una lista que se convierte en `DataFrame` y se guarda en CSV.

**Organización de resultados mediante Pandas.** `groupby(factores).mean()` da la tabla por combinación; `groupby(un_factor)` da el **efecto principal** de ese factor.

**Cuántas réplicas.** Para un error de ±ε con desviación $s$: $n \approx (t\,s/\varepsilon)^2$. Si $s\approx 17$ u y quieres ±5 u, necesitas ≈ 45 réplicas; con 5 réplicas solo se detectan efectos grandes.

### 8.2 Ejemplo ejecutado

**Código** (`modulo5/m5_8_experimentos.py`)

```python
# Ejecucion de experimentos con Python y SimPy: automatizar corridas, registrar resultados por escenario y organizarlos con Pandas
import itertools
import pandas as pd
from gd import Linea, cargar_parametros

p = cargar_parametros()
factores = {"ia_min": [2.4, 2.0, 1.8], "recursos_etiq": [1, 2], "mttr_mult": [1.0, 0.5]}
REPS = 5
filas = []
for ia, rec, mm in itertools.product(*factores.values()):
    q = p.astype({"recursos": float, "mttr_min": float}); i = q.estacion == "Etiquetado"
    q.loc[i, "recursos"] = rec; q.loc[:, "mttr_min"] = q.mttr_min * mm
    for s in range(REPS):
        r = Linea(q, ia_min=ia, semilla=8000 + s).correr()
        filas.append({"ia_min": ia, "recursos_etiq": rec, "mttr_mult": mm, "semilla": 8000 + s,
                      **{k: r[k] for k in ("terminadas", "ciclo_medio", "espera_media", "wip_prom")}})
df = pd.DataFrame(filas)
df.round(2).to_csv("datos/experimentos.csv", index=False)
print(f"{len(df)} corridas = {len(factores['ia_min'])}x{len(factores['recursos_etiq'])}x{len(factores['mttr_mult'])} combinaciones x {REPS} replicas -> datos/experimentos.csv\n")
print(df.head(4).round(1).to_string(index=False))

res = df.groupby(["ia_min", "recursos_etiq", "mttr_mult"]).agg(terminadas=("terminadas", "mean"), ciclo=("ciclo_medio", "mean"), wip=("wip_prom", "mean")).round(1)
print("\nResultados por combinacion (media de las replicas):")
print(res.to_string())
print("\nEfecto principal de cada factor sobre 'terminadas':")
for f in factores:
    print(f"  {f}: ", df.groupby(f).terminadas.mean().round(1).to_dict())
```

**Salida real**

```text
60 corridas = 3x2x2 combinaciones x 5 replicas -> datos/experimentos.csv

 ia_min  recursos_etiq  mttr_mult  semilla  terminadas  ciclo_medio  espera_media  wip_prom
    2.4              1        1.0     8000         170         26.5          17.9      11.0
    2.4              1        1.0     8001         193         22.3          13.9       9.2
    2.4              1        1.0     8002         172         24.5          15.9       9.7
    2.4              1        1.0     8003         165         48.0          39.4      18.7

Resultados por combinacion (media de las replicas):
                                terminadas  ciclo   wip
ia_min recursos_etiq mttr_mult                         
1.8    1             0.5             188.6   78.0  45.5
                     1.0             181.4   81.8  43.3
       2             0.5             246.2   27.7  15.4
                     1.0             233.4   32.9  18.8
2.0    1             0.5             186.4   61.4  30.3
                     1.0             182.6   61.1  32.0
       2             0.5             230.8   24.4  12.4
                     1.0             228.8   21.5  10.4
2.4    1             0.5             179.6   30.3  12.3
                     1.0             174.2   27.0  10.7
       2             0.5             193.8   11.4   4.7
                     1.0             195.2   20.1   8.5

Efecto principal de cada factor sobre 'terminadas':
  ia_min:  {1.8: 212.4, 2.0: 207.2, 2.4: 185.7}
  recursos_etiq:  {1: 182.1, 2: 221.4}
  mttr_mult:  {0.5: 204.2, 1.0: 199.3}
```

**Cómo leer la salida**
- Se ejecutan 60 corridas y se guardan en `datos/experimentos.csv` (reproducible: las semillas están en la tabla).
- Efectos principales sobre la producción: **recursos de Etiquetado** (1 → 2: 182 → 221 u) domina; la demanda aporta de 186 a 212 u; el MTTR (1.0 → 0.5) solo 5 u.
- Hay **interacción**: con una sola etiquetadora, subir la demanda de ia = 2.4 a 1.8 apenas mueve la producción (174 → 181 u, con MTTR normal); con dos etiquetadoras sube de 195 a 233 u. El efecto de una palanca depende del nivel de las otras.

---

## 9. Análisis comparativo de escenarios

### 9.1 Teoría

**Comparación de producción, esperas y utilización** con el escenario base.

**Diferencias pareadas.** Como todos los escenarios usan las mismas semillas, se calcula la diferencia *por semilla* $d_k=y^{(A)}_k-y^{(base)}_k$ y su IC95: $\bar d\pm t\,s_d/\sqrt n$. La **t pareada** contrasta si $\bar d\ne 0$. Es mucho más sensible que comparar dos medias independientes.

**Identificación de mejoras y limitaciones.** Una mejora puede mover el problema: mira la **utilización máxima** del sistema y la estación que pasa a ser crítica.

### 9.2 Ejemplo ejecutado

**Código** (`modulo5/m5_9_comparativo.py`)

```python
# Analisis comparativo de escenarios: produccion, esperas y utilizacion frente al escenario base (semillas comunes y t pareada)
import pandas as pd
from scipy import stats
from gd import cargar_parametros, replicar, modificar

p = cargar_parametros()
con = lambda c: modificar(p, c)
esc = {"Base": p,
       "A: 2a etiquetadora": con({("Etiquetado", "recursos"): 2}),
       "B: etiquetado 2.0 min": con({("Etiquetado", "tiempo_proceso_min"): 2.0}),
       "C: MTTR 12 en todas": p.assign(mttr_min=p.mttr_min / 2.0)}
N = 25
datos, res = {}, {}
for n, q in esc.items():
    datos[n], res[n] = replicar(q, N, semilla0=9000, ia_min=2.0)        # MISMAS semillas en todos los escenarios

base = datos["Base"]
filas = []
for n in list(esc)[1:]:
    d = datos[n].terminadas - base.terminadas
    t, pv = stats.ttest_rel(datos[n].terminadas, base.terminadas)
    ic = stats.t.ppf(.975, N - 1) * d.std(ddof=1) / N ** .5
    u = pd.concat([r["estaciones"].set_index("estacion").util for r in res[n]], axis=1).mean(axis=1)
    filas.append({"escenario": n, "d_terminadas": d.mean(), "ic95": ic, "p_valor": pv,
                  "d_ciclo": (datos[n].ciclo_medio - base.ciclo_medio).mean(), "d_espera": (datos[n].espera_media - base.espera_media).mean(),
                  "util_max": u.max()})
print(f"Base: terminadas {base.terminadas.mean():.1f}, ciclo {base.ciclo_medio.mean():.1f} min, espera {base.espera_media.mean():.1f} min\n")
t = pd.DataFrame(filas); t["p_valor"] = t.p_valor.map("{:.1e}".format)
print(t.round(2).to_string(index=False))
print("\nLectura: d_* = diferencia contra el base (pareada por semilla). p < 0.05 -> la mejora no es producto del azar.")
print("Limitacion: la mejora de un cuello lo desplaza al siguiente (ver util_max): evaluar siempre el sistema completo.")
```

**Salida real**

```text
Base: terminadas 178.1, ciclo 69.5 min, espera 60.6 min

            escenario  d_terminadas  ic95 p_valor  d_ciclo  d_espera  util_max
   A: 2a etiquetadora         41.48  9.21 2.0e-09   -37.90    -37.68      0.84
B: etiquetado 2.0 min         28.88  6.74 5.1e-09   -30.01    -29.40      0.87
  C: MTTR 12 en todas         10.88  6.31 1.6e-03    -9.31     -9.07      0.94

Lectura: d_* = diferencia contra el base (pareada por semilla). p < 0.05 -> la mejora no es producto del azar.
Limitacion: la mejora de un cuello lo desplaza al siguiente (ver util_max): evaluar siempre el sistema completo.
```

**Cómo leer la salida**
- Frente al base (178.1 u, ciclo 69.5 min): 2.ª etiquetadora **+41.5 ± 9.2 u**; etiquetado a 2.0 min **+28.9 ± 6.7 u**; MTTR a la mitad en todas **+10.9 ± 6.3 u**. Los tres con $p<0.01$ (valores exactos en la tabla).
- Mejor alternativa: la 2.ª etiquetadora (mayor producción y ciclo −38 min). Pero la utilización máxima del sistema ya es 0.84–0.94: **la restricción se está moviendo** a otras estaciones.
- Reducir el MTTR en *todas* las máquinas da la menor ganancia y la mayor utilización máxima (0.94): mejora el sistema, no el cuello.

---

## 10. Interpretación y comunicación de resultados

### 10.1 Teoría

**Elaboración de tablas y gráficos comparativos.** Una buena tabla: escenarios en filas, indicadores en columnas, **media ± IC95**, el base destacado. Un buen gráfico: barras con **barras de error**; un mensaje por figura; ejes con unidades.

**Identificación de las alternativas más convenientes.** Se ordena por el indicador objetivo *y* se revisan los efectos colaterales (ciclo, WIP).

**Formulación de recomendaciones basadas en la simulación.** Estructura de una recomendación: *qué hacer → cuánto mejora (con IC) → qué riesgos o supuestos → qué falta decidir (costo)*. Lo que el modelo **no** incluye (inversión, espacio, capacitación) debe decirse explícitamente.

### 10.2 Ejemplo ejecutado

**Código** (`modulo5/m5_10_comunicacion.py`)

```python
# Interpretacion y comunicacion de resultados: tablas y graficos comparativos y recomendaciones
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from gd import cargar_parametros, replicar, ic95, modificar

p = cargar_parametros()
con = lambda c: modificar(p, c)
esc = {"Base": p, "2a etiquetadora": con({("Etiquetado", "recursos"): 2}),
       "Etiquetado 2.0": con({("Etiquetado", "tiempo_proceso_min"): 2.0}),
       "Etiq. + Llenado rapidos": con({("Etiquetado", "tiempo_proceso_min"): 2.0, ("Llenado", "tiempo_proceso_min"): 1.5})}
filas, serie = [], {}
for n, q in esc.items():
    df, _ = replicar(q, 20, semilla0=9500, ia_min=2.0)
    serie[n] = df
    filas.append({"escenario": n, "terminadas": df.terminadas.mean(), "ic_term": ic95(df.terminadas),
                  "ciclo": df.ciclo_medio.mean(), "ic_ciclo": ic95(df.ciclo_medio), "wip": df.wip_prom.mean()})
t = pd.DataFrame(filas).set_index("escenario")
print("TABLA COMPARATIVA (media +/- IC95, 20 replicas)")
print(t.round(1).to_string())

fig, ax = plt.subplots(1, 2, figsize=(9, 3.2))
t.terminadas.plot.bar(yerr=t.ic_term, ax=ax[0], rot=20, capsize=3, color="#4c78a8"); ax[0].set_title("Unidades terminadas por turno")
t.ciclo.plot.bar(yerr=t.ic_ciclo, ax=ax[1], rot=20, capsize=3, color="#e45756"); ax[1].set_title("Tiempo de ciclo medio (min)")
plt.tight_layout(); plt.savefig("figs/m5_comparativo.png", dpi=130)

mejor = t.terminadas.idxmax(); b = t.loc["Base"]
print("\nRECOMENDACIONES (generadas desde los datos):")
for n in t.index[1:]:
    print(f"  - {n}: {t.loc[n,'terminadas']-b.terminadas:+.0f} u/turno ({t.loc[n,'terminadas']/b.terminadas-1:+.1%}), ciclo {t.loc[n,'ciclo']/b.ciclo-1:+.0%}, WIP {t.loc[n,'wip']-b.wip:+.1f}")
print(f"  => Mayor produccion: '{mejor}'. Antes de decidir falta el criterio economico (modulo 6).")
```

**Salida real**

```text
TABLA COMPARATIVA (media +/- IC95, 20 replicas)
                         terminadas  ic_term  ciclo  ic_ciclo   wip
escenario                                                          
Base                          176.2      8.0   71.5      11.2  34.5
2a etiquetadora               219.2      7.7   22.7       4.7  11.2
Etiquetado 2.0                205.1      8.5   43.9      10.6  21.5
Etiq. + Llenado rapidos       208.4      9.7   36.7       9.3  17.7

RECOMENDACIONES (generadas desde los datos):
  - 2a etiquetadora: +43 u/turno (+24.4%), ciclo -68%, WIP -23.3
  - Etiquetado 2.0: +29 u/turno (+16.4%), ciclo -39%, WIP -13.0
  - Etiq. + Llenado rapidos: +32 u/turno (+18.3%), ciclo -49%, WIP -16.8
  => Mayor produccion: '2a etiquetadora'. Antes de decidir falta el criterio economico (modulo 6).
```

![m5_comparativo](figs/m5_comparativo.png)

**Cómo leer la salida**
- Las recomendaciones se generan **desde los datos**, no a mano: 2.ª etiquetadora +43 u/turno (+24.4 %), ciclo −68 %; etiquetado a 2.0 min +29 u (+16.4 %); etiquetado + llenado rápidos +32 u (+18.3 %).
- Las barras de error no se traslapan para la 2.ª etiquetadora frente al base, pero sí entre las otras dos alternativas: **no se puede afirmar** que una de ellas sea mejor que la otra con 20 réplicas.
- El texto final deja explícito lo que falta: el **criterio económico** (módulo VI).

---

## 11. Taller práctico: experimentación con el gemelo digital

### 11.1 Qué pide el folleto
Ejecutar tres escenarios operativos, comparar indicadores, seleccionar una alternativa de mejora y elaborar conclusiones técnicas.

### 11.2 Ejemplo ejecutado

Criterio de selección fijado **antes** de mirar los resultados: cumplimiento ≥ 90 % de los pedidos y ciclo ≤ 30 min; entre las que lo cumplen, la de menor inversión (la primera de la lista).

**Código** (`modulo5/m5_11_taller.py`)

```python
# TALLER: ejecutar tres escenarios operativos, comparar indicadores, elegir una alternativa y concluir tecnicamente
import pandas as pd
from gd import cargar_parametros, replicar, modificar

p = cargar_parametros()
def con(*cambios):
    return modificar(p, {(e, col): v for e, col, v in cambios})
escenarios = {
    "Operativo 1 - Situacion actual":          dict(q=p, ia=2.0),
    "Operativo 2 - 2a etiquetadora":           dict(q=con(("Etiquetado", "recursos", 2)), ia=2.0),
    "Operativo 3 - 2a etiq. + 2a llenadora":   dict(q=con(("Etiquetado", "recursos", 2), ("Llenado", "recursos", 2)), ia=2.0),
}
filas = []
for n, e in escenarios.items():
    df, res = replicar(e["q"], 20, semilla0=9900, ia_min=e["ia"])
    u = pd.concat([r["estaciones"].set_index("estacion").util for r in res], axis=1).mean(axis=1)
    ing = sum(r["ingresadas"] for r in res) / 20
    filas.append({"escenario": n, "pedidas": ing, "terminadas": df.terminadas.mean(), "cumple_%": df.terminadas.mean() / ing * 100,
                  "ciclo": df.ciclo_medio.mean(), "wip": df.wip_prom.mean(), "util_max": u.max(), "estacion_critica": u.idxmax()})
d = pd.DataFrame(filas).set_index("escenario")
print(d.round(1).to_string())

ok = d[(d["cumple_%"] >= 90) & (d.ciclo <= 30)]
print("\nCriterio tecnico: cumplimiento >= 90 % y ciclo <= 30 min ->", list(ok.index) or "ninguno")
sel = ok.index[0] if len(ok) else d.terminadas.idxmax()
print(f"Alternativa seleccionada: {sel}")
a, b, c = d.index
print(f"Conclusion tecnica: con la situacion actual solo se cumple el {d.loc[a,'cumple_%']:.0f} % de los pedidos y el ciclo es {d.loc[a,'ciclo']:.0f} min (Etiquetado saturado).")
print(f"Duplicar Etiquetado sube el cumplimiento a {d.loc[b,'cumple_%']:.0f} % y baja el ciclo a {d.loc[b,'ciclo']:.0f} min; el cuello pasa a {d.loc[b,'estacion_critica']}.")
print(f"Sumar una segunda llenadora llega a {d.loc[c,'cumple_%']:.0f} % con ciclo {d.loc[c,'ciclo']:.0f} min, pero con una maquina mas: decidir con costos (modulo 6).")
```

**Salida real**

```text
                                       pedidas  terminadas  cumple_%  ciclo   wip  util_max estacion_critica
escenario                                                                                                   
Operativo 1 - Situacion actual           239.7       176.8      73.8   63.7  31.6       0.9       Etiquetado
Operativo 2 - 2a etiquetadora            237.9       221.8      93.2   23.5  11.5       0.8          Llenado
Operativo 3 - 2a etiq. + 2a llenadora    239.3       232.8      97.3   12.8   6.3       0.7           Tapado

Criterio tecnico: cumplimiento >= 90 % y ciclo <= 30 min -> ['Operativo 2 - 2a etiquetadora', 'Operativo 3 - 2a etiq. + 2a llenadora']
Alternativa seleccionada: Operativo 2 - 2a etiquetadora
Conclusion tecnica: con la situacion actual solo se cumple el 74 % de los pedidos y el ciclo es 64 min (Etiquetado saturado).
Duplicar Etiquetado sube el cumplimiento a 93 % y baja el ciclo a 24 min; el cuello pasa a Llenado.
Sumar una segunda llenadora llega a 97 % con ciclo 13 min, pero con una maquina mas: decidir con costos (modulo 6).
```

**Cómo leer la salida**
- Situación actual: 74 % de cumplimiento y ciclo 64 min (Etiquetado saturada).
- Duplicar Etiquetado: **93 % y 24 min**, el cuello pasa a Llenado (cumple el criterio).
- Añadir además una 2.ª llenadora: 97 % y 13 min, con una máquina más: es mejor técnicamente pero la decisión final necesita costos (módulo VI).
- Seleccionada con el criterio técnico: **Operativo 2 (2.ª etiquetadora)**.

---

## Ejercicios propuestos (sin resolver)

1. En `m5_1` cambia la demanda a 250 u: ¿cuántas estaciones mínimas hacen falta y cuál es el nuevo takt?
2. En `m5_8` aumenta a 20 réplicas y compara el ancho de los IC95 de los efectos principales.
3. En `m5_9` agrega el escenario “2.ª etiquetadora + MTTR a la mitad” y revisa la utilización máxima.
4. En `m5_10` cambia las barras de error a IC90 y observa qué conclusiones se mantienen.

## Lista de comprobación del módulo
- [ ] Distingo verificación de validación y sé dar un ejemplo de cada una.
- [ ] Balanceo una línea contra el takt y calculo la eficiencia.
- [ ] Mis escenarios cambian una variable a la vez y usan semillas comunes.
- [ ] Automatizo experimentos con `itertools.product` y guardo CSV.
- [ ] Comparo con t pareada e IC95 y distingo efecto real de ruido.
- [ ] Mis recomendaciones nombran el supuesto y lo que falta decidir.

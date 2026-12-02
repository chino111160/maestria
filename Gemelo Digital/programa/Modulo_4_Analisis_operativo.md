# Módulo IV — Modelamiento avanzado y análisis operativo del gemelo digital

> **Fuente:** temario del módulo IV del folleto (`curso.pdf`, págs. 8–9; `curso0.pdf`). Los 9 temas siguen el orden del folleto; el tema 4 incluye también el modelamiento de confiabilidad y mantenimiento (MTBF/MTTR, TPM) que el folleto indica dentro de la variabilidad.
> Usa la biblioteca `gd.py` del módulo III (anexo de ese documento). Los datos son sintéticos; las salidas mostradas son las reales.

**Objetivo del módulo:** pasar de “la línea funciona” a **entender por qué se comporta como lo hace**: dónde se forman colas, cómo afectan las fallas y la variabilidad, cuál es el cuello de botella y qué tan eficiente es cada máquina (OEE).

**Duración sugerida:** semanas 9–10.

| Semana | Temas del folleto | Entregable |
|---|---|---|
| 9 | 1 Colas · 2 Recursos compartidos · 3 Paradas · 4 Variabilidad y confiabilidad (MTBF/MTTR) · 5 Cuellos de botella | Análisis de colas y cuello con gráficos |
| 10 | 6 Indicadores · 7 Validación y ajuste · 8 Antes/después y OEE · 9 Taller de restricciones | Informe: cuello, OEE por estación y mejora evaluada |

---

## 1. Modelamiento de colas y acumulación de productos

### 1.1 Teoría

**Formación de colas entre estaciones.** Aparece una cola cuando la tasa de llegada a una estación supera, aunque sea momentáneamente, su tasa de servicio. Incluso con capacidad promedio suficiente hay colas por la **variabilidad** (llegadas en racimos, piezas lentas, fallas).

**La relación utilización–espera es no lineal.** Para una cola simple M/M/1:

$$ W_q = \frac{\rho}{1-\rho}\cdot E[S] , \qquad \rho=\frac{\lambda}{\mu} $$

A $\rho=0.5$ la espera es 1 vez el servicio; a $\rho=0.9$, 9 veces; a $\rho=0.95$, 19 veces. Por eso una estación al 90 % “parece sana” en promedio pero tiene colas enormes.

**Gestión de unidades en espera.** La cola se mide con un **monitor**: un proceso que cada minuto anota `len(recurso.queue)`. La **longitud media** y la **máxima** son los indicadores; el máximo dimensiona el espacio físico necesario.

**Efectos de la acumulación sobre el flujo.** Más WIP implica más tiempo de ciclo (Ley de Little: $L = WIP/\lambda$) sin producir más: el inventario en cola es capital inmovilizado.

### 1.2 Ejemplo ejecutado

**Código** (`modulo4/m4_1_colas.py`)

```python
# Modelamiento de colas y acumulacion de productos entre estaciones
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from gd import Linea, cargar_parametros, replicar

p = cargar_parametros()
l = Linea(p, ia_min=2.2, semilla=3)
l.correr()
t = [s[0] for s in l.serie]
colas = pd.DataFrame([s[2] for s in l.serie], index=t)
print("Cola (unidades esperando) en un instante de la corrida - minutos 60, 180, 300, 420:")
print(colas.loc[[60, 180, 300, 420]].to_string())
print("\nCola maxima por estacion:", colas.max().to_dict())

colas.plot(figsize=(8, 3.2)); plt.xlabel("minuto"); plt.ylabel("unidades en cola"); plt.tight_layout()
plt.savefig("figs/m4_colas.png", dpi=130)

print("\nEfecto de la acumulacion sobre el flujo al subir la demanda (10 replicas, sin importar fallas):")
filas = []
for ia in (3.2, 2.8, 2.6, 2.4, 2.2, 2.0):
    df, res = replicar(p, 10, ia_min=ia)
    cola_et = sum(r["estaciones"].set_index("estacion").cola_media["Etiquetado"] for r in res) / 10
    filas.append({"ia_min": ia, "terminadas": df.terminadas.mean(), "ciclo_medio": df.ciclo_medio.mean(),
                  "wip_prom": df.wip_prom.mean(), "cola_Etiquetado": cola_et})
print(pd.DataFrame(filas).round(1).to_string(index=False))
print("\nCuando la llegada se acerca al ritmo del cuello (2.4 min) la cola crece de forma no lineal; por debajo, la produccion se estanca.")
```

**Salida real**

```text
Cola (unidades esperando) en un instante de la corrida - minutos 60, 180, 300, 420:
       Lavado  Llenado  Tapado  Etiquetado  Empaque
60.0        0        1       1           1        0
180.0       0       14       0           0        0
300.0       2        4       0          13        0
420.0       0        5       0          12        0

Cola maxima por estacion: {'Lavado': 4, 'Llenado': 16, 'Tapado': 1, 'Etiquetado': 23, 'Empaque': 0}

Efecto de la acumulacion sobre el flujo al subir la demanda (10 replicas, sin importar fallas):
 ia_min  terminadas  ciclo_medio  wip_prom  cola_Etiquetado
    3.2       131.3         23.4       7.3              4.1
    2.8       152.3         24.1       9.4              5.5
    2.6       164.3         34.3      13.7              9.1
    2.4       169.4         42.4      16.8             11.8
    2.2       177.1         57.3      25.7             17.8
    2.0       175.9         60.7      29.1             18.6

Cuando la llegada se acerca al ritmo del cuello (2.4 min) la cola crece de forma no lineal; por debajo, la produccion se estanca.
```

![m4_colas](figs/m4_colas.png)

**Cómo leer la salida**
- Con una pieza cada 2.2 min las colas se forman en **Llenado** (14 piezas en el minuto 180) y en **Etiquetado** (12–13 en los minutos 300–420). La cola máxima llega a 23 delante de Etiquetado.
- Barrido de demanda: de 3.2 a 2.4 min entre llegadas, la producción sube de 131 a 169 u pero el ciclo pasa de 23 a 42 min; de 2.4 a 2.0 la producción **ya no sube** (169 → 176) y el ciclo llega a 61 min. La cola delante de Etiquetado crece de 4 a 19 piezas.
- Esa curva —producción que se aplana mientras el ciclo se dispara— es la firma de un sistema que opera sobre su capacidad.

---

## 2. Simulación de recursos compartidos

### 2.1 Teoría

**Uso de recursos por varias operaciones.** Un mismo recurso (técnico de mantenimiento, montacargas, operador) atiende solicitudes de distintas máquinas. Su capacidad pasa a ser un **cuello oculto**: las máquinas pueden estar sanas y aun así esperar por la cuadrilla.

**Priorización básica de solicitudes.** `PriorityResource`: la solicitud con menor número de prioridad se atiende primero (a igual prioridad, FIFO). La prioridad **redistribuye** la espera: protege a la máquina crítica a costa de las demás; no crea capacidad nueva.

**Efectos de la disponibilidad limitada.** Si hay un solo técnico y varias máquinas se descomponen a la vez, el tiempo de parada de cada una es *espera de técnico + reparación*, no solo reparación.

### 2.2 Ejemplo ejecutado

**Código** (`modulo4/m4_2_recursos_compartidos.py`)

```python
# Simulacion de recursos compartidos: una cuadrilla de reparacion atiende a varias maquinas; priorizacion de solicitudes
import random, simpy
import pandas as pd

MTBF, MTTR, T = 60.0, 20.0, 480 * 30        # fallas frecuentes para que haya conflicto por la cuadrilla

def correr(n_tecnicos, prioridad, semilla):
    random.seed(semilla)
    env = simpy.Environment()
    crew = simpy.PriorityResource(env, capacity=n_tecnicos)
    parado = [0.0] * 4
    def maquina(k):
        prio = 0 if (prioridad and k == 0) else 1          # la maquina 0 es el cuello: se repara primero
        while True:
            yield env.timeout(random.expovariate(1 / MTBF))
            t0 = env.now                                    # se descompone
            with crew.request(priority=prio) as rq:
                yield rq                                    # espera a que haya tecnico libre
                yield env.timeout(random.expovariate(1 / MTTR))
            parado[k] += env.now - t0                       # parada = espera de tecnico + reparacion
    for k in range(4):
        env.process(maquina(k))
    env.run(until=T)
    return [1 - x / T for x in parado]

print(f"4 maquinas con MTBF={MTBF:.0f} y MTTR={MTTR:.0f} min  -> disponibilidad teorica con tecnico propio = {MTBF/(MTBF+MTTR):.3f}\n")
filas = []
for tec, pri, nombre in [(4, False, "4 tecnicos (uno por maquina)"), (2, False, "2 tecnicos compartidos"),
                         (1, False, "1 tecnico compartido"), (1, True, "1 tecnico + prioridad a la maquina 0")]:
    r = pd.DataFrame([correr(tec, pri, s) for s in range(10)]).mean()
    filas.append({"configuracion": nombre, **{f"maq{k}": round(r[k], 3) for k in range(4)}, "promedio": round(r.mean(), 3)})
print(pd.DataFrame(filas).to_string(index=False))
print("\nEl recurso limitado reduce la disponibilidad de TODAS las maquinas; la prioridad la traslada hacia la maquina critica.")
```

**Salida real**

```text
4 maquinas con MTBF=60 y MTTR=20 min  -> disponibilidad teorica con tecnico propio = 0.750

                       configuracion  maq0  maq1  maq2  maq3  promedio
        4 tecnicos (uno por maquina) 0.744 0.746 0.761 0.749     0.750
              2 tecnicos compartidos 0.732 0.732 0.735 0.744     0.736
                1 tecnico compartido 0.585 0.593 0.591 0.595     0.591
1 tecnico + prioridad a la maquina 0 0.640 0.572 0.577 0.575     0.591

El recurso limitado reduce la disponibilidad de TODAS las maquinas; la prioridad la traslada hacia la maquina critica.
```

**Cómo leer la salida**
- Con un técnico por máquina la disponibilidad promedio es 0.750, igual a la teórica $60/(60+20)$.
- Con 2 técnicos compartidos baja a 0.736 (casi igual) pero con **1 solo técnico cae a 0.591**: el recurso compartido cuesta 16 puntos de disponibilidad.
- Priorizar la máquina 0 sube su disponibilidad de 0.585 a 0.640 y deja a las demás en 0.57–0.58: el **promedio no cambia** (0.591); la prioridad solo trasladó las pérdidas.

---

## 3. Representación de paradas operativas

### 3.1 Teoría

**Modelamiento de interrupciones mediante supuestos.** Hay dos familias:
- **Programadas** (almuerzo, mantenimiento preventivo, cambio de turno): ocurren a hora conocida. Suelen esperar a que termine la pieza en curso (solicitud *no apropiativa*, `preempt=False`).
- **No programadas** (fallas): ocurren al azar y **desalojan** la pieza (solicitud *apropiativa*, `preempt=True`); la pieza retoma luego con el tiempo restante.

**Incorporación de periodos de inactividad.** Una parada es un proceso que pide el recurso con prioridad máxima, lo mantiene el tiempo de la parada y lo libera.

**Efectos de las paradas en la producción simulada.** Regla útil: cada minuto de parada cuesta $1/C$ piezas, con $C$ el tiempo de ciclo de la máquina; la producción perdida es aproximadamente (minutos de parada)/$C$.

### 3.2 Ejemplo ejecutado

**Código** (`modulo4/m4_3_paradas.py`)

```python
# Representacion de paradas operativas: interrupciones programadas y no programadas; periodos de inactividad
import random, simpy
import pandas as pd

T_CICLO, T_SIM = 2.4, 480

def turno(semilla, almuerzo, fallas):
    random.seed(semilla)
    env = simpy.Environment()
    maq = simpy.PreemptiveResource(env, capacity=1)
    n, perdido = [0], [0.0]
    def produce():
        while True:                                          # fuente saturada: siempre hay piezas
            restante = random.gauss(T_CICLO, 0.2)
            while restante > 1e-9:
                with maq.request(priority=1) as rq:
                    yield rq
                    ini = env.now
                    try:
                        yield env.timeout(restante); restante = 0
                    except simpy.Interrupt:
                        restante -= env.now - ini
            n[0] += 1
    def parada_programada():
        yield env.timeout(240)
        with maq.request(priority=0, preempt=False) as rq:   # espera a terminar la pieza actual
            yield rq
            yield env.timeout(30); perdido[0] += 30
    def falla():
        while True:
            yield env.timeout(random.expovariate(1 / 120))
            with maq.request(priority=0, preempt=True) as rq:  # desaloja la pieza
                yield rq
                d = random.expovariate(1 / 15); yield env.timeout(d); perdido[0] += d
    env.process(produce())
    if almuerzo: env.process(parada_programada())
    if fallas: env.process(falla())
    env.run(until=T_SIM)
    return n[0], perdido[0]

filas = []
for nombre, alm, fal in [("Sin paradas", False, False), ("Solo parada programada (30 min)", True, False),
                         ("Solo fallas (MTBF 120, MTTR 15)", False, True), ("Ambas", True, True)]:
    r = [turno(s, alm, fal) for s in range(30)]
    filas.append({"escenario": nombre, "unidades": sum(x[0] for x in r) / 30, "min_parada": sum(x[1] for x in r) / 30})
df = pd.DataFrame(filas)
ideal = df.unidades.iloc[0]
df["perdida_u"] = ideal - df.unidades
df["perdida_%"] = (df.perdida_u / ideal * 100)
print(df.round(1).to_string(index=False))
df["u_por_min_parada"] = df.perdida_u / df.min_parada
print(df[["escenario", "min_parada", "perdida_u", "u_por_min_parada"]].iloc[1:].round(2).to_string(index=False))
print(f"\nCada minuto de parada cuesta ~1/{T_CICLO} = {1/T_CICLO:.2f} piezas, sea programada o no: lo que cambia es cuantos minutos se pierden.")
```

**Salida real**

```text
                      escenario  unidades  min_parada  perdida_u  perdida_%
                    Sin paradas     199.1         0.0        0.0        0.0
Solo parada programada (30 min)     186.6        30.0       12.5        6.3
Solo fallas (MTBF 120, MTTR 15)     180.0        45.7       19.1        9.6
                          Ambas     167.6        75.3       31.5       15.8
                      escenario  min_parada  perdida_u  u_por_min_parada
Solo parada programada (30 min)       30.00      12.53              0.42
Solo fallas (MTBF 120, MTTR 15)       45.65      19.10              0.42
                          Ambas       75.26      31.50              0.42

Cada minuto de parada cuesta ~1/2.4 = 0.42 piezas, sea programada o no: lo que cambia es cuantos minutos se pierden.
```

**Cómo leer la salida**
- Sin paradas la máquina produce 199 u en un turno de 480 min con ciclo de 2.4 (≈ 200 teóricas).
- Parada programada de 30 min: −12.5 u (−6.3 %). Fallas (MTBF 120, MTTR 15): −19.1 u (−9.6 %); ambas: −31.5 u (−15.8 %).
- La tabla final muestra que **cada minuto de parada cuesta el mismo número de piezas** sea programada o no; lo que distingue a las fallas es que suman más minutos y son impredecibles.

---

## 4. Variabilidad de tiempos de procesamiento, confiabilidad y mantenimiento (TPM)

### 4.1 Teoría de la variabilidad

**Definición de tiempos variables.** Se usa una distribución (normal truncada) con la misma media y distinta desviación. La medida adimensional es el **coeficiente de variación** $CV=\sigma/\mu$.

**Comparación entre tiempos constantes y variables.** Fórmula de Kingman (aproximación para colas con un servidor):

$$ W_q \approx \frac{\rho}{1-\rho}\cdot\frac{c_a^2 + c_s^2}{2}\cdot E[S] $$

con $c_a$ y $c_s$ los CV de las llegadas y del servicio. La espera crece con **ambas** variabilidades. Si las llegadas son Poisson ($c_a=1$) y el servicio tiene $c_s=0.17$, casi toda la espera viene de las **llegadas**, no de los tiempos de proceso.

**Análisis de su efecto sobre los resultados.** Para aislar el efecto se comparan escenarios con **la misma media** y solo cambia la desviación.

### 4.2 Ejemplo ejecutado

**Código** (`modulo4/m4_4_variabilidad.py`)

```python
# Variabilidad de tiempos de procesamiento: tiempos constantes vs variables y su efecto en los resultados
import pandas as pd
from gd import cargar_parametros, replicar, resumen

p = cargar_parametros()
print("Mismo promedio de tiempos, distinta variabilidad (factor sobre la desviacion del CSV); sin fallas; ia = 2.8 min; 20 replicas\n")
filas = []
for f in (0.0, 1.0, 2.0, 3.0):
    df, _ = replicar(p, 20, ia_min=2.8, fallas=False, factor_desv=f, llegadas="fija" if f == 0 else "exp")
    r = resumen(df)
    filas.append({"factor_desv": f, "cv_Etiquetado": round(0.40 * f / 2.4, 2),
                  "terminadas": f"{r.media.terminadas:.1f} +/- {r.ic95.terminadas:.1f}",
                  "ciclo": f"{r.media.ciclo_medio:.1f} +/- {r.ic95.ciclo_medio:.1f}",
                  "espera": f"{r.media.espera_media:.1f} +/- {r.ic95.espera_media:.1f}",
                  "wip": f"{r.media.wip_prom:.1f} +/- {r.ic95.wip_prom:.1f}"})
print(pd.DataFrame(filas).to_string(index=False))
print("\nNota: con factor 0 las llegadas tambien se fijan (D/D/1): no hay ninguna aleatoriedad y no se forma cola.")

print("\nSolo variabilidad de los tiempos (llegadas aleatorias siempre):")
for f in (0.0, 2.0, 4.0):
    df, _ = replicar(p, 20, ia_min=2.8, fallas=False, factor_desv=f)
    print(f"  factor {f}: espera media {df.espera_media.mean():5.2f} min | ciclo {df.ciclo_medio.mean():5.2f} min")
```

**Salida real**

```text
Mismo promedio de tiempos, distinta variabilidad (factor sobre la desviacion del CSV); sin fallas; ia = 2.8 min; 20 replicas

 factor_desv  cv_Etiquetado    terminadas        ciclo      espera         wip
         0.0           0.00 168.0 +/- 0.0  8.3 +/- 0.0 0.0 +/- 0.0 2.9 +/- 0.0
         1.0           0.17 164.8 +/- 6.4 14.8 +/- 1.5 6.5 +/- 1.5 5.2 +/- 0.7
         2.0           0.33 163.3 +/- 6.1 14.8 +/- 1.6 6.5 +/- 1.6 5.2 +/- 0.7
         3.0           0.50 161.1 +/- 6.1 15.9 +/- 2.4 7.6 +/- 2.4 5.6 +/- 1.1

Nota: con factor 0 las llegadas tambien se fijan (D/D/1): no hay ninguna aleatoriedad y no se forma cola.

Solo variabilidad de los tiempos (llegadas aleatorias siempre):
  factor 0.0: espera media  6.10 min | ciclo 14.40 min
  factor 2.0: espera media  6.52 min | ciclo 14.82 min
  factor 4.0: espera media  9.02 min | ciclo 17.38 min
```

**Cómo leer la salida**
- Sin ninguna aleatoriedad (factor 0, llegadas fijas) la espera es **0** y el ciclo es exactamente 8.3 min.
- Al activar la variabilidad (factor 1 → 3) la espera pasa de 6.5 a 7.6 min y el ciclo de 14.8 a 15.9 min; pero los IC95 se traslapan: el efecto de **los tiempos** es modesto con CV ≤ 0.5.
- La segunda tabla (llegadas siempre aleatorias) lo aclara: con tiempos *constantes* la espera ya es 6.10 min; multiplicar por 4 la desviación la sube a 9.02. **La aleatoriedad de las llegadas aporta la mayor parte.**

### 4.3 Teoría de confiabilidad y mantenimiento (TPM)

**Modelamiento de confiabilidad y mantenimiento.** Una máquina alterna entre “funcionando” y “en reparación”. Si el tiempo hasta la falla es exponencial con media **MTBF** y el de reparación tiene media **MTTR**:

$$ A=\frac{MTBF}{MTBF+MTTR},\qquad \text{paro por turno}\approx 480\,(1-A) $$

**Simulación de paradas no programadas.** Se escribe como un proceso que espera `expovariate(1/MTBF)`, desaloja la pieza, repara `expovariate(1/MTTR)` y vuelve a empezar.

**TPM (Mantenimiento Productivo Total).** Se actúa sobre MTBF (mantenimiento preventivo y autónomo: *que falle menos*) y sobre MTTR (repuestos, estandarización: *que se repare más rápido*). Ambas palancas suben $A$; en el modelo se ve cuál rinde más.

### 4.4 Ejemplo ejecutado

**Código** (`modulo4/m4_5_confiabilidad_tpm.py`)

```python
# Confiabilidad y mantenimiento (TPM): paradas por MTBF y MTTR en una estacion saturada
import pandas as pd
from gd import Linea, cargar_parametros

et = cargar_parametros().query("estacion == 'Etiquetado'").copy()
T = 20000                                                  # ~42 turnos por corrida, para tener muchas fallas
filas = []
casos = [("Sin fallas", 0, 25), ("Base: MTBF 360 / MTTR 25", 360, 25), ("Peor: MTBF 180 / MTTR 25", 180, 25),
         ("TPM: MTTR 12 (reparar mas rapido)", 360, 12), ("TPM: MTBF 720 (prevenir fallas)", 720, 25),
         ("TPM: ambas mejoras", 720, 12)]
for nombre, mtbf, mttr in casos:
    q = et.copy(); q["mtbf_min"] = mtbf; q["mttr_min"] = mttr
    ls = [Linea(q, ia_min=1.0, llegadas="fija", t_sim=T, fallas=mtbf > 0, semilla=3 + k) for k in range(4)]
    rs = [l.correr() for l in ls]                                  # 4 corridas largas con semillas distintas
    paro = sum(l.paro["Etiquetado"] for l in ls) / 4
    teo = mtbf / (mtbf + mttr) if mtbf else 1.0
    filas.append({"caso": nombre, "disp_sim": 1 - paro / T, "disp_teorica": teo,
                  "u_por_h": sum(r["terminadas"] for r in rs) / 4 / T * 60, "paro_min_por_turno": paro / T * 480})
df = pd.DataFrame(filas)
base = df.u_por_h.iloc[0]
df["perdida_%"] = (1 - df.u_por_h / base) * 100
print(df.round(3).to_string(index=False))
print("\nDisponibilidad A = MTBF/(MTBF+MTTR). Reducir el MTTR a la mitad o duplicar el MTBF recupera produccion de forma casi equivalente.")
```

**Salida real**

```text
                             caso  disp_sim  disp_teorica  u_por_h  paro_min_por_turno  perdida_%
                       Sin fallas     1.000         1.000   25.008               0.000      0.000
         Base: MTBF 360 / MTTR 25     0.931         0.935   23.248              32.922      7.039
         Peor: MTBF 180 / MTTR 25     0.870         0.878   21.667              62.298     13.361
TPM: MTTR 12 (reparar mas rapido)     0.970         0.968   24.234              14.357      3.095
  TPM: MTBF 720 (prevenir fallas)     0.969         0.966   24.169              15.044      3.356
               TPM: ambas mejoras     0.988         0.984   24.634               5.931      1.497

Disponibilidad A = MTBF/(MTBF+MTTR). Reducir el MTTR a la mitad o duplicar el MTBF recupera produccion de forma casi equivalente.
```

**Cómo leer la salida**
- La disponibilidad **simulada** coincide con la teórica (0.931 vs 0.935; 0.870 vs 0.878…) → el modelo de fallas está verificado.
- Fallas base (MTBF 360, MTTR 25): −7 % de producción. Peor caso (MTBF 180): −13.4 %.
- Reducir el MTTR a 12 o duplicar el MTBF a 720 recupera casi lo mismo (pérdida de 3.1 % y 3.4 %); con ambas mejoras la pérdida baja a 1.5 %.

---

## 5. Identificación de cuellos de botella

### 5.1 Teoría

**Comparación de capacidades entre estaciones** (módulo I) y **análisis de acumulaciones y retrasos** (este módulo). Cuatro señales que deberían apuntar a la **misma** estación:

| Señal | Qué indica |
|---|---|
| Menor capacidad (nominal o efectiva) | restricción por diseño |
| Mayor utilización | trabaja casi sin pausa |
| Mayor cola *antes* de la estación | recibe más de lo que despacha |
| Mayor espera | los efectos aguas arriba |

**Identificación de etapas restrictivas.** Si las señales apuntan a estaciones distintas hay que investigar (p. ej. una estación sin cola pero con alta utilización puede estar bien dimensionada).

**Teoría de restricciones (TOC)** — cinco pasos: identificar la restricción, explotarla al máximo, subordinar el resto a ella, elevarla (invertir) y **repetir** porque al mejorarla la restricción se desplaza.

### 5.2 Ejemplo ejecutado

**Código** (`modulo4/m4_6_cuellos_botella.py`)

```python
# Identificacion de cuellos de botella: comparacion de capacidades, etapas restrictivas, acumulaciones y retrasos
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from gd import cargar_parametros, replicar

p = cargar_parametros()
df, res = replicar(p, 20, ia_min=2.2)
est = pd.concat([r["estaciones"].set_index("estacion") for r in res]).groupby(level=0, sort=False).mean()
cap = (60 / p.set_index("estacion").tiempo_proceso_min * p.set_index("estacion").recursos)
est["cap_nominal_h"] = cap
tabla = est[["cap_nominal_h", "util", "cola_media", "espera_media", "disp"]].round(2)
print(tabla.to_string())

print("\nCriterios de deteccion:")
print("  1) menor capacidad nominal      :", tabla.cap_nominal_h.idxmin())
print("  2) mayor utilizacion            :", tabla.util.idxmax())
print("  3) mayor cola antes de la etapa :", tabla.cola_media.idxmax())
print("  4) mayor espera                 :", tabla.espera_media.idxmax())

print("\nDonde se acumula el WIP (cola media, unidades):", tabla.cola_media.round(1).to_dict())

# El cuello se desplaza al mejorar la primera restriccion
q = p.copy(); q.loc[q.estacion == "Etiquetado", "tiempo_proceso_min"] = 1.5
df2, res2 = replicar(q, 20, ia_min=2.2)
est2 = pd.concat([r["estaciones"].set_index("estacion") for r in res2]).groupby(level=0, sort=False).mean()
print("\nTras acelerar Etiquetado a 1.5 min:")
print(est2[["util", "cola_media"]].round(2).to_string())
print(f"Nuevo cuello (mayor utilizacion y cola): {est2.cola_media.idxmax()} | produccion {df.terminadas.mean():.0f} -> {df2.terminadas.mean():.0f}")

fig, ax = plt.subplots(1, 2, figsize=(9, 3))
tabla.util.plot.bar(ax=ax[0], rot=30, color="#4c78a8"); ax[0].set_title("Utilizacion"); ax[0].set_ylim(0, 1)
tabla.cola_media.plot.bar(ax=ax[1], rot=30, color="#e45756"); ax[1].set_title("Cola media (u)")
plt.tight_layout(); plt.savefig("figs/m4_cuello.png", dpi=130)
```

**Salida real**

```text
            cap_nominal_h  util  cola_media  espera_media  disp
estacion                                                       
Lavado              50.00  0.55        0.98          2.08  0.97
Llenado             33.33  0.80        3.06          6.46  0.96
Tapado              40.00  0.66        0.79          1.67  0.97
Etiquetado          25.00  0.89       15.52         34.03  0.95
Empaque             85.71  0.26        0.00          0.00  0.98

Criterios de deteccion:
  1) menor capacidad nominal      : Etiquetado
  2) mayor utilizacion            : Etiquetado
  3) mayor cola antes de la etapa : Etiquetado
  4) mayor espera                 : Etiquetado

Donde se acumula el WIP (cola media, unidades): {'Lavado': 1.0, 'Llenado': 3.1, 'Tapado': 0.8, 'Etiquetado': 15.5, 'Empaque': 0.0}

Tras acelerar Etiquetado a 1.5 min:
            util  cola_media
estacion                    
Lavado      0.55        1.14
Llenado     0.78        5.15
Tapado      0.65        0.52
Etiquetado  0.64        1.65
Empaque     0.30        0.00
Nuevo cuello (mayor utilizacion y cola): Llenado | produccion 178 -> 205
```

![m4_cuello](figs/m4_cuello.png)

**Cómo leer la salida**
- Las cuatro señales apuntan a **Etiquetado**: capacidad nominal más baja (25 u/h), utilización 0.89, cola media 15.5 piezas, espera media 34 min. El 76 % del WIP en cola está delante de ella.
- Tras acelerar Etiquetado a 1.5 min la producción sube de 178 a 205 u/turno y **el cuello se desplaza a Llenado** (cola de 5.2 piezas). Es el cuarto paso de TOC en acción.

---

## 6. Cálculo de indicadores operativos

### 6.1 Teoría

Indicadores mínimos de un gemelo de línea:

| Indicador | Fórmula |
|---|---|
| Producción total | piezas terminadas (y buenas) en el horizonte |
| Productividad por estación | piezas procesadas / horas |
| Tiempo de ciclo | tiempo de la pieza en el sistema |
| Tiempo de espera | suma de colas de la pieza |
| Utilización | tiempo ocupado / (tiempo × recursos) |
| Capacidad disponible | capacidad nominal × (1 − utilización) |
| Eficiencia del flujo | (ciclo − espera)/ciclo |

### 6.2 Ejemplo ejecutado

**Código** (`modulo4/m4_7_indicadores.py`)

```python
# Calculo de indicadores operativos: produccion total, productividad por estacion, ciclo, espera, utilizacion y capacidad disponible
import pandas as pd
from gd import Linea, cargar_parametros, cargar_productos

p, pr = cargar_parametros(), cargar_productos()
HORAS = 8
l = Linea(p, pr, ia_min=2.6, semilla=21)
r = l.correr()
e = r["estaciones"].set_index("estacion")
cap_h = 60 / p.set_index("estacion").tiempo_proceso_min * p.set_index("estacion").recursos

ind = pd.DataFrame({
    "piezas": e.piezas,
    "productividad_u_h": (e.piezas / HORAS).round(1),
    "utilizacion": e.util.round(3),
    "cap_nominal_u_h": cap_h.round(1),
    "cap_disponible_u_h": (cap_h * (1 - e.util)).round(1),
    "espera_media_min": e.espera_media.round(2),
})
print(ind.to_string())
print(f"\nProduccion total: {r['terminadas']} terminadas ({r['buenas']} buenas) en {HORAS} h -> {r['terminadas']/HORAS:.1f} u/h")
print(f"Tiempo de ciclo medio: {r['ciclo_medio']:.1f} min | espera media acumulada por pieza: {r['espera_media']:.1f} min")
print(f"Eficiencia del flujo (proceso/ciclo): {(r['ciclo_medio']-r['espera_media'])/r['ciclo_medio']:.1%}")
print(f"WIP promedio: {r['wip_prom']:.1f} | Ley de Little: tasa x ciclo = {r['terminadas']/480*r['ciclo_medio']:.1f}")
```

**Salida real**

```text
            piezas  productividad_u_h  utilizacion  cap_nominal_u_h  cap_disponible_u_h  espera_media_min
estacion                                                                                                 
Lavado         179               22.4        0.489             50.0                25.6              0.49
Llenado        175               21.9        0.713             33.3                 9.6              1.77
Tapado         174               21.8        0.599             40.0                16.0              0.72
Etiquetado     134               16.8        0.725             25.0                 6.9              4.00
Empaque        172               21.5        0.274             85.7                62.2              0.00

Produccion total: 172 terminadas (156 buenas) en 8 h -> 21.5 u/h
Tiempo de ciclo medio: 14.8 min | espera media acumulada por pieza: 6.1 min
Eficiencia del flujo (proceso/ciclo): 58.9%
WIP promedio: 5.4 | Ley de Little: tasa x ciclo = 5.3
```

**Cómo leer la salida**
- Producción 172 u terminadas (156 buenas) = 21.5 u/h; ciclo 14.8 min, de los cuales 6.1 min son espera (eficiencia de flujo 58.9 %).
- Capacidad disponible: Etiquetado solo tiene 6.9 u/h libres frente a 62.2 u/h de Empaque: **es donde cualquier aumento de demanda se ahogará primero**.
- Ley de Little: WIP medido 5.4 vs tasa × ciclo = 5.3: el modelo es internamente coherente.

---

## 7. Validación y ajuste del comportamiento del modelo

### 7.1 Teoría

**Revisión de la secuencia de eventos.** Tomar una pieza y leer su historia (llegada, inicio, fin, salida por estación) para comprobar que cada paso es posible físicamente.

**Identificación de errores de lógica.** Pruebas de cordura: utilización máxima ≤ 100 %, conservación del flujo, ciclo ≥ suma de tiempos. Los errores clásicos: olvidar liberar un recurso, procesar sin tenerlo o contar dos veces una pieza.

**Ajuste de parámetros y condiciones de operación (calibración).** Cuando el modelo difiere de los datos reales, se ajusta el parámetro más incierto (aquí el tiempo de Etiquetado) buscando el valor que minimice el error entre producción simulada y real, siempre con réplicas.

### 7.2 Ejemplo ejecutado

**Código** (`modulo4/m4_8_validacion_ajuste.py`)

```python
# Validacion y ajuste del comportamiento del modelo: revision de eventos, errores de logica y ajuste de parametros
import random, simpy
import pandas as pd
from gd import Linea, cargar_parametros, replicar

# 1) Revision de la secuencia de eventos de una pieza
p = cargar_parametros()
l = Linea(p, ia_min=3.0, fallas=False, semilla=2); l.correr(); v, _ = l.tablas()
print("Secuencia de eventos de la pieza 3:")
print(v[v.pieza == 3][["estacion", "t_llega", "t_inicio", "t_fin", "t_salida"]].round(2).to_string(index=False))

# 2) Deteccion de un error de logica: el modelo con error procesa FUERA del 'with' (no respeta la capacidad)
def modelo(con_error, semilla=1, T=480):
    random.seed(semilla); env = simpy.Environment(); m = simpy.Resource(env, capacity=1); ocupado = [0.0]
    def pieza():
        d = random.gauss(2.4, 0.3)
        if con_error:
            with m.request() as rq: yield rq          # pide la maquina pero...
            yield env.timeout(d); ocupado[0] += d    # ...procesa sin tenerla
        else:
            with m.request() as rq:
                yield rq; yield env.timeout(d); ocupado[0] += d
    def fuente():
        while True:
            yield env.timeout(random.expovariate(1 / 2.0)); env.process(pieza())
    env.process(fuente()); env.run(until=T)
    return ocupado[0] / T
print("\nPrueba de cordura: la utilizacion de UNA maquina no puede superar 100 %")
print(f"  modelo con error   : utilizacion = {modelo(True):.1%}  -> imposible: hay error de logica")
print(f"  modelo corregido   : utilizacion = {modelo(False):.1%}  -> coherente")

# 3) Ajuste (calibracion) del tiempo de Etiquetado contra produccion real (datos/produccion_real.csv)
real = pd.read_csv("datos/produccion_real.csv")
objetivo = real.terminadas.mean()
print(f"\nProduccion real (20 turnos): {objetivo:.1f} +/- {real.terminadas.std()/20**.5*2.09:.1f} u/turno | ciclo {real.ciclo_medio_min.mean():.1f} min")
filas = []
for t in (2.3, 2.4, 2.5, 2.6):
    q = p.copy(); q.loc[q.estacion == "Etiquetado", "tiempo_proceso_min"] = t
    df, _ = replicar(q, 20, ia_min=2.0)
    filas.append({"t_etiquetado": t, "terminadas_sim": df.terminadas.mean(), "error_%": (df.terminadas.mean() - objetivo) / objetivo * 100,
                  "ciclo_sim": df.ciclo_medio.mean()})
d = pd.DataFrame(filas)
print(d.round(2).to_string(index=False))
print(f"\nMejor ajuste: tiempo de Etiquetado = {d.loc[d['error_%'].abs().idxmin(), 't_etiquetado']} min")
```

**Salida real**

```text
Secuencia de eventos de la pieza 3:
  estacion  t_llega  t_inicio  t_fin  t_salida
    Lavado    12.87     12.87  14.13     14.13
   Llenado    14.13     14.13  16.27     16.27
    Tapado    16.27     16.27  17.61     17.61
Etiquetado    17.61     18.07  20.38     20.38
   Empaque    20.38     20.38  21.95     21.95

Prueba de cordura: la utilizacion de UNA maquina no puede superar 100 %
  modelo con error   : utilizacion = 120.7%  -> imposible: hay error de logica
  modelo corregido   : utilizacion = 99.5%  -> coherente

Produccion real (20 turnos): 173.2 +/- 6.6 u/turno | ciclo 72.7 min
 t_etiquetado  terminadas_sim  error_%  ciclo_sim
          2.3          185.05     6.84      56.48
          2.4          179.65     3.72      62.71
          2.5          173.50     0.17      66.82
          2.6          163.95    -5.34      70.96

Mejor ajuste: tiempo de Etiquetado = 2.5 min
```

**Cómo leer la salida**
- La pieza 3 espera 0.46 min antes de iniciar en Etiquetado (llega a 17.61, inicia a 18.07): la secuencia respeta el orden y los tiempos son consistentes.
- El **modelo con error** (procesa sin tener el recurso) da una utilización de 120.7 %: físicamente imposible → delata el fallo. El corregido da 99.5 % (saturado, pero ≤ 100 %).
- Calibración contra `produccion_real.csv` (173.2 u/turno): el mejor tiempo de Etiquetado es **2.5 min** (error +0.17 %); con 2.4 el error es +3.7 % y con 2.6, −5.3 %.

---

## 8. Comparación del desempeño antes y después de una mejora (incluye OEE simulado)

### 8.1 Teoría

**Modificación de tiempos o recursos; comparación de producción y esperas; cambios en los indicadores.** Regla de oro: **mismas semillas** en el antes y el después (números aleatorios comunes). Así la diferencia refleja la mejora y no el azar, y se puede usar una **t pareada**.

**Cálculo automatizado del OEE simulado.** Mide en tiempo simulado los tres pilares:

$$ OEE = \underbrace{\frac{\text{tiempo programado}-\text{paradas}}{\text{tiempo programado}}}_{\text{Disponibilidad}}\times \underbrace{\frac{\text{tiempo ideal} \times \text{piezas}}{\text{tiempo de proceso real}}}_{\text{Eficiencia (rendimiento)}}\times \underbrace{\frac{\text{piezas buenas}}{\text{piezas totales}}}_{\text{Calidad}} $$

Referencia habitual: 85 % se considera clase mundial; 60 % es típico. Un OEE bajo se descompone en qué pilar falla: disponibilidad (fallas), eficiencia (velocidad reducida, micro-paradas) o calidad (rechazos).

### 8.2 Ejemplo ejecutado

**Código** (`modulo4/m4_9_antes_despues_oee.py`)

```python
# Comparacion del desempeno antes y despues de una mejora + OEE simulado (Disponibilidad x Eficiencia x Calidad)
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from scipy import stats
from gd import cargar_parametros, replicar

p = cargar_parametros()
mej = p.copy()
mej.loc[mej.estacion == "Etiquetado", ["tiempo_proceso_min", "mttr_min"]] = [2.1, 12]     # reduce tiempo y MTTR
N = 20
a, ra = replicar(p, N, semilla0=500, ia_min=2.0)
b, rb = replicar(mej, N, semilla0=500, ia_min=2.0)                                         # mismas semillas (comparacion justa)
tab = pd.DataFrame({"antes": a.mean(), "despues": b.mean()}).loc[["terminadas", "buenas", "ciclo_medio", "espera_media", "wip_prom"]]
tab["cambio_%"] = (tab.despues / tab.antes - 1) * 100
print(tab.round(1).to_string())
t, pv = stats.ttest_rel(b.terminadas, a.terminadas)
print(f"\nDiferencia en terminadas: +{(b.terminadas - a.terminadas).mean():.1f} u/turno (t pareada p = {pv:.2g})")

def oee(res):
    return pd.concat([r["estaciones"].set_index("estacion")[["disp", "rend", "cal", "oee"]] for r in res]).groupby(level=0, sort=False).mean()
oa, ob = oee(ra), oee(rb)
print("\nOEE simulado por estacion = Disponibilidad x Eficiencia(rendimiento) x Calidad")
print("ANTES\n", oa.round(3).to_string())
print("DESPUES\n", ob.round(3).to_string())

ax = pd.DataFrame({"antes": oa.oee, "despues": ob.oee}).plot.bar(figsize=(7, 3.2), rot=0)
ax.set_ylabel("OEE"); ax.set_ylim(0.5, 1); plt.tight_layout(); plt.savefig("figs/m4_oee.png", dpi=130)
```

**Salida real**

```text
              antes  despues  cambio_%
terminadas    177.1    210.3      18.7
buenas        159.4    187.9      17.9
ciclo_medio    74.8     39.1     -47.8
espera_media   65.8     30.8     -53.2
wip_prom       36.1     19.3     -46.5

Diferencia en terminadas: +33.2 u/turno (t pareada p = 7.1e-07)

OEE simulado por estacion = Disponibilidad x Eficiencia(rendimiento) x Calidad
ANTES
              disp   rend    cal    oee
estacion                              
Lavado      0.974  0.918  0.988  0.883
Llenado     0.956  0.887  0.968  0.820
Tapado      0.969  0.937  0.981  0.890
Etiquetado  0.921  0.874  0.965  0.777
Empaque     0.979  0.861  0.995  0.840
DESPUES
              disp   rend    cal    oee
estacion                              
Lavado      0.983  0.915  0.989  0.889
Llenado     0.965  0.891  0.971  0.835
Tapado      0.984  0.935  0.980  0.902
Etiquetado  0.978  1.000  0.955  0.934
Empaque     0.980  0.855  0.996  0.834
```

![m4_oee](figs/m4_oee.png)

**Cómo leer la salida**
- Mejora aplicada: Etiquetado de 2.4 a 2.1 min y MTTR de 25 a 12 min. Producción **177 → 210 u (+18.7 %)**, ciclo 75 → 39 min (−48 %), WIP −46 %. La t pareada da $p=7\times10^{-7}$: no es azar.
- OEE de Etiquetado: **0.777 → 0.934**. Se descompone en disponibilidad 0.921 → 0.978 (menos MTTR), eficiencia 0.874 → 1.000 (el tiempo real ya iguala al ideal) y calidad ≈ 0.96.
- Las demás estaciones apenas cambian su OEE: **mejorar el cuello no tiene por qué mejorar a las demás**.

---

## 9. Taller práctico: análisis de restricciones

### 9.1 Qué pide el folleto
Incorporar una parada o limitación, simular un cuello de botella, evaluar una alternativa de mejora e interpretar resultados.

### 9.2 Ejemplo ejecutado

Situación: la etiquetadora se vuelve poco confiable (MTBF 150, MTTR 40). Se evalúan dos alternativas: una segunda etiquetadora, o modernizar la actual (2.0 min, MTTR 15).

**Código** (`modulo4/m4_10_taller_restricciones.py`)

```python
# TALLER: incorporar una parada, simular el cuello de botella, evaluar una alternativa de mejora e interpretar
import pandas as pd
from gd import cargar_parametros, replicar

p = cargar_parametros()
parada = p.copy()
parada.loc[parada.estacion == "Etiquetado", ["mtbf_min", "mttr_min"]] = [150, 40]       # etiquetadora poco confiable
alt1 = parada.copy(); alt1.loc[alt1.estacion == "Etiquetado", "recursos"] = 2            # 2a etiquetadora
alt2 = parada.copy(); alt2.loc[alt2.estacion == "Etiquetado", ["tiempo_proceso_min", "mttr_min"]] = [2.0, 15]   # modernizar/mantener
casos = {"Base": p, "Con parada (MTBF 150, MTTR 40)": parada, "Alt 1: 2a etiquetadora": alt1, "Alt 2: acelerar + mantenimiento": alt2}
filas = []
for nombre, q in casos.items():
    df, res = replicar(q, 20, semilla0=700, ia_min=2.0)
    e = pd.concat([r["estaciones"].set_index("estacion") for r in res]).groupby(level=0).mean().loc["Etiquetado"]
    filas.append({"escenario": nombre, "terminadas": df.terminadas.mean(), "ciclo": df.ciclo_medio.mean(),
                  "cola_Etiq": e.cola_media, "disp_Etiq": e.disp, "oee_Etiq": e.oee})
d = pd.DataFrame(filas).set_index("escenario")
print(d.round(2).to_string())
b, c = d.loc["Base", "terminadas"], d.loc["Con parada (MTBF 150, MTTR 40)", "terminadas"]
print(f"\nLa parada cuesta {b-c:.0f} u/turno ({(b-c)/b:.1%}).")
for k in ("Alt 1: 2a etiquetadora", "Alt 2: acelerar + mantenimiento"):
    print(f"{k}: recupera {d.loc[k,'terminadas']-c:+.0f} u/turno frente a la situacion con parada")
print("Interpretacion: la alternativa que mas sube la produccion no siempre es la mas barata; el costo se evalua en el modulo 6.")
```

**Salida real**

```text
                                 terminadas   ciclo  cola_Etiq  disp_Etiq  oee_Etiq
escenario                                                                          
Base                                 175.95   70.28      20.72       0.93      0.79
Con parada (MTBF 150, MTTR 40)       145.75  102.79      34.38       0.75      0.63
Alt 1: 2a etiquetadora               220.35   33.08       1.02       0.80      0.68
Alt 2: acelerar + mantenimiento      199.30   56.11      15.39       0.89      0.90

La parada cuesta 30 u/turno (17.2%).
Alt 1: 2a etiquetadora: recupera +75 u/turno frente a la situacion con parada
Alt 2: acelerar + mantenimiento: recupera +54 u/turno frente a la situacion con parada
Interpretacion: la alternativa que mas sube la produccion no siempre es la mas barata; el costo se evalua en el modulo 6.
```

**Cómo leer la salida**
- La parada cuesta **30 u/turno (−17.2 %)**: la disponibilidad de Etiquetado cae de 0.93 a 0.75 y su cola crece de 21 a 34 piezas.
- Una **segunda etiquetadora** recupera +75 u/turno (220 u, ciclo 33 min) pero su disponibilidad sigue siendo baja (0.80); modernizar + mantenimiento recupera +54 u y deja el OEE de Etiquetado más alto (0.90 vs 0.68).
- Interpretación técnica: la segunda máquina “absorbe” el problema con capacidad; la modernización lo **ataca en la causa** (fallas y velocidad). Cuál conviene depende del costo — se evalúa en el módulo VI.

---

## Ejercicios propuestos (sin resolver)

1. En `m4_2` agrega una quinta máquina con prioridad 0: ¿cuánto baja la disponibilidad de las demás?
2. En `m4_3` mueve la parada programada al minuto 100 y comprueba que la pérdida sigue siendo la misma.
3. En `m4_5` calcula cuántas fallas por turno hay con MTBF 360 (480/MTBF) y cuánto dura el paro esperado.
4. En `m4_9` aplica solo la reducción de tiempo (sin tocar MTTR) y descompón el efecto en el OEE.

## Lista de comprobación del módulo
- [ ] Sé medir colas con un monitor y explicar la relación utilización–espera.
- [ ] Modelo paradas programadas (no apropiativas) y fallas (apropiativas) correctamente.
- [ ] Distingo el efecto de la variabilidad de llegadas del de los tiempos de proceso.
- [ ] Identifico el cuello con cuatro señales y entiendo que se desplaza al mejorarlo.
- [ ] Calculo y descompongo el OEE (disponibilidad × eficiencia × calidad).
- [ ] Comparo escenarios con las mismas semillas y t pareada.

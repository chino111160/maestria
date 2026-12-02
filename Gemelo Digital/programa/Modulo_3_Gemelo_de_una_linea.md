# Módulo III — Desarrollo del gemelo digital de una línea de producción

> **Fuente:** temario del módulo III del folleto (`curso.pdf`, págs. 7–8; `curso0.pdf`). Los 10 temas siguen el orden del folleto. (El folleto repite el tema “Configuración de estaciones y recursos productivos”; aquí se trata una sola vez.)
> A partir de este módulo se usa la biblioteca **`gd.py`** (anexo al final), que acumula lo aprendido en el módulo II y se reutiliza en los módulos IV a VI. Los datos son sintéticos con semilla fija; la salida mostrada es la real.

**Objetivo del módulo:** construir un **prototipo funcional** de una línea de producción —estaciones, recursos, parámetros leídos de archivos, flujo de materiales— y ejecutar y analizar su escenario base.

**Duración sugerida:** semanas 6–8.

| Semana | Temas del folleto | Entregable |
|---|---|---|
| 6 | 1 Arquitectura lógica · 2 Representación digital · 3 Estaciones y recursos | Diagrama de arquitectura y estaciones creadas desde CSV |
| 7 | 4 Tiempos de operación · 5 Flujo de materiales · 6 Restricciones | Modelo con setup, buffers y recursos limitados |
| 8 | 7 Parámetros de entrada · 8 Escenario base · 9 Análisis · 10 Taller integrador | Prototipo verificado y escenario base documentado |

---

## 1. Arquitectura lógica del gemelo digital industrial

### 1.1 Teoría

**Un gemelo digital de planta** (en el sentido que usa el curso: un modelo de simulación alimentado con datos de la planta) se organiza en cuatro bloques:

| Bloque | Contenido | Dónde vive en el caso guía |
|---|---|---|
| **Entradas** | pedidos que llegan, mezcla de productos, horizonte | argumentos `ia_min`, `t_sim`, `productos` |
| **Parámetros** | tiempos, desviaciones, setups, MTBF/MTTR, recursos, calidad | `linea_botellas.csv`, `productos.csv` |
| **Modelo** | estaciones (`Resource`), piezas (procesos), reglas de flujo | clase `Linea` de `gd.py` |
| **Resultados** | producción, ciclo, esperas, WIP, utilización, OEE, costos | diccionario y tablas que devuelve `Linea` |

**Mapeo de flujos complejos: Flow Shop y Job Shop.**
- **Flow shop:** todos los productos pasan por *las mismas estaciones en el mismo orden* (línea de embotellado clásica).
- **Job shop:** cada producto tiene su propia ruta, a veces saltando estaciones y compartiendo máquinas con otros productos (taller). Es más difícil de equilibrar porque la carga de cada estación depende de la mezcla.

Se representa con una **matriz de rutas** (producto × estación, 1 si pasa). La carga esperada de una estación es $\sum_p (\text{fracción del producto } p)\cdot t_{i}\cdot f_p$, con $f_p$ un factor de tiempo del producto (la botella de 1 L tarda más que la de 500 mL).

**Definición de entradas, parámetros y resultados.** Regla de diseño: *ningún número del modelo debe estar “quemado” en el código*; todo viene de los parámetros o de las entradas. Así cambiar de escenario es cambiar un dato, no reprogramar.

**Organización de la lógica del proceso productivo.** Lo mínimo: (1) quién genera las entidades, (2) por qué estaciones pasan y en qué orden, (3) qué recurso piden en cada una, (4) cuánto tardan, (5) qué se registra al pasar.

### 1.2 Ejemplo ejecutado

**Código** (`modulo3/m3_1_arquitectura.py`)

```python
# Arquitectura logica del gemelo: entradas -> parametros -> modelo -> resultados; flow shop vs job shop
import pandas as pd

est = pd.read_csv("datos/linea_botellas.csv")
prod = pd.read_csv("datos/productos.csv")
print("ENTRADAS      : llegadas (ritmo de pedidos), mezcla de productos, turno (480 min)")
print("PARAMETROS    : tabla de estaciones (tiempos, desv., setup, MTBF/MTTR, recursos, calidad)")
print("MODELO        : estaciones = Resource, piezas = procesos, rutas por producto")
print("RESULTADOS    : produccion, ciclo, esperas, WIP, utilizacion, OEE\n")

print("Rutas por producto:")
for r in prod.itertuples():
    print(f"  {r.producto:<15} {r.ruta}   (factor de tiempo {r.factor_tiempo}, mezcla {r.prob:.0%})")

orden = list(est.estacion)
tipo = "FLOW SHOP (todos siguen la misma ruta)" if prod.ruta.nunique() == 1 else "JOB SHOP (rutas distintas segun el producto)"
print("\nClasificacion:", tipo)

# Matriz producto x estacion: 1 si la ruta pasa por la estacion
M = pd.DataFrame({r.producto: [int(e in r.ruta.split(">")) for e in orden] for r in prod.itertuples()}, index=orden).T
print("\nMatriz de rutas (1 = visita la estacion):\n", M.to_string())

# Carga esperada por estacion para 200 piezas: visitas esperadas x tiempo
carga = pd.Series(0.0, index=orden)
for r in prod.itertuples():
    for e in r.ruta.split(">"):
        carga[e] += 200 * r.prob * est.set_index("estacion").tiempo_proceso_min[e] * r.factor_tiempo
cap = est.set_index("estacion").recursos * 480
print("\nCarga de trabajo esperada para 200 piezas/turno (min) vs capacidad (min):")
print(pd.DataFrame({"carga_min": carga.round(0), "capacidad_min": cap, "ocupacion": (carga / cap).round(2)}).to_string())
```

**Salida real**

```text
ENTRADAS      : llegadas (ritmo de pedidos), mezcla de productos, turno (480 min)
PARAMETROS    : tabla de estaciones (tiempos, desv., setup, MTBF/MTTR, recursos, calidad)
MODELO        : estaciones = Resource, piezas = procesos, rutas por producto
RESULTADOS    : produccion, ciclo, esperas, WIP, utilizacion, OEE

Rutas por producto:
  A_500ml         Lavado>Llenado>Tapado>Etiquetado>Empaque   (factor de tiempo 1.0, mezcla 50%)
  B_1L            Lavado>Llenado>Tapado>Etiquetado>Empaque   (factor de tiempo 1.25, mezcla 30%)
  C_sin_etiqueta  Lavado>Llenado>Tapado>Empaque   (factor de tiempo 1.1, mezcla 20%)

Clasificacion: JOB SHOP (rutas distintas segun el producto)

Matriz de rutas (1 = visita la estacion):
                 Lavado  Llenado  Tapado  Etiquetado  Empaque
A_500ml              1        1       1           1        1
B_1L                 1        1       1           1        1
C_sin_etiqueta       1        1       1           0        1

Carga de trabajo esperada para 200 piezas/turno (min) vs capacidad (min):
            carga_min  capacidad_min  ocupacion
Lavado          263.0            480       0.55
Llenado         394.0            480       0.82
Tapado          328.0            480       0.68
Etiquetado      420.0            480       0.88
Empaque         307.0            960       0.32
```

**Cómo leer la salida**
- La clasificación es **job shop**: A y B usan las cinco estaciones; C se salta Etiquetado.
- Para 200 piezas por turno, Etiquetado está ocupado 88 % y Llenado 82 %: ambas cerca del límite; Empaque (2 máquinas) solo 32 %.
- La carga de Etiquetado (420 min) es menor que la de 200 piezas todas tipo A (480 min) porque 20 % de las piezas no pasa por ella aunque B tarda 25 % más: **el cuello depende de la mezcla**.

---

## 2. Representación digital de una línea de producción

### 2.1 Teoría

**Identificación de estaciones y operaciones.** Cada fila de la tabla de parámetros es una estación con un tiempo, una variabilidad y un número de máquinas.

**Definición de secuencias de procesamiento.** La ruta es una lista ordenada de estaciones. En SimPy, la pieza es un proceso que recorre la lista, y en cada estación aplica el patrón “solicitar → procesar → liberar”.

**Representación de entradas, transferencias y salidas.**
- *Entrada:* un proceso generador crea piezas (módulo II).
- *Transferencia:* el tiempo y la lógica de pasar de una estación a otra; puede ser un `timeout` (transporte) o la espera de un espacio libre (búfer).
- *Salida:* el instante en que la pieza abandona la última estación; se registra para calcular el tiempo de ciclo.

**Regla de oro para verificar:** con llegadas más lentas que el cuello **no** debe haber cola y el ciclo de cada pieza debe ser exactamente la suma de tiempos más transferencias. Si no, hay un error de lógica.

### 2.2 Ejemplo ejecutado

**Código** (`modulo3/m3_2_representacion_linea.py`)

```python
# Representacion digital de una linea: estaciones, secuencia, entradas, transferencias y salidas
import simpy

TIEMPOS = [("Lavado", 1.2), ("Llenado", 1.8), ("Tapado", 1.5), ("Etiquetado", 2.4), ("Empaque", 1.4)]
TRANSFERENCIA = 0.2

def correr(ia, n=60):
    env = simpy.Environment()
    est = {n_: simpy.Resource(env, capacity=1) for n_, _ in TIEMPOS}
    salidas = []
    def pieza(i):
        t0 = env.now
        for nombre, t in TIEMPOS:
            with est[nombre].request() as rq:
                yield rq
                yield env.timeout(t)
            yield env.timeout(TRANSFERENCIA)               # transferencia a la siguiente estacion
        salidas.append((i, t0, env.now))
    def entrada():
        for i in range(n):
            env.process(pieza(i)); yield env.timeout(ia)
    env.process(entrada()); env.run()
    return salidas

teorico = sum(t for _, t in TIEMPOS) + TRANSFERENCIA * len(TIEMPOS)
print(f"Tiempo de flujo teorico (sin esperas) = {sum(t for _, t in TIEMPOS):.1f} + {len(TIEMPOS)}*{TRANSFERENCIA} = {teorico:.1f} min\n")
for ia in (3.0, 2.4, 2.0):
    s = correr(ia)
    ciclos = [f - t0 for _, t0, f in s]
    print(f"Entrada cada {ia} min -> ciclo 1a pieza {ciclos[0]:.1f}, pieza 30: {ciclos[29]:.1f}, ultima: {ciclos[-1]:.1f} min | salida 60 piezas en {s[-1][2]:.1f} min")
print("\nCon ia=3.0 y 2.4 no hay acumulacion (ciclo = teorico); con ia=2.0 < 2.4 (cuello) el ciclo crece: se forma cola en Etiquetado.")
```

**Salida real**

```text
Tiempo de flujo teorico (sin esperas) = 8.3 + 5*0.2 = 9.3 min

Entrada cada 3.0 min -> ciclo 1a pieza 9.3, pieza 30: 9.3, ultima: 9.3 min | salida 60 piezas en 186.3 min
Entrada cada 2.4 min -> ciclo 1a pieza 9.3, pieza 30: 9.3, ultima: 9.3 min | salida 60 piezas en 150.9 min
Entrada cada 2.0 min -> ciclo 1a pieza 9.3, pieza 30: 20.9, ultima: 32.9 min | salida 60 piezas en 150.9 min

Con ia=3.0 y 2.4 no hay acumulacion (ciclo = teorico); con ia=2.0 < 2.4 (cuello) el ciclo crece: se forma cola en Etiquetado.
```

**Cómo leer la salida**
- Tiempo de flujo teórico: 8.3 + 5×0.2 = 9.3 min. Con llegadas cada 3.0 y 2.4 min el ciclo de **todas** las piezas es 9.3: no hay acumulación.
- Con llegadas cada 2.0 min (más rápido que el cuello de 2.4) el ciclo crece pieza a pieza: 9.3 → 20.9 → 32.9 min. La cola se forma *delante de Etiquetado*.
- 60 piezas salen en 150.9 min tanto con 2.4 como con 2.0: **la salida la fija el cuello**, no la demanda.

---

## 3. Configuración de estaciones y recursos productivos

### 3.1 Teoría

**Creación de estaciones mediante Python y SimPy.** Se recorre la tabla de parámetros y se crea un recurso por fila:

```python
maq = {r.estacion: simpy.Resource(env, capacity=int(r.recursos)) for r in p.itertuples()}
```
Si mañana el CSV tiene una estación más, el modelo crece solo.

**Asignación de máquinas y recursos compartidos.** Cuando una operación necesita **dos recursos a la vez** (la máquina *y* un operario), la pieza los pide uno dentro del otro. Los operarios forman un `Resource` aparte, compartido por todas las estaciones: si hay menos operarios que máquinas trabajando simultáneamente, el operario es la restricción real.

**Definición de capacidades por estación.** `capacity=1` una máquina, `capacity=2` dos máquinas idénticas en paralelo (una sola cola que alimenta a ambas).

### 3.2 Ejemplo ejecutado

**Código** (`modulo3/m3_3_estaciones_recursos_csv.py`)

```python
# Estaciones desde el CSV con Python y SimPy; maquinas + operarios compartidos; capacidades por estacion
import random, simpy
import pandas as pd

p = pd.read_csv("datos/linea_botellas.csv")

def correr(n_operarios, semilla=3, t_sim=480, ia=2.6):
    random.seed(semilla)
    env = simpy.Environment()
    maq = {r.estacion: simpy.Resource(env, capacity=int(r.recursos)) for r in p.itertuples()}   # una por fila del CSV
    ops = simpy.Resource(env, capacity=n_operarios)                                              # operarios COMPARTIDOS
    hechas = [0]
    def pieza():
        for r in p.itertuples():
            with maq[r.estacion].request() as m:
                yield m
                with ops.request() as o:                      # necesita maquina Y operario
                    yield o
                    yield env.timeout(max(0.1, random.gauss(r.tiempo_proceso_min, r.desv_min)))
        hechas[0] += 1
    def fuente():
        while True:
            yield env.timeout(random.expovariate(1 / ia)); env.process(pieza())
    env.process(fuente()); env.run(until=t_sim)
    return hechas[0]

print("Recursos creados desde el CSV:")
for r in p.itertuples():
    print(f"  {r.estacion:<11} capacidad = {r.recursos} maquina(s)")
print("\nUnidades terminadas en un turno segun operarios compartidos (5 replicas):")
for n in (1, 2, 3, 5):
    v = [correr(n, semilla=s) for s in range(5)]
    print(f"  {n} operario(s): media {sum(v)/len(v):6.1f}  (min {min(v)}, max {max(v)})")
print("\nLas maquinas no son el limite cuando hay pocos operarios: el recurso compartido manda.")
```

**Salida real**

```text
Recursos creados desde el CSV:
  Lavado      capacidad = 1 maquina(s)
  Llenado     capacidad = 1 maquina(s)
  Tapado      capacidad = 1 maquina(s)
  Etiquetado  capacidad = 1 maquina(s)
  Empaque     capacidad = 2 maquina(s)

Unidades terminadas en un turno segun operarios compartidos (5 replicas):
  1 operario(s): media   55.8  (min 55, max 57)
  2 operario(s): media  105.6  (min 104, max 107)
  3 operario(s): media  149.8  (min 143, max 155)
  5 operario(s): media  177.0  (min 166, max 193)

Las maquinas no son el limite cuando hay pocos operarios: el recurso compartido manda.
```

**Cómo leer la salida**
- Con 1 operario terminan unas 56 piezas por turno; con 2, 106; con 3, 150; con 5 (uno por puesto), 177.
- Pasar de 3 a 5 operarios apenas aporta +27 piezas: a partir de cierto punto **la restricción vuelve a ser la máquina** (Etiquetado), no el operario.
- Conclusión práctica: el *número de operarios* se dimensiona con una simulación, no por intuición.

---

## 4. Parametrización de tiempos de operación

### 4.1 Teoría

**Configuración de tiempos de procesamiento.** Cada estación tiene una media y una desviación (columnas `tiempo_proceso_min`, `desv_min`). El tiempo de cada pieza se sortea de una normal truncada: $\max(0.05\bar t,\ \mathcal N(\bar t,\sigma))$. El factor del producto escala ambos valores.

**Incorporación de tiempos de preparación (setup).** Cada vez que una máquina cambia de un producto a otro se suma `setup_min` al tiempo que ocupa la máquina. El modelo recuerda el último producto procesado por estación.

**Definición de tiempos de espera y transferencia.** La espera en cola **no se programa**: la produce el modelo al competir por recursos. Se *mide* (`t_cola`) en vez de ingresarse como dato. Lo que sí se ingresa es el tiempo de transporte (si existe).

**Idea clave del setup:** con una mezcla aleatoria de productos, el setup se paga con mucha frecuencia (en la corrida de abajo, 41 % de las visitas a Etiquetado). Por eso en la práctica se **agrupan lotes (campañas)** del mismo producto.

### 4.2 Ejemplo ejecutado

**Código** (`modulo3/m3_4_tiempos_operacion.py`)

```python
# Parametrizacion de tiempos: procesamiento, preparacion (setup) y espera/transferencia
import pandas as pd
from gd import Linea, cargar_parametros, cargar_productos

p, pr = cargar_parametros(), cargar_productos()
print("Efecto del setup al cambiar de producto (mezcla aleatoria 50/30/20, sin fallas, 8 h, 10 semillas)\n")
filas = []
for ia in (6.0, 4.0, 3.0):
    for setup in (False, True):
        for s in range(10):
            r = Linea(p, pr, ia_min=ia, setup=setup, fallas=False, semilla=40 + s).correr()
            filas.append({"ia_min": ia, "setup": setup, "terminadas": r["terminadas"], "ciclo": r["ciclo_medio"], "espera": r["espera_media"]})
print(pd.DataFrame(filas).groupby(["ia_min", "setup"], sort=False).mean().round(1).to_string())

l = Linea(p, pr, ia_min=6.0, setup=True, fallas=False, semilla=7); l.correr()
v, _ = l.tablas()
print("\nDescomposicion del tiempo por estacion (min promedio por visita), ia=6.0 con setup, 1 corrida:")
t = v.groupby("estacion", sort=False)[["t_cola", "t_setup", "t_proceso"]].mean().round(2)
t["bloqueo"] = (v.assign(b=v.t_salida - v.t_fin).groupby("estacion", sort=False).b.mean()).round(2)
print(t.to_string())
e = v[v.estacion == "Etiquetado"]
print(f"\nSetups en Etiquetado: {int((e.t_setup > 0).sum())} de {len(e)} visitas (cada cambio de producto cuesta 8 min)")
print("Con mezcla aleatoria, el setup consume capacidad: por eso se agrupan lotes del mismo producto (campanas).")
```

**Salida real**

```text
Efecto del setup al cambiar de producto (mezcla aleatoria 50/30/20, sin fallas, 8 h, 10 semillas)

              terminadas  ciclo  espera
ia_min setup                           
6.0    False        78.1    9.4     0.8
       True         71.5   34.0    19.4
4.0    False       115.8   10.4     1.8
       True         87.7   70.8    56.4
3.0    False       165.6   13.0     4.4
       True         87.9  116.3   101.8

Descomposicion del tiempo por estacion (min promedio por visita), ia=6.0 con setup, 1 corrida:
            t_cola  t_setup  t_proceso  bloqueo
estacion                                       
Lavado        0.20     0.00       1.35      0.0
Llenado       9.13     2.85       1.95      0.0
Tapado        0.01     0.00       1.64      0.0
Etiquetado    6.37     3.25       2.58      0.0
Empaque       0.00     0.00       1.54      0.0

Setups en Etiquetado: 24 de 59 visitas (cada cambio de producto cuesta 8 min)
Con mezcla aleatoria, el setup consume capacidad: por eso se agrupan lotes del mismo producto (campanas).
```

**Cómo leer la salida**
- A baja demanda (una pieza cada 6 min) el ciclo con setup sube de 9.4 a 34 min. A demanda media (cada 3 min) pasa de 13 a 116 min y la producción cae de 165 a 88: **el setup consume capacidad** hasta saturar la línea.
- La descomposición por estación (ia = 6.0 con setup) muestra dónde se pierde el tiempo: 24 de 59 visitas a Etiquetado pagaron un setup (promedio 3.25 min por visita) y Llenado acumula 9.1 min de cola.

---

## 5. Programación del flujo de materiales y productos

### 5.1 Teoría

**Simulación del movimiento de unidades entre estaciones.** La pieza libera la máquina anterior y pide la siguiente. Si entre estaciones hay un **búfer** de capacidad limitada, la pieza solo puede salir cuando hay espacio libre delante: mientras tanto sigue *ocupando* la máquina (bloqueo).

**Definición de reglas de procesamiento.** La más simple es **FIFO** (orden de llegada). Alternativas (prioridad por producto, menor tiempo primero) se implementan con `PriorityResource`; el modelo base usa FIFO.

**Registro de entradas, salidas y unidades en proceso.** Se cumple siempre la **ecuación de conservación**:

$$ \text{entradas} = \text{salidas} + \text{WIP final} $$

Si no se cumple, hay piezas “perdidas” en el modelo (un error clásico).

### 5.2 Ejemplo ejecutado

**Código** (`modulo3/m3_5_flujo_materiales.py`)

```python
# Flujo de materiales: movimiento entre estaciones, reglas de procesamiento y registro de entradas/salidas/WIP
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from gd import Linea, cargar_parametros, cargar_productos

p, pr = cargar_parametros(), cargar_productos()
l = Linea(p, pr, ia_min=2.6, semilla=11)
r = l.correr()
v, pz = l.tablas()
print(f"Entradas (ingresadas)  : {r['ingresadas']}")
print(f"Salidas (terminadas)   : {r['terminadas']}")
print(f"Unidades en proceso    : {r['ingresadas'] - r['terminadas']}  (WIP final)")
print(f"Balance: {r['ingresadas']} = {r['terminadas']} + {r['ingresadas']-r['terminadas']}  -> conservacion del flujo OK\n")

print("Unidades que pasaron por cada estacion (job shop: la ruta depende del producto):")
print(v.groupby(["estacion", "producto"], sort=False).size().unstack(fill_value=0).reindex(p.estacion).to_string())

print("\nRegla de procesamiento: FIFO (primero en llegar, primero en procesarse). Comprobacion en Etiquetado:")
e = v[v.estacion == "Etiquetado"].sort_values("t_inicio")
print("  orden de llegada == orden de inicio:", bool((e.sort_values("t_llega").pieza.values == e.pieza.values).all()))

t = [s[0] for s in l.serie]; w = [s[1] for s in l.serie]
plt.figure(figsize=(7, 3)); plt.plot(t, w); plt.xlabel("minuto del turno"); plt.ylabel("WIP (unidades)")
plt.title("Unidades en proceso a lo largo del turno"); plt.tight_layout(); plt.savefig("figs/m3_wip.png", dpi=130)
print("\nFigura guardada: figs/m3_wip.png")
```

**Salida real**

```text
Entradas (ingresadas)  : 205
Salidas (terminadas)   : 195
Unidades en proceso    : 10  (WIP final)
Balance: 205 = 195 + 10  -> conservacion del flujo OK

Unidades que pasaron por cada estacion (job shop: la ruta depende del producto):
producto    A_500ml  C_sin_etiqueta  B_1L
estacion                                 
Lavado          111              34    59
Llenado         110              33    58
Tapado          110              33    58
Etiquetado      107               0    56
Empaque         106              33    56

Regla de procesamiento: FIFO (primero en llegar, primero en procesarse). Comprobacion en Etiquetado:
  orden de llegada == orden de inicio: True

Figura guardada: figs/m3_wip.png
```

![m3_wip](figs/m3_wip.png)

**Cómo leer la salida**
- Balance: 205 entradas = 195 salidas + 10 en proceso → conservación correcta.
- La tabla de visitas prueba la lógica job shop: Etiquetado atiende A y B (107 + 56) pero **ninguna pieza C**, mientras que Lavado atiende a las tres.
- FIFO confirmado en Etiquetado (el orden de llegada coincide con el de inicio).
- La figura del WIP muestra cómo se llena la línea al inicio del turno y cómo varía por tandas de fallas y de piezas lentas.

---

## 6. Incorporación de restricciones operativas

### 6.1 Teoría

Una restricción es cualquier condición que **impide** o **retrasa** el avance. Las tres del folleto:
1. **Limitaciones de recursos disponibles:** pocos operarios, un solo técnico.
2. **Capacidad máxima de las estaciones:** número de máquinas; espacio en los búferes.
3. **Condiciones que generan esperas y acumulaciones:** alta utilización, variabilidad, fallas.

**Búfer pequeño:** reduce el inventario entre estaciones (bueno para el costo) pero **traslada** el inventario hacia la entrada y **bloquea** estaciones aguas arriba. **Recursos adicionales en el cuello:** la forma más directa de aumentar la capacidad.

### 6.2 Ejemplo ejecutado

**Código** (`modulo3/m3_6_restricciones.py`)

```python
# Restricciones operativas: recursos limitados, capacidad maxima de las estaciones y condiciones que generan esperas
import pandas as pd
from gd import Linea, cargar_parametros, replicar

p = cargar_parametros()
filas, N = [], 20
for cap in (None, 5, 2, 1):
    ls = [Linea(p, ia_min=2.4, buffer_cap=cap, semilla=60 + s) for s in range(N)]
    rs = [l.correr() for l in ls]
    bloq = []
    for l in ls:
        v, _ = l.tablas(); bloq.append((v.t_salida - v.t_fin).clip(lower=0).sum())
    est = [r["estaciones"].set_index("estacion").cola_media for r in rs]
    cola = pd.concat(est, axis=1).mean(axis=1)
    filas.append({"buffer": "ilimitado" if cap is None else cap,
                  "terminadas": sum(r["terminadas"] for r in rs) / N,
                  "cola_entrada(Lavado)": cola["Lavado"],
                  "cola_interna": cola.drop("Lavado").sum(),
                  "min_bloqueados": sum(bloq) / N})
print(f"Efecto de limitar el espacio entre estaciones (buffer), demanda alta ia=2.4 - promedio de {N} replicas:\n")
print(pd.DataFrame(filas).round(1).to_string(index=False))
print("\nLectura: el buffer pequeno casi no cambia la produccion (la manda el cuello), pero EMPUJA el WIP hacia la entrada")
print("y bloquea estaciones (minutos con la pieza terminada que no puede avanzar).")

print("\nCapacidad por recursos: Etiquetado con 1 vs 2 maquinas (demanda alta, ia=1.8):")
for rec in (1, 2):
    q = p.copy(); q.loc[q.estacion == "Etiquetado", "recursos"] = rec
    df, _ = replicar(q, 8, ia_min=1.8)
    print(f"  {rec} maquina(s): terminadas {df.terminadas.mean():6.1f} | ciclo {df.ciclo_medio.mean():6.1f} min | WIP prom {df.wip_prom.mean():5.1f}")
```

**Salida real**

```text
Efecto de limitar el espacio entre estaciones (buffer), demanda alta ia=2.4 - promedio de 20 replicas:

   buffer  terminadas  cola_entrada(Lavado)  cola_interna  min_bloqueados
ilimitado       169.6                   0.8          14.3             0.0
        5       170.5                   4.4           7.6           213.6
        2       162.0                  10.8           4.3           415.1
        1       169.0                  13.0           2.5           483.2

Lectura: el buffer pequeno casi no cambia la produccion (la manda el cuello), pero EMPUJA el WIP hacia la entrada
y bloquea estaciones (minutos con la pieza terminada que no puede avanzar).

Capacidad por recursos: Etiquetado con 1 vs 2 maquinas (demanda alta, ia=1.8):
  1 maquina(s): terminadas  176.8 | ciclo   82.7 min | WIP prom  47.6
  2 maquina(s): terminadas  227.8 | ciclo   36.2 min | WIP prom  20.6
```

**Cómo leer la salida**
- Al reducir el búfer de “ilimitado” a 1, la cola interna cae de 14.3 a 2.5 unidades pero la cola de **entrada** (delante de Lavado) sube de 0.8 a 13.0 y se acumulan ~480 min-estación de bloqueo por turno.
- La producción casi no cambia (162–170 u): *el cuello manda*; el búfer solo decide **dónde** espera el inventario.
- Duplicar Etiquetado (1→2 máquinas) con demanda alta sube la producción de 177 a 228 u/turno y baja el ciclo de 83 a 36 min.

---

## 7. Configuración de parámetros de entrada

### 7.1 Teoría

**Importación de datos desde archivos CSV.** `pd.read_csv("datos/linea_botellas.csv")` devuelve un `DataFrame`. Primero se revisan tipos (`df.dtypes`) y se **validan** las condiciones lógicas (tiempos > 0, calidad entre 0 y 1, sin faltantes) *antes* de simular.

**Preparación de parámetros con Pandas.** Se derivan columnas útiles (coeficiente de variación, capacidad) con operaciones vectorizadas.

**Definición de cantidades, tiempos y condiciones iniciales.** La **condición inicial** (cuántas piezas hay ya en la línea al comenzar) afecta los resultados: arrancar vacío no representa un turno que continúa del anterior. Si se omite, se subestima el ciclo del primer tramo.

### 7.2 Ejemplo ejecutado

**Código** (`modulo3/m3_7_parametros_csv.py`)

```python
# Configuracion de parametros de entrada: importar CSV, preparar con Pandas, cantidades, tiempos y condiciones iniciales
import pandas as pd
from gd import Linea

p = pd.read_csv("datos/linea_botellas.csv")
print("Tipos de datos leidos:\n", p.dtypes.to_string())

# Validacion de la tabla antes de simular
errores = []
if (p.tiempo_proceso_min <= 0).any(): errores.append("tiempos <= 0")
if (p.desv_min < 0).any(): errores.append("desviaciones negativas")
if not p.calidad.between(0, 1).all(): errores.append("calidad fuera de [0,1]")
if p.isna().any().any(): errores.append("valores faltantes")
print("\nValidacion:", "sin errores" if not errores else errores)

# Parametros derivados con Pandas
p["cv"] = p.desv_min / p.tiempo_proceso_min
print("\nCoeficiente de variacion por estacion:", p.set_index("estacion").cv.round(2).to_dict())

# Cantidades, tiempos y condiciones iniciales
cond = {"ia_min": 2.6, "t_sim": 480, "wip_inicial": 0}
print("\nCondiciones iniciales y efecto del WIP inicial (media de 8 semillas):")
for w in (0, 10, 25):
    v = [Linea(p, **{**cond, "wip_inicial": w}, semilla=80 + s).correr() for s in range(8)]
    print(f"  WIP inicial {w:2d}: terminadas {sum(r['terminadas'] for r in v)/8:6.1f} | ciclo medio {sum(r['ciclo_medio'] for r in v)/8:6.1f} min")
print("\nEl arranque con la linea llena (WIP) altera el ciclo medio: por eso se define la condicion inicial explicitamente.")
```

**Salida real**

```text
Tipos de datos leidos:
 estacion               object
tiempo_ideal_min      float64
tiempo_proceso_min    float64
desv_min              float64
setup_min               int64
mtbf_min                int64
mttr_min                int64
recursos                int64
calidad               float64

Validacion: sin errores

Coeficiente de variacion por estacion: {'Lavado': 0.12, 'Llenado': 0.17, 'Tapado': 0.13, 'Etiquetado': 0.17, 'Empaque': 0.14}

Condiciones iniciales y efecto del WIP inicial (media de 8 semillas):
  WIP inicial  0: terminadas  164.9 | ciclo medio   30.2 min
  WIP inicial 10: terminadas  164.9 | ciclo medio   60.7 min
  WIP inicial 25: terminadas  176.5 | ciclo medio   67.8 min

El arranque con la linea llena (WIP) altera el ciclo medio: por eso se define la condicion inicial explicitamente.
```

**Cómo leer la salida**
- Todas las columnas se leen con el tipo esperado, la validación pasa y los CV están entre 0.12 y 0.17.
- Con la línea llena de 10 piezas al empezar, el ciclo medio sube de 30.2 a 60.7 min (la producción casi no cambia): la **condición inicial** cambia los indicadores de tiempo aunque no la capacidad.

---

## 8. Ejecución del escenario base

### 8.1 Teoría

El **escenario base** es la fotografía “tal como opera hoy” contra la cual se comparará todo lo demás. Debe quedar completamente especificado:
- parámetros (CSV), demanda (`ia_min = 2.6`), horizonte (480 min), búferes (ilimitados), fallas (activas), setup (apagado);
- número de **réplicas** y semilla inicial (20 réplicas, semillas 100–119).

Un solo número del base es una opinión; una media con **IC95** sobre varias réplicas es un resultado.

### 8.2 Ejemplo ejecutado

**Código** (`modulo3/m3_8_escenario_base.py`)

```python
# Ejecucion del escenario base: configuracion, ejecucion completa, registro de produccion y tiempos operativos
import pandas as pd
from gd import Linea, cargar_parametros, cargar_productos, replicar, resumen

p, pr = cargar_parametros(), cargar_productos()
BASE = dict(ia_min=2.6, t_sim=480, buffer_cap=None, fallas=True, setup=False)
print("Escenario base:", BASE, "| mezcla:", dict(zip(pr.producto, pr.prob)))

r = Linea(p, pr, semilla=100, **BASE).correr()
print("\nUna corrida (semilla 100):")
print({k: round(v, 2) for k, v in r.items() if k != "estaciones"})

df, res = replicar(p, 20, productos=pr, **BASE)
print("\n20 replicas (media +/- IC95):")
print(resumen(df).round(2).to_string())

est = pd.concat([x["estaciones"].set_index("estacion") for x in res]).groupby(level=0, sort=False).mean()
print("\nIndicadores por estacion (promedio de 20 replicas):")
print(est[["piezas", "util", "cola_media", "espera_media", "paro_min"]].round(2).to_string())
df.round(2).to_csv("datos/resultados_escenario_base.csv", index=False)
```

**Salida real**

```text
Escenario base: {'ia_min': 2.6, 't_sim': 480, 'buffer_cap': None, 'fallas': True, 'setup': False} | mezcla: {'A_500ml': 0.5, 'B_1L': 0.3, 'C_sin_etiqueta': 0.2}

Una corrida (semilla 100):
{'ingresadas': 164, 'terminadas': 156, 'buenas': 129, 'ciclo_medio': 12.9, 'espera_media': 4.3, 'wip_prom': 4.31, 'wip_max': 12}

20 replicas (media +/- IC95):
               media  ic95
terminadas    168.35  5.34
buenas        151.15  6.10
ciclo_medio    19.85  3.17
espera_media   11.10  3.12
wip_prom        7.70  1.31
wip_max        20.45  4.30

Indicadores por estacion (promedio de 20 replicas):
            piezas  util  cola_media  espera_media  paro_min
estacion                                                    
Lavado      180.75  0.49        0.56          1.36     16.12
Llenado     177.05  0.73        1.55          3.95     16.95
Tapado      176.45  0.60        0.10          0.27      6.87
Etiquetado  133.45  0.73        2.38          7.08     36.06
Empaque     168.35  0.27        0.00          0.01     11.59
```

**Cómo leer la salida**
- Con 20 réplicas: **168.4 ± 5.3** piezas terminadas por turno (151.2 ± 6.1 buenas: ~10 % se rechaza), ciclo medio 19.9 ± 3.2 min, WIP promedio 7.7.
- Por estación: Llenado y Etiquetado tienen las utilizaciones más altas (0.73) y las mayores colas; Empaque, la menor (0.27).
- Se guardan los resultados en `datos/resultados_escenario_base.csv` para compararlos luego.

---

## 9. Análisis de resultados del gemelo digital

### 9.1 Teoría

**Cálculo de producción total.** Terminadas = buenas + defectuosas. El rechazo acumulado es $1-\prod_i Q_i$ (aquí ≈ 10 %).

**Medición de tiempos de ciclo y espera.** El ciclo tiene una **distribución** (no un solo valor): usa media, mediana y percentiles (P90, P95). El promedio oculta las piezas que tardan mucho.

**Análisis inicial de utilización de recursos.** Utilización = tiempo ocupado / (tiempo × recursos). Alta utilización (>85 %) + cola larga ⇒ candidata a cuello; baja utilización (<30 %) ⇒ holgura.

### 9.2 Ejemplo ejecutado

**Código** (`modulo3/m3_9_analisis_resultados.py`)

```python
# Analisis de resultados: produccion total, tiempos de ciclo y espera, utilizacion de recursos
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from gd import Linea, cargar_parametros, cargar_productos

p, pr = cargar_parametros(), cargar_productos()
l = Linea(p, pr, ia_min=2.6, semilla=100); r = l.correr()
v, pz = l.tablas()
term = pz[pz.t_sal.notna()].copy(); term["ciclo"] = term.t_sal - term.t_ent

print(f"Produccion total: {r['terminadas']} u terminadas ({r['buenas']} buenas, {r['terminadas']-r['buenas']} defectuosas)")
print("\nTiempos de ciclo por producto (min):")
print(term.groupby("producto").ciclo.agg(["count", "mean", "median", "max"]).round(1).to_string())
q = term.ciclo.quantile([.5, .9, .95]).round(1)
print(f"\nPercentiles del ciclo: P50={q[.5]}  P90={q[.9]}  P95={q[.95]}")

esp = v.groupby("estacion", sort=False).t_cola.mean().round(2)
print("\nEspera media antes de cada estacion (min):", esp.to_dict())
print("\nUtilizacion de recursos:")
u = r["estaciones"].set_index("estacion").util.round(3)
print(u.to_string())
print(f"\nMayor utilizacion: {u.idxmax()} ({u.max():.1%})  | menor: {u.idxmin()} ({u.min():.1%})")

fig, ax = plt.subplots(1, 2, figsize=(9, 3))
term.ciclo.plot.hist(bins=20, ax=ax[0]); ax[0].set_xlabel("ciclo (min)"); ax[0].set_title("Distribucion del ciclo")
u.plot.bar(ax=ax[1], rot=30); ax[1].set_ylim(0, 1); ax[1].set_title("Utilizacion")
plt.tight_layout(); plt.savefig("figs/m3_resultados.png", dpi=130)
```

**Salida real**

```text
Produccion total: 156 u terminadas (129 buenas, 27 defectuosas)

Tiempos de ciclo por producto (min):
                count  mean  median   max
producto                                 
A_500ml            85  13.0    11.9  26.1
B_1L               41  15.0    14.4  27.3
C_sin_etiqueta     30   9.6     7.6  23.0

Percentiles del ciclo: P50=11.8  P90=19.8  P95=21.6

Espera media antes de cada estacion (min): {'Lavado': 0.54, 'Llenado': 2.32, 'Tapado': 0.07, 'Empaque': 0.0, 'Etiquetado': 1.77}

Utilizacion de recursos:
estacion
Lavado        0.435
Llenado       0.665
Tapado        0.539
Etiquetado    0.672
Empaque       0.248

Mayor utilizacion: Etiquetado (67.2%)  | menor: Empaque (24.8%)
```

![m3_resultados](figs/m3_resultados.png)

**Cómo leer la salida**
- En esta corrida: 156 terminadas, 129 buenas, 27 defectuosas.
- El ciclo medio por producto muestra el efecto del job shop: C (sin etiquetado) tarda 9.6 min en promedio frente a 13.0 de A y 15.0 de B.
- P50 = 11.8, P90 = 19.8, P95 = 21.6 min: el 10 % de las piezas más lentas tarda casi el doble de la mediana.
- La mayor utilización es Etiquetado (67 %) y la menor Empaque (25 %).

---

## 10. Taller integrador: construcción del prototipo

### 10.1 Qué pide el folleto
Integrar estaciones, recursos y parámetros; programar una línea con varias etapas; ejecutar el escenario base; **revisar y corregir la lógica del modelo**.

### 10.2 Teoría: pruebas de verificación del prototipo
Antes de confiar en un modelo se ejecutan pruebas con respuesta conocida:
1. **Conservación:** entradas = salidas + en proceso.
2. **Tiempos no negativos.**
3. **Respeto de rutas:** cada pieza visita sus estaciones en el orden definido.
4. **Exclusión de recursos:** una máquina de capacidad 1 nunca atiende dos piezas a la vez.
5. **Utilización entre 0 y 1.**
6. **Caso determinista:** sin variabilidad ni cola, el ciclo debe ser igual a la suma de tiempos.

### 10.3 Ejemplo ejecutado

**Código** (`modulo3/m3_10_taller_prototipo.py`)

```python
# TALLER INTEGRADOR: prototipo = estaciones + recursos + parametros; escenario base; revision y correccion de la logica
import numpy as np
from gd import Linea, cargar_parametros, cargar_productos

p, pr = cargar_parametros(), cargar_productos()
l = Linea(p, pr, ia_min=2.6, semilla=5, fallas=False)     # sin fallas para poder verificar la logica con exactitud
r = l.correr(); v, pz = l.tablas()

def chequeo(nombre, ok): print(f"  [{'OK' if ok else 'FALLA'}] {nombre}")
print("Revision de la logica del modelo:")
chequeo("conservacion: ingresadas = terminadas + en proceso", r["ingresadas"] == r["terminadas"] + int(pz.t_sal.isna().sum()))
chequeo("ningun tiempo negativo", bool((v[["t_cola", "t_proceso"]] >= 0).all().all()))
chequeo("cada pieza respeta su ruta", all(
    list(g.sort_values("t_inicio").estacion) == list(pr.set_index("producto").ruta[g["producto"].iloc[0]])
    for _, g in v[v.pieza.isin(pz[pz.t_sal.notna()].pieza)].groupby("pieza")))
mismo = True
for e in p.estacion:
    x = v[v.estacion == e].sort_values("t_inicio")
    cap = int(p.set_index("estacion").recursos[e])
    if cap == 1 and (x.t_inicio.values[1:] < x.t_fin.values[:-1] - 1e-9).any(): mismo = False
chequeo("una maquina (capacidad 1) nunca atiende dos piezas a la vez", mismo)
chequeo("utilizacion entre 0 y 1", bool(r["estaciones"].util.between(0, 1).all()))

# Con una correccion de logica deliberada: un modelo con tiempos > 0 pero sin variabilidad (desv=0) debe dar ciclo >= suma de tiempos
q = p.copy(); q["desv_min"] = 0
l2 = Linea(q, ia_min=10.0, llegadas="fija", fallas=False, semilla=1); l2.correr(); v2, pz2 = l2.tablas()
c = (pz2.t_sal - pz2.t_ent).dropna()
chequeo(f"sin cola ni variabilidad: ciclo = suma de tiempos ({c.mean():.2f} vs {q.tiempo_proceso_min.sum():.2f})", abs(c.mean() - q.tiempo_proceso_min.sum()) < 1e-6)

print(f"\nPrototipo listo: {r['terminadas']} terminadas, ciclo medio {r['ciclo_medio']:.1f} min, WIP max {r['wip_max']}")
```

**Salida real**

```text
Revision de la logica del modelo:
  [OK] conservacion: ingresadas = terminadas + en proceso
  [OK] ningun tiempo negativo
  [OK] cada pieza respeta su ruta
  [OK] una maquina (capacidad 1) nunca atiende dos piezas a la vez
  [OK] utilizacion entre 0 y 1
  [OK] sin cola ni variabilidad: ciclo = suma de tiempos (8.30 vs 8.30)

Prototipo listo: 184 terminadas, ciclo medio 13.9 min, WIP max 14
```

**Cómo leer la salida**
- Las seis pruebas pasan. La sexta tiene historia: en la primera versión dio 8.50 vs 8.30 porque las llegadas eran aleatorias y a veces dos piezas coincidían; al fijar las llegadas (`llegadas="fija"`) da 8.30 vs 8.30. **Una prueba que falla es información**: ahí estaba el error del *experimento*, no del modelo.
- El prototipo queda listo: 184 piezas terminadas, ciclo medio 13.9 min y WIP máximo 14 (sin fallas).

---

## Ejercicios propuestos (sin resolver)

1. En `m3_4` cambia la mezcla a 90 % A, 5 % B, 5 % C: ¿cuánto baja la frecuencia de setups?
2. En `m3_6` prueba `buffer_cap=3` y `buffer_cap=10` y ubícalos en la tabla.
3. Añade una séptima prueba a `m3_10`: ninguna pieza puede salir antes de haber entrado.
4. Cambia `ia_min` del escenario base a 3.0 y 2.2 y observa cómo cambia el IC95.

## Lista de comprobación del módulo
- [ ] Mi modelo lee estaciones, rutas y parámetros de archivos (sin números “quemados”).
- [ ] Distingo flow shop de job shop y construyo la matriz de rutas.
- [ ] Sé simular recursos compartidos, búferes finitos y condiciones iniciales.
- [ ] Mi escenario base está definido y ejecutado con réplicas e IC95.
- [ ] Sé aplicar las pruebas de verificación y explicar cuando una falla.

---

## Anexo — La biblioteca `gd.py` completa

Esta es la biblioteca que usan todos los scripts de los módulos III a VI. Se explica por bloques:

- `Linea.__init__`: crea el reloj, un `PreemptiveResource` por estación (permite fallas que desalojan la pieza), búferes opcionales y los procesos generador, monitor y fallas.
- `_pieza`: la entidad. Recorre su ruta; para cada estación pide búfer (si existe) y máquina, procesa (con reanudación si la desalojó una falla) y registra una **visita** (tabla `visitas`).
- `resultados`: calcula producción, ciclo, esperas, WIP y, por estación, utilización, cola, disponibilidad, rendimiento, calidad y OEE.
- `replicar` / `resumen`: corren N réplicas y devuelven media ± IC95.
- `modificar`, `economia`, `evaluar`: crear variantes de la tabla, calcular costos y utilidad (módulo VI).

```python
# gd.py
"""gd.py - Gemelo digital de una linea de produccion con SimPy (modulos 3 a 6).

Entradas : tabla de estaciones (CSV) y, opcionalmente, tabla de productos (CSV).
Salidas  : produccion, tiempos de ciclo, esperas, WIP, utilizacion, OEE y costos por estacion.
Permite  : flow shop / job shop, buffers finitos (bloqueo), fallas MTBF/MTTR, setups,
           variabilidad de tiempos, semillas y replicas.
"""
import random
import numpy as np
import pandas as pd
import simpy
from scipy import stats


def cargar_parametros(ruta="datos/linea_botellas.csv"):
    return pd.read_csv(ruta)


def cargar_productos(ruta="datos/productos.csv"):
    p = pd.read_csv(ruta)
    p["ruta"] = p["ruta"].str.split(">")
    return p


class Linea:
    def __init__(self, params, productos=None, ia_min=2.0, llegadas="exp", t_sim=480.0,
                 semilla=1, buffer_cap=None, fallas=True, factor_desv=1.0, setup=False,
                 plazo_min=None, wip_inicial=0):
        self.p = params.set_index("estacion")
        self.orden = list(params["estacion"])
        if productos is None:
            productos = pd.DataFrame({"producto": ["A"], "ruta": [self.orden],
                                      "factor_tiempo": [1.0], "prob": [1.0]})
        self.prod = productos.set_index("producto")
        self.ia, self.llegadas, self.t_sim = ia_min, llegadas, t_sim
        self.buffer_cap, self.setup, self.fd, self.plazo = buffer_cap, setup, factor_desv, plazo_min
        self.rng = random.Random(semilla)
        self.env = simpy.Environment()
        self.maq = {e: simpy.PreemptiveResource(self.env, capacity=int(self.p.loc[e, "recursos"]))
                    for e in self.orden}
        self.buf = ({e: simpy.Resource(self.env, capacity=buffer_cap) for e in self.orden}
                    if buffer_cap else None)
        self.visitas, self.piezas = [], []
        self.paro = {e: 0.0 for e in self.orden}
        self.ultimo = {e: None for e in self.orden}
        self.wip = 0
        self.serie = []                      # (t, wip, {estacion: cola})
        nombres0, pesos0 = list(self.prod.index), list(self.prod["prob"])
        for k in range(wip_inicial):                      # condicion inicial: piezas ya en la linea
            self.env.process(self._pieza(-(k + 1), self.rng.choices(nombres0, pesos0)[0]))
        self.env.process(self._fuente())
        self.env.process(self._monitor())
        if fallas:
            for e in self.orden:
                if self.p.loc[e, "mtbf_min"] > 0:
                    self.env.process(self._falla(e))

    # ---------- procesos ----------
    def _fuente(self):
        nombres, pesos = list(self.prod.index), list(self.prod["prob"])
        i = 0
        while True:
            dt = self.rng.expovariate(1 / self.ia) if self.llegadas == "exp" else self.ia
            yield self.env.timeout(dt)
            i += 1
            self.env.process(self._pieza(i, self.rng.choices(nombres, pesos)[0]))

    def _monitor(self):
        while True:
            self.serie.append((self.env.now, self.wip,
                               {e: len(self.maq[e].queue) for e in self.orden}))
            yield self.env.timeout(1.0)

    def _falla(self, e):
        mtbf, mttr = self.p.loc[e, "mtbf_min"], self.p.loc[e, "mttr_min"]
        while True:
            yield self.env.timeout(self.rng.expovariate(1 / mtbf))
            with self.maq[e].request(priority=-1, preempt=True) as rq:
                yield rq
                d = self.rng.expovariate(1 / mttr)
                self.paro[e] += d
                yield self.env.timeout(d)

    def _esperar(self, ev):
        while True:
            try:
                yield ev
                return
            except simpy.Interrupt:
                continue

    def _pieza(self, i, prod):
        env = self.env
        reg = {"pieza": i, "producto": prod, "t_ent": env.now, "t_sal": np.nan, "defecto": False}
        self.piezas.append(reg)
        self.wip += 1
        ruta = self.prod.loc[prod, "ruta"]
        fac = self.prod.loc[prod, "factor_tiempo"]
        prev, vis_prev = None, None
        for k, e in enumerate(ruta):
            row = self.p.loc[e]
            t_llega = env.now
            bslot = None
            if self.buf is not None and prev is not None:
                bslot = self.buf[e].request()
                yield from self._esperar(bslot)          # bloqueo: sigue ocupando la maquina anterior
            if prev is not None:
                self.maq[prev[0]].release(prev[1])
                vis_prev["t_salida"] = env.now
            dur = max(0.05 * row.tiempo_proceso_min * fac,
                      self.rng.gauss(row.tiempo_proceso_min * fac, row.desv_min * fac * self.fd))
            t_set = row.setup_min if (self.setup and self.ultimo[e] not in (None, prod)) else 0.0
            self.ultimo[e] = prod
            restante, inicio, ocupado = dur + t_set, None, 0.0
            while restante > 1e-9:
                req = self.maq[e].request(priority=1)
                yield req
                if bslot is not None:
                    self.buf[e].release(bslot)
                    bslot = None
                if inicio is None:
                    inicio = env.now
                ini = env.now
                try:
                    yield env.timeout(restante)
                    restante = 0.0
                except simpy.Interrupt:                   # una falla desalojo la pieza
                    restante -= env.now - ini
                ocupado += env.now - ini
            defecto = self.rng.random() > row.calidad
            reg["defecto"] = reg["defecto"] or defecto
            vis_prev = {"pieza": i, "producto": prod, "estacion": e, "t_llega": t_llega,
                        "t_inicio": inicio, "t_fin": env.now, "t_salida": np.nan,
                        "t_cola": inicio - t_llega, "t_proceso": dur, "t_setup": t_set,
                        "t_ocupado": ocupado, "t_ideal": row.tiempo_ideal_min * fac,
                        "defecto": defecto}
            self.visitas.append(vis_prev)
            prev = (e, req)
        self.maq[prev[0]].release(prev[1])
        vis_prev["t_salida"] = env.now
        reg["t_sal"] = env.now
        self.wip -= 1

    # ---------- ejecucion y resultados ----------
    def correr(self):
        self.env.run(until=self.t_sim)
        return self.resultados()

    def tablas(self):
        return pd.DataFrame(self.visitas), pd.DataFrame(self.piezas)

    def resultados(self):
        vis, pz = self.tablas()
        term = pz[pz.t_sal.notna()]
        ciclo = term.t_sal - term.t_ent
        esp = vis.groupby("pieza")["t_cola"].sum().reindex(term.pieza)
        wips = np.array([s[1] for s in self.serie])
        r = {"ingresadas": len(pz), "terminadas": len(term),
             "buenas": int((~term.defecto).sum()),
             "ciclo_medio": float(ciclo.mean()) if len(term) else np.nan,
             "espera_media": float(esp.mean()) if len(term) else np.nan,
             "wip_prom": float(wips.mean()), "wip_max": int(wips.max())}
        if self.plazo is not None:
            edad = np.concatenate([ciclo.values, (self.t_sim - pz[pz.t_sal.isna()].t_ent).values])
            r["tardias"] = int((edad > self.plazo).sum())
        filas = []
        for e in self.orden:
            v = vis[vis.estacion == e]
            n_rec = int(self.p.loc[e, "recursos"])
            busy = (v.t_proceso + v.t_setup).sum()
            colas = np.array([s[2][e] for s in self.serie])
            disp = 1 - self.paro[e] / self.t_sim
            rend = v.t_ideal.sum() / v.t_proceso.sum() if len(v) else np.nan
            cal = 1 - v.defecto.mean() if len(v) else np.nan
            filas.append({"estacion": e, "piezas": len(v), "util": busy / (self.t_sim * n_rec),
                          "cola_media": colas.mean(), "cola_max": int(colas.max()),
                          "espera_media": v.t_cola.mean(), "paro_min": self.paro[e],
                          "disp": disp, "rend": rend, "cal": cal, "oee": disp * rend * cal})
        r["estaciones"] = pd.DataFrame(filas)
        return r


KPI = ["terminadas", "buenas", "ciclo_medio", "espera_media", "wip_prom", "wip_max"]


def replicar(params, n=10, semilla0=100, **kw):
    """Corre n replicas (semillas semilla0..semilla0+n-1). Devuelve DataFrame de KPIs y lista de resultados."""
    res = [Linea(params, semilla=semilla0 + k, **kw).correr() for k in range(n)]
    cols = KPI + (["tardias"] if "tardias" in res[0] else [])
    return pd.DataFrame([{c: r[c] for c in cols} for r in res]), res


def ic95(x):
    x = np.asarray(x, dtype=float)
    if len(x) < 2:
        return float("nan")
    return float(stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x)))


def resumen(df):
    """Media +/- IC95 por columna."""
    return pd.DataFrame({"media": df.mean(), "ic95": df.apply(ic95)})


def modificar(params, cambios):
    """Copia de la tabla de estaciones con cambios {(estacion, columna): valor}. Ej.: modificar(p, {("Etiquetado", "recursos"): 2})"""
    q = params.copy()
    for (e, col), v in cambios.items():
        q[col] = q[col].astype(float)
        q.loc[q.estacion == e, col] = float(v)
    return q


def cargar_costos(ruta="datos/costos.csv"):
    return pd.read_csv(ruta)


def economia(l, res, costos, productos, c_wip=0.05, c_pen=1.0):
    """Resultado economico de una corrida (Linea ya ejecutada, res = l.correr()).
    ingreso   = margen de contribucion de las piezas BUENAS terminadas (precio - materiales)
    c_maquina = costo/hora de cada maquina propia x horas del horizonte
    c_mo      = operarios por maquina x costo/hora x horas
    c_wip     = WIP promedio x horas x costo de almacenar una unidad-hora
    c_pen     = piezas tardias (ciclo > plazo) x penalizacion"""
    horas = l.t_sim / 60
    pz = pd.DataFrame(l.piezas)
    buenas = pz[pz.t_sal.notna() & ~pz.defecto]
    margen = productos.set_index("producto")["margen_usd"]
    ingreso = float(buenas["producto"].map(margen).sum())
    c = costos.set_index("estacion").loc[l.orden]
    rec = l.p["recursos"].loc[l.orden]
    c_maq = float((c.costo_maquina_h * rec).sum() * horas)
    c_mo = float((c.operarios_por_maq * rec * c.costo_operario_h).sum() * horas)
    c_w = float(res["wip_prom"] * horas * c_wip)
    c_p = float(res.get("tardias", 0) * c_pen)
    total = c_maq + c_mo + c_w + c_p
    return {"buenas": len(buenas), "ingreso": ingreso, "c_maquina": c_maq, "c_mo": c_mo, "c_wip": c_w,
            "c_pen": c_p, "costo_total": total, "utilidad": ingreso - total,
            "costo_unitario": total / max(len(buenas), 1)}


def evaluar(params, productos, costos, n=10, semilla0=100, c_wip=0.05, c_pen=1.0, **kw):
    """n replicas con resultado economico. Devuelve DataFrame (una fila por replica)."""
    filas = []
    for k in range(n):
        l = Linea(params, productos, semilla=semilla0 + k, **kw)
        r = l.correr()
        filas.append({**{c: r[c] for c in KPI + (["tardias"] if "tardias" in r else [])},
                      "ingresadas": r["ingresadas"], **economia(l, r, costos, productos, c_wip, c_pen)})
    return pd.DataFrame(filas)
```

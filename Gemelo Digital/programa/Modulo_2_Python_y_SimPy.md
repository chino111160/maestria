# Módulo II — Programación de modelos de simulación con Python y SimPy

> **Fuente:** temario del módulo II del folleto (`curso.pdf`, pág. 6; `curso0.pdf`). Los 8 temas siguen el orden del folleto.
> Todo el código se ejecuta con los datos del caso guía (línea de embotellado); la salida mostrada es la salida **real**, regenerada por `build.py`.

**Objetivo del módulo:** dominar tres primitivas de SimPy — el **reloj** (`Environment`), el **proceso** (una función generadora con `yield`) y el **recurso limitado** (`Resource`) — y con ellas simular una estación industrial completa, comparando el resultado con la teoría.

**Duración sugerida:** semanas 3–5.

| Semana | Temas del folleto | Entregable |
|---|---|---|
| 3 | 1 Fundamentos de Python · 2 Entorno Google Colab · 3 Introducción a SimPy | Notebook de Colab con el entorno verificado y el primer proceso |
| 4 | 4 Modelamiento mediante código · 5 Gestión de recursos · 6 Llegadas y procesamiento | Secuencia de actividades con recurso limitado y llegadas aleatorias |
| 5 | 7 Registro y análisis de eventos · 8 Taller | Estación simulada, tabla de eventos y validación contra teoría |

---

## 1. Fundamentos de Python aplicados a la simulación industrial

### 1.1 Teoría

**Variables, tipos de datos y operadores.** Una variable guarda un valor con un tipo: `int` (número entero: recursos), `float` (decimal: minutos), `str` (texto: nombre de estación), `bool` (verdadero/falso: máquina activa). Operadores útiles en producción: `/` (división real), `//` (cociente entero: cuántas piezas caben en el turno), `%` (resto) y `**` (potencia).

**Estructuras condicionales** (`if / elif / else`): permiten clasificar (“¿la estación supera el takt?”) y reproducir reglas de decisión del proceso (“si la pieza es B, usa la ruta larga”).

**Estructuras repetitivas** (`for` y `while`): `for` recorre colecciones (las estaciones); `while` repite hasta que una condición cambie (mientras quede tiempo de turno). **Cuidado:** un `while` sin condición que cambie es un bucle infinito; en SimPy ese riesgo desaparece porque el avance lo controla el reloj de la simulación.

**Funciones.** Empaquetan un cálculo reutilizable (`capacidad(t, recursos, disponibilidad)`). Todo modelo serio es una colección de funciones pequeñas con nombre claro.

**Estructuras de datos aplicadas a operaciones industriales**
| Estructura | Úsala para | Ejemplo |
|---|---|---|
| `list` | secuencias ordenadas | tiempos por etapa |
| `tuple` | pares fijos | `("Lavado", 1.2)` |
| `dict` | búsquedas por nombre | `tiempos["Etiquetado"]` |
| comprensión de listas | transformar una lista en una línea | `[60/t for _, t in etapas]` |

### 1.2 Ejemplo ejecutado

**Código** (`modulo2/m2_1_python_industrial.py`)

```python
# Fundamentos de Python aplicados a operaciones industriales
# 1) Variables, tipos y operadores
estacion = "Etiquetado"          # str
t_proceso = 2.4                  # float (min)
recursos = 1                     # int
activa = True                    # bool
cap_h = 60 / t_proceso * recursos
print(f"{estacion}: {type(estacion).__name__}, {type(t_proceso).__name__}, {type(recursos).__name__}, {type(activa).__name__}")
print(f"Capacidad = 60/{t_proceso}*{recursos} = {cap_h} u/h | resto de 480 min entre ciclos: {480 % t_proceso:.1f} | 480//2.4 = {480 // t_proceso:.0f} unidades")

# 2) Estructuras de datos: lista de tuplas y diccionario
etapas = [("Lavado", 1.2), ("Llenado", 1.8), ("Tapado", 1.5), ("Etiquetado", 2.4), ("Empaque", 1.4)]
tiempos = dict(etapas)
print("\nDiccionario:", tiempos)

# 3) Estructuras condicionales
takt = 2.5
for nombre, t in etapas:
    if t > takt:
        estado = "CRITICA"
    elif t > 0.9 * takt:
        estado = "al limite"
    else:
        estado = "holgada"
    print(f"  {nombre:<11} t={t:<4} vs takt {takt}: {estado}")

# 4) Estructuras repetitivas: simular un turno en 'pasos' a mano
t, producidas = 0.0, 0
while t + t_proceso <= 480:
    t += t_proceso
    producidas += 1
print(f"\nwhile: en 480 min se producen {producidas} unidades (reloj final {t:.1f})")

# 5) Funciones y comprension de listas
def capacidad(t_min, recursos=1, disponibilidad=1.0):
    """unidades por hora"""
    return 60 / t_min * recursos * disponibilidad

caps = [round(capacidad(t), 1) for _, t in etapas]
print("Capacidades u/h:", caps, "| cuello:", etapas[caps.index(min(caps))][0])
print("Con A=0.94:", round(capacidad(2.4, disponibilidad=0.94), 2), "u/h")

# 6) Funciones aplicadas a una orden de produccion
def tiempo_orden(n, tiempos):
    return sum(tiempos) + (n - 1) * max(tiempos)

print(f"Tiempo de una orden de 120 u: {tiempo_orden(120, [t for _, t in etapas]):.1f} min")
```

**Salida real**

```text
Etiquetado: str, float, int, bool
Capacidad = 60/2.4*1 = 25.0 u/h | resto de 480 min entre ciclos: 0.0 | 480//2.4 = 200 unidades

Diccionario: {'Lavado': 1.2, 'Llenado': 1.8, 'Tapado': 1.5, 'Etiquetado': 2.4, 'Empaque': 1.4}
  Lavado      t=1.2  vs takt 2.5: holgada
  Llenado     t=1.8  vs takt 2.5: holgada
  Tapado      t=1.5  vs takt 2.5: holgada
  Etiquetado  t=2.4  vs takt 2.5: al limite
  Empaque     t=1.4  vs takt 2.5: holgada

while: en 480 min se producen 200 unidades (reloj final 480.0)
Capacidades u/h: [50.0, 33.3, 40.0, 25.0, 42.9] | cuello: Etiquetado
Con A=0.94: 23.5 u/h
Tiempo de una orden de 120 u: 293.9 min
```

**Cómo leer la salida**
- Los tipos se imprimen con `type(...)`; `480 // 2.4` da 200: el turno cabe exactamente 200 ciclos del cuello.
- Contra un takt de 2.5 min, Etiquetado (2.4) queda “al límite” (supera el 90 % del takt) y las demás estaciones “holgadas”.
- `capacidad(...)` devuelve 25.0 u/h y 23.5 u/h al aplicar $A=0.94$: la misma función sirve para cualquier estación y escenario.
- `tiempo_orden(120, ...)` reproduce los 293.9 min del módulo I.

---

## 2. Entorno de programación con Google Colab

### 2.1 Teoría

**Colab** es un cuaderno (*notebook*) de Python que se ejecuta en un servidor de Google desde el navegador: no instalas nada y puedes compartir el cuaderno como un documento.

**Estructura de un notebook.** Alterna **celdas de texto** (Markdown: título, explicación, supuestos) y **celdas de código**. Orden recomendado para un proyecto de simulación:
1. Título y objetivo.
2. Celda de instalación/importación (`!pip install simpy`, `import simpy, pandas as pd…`).
3. Celda de **parámetros** (todos los números del modelo en un solo lugar).
4. Celdas de definición del modelo (funciones/procesos).
5. Celdas de ejecución y de resultados (tablas y gráficos).

**Ejecución del código en el navegador.** `Shift+Enter` ejecuta la celda. Colab conserva las variables mientras la sesión está activa; si la sesión se reinicia, hay que volver a ejecutar desde la primera celda (por eso el orden importa). *Entorno de ejecución → Ejecutar todas* comprueba que el notebook funciona de principio a fin.

**Importación de bibliotecas.** Colab trae `numpy`, `pandas`, `scipy`, `matplotlib` y `plotly`. **SimPy y Streamlit no vienen**: se instalan con `!pip install simpy streamlit`. Los archivos CSV se suben con el panel de archivos o con `from google.colab import files`.

**Organización de notebooks.** Un notebook por tema, nombres con número (`M2_3_primer_proceso.ipynb`), la celda de parámetros arriba, y evitar celdas con efectos ocultos (mutar variables globales en celdas dispersas).

> En este documento los ejemplos se ejecutan como scripts (`python archivo.py`) para poder registrar su salida; cada script se pega tal cual en una celda de Colab (subiendo `gd.py` y `datos/` cuando se use esa biblioteca).

### 2.2 Ejemplo ejecutado: verificación del entorno

**Código** (`modulo2/m2_0_entorno.py`)

```python
# Verificacion del entorno (lo que se comprueba en la primera celda de un notebook de Colab)
import sys, platform
import numpy, pandas, scipy, simpy
print("Python  :", sys.version.split()[0], "|", platform.system())
for m in (simpy, numpy, pandas, scipy):
    print(f"{m.__name__:<7}:", m.__version__)
import simpy
env = simpy.Environment()
env.process((lambda e: (yield e.timeout(3)))(env))
env.run()
print("Prueba rapida de SimPy: el reloj avanzo hasta", env.now)
```

**Salida real**

```text
Python  : 3.12.10 | Windows
simpy  : 4.1.2
numpy  : 2.2.6
pandas : 2.2.3
scipy  : 1.13.1
Prueba rapida de SimPy: el reloj avanzo hasta 3
```

**Cómo leer la salida**
Esta es la “primera celda” de cualquier proyecto: confirma las versiones y que SimPy puede avanzar un reloj. Si falla una importación, el resto del notebook no tiene sentido.

---

## 3. Introducción a la simulación computacional con SimPy

### 3.1 Teoría

**Simulación de eventos discretos (DES).** El estado del sistema solo cambia en instantes concretos (*eventos*): llega una pieza, termina un proceso, falla una máquina. Entre eventos no pasa nada, así que el simulador **salta** de evento en evento en vez de avanzar paso a paso. Por eso simular una semana de planta tarda segundos.

**Conceptos de SimPy**
- `Environment`: el reloj y la lista de eventos futuros ordenada por tiempo (`env.now` es la hora actual).
- **Proceso**: una función *generadora* (usa `yield`) que describe el comportamiento de una entidad (una pieza, una máquina). Se registra con `env.process(f(env, ...))`.
- **Evento**: algo que ocurrirá. `env.timeout(t)` es el evento “pasan $t$ unidades de tiempo”; al hacer `yield env.timeout(2.4)` el proceso se suspende hasta ese instante.
- `env.run()` corre hasta agotar eventos; `env.run(until=T)` corta en el tiempo $T$.

**Cómo funciona el `yield`.** Cuando un proceso hace `yield evento`, SimPy lo “congela”, atiende los demás procesos y lo reanuda cuando el evento ocurre. Es una *corrutina*: por eso decenas de piezas pueden “esperar” simultáneamente sin hilos reales.

**Representación del avance del tiempo.** El reloj es un número (aquí, minutos). No tiene relación con el tiempo real de tu computador: simular 480 minutos no tarda 480 minutos.

**Ejecución y seguimiento de eventos.** `env.peek()` dice cuándo ocurrirá el siguiente evento; `env.step()` ejecuta exactamente uno. Son la herramienta de depuración: te dejan ver la simulación “en cámara lenta”.

### 3.2 Ejemplo ejecutado

**Código** (`modulo2/m2_2_simpy_basico.py`)

```python
# Introduccion a SimPy: entorno, proceso, evento (timeout), reloj y seguimiento de eventos
import simpy

def maquina(env, nombre, t_proceso, n):
    for i in range(1, n + 1):
        print(f"t={env.now:5.1f}  {nombre}: empieza pieza {i}")
        yield env.timeout(t_proceso)                    # <- el reloj salta t_proceso
        print(f"t={env.now:5.1f}  {nombre}: termina pieza {i}")

env = simpy.Environment()                               # reloj en 0
env.process(maquina(env, "Etiquetadora", 2.4, 3))       # registra el proceso en el entorno
env.run()                                               # corre hasta que no queden eventos
print(f"\nFin de la simulacion: reloj = {env.now:.1f} (3 piezas x 2.4 min)")

print("\n--- Avance paso a paso con env.step() ---")
env = simpy.Environment()
env.process(maquina(env, "Tapadora", 1.5, 2))
while True:
    try:
        sig = env.peek()                                # tiempo del proximo evento
        print(f"   [proximo evento en t={sig}]")
        env.step()
    except simpy.core.EmptySchedule:
        break

print("\n--- env.run(until=...) corta la simulacion en un instante ---")
env = simpy.Environment()
env.process(maquina(env, "Llenadora", 1.8, 10))
env.run(until=5)
print(f"Reloj tras run(until=5): {env.now}")
```

**Salida real**

```text
t=  0.0  Etiquetadora: empieza pieza 1
t=  2.4  Etiquetadora: termina pieza 1
t=  2.4  Etiquetadora: empieza pieza 2
t=  4.8  Etiquetadora: termina pieza 2
t=  4.8  Etiquetadora: empieza pieza 3
t=  7.2  Etiquetadora: termina pieza 3

Fin de la simulacion: reloj = 7.2 (3 piezas x 2.4 min)

--- Avance paso a paso con env.step() ---
   [proximo evento en t=0]
t=  0.0  Tapadora: empieza pieza 1
   [proximo evento en t=1.5]
t=  1.5  Tapadora: termina pieza 1
t=  1.5  Tapadora: empieza pieza 2
   [proximo evento en t=3.0]
t=  3.0  Tapadora: termina pieza 2
   [proximo evento en t=3.0]
   [proximo evento en t=inf]

--- env.run(until=...) corta la simulacion en un instante ---
t=  0.0  Llenadora: empieza pieza 1
t=  1.8  Llenadora: termina pieza 1
t=  1.8  Llenadora: empieza pieza 2
t=  3.6  Llenadora: termina pieza 2
t=  3.6  Llenadora: empieza pieza 3
Reloj tras run(until=5): 5
```

**Cómo leer la salida**
- Primer bloque: tres piezas de 2.4 min dan un reloj final de 7.2: la simulación no “espera”, solo suma.
- Segundo bloque: con `peek()` y `step()` se ve que los eventos ocurren en 0, 1.5 y 3.0 (el último `peek` devuelve `inf`: no quedan eventos).
- Tercer bloque: `run(until=5)` detiene la simulación en 5 min con la tercera pieza *a medio procesar*: el corte de un turno no espera a que termine lo que está en curso.

---

## 4. Modelamiento de procesos industriales mediante código

### 4.1 Teoría

**Representación de operaciones como procesos programados.** Cada *entidad* (una unidad de producto) es un proceso que recorre las operaciones. La operación se escribe como: *pedir recurso → esperar tiempo de proceso → liberar*. Sin recursos todavía (este tema), solo se representa el tiempo.

**Secuencia de actividades productivas.** Una lista de pares `(actividad, duración)` recorrida con un `for` describe cualquier proceso lineal sin repetir código.

**Definición de tiempos de procesamiento y de espera.** Se distinguen:
- `timeout(t_proceso)`: el recurso transforma la unidad.
- `timeout(t_transferencia)`: la unidad se mueve o espera (transporte, enfriamiento).

Una **bitácora** (lista de eventos `(t, entidad, evento)`) permite comprobar que el modelo hace lo que dibujaste en el diagrama de flujo.

### 4.2 Ejemplo ejecutado

**Código** (`modulo2/m2_3_proceso_secuencia.py`)

```python
# Modelamiento de operaciones como procesos programados: secuencia de actividades con espera
import simpy

ACT = [("Lavado", 1.2), ("Llenado", 1.8), ("Tapado", 1.5)]
ESPERA_TRANSFERENCIA = 0.3

def unidad(env, nombre, bitacora):
    t0 = env.now
    for act, t in ACT:
        bitacora.append((round(env.now, 2), nombre, f"inicia {act}"))
        yield env.timeout(t)
        bitacora.append((round(env.now, 2), nombre, f"termina {act}"))
        if act != ACT[-1][0]:
            yield env.timeout(ESPERA_TRANSFERENCIA)      # tiempo de espera/transferencia
    bitacora.append((round(env.now, 2), nombre, f"SALE (tiempo total {env.now - t0:.2f})"))

env = simpy.Environment()
bit = []
env.process(unidad(env, "U1", bit))
env.process(unidad(env, "U2", bit))                      # dos unidades en paralelo (sin recursos limitados aun)
env.run()
for fila in sorted(bit):
    print(f"t={fila[0]:5.2f}  {fila[1]}  {fila[2]}")
print(f"\nTiempo esperado por unidad = {sum(t for _, t in ACT)} + 2*{ESPERA_TRANSFERENCIA} = {sum(t for _, t in ACT) + 2*ESPERA_TRANSFERENCIA:.1f} min")
```

**Salida real**

```text
t= 0.00  U1  inicia Lavado
t= 0.00  U2  inicia Lavado
t= 1.20  U1  termina Lavado
t= 1.20  U2  termina Lavado
t= 1.50  U1  inicia Llenado
t= 1.50  U2  inicia Llenado
t= 3.30  U1  termina Llenado
t= 3.30  U2  termina Llenado
t= 3.60  U1  inicia Tapado
t= 3.60  U2  inicia Tapado
t= 5.10  U1  SALE (tiempo total 5.10)
t= 5.10  U1  termina Tapado
t= 5.10  U2  SALE (tiempo total 5.10)
t= 5.10  U2  termina Tapado

Tiempo esperado por unidad = 4.5 + 2*0.3 = 5.1 min
```

**Cómo leer la salida**
- Cada unidad tarda 5.1 min = 4.5 de proceso + 2×0.3 de transferencia: coincide con la fórmula, que es la primera **verificación** del modelo.
- U1 y U2 corren *a la vez* (los dos terminan en 5.1 min) porque aún no hay recursos limitados. En el tema siguiente esto cambia.

---

## 5. Gestión de recursos productivos

### 5.1 Teoría

**Representación de máquinas y estaciones de trabajo.** Una máquina se representa con `simpy.Resource(env, capacity=c)`: un recurso con $c$ “plazas”. Una estación con 2 máquinas iguales es un recurso de capacidad 2.

**Configuración de recursos limitados.** Si hay más entidades que plazas, las sobrantes forman una **cola** (por defecto FIFO: primero en llegar, primero en atenderse).

**Solicitud, utilización y liberación de recursos.** El patrón correcto es:

```python
with maquina.request() as req:   # SOLICITAR: queda en cola hasta que haya plaza
    yield req                    # se concede la plaza
    yield env.timeout(t)         # UTILIZAR
# al salir del bloque with, se LIBERA automáticamente
```
El `with` evita el error más típico: **olvidar liberar** el recurso (la máquina quedaría “ocupada para siempre” y la simulación se atascaría).

Atributos para inspeccionar: `res.capacity` (plazas), `res.count` (en uso), `res.queue` (solicitudes en espera).

Variantes que usarás después: `PriorityResource` (atiende por prioridad), `PreemptiveResource` (una solicitud urgente puede *desalojar* a la que se está procesando; lo usa el modelo de fallas del módulo IV) y `Store` (almacén/búfer de piezas).

### 5.2 Ejemplo ejecutado

**Código** (`modulo2/m2_4_recursos.py`)

```python
# Gestion de recursos productivos: solicitud, utilizacion y liberacion de un recurso limitado
import simpy

def pieza(env, nombre, maquina, t_proc, log):
    llega = env.now
    with maquina.request() as req:                       # SOLICITAR
        yield req                                        # espera en cola si esta ocupada
        espera = env.now - llega
        log.append((nombre, llega, env.now, espera))
        yield env.timeout(t_proc)                        # USAR
    # al salir del 'with' se LIBERA automaticamente

def llegadas(env, maquina, log, t_proc):
    for i in range(4):
        env.process(pieza(env, f"P{i+1}", maquina, t_proc, log))
        yield env.timeout(1.0)                           # llega una pieza por minuto

for cap in (1, 2):
    env = simpy.Environment()
    maq = simpy.Resource(env, capacity=cap)
    log = []
    env.process(llegadas(env, maq, log, t_proc=2.4))
    env.run()
    print(f"\nCapacidad del recurso = {cap}")
    for n, ll, ini, esp in log:
        print(f"  {n}: llega {ll:4.1f} | empieza {ini:4.1f} | espera {esp:4.1f} | termina {ini+2.4:4.1f}")
    print(f"  Espera media = {sum(l[3] for l in log)/len(log):.2f} min | fin = {env.now:.1f} min")

print("\nAtributos utiles del recurso en un instante:")
env = simpy.Environment(); maq = simpy.Resource(env, capacity=1)
for i in range(3):
    env.process(pieza(env, f"P{i}", maq, 5.0, []))
env.run(until=1)
print(f"  t=1: capacity={maq.capacity}, count (en uso)={maq.count}, en cola={len(maq.queue)}")
```

**Salida real**

```text

Capacidad del recurso = 1
  P1: llega  0.0 | empieza  0.0 | espera  0.0 | termina  2.4
  P2: llega  1.0 | empieza  2.4 | espera  1.4 | termina  4.8
  P3: llega  2.0 | empieza  4.8 | espera  2.8 | termina  7.2
  P4: llega  3.0 | empieza  7.2 | espera  4.2 | termina  9.6
  Espera media = 2.10 min | fin = 9.6 min

Capacidad del recurso = 2
  P1: llega  0.0 | empieza  0.0 | espera  0.0 | termina  2.4
  P2: llega  1.0 | empieza  1.0 | espera  0.0 | termina  3.4
  P3: llega  2.0 | empieza  2.4 | espera  0.4 | termina  4.8
  P4: llega  3.0 | empieza  3.4 | espera  0.4 | termina  5.8
  Espera media = 0.20 min | fin = 5.8 min

Atributos utiles del recurso en un instante:
  t=1: capacity=1, count (en uso)=1, en cola=2
```

**Cómo leer la salida**
- Una máquina (capacidad 1): las piezas llegan cada 1 min y se procesan cada 2.4; las esperas crecen 0, 1.4, 2.8, 4.2 → **espera media 2.10 min** y fin en 9.6.
- Con capacidad 2 la espera media baja a **0.20 min** y el fin a 5.8: el recurso es lo que genera la cola, no el tiempo de proceso.
- La última línea muestra el estado en $t=1$: 1 pieza en uso y 2 en cola.

---

## 6. Programación de llegadas y procesamiento de unidades

### 6.1 Teoría

**Simulación de llegada de productos u órdenes.** Se usa un proceso *generador* que espera un tiempo entre llegadas y crea una entidad con `env.process(...)`. Dos modelos de llegadas:
- **Deterministas:** una cada $a$ minutos (línea sincronizada).
- **Aleatorias (Poisson):** el tiempo entre llegadas es exponencial con media $1/\lambda$ — `random.expovariate(1/media)`. Es el modelo estándar cuando llegan pedidos de clientes independientes.

**Definición de cantidades y tiempos de procesamiento.** Cada orden puede traer una cantidad (`random.randint(5, 20)`) y cada unidad un tiempo aleatorio, por ejemplo normal (`random.gauss(media, desv)`) truncado para no obtener negativos.

**Registro de unidades atendidas y pendientes.** Al cortar la simulación en $T$ hay órdenes a medias. Distinguir **atendidas** (completas), **en proceso** y **pendientes** da la medida de si la estación alcanza.

**Reproducibilidad.** `random.seed(n)` fija la secuencia de números aleatorios: la misma semilla produce exactamente la misma corrida (indispensable para depurar y para comparar escenarios).

### 6.2 Ejemplo ejecutado

**Código** (`modulo2/m2_5_llegadas_ordenes.py`)

```python
# Llegada de ordenes, cantidades y tiempos de procesamiento; unidades atendidas y pendientes
import random, simpy

random.seed(5)
T_SIM, T_UNIDAD = 480, 0.55          # minutos; tiempo de proceso por unidad en la estacion
ordenes = []

def orden(env, k, estacion):
    qty = random.randint(5, 20)                          # cantidad de la orden
    reg = {"orden": k, "llega": env.now, "cantidad": qty, "hechas": 0, "fin": None}
    ordenes.append(reg)
    with estacion.request() as req:
        yield req
        for _ in range(qty):
            yield env.timeout(random.gauss(T_UNIDAD, 0.08))
            reg["hechas"] += 1
        reg["fin"] = env.now

def generador(env, estacion):
    k = 0
    while True:
        yield env.timeout(random.expovariate(1 / 6.0))   # una orden cada 6 min en promedio
        k += 1
        env.process(orden(env, k, estacion))

env = simpy.Environment()
est = simpy.Resource(env, capacity=1)
env.process(generador(env, est))
env.run(until=T_SIM)

pedidas = sum(o["cantidad"] for o in ordenes)
hechas = sum(o["hechas"] for o in ordenes)
completas = [o for o in ordenes if o["fin"] is not None]
print(f"Ordenes recibidas: {len(ordenes)} | completas: {len(completas)} | en proceso/pendientes: {len(ordenes)-len(completas)}")
print(f"Unidades pedidas: {pedidas} | atendidas: {hechas} | pendientes: {pedidas-hechas}")
print(f"Utilizacion aproximada = {hechas*T_UNIDAD/T_SIM:.1%}")
print("\nPrimeras 5 ordenes:")
for o in ordenes[:5]:
    print(f"  #{o['orden']}: llega {o['llega']:6.1f} | {o['cantidad']:2d} u | termina {o['fin'] and round(o['fin'],1)}")
```

**Salida real**

```text
Ordenes recibidas: 76 | completas: 59 | en proceso/pendientes: 17
Unidades pedidas: 976 | atendidas: 782 | pendientes: 194
Utilizacion aproximada = 89.6%

Primeras 5 ordenes:
  #1: llega    5.9 |  5 u | termina 8.6
  #2: llega   14.0 | 17 u | termina 23.6
  #3: llega   26.1 | 10 u | termina 31.6
  #4: llega   50.4 | 10 u | termina 55.9
  #5: llega   53.1 |  7 u | termina 60.0
```

**Cómo leer la salida**
- Llegan 76 órdenes con 976 unidades pedidas en 8 h; la estación completa 59 órdenes y deja 17 en proceso/pendientes: **194 unidades sin terminar**.
- La utilización aproximada es de 89.6 %: una estación cargada a ~90 % casi siempre acumula cola cuando las llegadas son aleatorias (se explica con la teoría del taller).
- La tabla de las primeras órdenes permite verificar a mano que cada orden termina `llega + espera + cantidad × tiempo`.

---

## 7. Registro y análisis de eventos de simulación

### 7.1 Teoría

**Captura de tiempos de inicio y finalización.** Cada entidad guarda `llega`, `inicio` (cuando obtuvo el recurso) y `fin`. De ahí salen todos los indicadores:

$$ \text{espera} = \text{inicio} - \text{llega}, \quad \text{proceso} = \text{fin} - \text{inicio}, \quad \text{tiempo en sistema} = \text{fin} - \text{llega} $$

**Registro de eventos y utilización de recursos.** Utilización $= \dfrac{\text{tiempo ocupado}}{\text{tiempo total}}$.

**Organización de resultados en tablas.** Cada evento es un diccionario → una lista de diccionarios se convierte en `pd.DataFrame` en una línea. Con él: `describe()` (media, desviación, mínimo, máximo), filtros (`df[df.espera > 5]`), `groupby` y exportación a CSV.

### 7.2 Ejemplo ejecutado

**Código** (`modulo2/m2_6_registro_eventos.py`)

```python
# Registro y analisis de eventos: tiempos de inicio/fin, uso del recurso y tablas de resultados
import random, simpy
import pandas as pd

random.seed(21)
eventos = []

def pieza(env, i, maq):
    t_llega = env.now
    with maq.request() as rq:
        yield rq
        t_ini = env.now
        yield env.timeout(max(0.5, random.gauss(2.0, 0.4)))
        eventos.append({"pieza": i, "llega": t_llega, "inicio": t_ini, "fin": env.now})

def fuente(env, maq):
    for i in range(1, 41):
        yield env.timeout(random.expovariate(1 / 2.4))
        env.process(pieza(env, i, maq))

env = simpy.Environment(); maq = simpy.Resource(env, capacity=1)
env.process(fuente(env, maq)); env.run()

df = pd.DataFrame(eventos)
df["espera"] = df.inicio - df.llega
df["proceso"] = df.fin - df.inicio
df["sistema"] = df.fin - df.llega
print(df.head(8).round(2).to_string(index=False))
print("\nResumen de resultados:")
print(df[["espera", "proceso", "sistema"]].describe().loc[["mean", "std", "min", "max"]].round(2).to_string())
util = df.proceso.sum() / df.fin.max()
print(f"\nUtilizacion del recurso = {df.proceso.sum():.1f} / {df.fin.max():.1f} = {util:.1%}")
print(f"Unidades que esperaron mas de 5 min: {(df.espera > 5).sum()} de {len(df)}")
df.round(3).to_csv("datos/eventos_estacion.csv", index=False)
print("Guardado datos/eventos_estacion.csv")
```

**Salida real**

```text
 pieza  llega  inicio   fin  espera  proceso  sistema
     1   0.43    0.43  2.13    0.00     1.70     1.70
     2   3.24    3.24  4.90    0.00     1.66     1.66
     3   3.83    4.90  7.07    1.07     2.17     3.24
     4   7.60    7.60  9.15    0.00     1.55     1.55
     5   9.29    9.29 11.67    0.00     2.39     2.39
     6   9.94   11.67 13.68    1.74     2.01     3.75
     7  12.05   13.68 15.71    1.63     2.03     3.67
     8  12.22   15.71 18.00    3.49     2.29     5.78

Resumen de resultados:
      espera  proceso  sistema
mean    1.60     1.98     3.58
std     1.66     0.38     1.67
min     0.00     1.19     1.43
max     5.21     2.69     7.57

Utilizacion del recurso = 79.2 / 111.7 = 70.9%
Unidades que esperaron mas de 5 min: 1 de 40
Guardado datos/eventos_estacion.csv
```

**Cómo leer la salida**
- Las 8 primeras filas muestran cómo una pieza que llega mientras la anterior se procesa espera (p. ej. pieza 8 esperó 3.49 min).
- Para 40 piezas: espera media 1.60 min, proceso medio 1.98 min, tiempo en el sistema 3.58 min; solo 1 pieza esperó más de 5 min.
- Utilización 70.9 %: la estación estuvo ocupada 79.2 de 111.7 min. Este es el patrón que repetirá el gemelo de línea del módulo III.

---

## 8. Taller práctico: primera simulación de una estación industrial

### 8.1 Qué pide el folleto
Programar una estación, configurar tiempos y recursos, ejecutar la simulación y analizar los resultados.

### 8.2 Teoría: cómo validar una estación contra una fórmula
Una estación con llegadas Poisson y tiempos de servicio con distribución cualquiera es una cola **M/G/1**. La fórmula de Pollaczek–Khinchine da la espera media en cola:

$$ W_q = \frac{\lambda\, E[S^2]}{2\,(1-\rho)}, \qquad \rho = \lambda\,E[S], \qquad E[S^2] = \sigma_S^2 + E[S]^2 $$

Si el modelo simulado es correcto, su espera media debe **coincidir con $W_q$ dentro del intervalo de confianza**. Una sola corrida no basta: se hacen **réplicas** con semillas distintas y se calcula el IC95 de la media: $\bar W \pm t_{0.975,\,n-1}\, s/\sqrt n$.

Estación elegida: **Llenado**, con $S\sim N(1.835,\,0.264)$ (parámetros estimados en el taller del módulo I) y llegadas cada 2.2 min en promedio.

### 8.3 Ejemplo ejecutado

**Código** (`modulo2/m2_7_taller_estacion.py`)

```python
# TALLER: primera simulacion de una estacion (Llenado) con tiempos y recursos del CSV y validacion
import random, simpy
import numpy as np
import pandas as pd
from scipy import stats

par = pd.read_csv("datos/parametros_estimados.csv").set_index("estacion").loc["Llenado"]
MEDIA, DESV = par.tiempo_medio_min, par.desv_min
IA = 2.2                                                   # una unidad cada 2.2 min en promedio

def simular(semilla, t_sim=4000):
    random.seed(semilla)
    env = simpy.Environment(); est = simpy.Resource(env, capacity=1)
    esperas, ocupado = [], [0.0]
    def unidad():
        t0 = env.now
        with est.request() as rq:
            yield rq
            esperas.append(env.now - t0)
            d = max(0.2, random.gauss(MEDIA, DESV)); ocupado[0] += d
            yield env.timeout(d)
    def fuente():
        while True:
            yield env.timeout(random.expovariate(1 / IA)); env.process(unidad())
    env.process(fuente()); env.run(until=t_sim)
    return np.mean(esperas), ocupado[0] / t_sim, len(esperas)

res = pd.DataFrame([simular(s) for s in range(30)], columns=["espera_media", "util", "atendidas"])
print(f"Estacion Llenado: tiempo ~ N({MEDIA:.3f}, {DESV:.3f}), llegadas Poisson (1 cada {IA} min)")
print(res.describe().loc[["mean", "std", "min", "max"]].round(3).to_string())

# Validacion con la formula de Pollaczek-Khinchine (cola M/G/1): Wq = lambda*E[S^2] / (2*(1-rho))
lam, ES, ES2 = 1 / IA, MEDIA, DESV**2 + MEDIA**2
rho = lam * ES
wq = lam * ES2 / (2 * (1 - rho))
ic = stats.t.ppf(.975, 29) * res.espera_media.std() / 30 ** .5
print(f"\nTeoria M/G/1: rho={rho:.3f}, Wq={wq:.3f} min")
print(f"Simulacion (30 replicas): Wq = {res.espera_media.mean():.3f} +/- {ic:.3f} min (IC95)")
print("Validacion:", "la teoria cae DENTRO del IC95" if abs(res.espera_media.mean() - wq) <= ic else "la teoria cae FUERA del IC95")
print(f"Utilizacion simulada {res.util.mean():.3f} vs teorica {rho:.3f}")
```

**Salida real**

```text
Estacion Llenado: tiempo ~ N(1.835, 0.264), llegadas Poisson (1 cada 2.2 min)
      espera_media   util  atendidas
mean         4.648  0.832    1811.40
std          0.680  0.016      36.25
min          3.285  0.802    1746.00
max          5.940  0.869    1902.00

Teoria M/G/1: rho=0.834, Wq=4.699 min
Simulacion (30 replicas): Wq = 4.648 +/- 0.254 min (IC95)
Validacion: la teoria cae DENTRO del IC95
Utilizacion simulada 0.832 vs teorica 0.834
```

**Cómo leer la salida**
- La teoría predice $\rho = 0.834$ y $W_q = 4.699$ min; la simulación de 30 réplicas da $4.648\pm0.254$ min: **la teoría cae dentro del IC95**, así que el modelo queda *verificado*.
- La utilización simulada (0.832) y la teórica (0.834) coinciden.
- Fíjate en lo que dice la tabla de réplicas: la espera media va de 3.29 a 5.94 min entre corridas con distintas semillas. Con una sola corrida podrías haber “concluido” cualquier cosa entre esos extremos.

---

## Ejercicios propuestos (sin resolver)

1. En `m2_4_recursos.py` cambia el tiempo de proceso a 1.0 min con capacidad 1: ¿sigue habiendo cola? (compara con $\rho$).
2. En `m2_5_llegadas_ordenes.py` cambia `capacity=1` a `2` y compara unidades pendientes.
3. En `m2_7_taller_estacion.py` cambia `IA` a 2.0 (ρ≈0.92). ¿Cómo cambia $W_q$ teórico y el ancho del IC95?
4. Escribe un proceso que registre la longitud de cola cada minuto y grafícala.

## Lista de comprobación del módulo
- [ ] Sé escribir un proceso con `yield env.timeout(...)` y correrlo con `env.run`.
- [ ] Uso `with recurso.request() as req: yield req` sin olvidar la liberación.
- [ ] Sé generar llegadas aleatorias y fijar la semilla.
- [ ] Convierto una lista de eventos en `DataFrame` y calculo espera y utilización.
- [ ] Valido mi estación contra una fórmula con IC95 de varias réplicas.

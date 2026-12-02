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

{{run:modulo2/m2_1_python_industrial.py}}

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

{{run:modulo2/m2_0_entorno.py}}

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

{{run:modulo2/m2_2_simpy_basico.py}}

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

{{run:modulo2/m2_3_proceso_secuencia.py}}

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

{{run:modulo2/m2_4_recursos.py}}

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

{{run:modulo2/m2_5_llegadas_ordenes.py}}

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

{{run:modulo2/m2_6_registro_eventos.py}}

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

{{run:modulo2/m2_7_taller_estacion.py}}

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

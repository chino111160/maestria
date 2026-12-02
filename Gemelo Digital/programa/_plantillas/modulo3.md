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

{{run:modulo3/m3_1_arquitectura.py}}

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

{{run:modulo3/m3_2_representacion_linea.py}}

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

{{run:modulo3/m3_3_estaciones_recursos_csv.py}}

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

{{run:modulo3/m3_4_tiempos_operacion.py}}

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

{{run:modulo3/m3_5_flujo_materiales.py}}

{{fig:figs/m3_wip.png}}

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

{{run:modulo3/m3_6_restricciones.py}}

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

{{run:modulo3/m3_7_parametros_csv.py}}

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

{{run:modulo3/m3_8_escenario_base.py}}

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

{{run:modulo3/m3_9_analisis_resultados.py}}

{{fig:figs/m3_resultados.png}}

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

{{run:modulo3/m3_10_taller_prototipo.py}}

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

{{code:gd.py}}

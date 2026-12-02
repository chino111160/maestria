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

{{run:modulo1/m1_1_flujo_ciclo.py}}

{{fig:figs/m1_flujo.png}}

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

{{run:modulo1/m1_2_estaciones_recursos.py}}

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

{{run:modulo1/m1_3_tiempos.py}}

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

{{run:modulo1/m1_4_capacidad.py}}

{{fig:figs/m1_capacidad.png}}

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

{{run:modulo1/m1_5_datos_hojas.py}}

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

{{run:modulo1/m1_6_limpieza.py}}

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

{{run:modulo1/m1_7_taller.py}}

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

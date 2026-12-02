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

{{run:modulo5/m5_1_takt_balanceo.py}}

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

{{run:modulo5/m5_2_verificacion_validacion.py}}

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

{{run:modulo5/m5_3_escenarios_base.py}}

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

{{run:modulo5/m5_4_demanda.py}}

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

{{run:modulo5/m5_5_tiempos_proceso.py}}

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

{{run:modulo5/m5_6_recursos_turnos.py}}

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

{{run:modulo5/m5_7_paradas_disponibilidad.py}}

{{fig:figs/m5_disponibilidad.png}}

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

{{run:modulo5/m5_8_experimentos.py}}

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

{{run:modulo5/m5_9_comparativo.py}}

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

{{run:modulo5/m5_10_comunicacion.py}}

{{fig:figs/m5_comparativo.png}}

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

{{run:modulo5/m5_11_taller.py}}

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

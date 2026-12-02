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

{{run:modulo4/m4_1_colas.py}}

{{fig:figs/m4_colas.png}}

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

{{run:modulo4/m4_2_recursos_compartidos.py}}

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

{{run:modulo4/m4_3_paradas.py}}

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

{{run:modulo4/m4_4_variabilidad.py}}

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

{{run:modulo4/m4_5_confiabilidad_tpm.py}}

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

{{run:modulo4/m4_6_cuellos_botella.py}}

{{fig:figs/m4_cuello.png}}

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

{{run:modulo4/m4_7_indicadores.py}}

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

{{run:modulo4/m4_8_validacion_ajuste.py}}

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

{{run:modulo4/m4_9_antes_despues_oee.py}}

{{fig:figs/m4_oee.png}}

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

{{run:modulo4/m4_10_taller_restricciones.py}}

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

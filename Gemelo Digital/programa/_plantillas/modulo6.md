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

{{run:modulo6/m6_1_modelo_economico.py}}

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

{{run:modulo6/m6_2_demanda_pronostico.py}}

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

{{run:modulo6/m6_3_escenarios_demanda.py}}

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

{{run:modulo6/m6_4_costos_operativos.py}}

{{fig:figs/m6_costo_unitario.png}}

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

{{run:modulo6/m6_5_evaluacion_economica.py}}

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

{{run:modulo6/m6_6_alternativas_produccion.py}}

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

{{run:modulo6/m6_7_optimizacion_fundamentos.py}}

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

{{run:modulo6/m6_8_scipy_modelos.py}}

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

{{run:modulo6/m6_9_integracion_opt_sim.py}}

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

{{run:modulo6/m6_10_sensibilidad.py}}

{{fig:figs/m6_tornado.png}}

**Cómo leer la salida**
- Utilidad base 483.6 USD/turno. Parámetros por efecto (rango entre −20 % y +20 %): **margen de los productos** (474 USD), **tiempo de Etiquetado** (235), **costo hora-máquina** (182), tiempo de Llenado (128), MTTR (87), mano de obra (80) y demanda (67).
- Estabilidad: “Etiquetado −15 % de tiempo” gana en 6 de las 9 combinaciones; con **demanda baja (×0.8)** gana el escenario *sin* inversión; la segunda etiquetadora **no gana en ninguna**. La decisión de modernizar es robusta mientras la demanda no baje; la de comprar una segunda etiquetadora no lo es.
- El precio de venta (margen) pesa más que cualquier mejora técnica: el análisis de sensibilidad **dirige qué dato vale la pena conocer mejor**.

---

## 11. Taller práctico: evaluación de un plan productivo

### 11.1 Qué pide el folleto
Formular un caso industrial, ejecutar el modelo de optimización, evaluar el plan mediante el gemelo digital y seleccionar y justificar una alternativa.

### 11.2 Ejemplo ejecutado

{{run:modulo6/m6_11_taller_plan.py}}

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

{{code:modulo6/app_streamlit.py}}

### 12.3 Prueba ejecutada de la aplicación

La app se prueba en modo *headless* (sin navegador): se carga, se cambian controles y se leen las métricas que muestra.

{{run:modulo6/m6_12_dashboard.py}}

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

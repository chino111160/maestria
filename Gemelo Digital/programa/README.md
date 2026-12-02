# Programa de estudio y desarrollo — Ingeniería de Gemelos Digitales

Fuente: folleto "Segunda campaña 29-nov" de Escuela Global (`../curso.pdf`, `../curso0.pdf`). Inicio de clases: **sáb 5-dic-2026**, sábados y domingos 19:00–21:00 (hora Ecuador), 4 meses, 450 h académicas, 6 módulos + proyecto integrador. Herramientas: Excel, Python, Pandas, SimPy, SciPy, Plotly, Streamlit, Google Colab.

> Este programa **no reemplaza las clases**: te deja llegar preparado, practicar con código que ya corre y conectar el curso con tu tesis (SynchroCity) y los módulos de la maestría.

## Cómo está organizado

- 16 semanas (5-dic-2026 → fines de marzo 2027). Cada semana: **2 h de clase en vivo ×2 (sáb/dom)** + **~6 h de estudio propio**: ver el ejemplo, modificarlo, resolver el ejercicio y anotar en tu bitácora.
- Los ejemplos están en [`ejemplos/`](ejemplos/), **probados** (Python 3.12, SimPy, Pandas 2.2.3, SciPy 1.13). Se ejecutan desde esa carpeta; los datos están en `ejemplos/datos/linea_botellas.csv` (línea de embotellado de 5 estaciones).
- Caso guía único para todo el curso: **línea de embotellado** (Lavado → Llenado → Tapado → Etiquetado → Empaque). Cada módulo la hace crecer, y así acabas con el proyecto integrador sin empezar de cero.

```powershell
cd "C:\Users\chino\Documents\maestria\Gemelo Digital"
python -m venv .venv          # ya creado; si no existe
.\.venv\Scripts\python -m pip install -r programa\ejemplos\requirements.txt
cd programa\ejemplos
..\..\.venv\Scripts\python m1_capacidad.py
```

> Nota de entorno: en este equipo Windows bloquea con "Control de aplicaciones" algunas versiones recientes de Pandas (3.x) y SciPy (1.15+). Por eso `requirements.txt` fija `pandas==2.2.3` y `scipy==1.13.1`. En Colab no hay problema.

## Calendario

| Semanas | Módulo | Entregable semanal clave | Ejemplo |
|---|---|---|---|
| 1–2 (5-dic → 14-dic) | **M1** Modelamiento básico de procesos y datos | Diagrama de flujo + tabla de parámetros + CSV limpio | `m1_capacidad.py` |
| 3–5 | **M2** Python y SimPy | Estación M/M/1 validada contra teoría | `m2_estacion_simpy.py` |
| 6–8 | **M3** Gemelo de una línea de producción | Prototipo del escenario base (5 estaciones leyendo CSV) | `m3_linea.py` |
| 9–10 | **M4** Colas, recursos, fallas, OEE | Informe de cuello de botella + OEE | `m4_fallas_oee.py` |
| 11–13 | **M5** Validación y escenarios | Tabla comparativa de ≥3 escenarios con réplicas | `m5_escenarios.py` |
| 14–16 | **M6** Demanda, costos y optimización | Plan óptimo (SciPy) verificado en el gemelo + dashboard | `m6_optimizacion.py`, `app_streamlit.py` |

Semana de colchón: si te atrasas, comprime M6 (el curso lo trata más ligero).

---

## M1 — Modelamiento básico de procesos y datos industriales

**Objetivo:** pasar de "una planta" a una tabla de parámetros que un simulador pueda leer.

**Teoría mínima**
- Tiempo de ciclo, takt time, setup/SMED, disponibilidad $A=\frac{MTBF}{MTBF+MTTR}$.
- Capacidad de una estación $=\frac{60}{t_{proc}}\cdot recursos$ u/h; capacidad efectiva $=cap\cdot A\cdot calidad$.
- El cuello de botella es la estación de menor capacidad efectiva (no de mayor tiempo nominal: puede cambiar al considerar fallas y turnos).

**Ejemplo práctico:** `m1_capacidad.py`. Resultado: el cuello es **Etiquetado** (22.4 u/h efectivas; nominal 25), es decir ~160 s/unidad. Fíjate que Llenado queda en 30.8 u/h: es el *segundo* cuello, el que aparecerá en cuanto mejores el primero.

**Ejercicios**
1. Dibuja el diagrama de flujo (diagrams.net o Mermaid) con tiempos por etapa.
2. Añade una sexta estación "Inspección" al CSV y recalcula el cuello.
3. Introduce un valor faltante y otro inconsistente (tiempo negativo); escribe `validar(df)` que los detecte antes de simular.

**Entregable:** `linea_botellas.csv` documentado (unidades en el encabezado, fuente de cada dato).

---

## M2 — Programación de simulación con Python y SimPy

**Objetivo:** dominar tres primitivas: `Environment` (reloj), proceso (generador con `yield`), `Resource` (recurso limitado).

**Teoría mínima**
- Simulación de eventos discretos (DES): el tiempo salta de evento en evento, no avanza a paso fijo.
- `with recurso.request() as r: yield r` = pedir → usar → liberar automáticamente.
- Semilla fija (`random.seed`) para reproducir; **réplicas** con semillas distintas para promediar.

**Ejemplo práctico:** `m2_estacion_simpy.py` simula una estación con llegadas Poisson (λ=0.5/min) y servicio exponencial (μ=0.65/min). Teoría M/M/1: $\rho=\lambda/\mu=0.77$ y $W_q=\rho/(\mu-\lambda)=5.13$ min. La simulación da ≈4.7 min con una corrida: acerca al valor teórico y varía con la semilla — es justamente por qué en M5 se hacen réplicas.

**Ejercicios**
1. Corre 30 semillas y calcula media e intervalo de confianza 95 % de la espera; ¿cae 5.13 dentro?
2. Sube μ a 0.55 (ρ≈0.91) y observa cómo la espera se dispara: el efecto no lineal de la utilización.
3. Cambia a `capacity=2` y compara con M/M/2.
4. Registra cada unidad en un `DataFrame` (llegada, inicio, fin) y calcula utilización = tiempo ocupado / tiempo total.

**Entregable:** notebook Colab con la estación, el registro de eventos en tabla y la comparación con la teoría.

---

## M3 — Gemelo digital de una línea de producción

**Objetivo:** arquitectura lógica (entradas → parámetros → modelo → resultados) y escenario base.

**Ejemplo práctico:** `m3_linea.py` construye las estaciones **a partir del CSV** (una `Resource` por fila, tiempo normal truncado con la desviación del dato), genera piezas y las pasa por la secuencia. Con demanda cada 2.0 min en un turno de 8 h: ~196 terminadas, ciclo medio ~50 min, WIP máximo ~44. El ciclo de 50 min con tiempos de proceso de ~8 min indica que el sistema *ya está saturado*: Etiquetado tarda 2.4 min por pieza y llegan piezas cada 2.0 min (ρ = 1.2 > 1), así que la cola crece sin límite durante el turno. Eso coincide con M1: capacidad ≈ 22–25 u/h × 8 h ≈ 180–200 piezas.

**Ejercicios**
1. Añade tiempo de *setup* al cambiar de producto (columna `setup_min` ya en el CSV).
2. Pasa de flow shop a **job shop**: dos productos con rutas distintas (A: Lavado→Llenado→Tapado→Empaque; B: todas).
3. Usa `simpy.Store(capacity=N)` como buffer entre estaciones con bloqueo, y mide cuántas veces se bloquea Llenado.

**Entregable:** prototipo con parámetros en CSV, escenario base ejecutado y gráfico de WIP en el tiempo.

---

## M4 — Modelamiento avanzado y análisis operativo

**Objetivo:** fallas reales, colas, indicadores y OEE.

**Teoría mínima:** $OEE=Disponibilidad\times Rendimiento\times Calidad$. Las fallas aleatorias se modelan con MTBF y MTTR; en SimPy, con `PreemptiveResource` (la falla "desaloja" a la pieza, que retoma después).

**Ejemplo práctico:** `m4_fallas_oee.py` (MTBF 120 min, MTTR 15 min, 30 días simulados): disponibilidad simulada 0.900 vs teórica 0.889 (con un solo día salía 0.80: **pocos eventos → alta variabilidad**, buena lección de horizonte de simulación). Calidad 0.971, rendimiento 0.855, OEE ≈ 0.75. Ojo con interpretar el rendimiento: aquí la máquina también espera piezas, así que baja por *falta de demanda*, no solo por lentitud.

**Ejercicios**
1. Separa "tiempo sin piezas" de "tiempo a velocidad reducida" para que el rendimiento sea honesto.
2. Mide longitud media de cola con un monitor (lista de `(t, len(res.queue))`) y grafícala con Matplotlib.
3. Simula "antes vs después" de mejorar MTTR de 15 a 8 min: ¿cuánto sube el OEE?

**Entregable:** informe de 1 página: cuello de botella, OEE por estación, mejora propuesta con números.

---

## M5 — Validación y simulación de escenarios

**Objetivo:** que tus conclusiones resistan una crítica: verificar ≠ validar, réplicas, comparación justa.

**Teoría mínima**
- **Verificación**: ¿el código hace lo que quise? (casos simples con respuesta conocida, como M/M/1 de M2).
- **Validación**: ¿el modelo se parece al sistema real? (comparar con datos reales de producción).
- Takt time $=\frac{tiempo\ disponible}{demanda}$; si ciclo > takt, la línea no cumple.
- Escenarios: cambia **una variable a la vez** y compara con el base usando las mismas semillas.

**Ejemplo práctico:** `m5_escenarios.py` corre 10 réplicas por escenario:

| Escenario | Terminadas/turno | Ciclo (min) | WIP máx |
|---|---|---|---|
| Base (pedido cada 2.0 min) | 193 | 47.8 | 49 |
| Demanda alta (1.6 min) | 197 | 86.8 | 107 |
| Alta + 2.º etiquetador | 256 | 41.8 | 50 |
| Alta + etiquetado −25 % tiempo | 252 | 43.9 | 54 |

Lectura: con más demanda la producción **no sube** (193→197) pero el ciclo se duplica y el WIP se dispara: capacidad saturada. Agregar un 2.º etiquetador o acelerar la etiquetadora destraba la línea (≈+30 % de producción); es el patrón clásico de "ataca el cuello".

**Ejercicios**
1. Añade intervalos de confianza por escenario (desv. estándar entre réplicas).
2. Barrido de demanda (1.2–3.0 min) y gráfica "producción vs demanda" para encontrar el punto de quiebre.
3. Escribe una validación: compara la producción simulada con una producción "real" inventada (o tus datos) y calcula el error %.

**Entregable:** tabla comparativa + 2 gráficos + recomendación redactada en 5 líneas.

---

## M6 — Demanda, costos y optimización + proyecto integrador

**Objetivo:** pasar de "qué pasa si" a "qué conviene" y presentarlo en un dashboard.

**Teoría mínima:** variables de decisión, función objetivo, restricciones; solución factible vs óptima; la optimización asume un modelo estático y la simulación revela lo que el modelo estático ignora (variabilidad, colas).

**Ejemplo práctico:** `m6_optimizacion.py` — mezcla de productos A/B/C con margen, minutos del cuello y demanda máxima, resuelta con `linprog`: plan óptimo A=0, B=58, C=150 → margen $1127/día usando todo el cuello (480 min); la sensibilidad de ±10 % de capacidad mueve el margen ≈ ±$100. Paso final del curso: **meter ese plan en el gemelo (M3/M5)** y ver si la simulación lo cumple. Normalmente no, por las colas; esa diferencia es el aprendizaje.

`app_streamlit.py` es un dashboard mínimo (slider de demanda, checkbox de 2.º etiquetador, métricas): `streamlit run app_streamlit.py` desde `ejemplos/`.

**Ejercicios**
1. Agrega costos: hora-máquina, mano de obra, WIP y penalización por pedido tardío; compara escenarios por **costo unitario**.
2. Cambia `linprog` por un `minimize` con costo de incumplir demanda.
3. Sensibilidad: tornado de qué parámetro mueve más el margen (demanda, tiempos, MTTR).

**Proyecto integrador (semanas 15–16):** gemelo de la línea con CSV de entrada, fallas, 3 escenarios, plan óptimo verificado y dashboard con 4 métricas. Informe de 3–5 páginas.

---

## Puente con la maestría y la tesis (SynchroCity)

El curso es de **manufactura**; SynchroCity es **tráfico urbano**. El esqueleto conceptual es el mismo y lo que aprendas se traslada:

| Curso | SynchroCity / maestría |
|---|---|
| Estación con `Resource` | Intersección / carril con fase de semáforo |
| Cola entre estaciones | Cola vehicular (SUMO) |
| Takt time vs ciclo | Flujo de llegada vs capacidad de saturación |
| MTBF/MTTR | Fallas de sensores/cámaras (calidad del dato en la fusión bayesiana) |
| Escenarios what-if con réplicas | Evaluación de algoritmos de control semafórico adaptativo contra tiempos fijos |
| Dashboard Streamlit | Visualización de la sombra digital |

Dos aclaraciones para no mezclar conceptos:
1. Lo que el curso llama "gemelo digital" (modelo de simulación alimentado con datos) es, en la terminología de tu protocolo, más cercano a una **sombra digital / modelo de simulación** — no hay control bidireccional hacia la planta. Úsalo con ese cuidado en los textos de la tesis.
2. SimPy es **DES** (eventos discretos, nivel macro). SUMO es **microscópico** de tráfico. Para SynchroCity, DES sirve para modelos agregados (p. ej. intersección como cola M/M/c) y como validación rápida de una idea antes de llevarla a SUMO.

Vínculos con módulos: **M2** (procesos estocásticos: Poisson, colas M/M/1 — el ejemplo de M2 del curso es el M/M/1 de tu materia), **M7** (identificación: estimar $\lambda,\mu$, MTBF desde datos), **M5** (grafos: la línea y la red vial son grafos; Floyd-Warshall/Ford-Fulkerson para flujo), **M8** (dashboard y datos industriales).

## Qué hacer esta semana (antes del 5-dic)

1. Crear cuenta en Colab y correr `m2_estacion_simpy.py` pegando el código en un notebook.
2. Repasar M/M/1 en `wiki/conceptos/` (o en tus notas de M2).
3. Modificar `linea_botellas.csv` con los datos de **un proceso que conozcas de verdad** (tu trabajo en potencia, o un caso del módulo de M8): es lo que vuelve el curso útil en lugar de genérico.
4. Verificar la agenda: sáb/dom 19:00–21:00 — revisa conflictos con sustentación de M7 (10-dic) y el proyecto final de M8.

## Criterios de logro

- [ ] Explico por qué el cuello de botella cambia al mejorar el primero.
- [ ] Mi M/M/1 simulado coincide con la teoría dentro del IC 95 %.
- [ ] Mi gemelo lee todos los parámetros de un CSV (cero números "quemados").
- [ ] Reporto OEE separando disponibilidad, rendimiento y calidad.
- [ ] Mis comparaciones usan réplicas y mismas semillas.
- [ ] Puedo explicar por qué el plan óptimo de SciPy no se cumple tal cual en la simulación.

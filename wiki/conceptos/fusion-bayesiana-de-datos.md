---
tipo: concepto
modulo: [M2, M5, M7, M8]
tags: [fusion-de-datos, bayes, inversa-de-varianza, filtro-de-kalman, incertidumbre, degradacion-controlada, tesis, oe3, synchrocity]
fecha_creacion: 2026-12-03
fecha_actualizacion: 2026-12-03
fuentes: 3
estado: activo
---

# Fusión bayesiana de datos

**Fusionar datos** es combinar varias mediciones imperfectas de una misma magnitud para obtener una estimación mejor que cualquiera de ellas por separado. La fusión es **bayesiana** cuando trata cada fuente como evidencia que actualiza una creencia previa, y entrega una **distribución**: un valor y su incertidumbre, no solo un número.

Es el núcleo del **OE3** de la tesis ([[protocolo]]): SynchroCity estima el flujo vehicular de cada intersección combinando cámaras con los históricos municipales, y lo extiende a las intersecciones sin cámara. Esta página reúne la teoría que el wiki tenía repartida entre M2, M7 y M5, y la aplica a la ecuación del protocolo.

## 1. La idea con dos fuentes gaussianas

Supón que la magnitud verdadera es q (por ejemplo, vehículos por hora en un acceso) y que dos fuentes la miden sin sesgo:

- un **histórico**: q_hist, con varianza σ²_hist;
- la **cámara**: q_vis, con varianza σ²_vis.

Por el teorema de Bayes ([[fundamentos-de-probabilidad]]), la creencia posterior es proporcional al producto de las dos densidades gaussianas. El producto de dos gaussianas es otra gaussiana, con:

- **media posterior**, que es la media ponderada por precisión:

  q̂ = (w_hist·q_hist + w_vis·q_vis) / (w_hist + w_vis), con wₖ = 1/σ²ₖ

- **varianza posterior**, que siempre es **menor** que la de cada fuente:

  σ̂² = 1 / (w_hist + w_vis)

La media ponderada es exactamente la **Ecuación 1 del protocolo**. La **varianza posterior no aparece en el protocolo**, y es la que hace falta para reportar la incertidumbre y para comprobar la «degradación controlada» (sección 4).

**Ejemplo numérico:**
- datos: el histórico dice 600 veh/h con σ = 120, y la cámara dice 700 veh/h con σ = 35;
- pesos: w_hist = 1/14 400 y w_vis = 1/1 225;
- resultado: **q̂ = 692 veh/h, con σ̂ = 33.6**.

El resultado queda muy cerca de la cámara, porque es mucho más precisa. Aun así, el histórico reduce un poco la incertidumbre: de 35 a 33.6.

## 2. La misma cuenta escrita como un filtro de Kalman

El protocolo describe la fusión como un ciclo de **predicción y actualización**: los históricos definen la distribución *a priori* y las lecturas de las cámaras son la evidencia que la corrige. Eso es una actualización de [[filtro-de-kalman]] con estado escalar:

- ganancia: K = σ²_hist / (σ²_hist + σ²_vis);
- actualización: q̂ = q_hist + K·(q_vis − q_hist);
- varianza: σ̂² = (1 − K)·σ²_hist.

Con los números del ejemplo, K = 0.92, q̂ = 692 y σ̂ = 33.6: lo mismo que la media ponderada. **La media ponderada por inversa de varianza es un solo paso de Kalman.** El filtro completo añade dos cosas:

1. **Memoria temporal.** Entre ventanas, el estado evoluciona según un modelo: un camino aleatorio, o el patrón histórico de esa franja horaria. La varianza crece en la predicción (Q) y se reduce con cada medición (R).
2. **Fuentes que llegan a ritmos distintos.** Cada medición se aplica cuando llega: la cámara cada minuto, el histórico cada 5 minutos. Una fuente ausente simplemente **no actualiza**, y la varianza crece sola.

Es la cadena que ya está documentada en el wiki: [[minimos-cuadrados-recursivos]] es un Kalman con parámetros constantes, y el proyecto final de M7 es un Kalman aumentado en línea con el motor del EPC. En los dos casos se comprobó la **consistencia** con el NIS: si el error de innovación al cuadrado, normalizado por su varianza, promedia 1, las varianzas declaradas son creíbles. **La misma prueba sirve para validar las σₖ de la tesis.**

## 3. Supuestos que la ecuación da por hechos

La fórmula solo es la posterior bayesiana correcta si se cumplen cuatro condiciones. Cada una es un punto que el OE3 tiene que justificar:

| Supuesto | Por qué puede fallar en SynchroCity | Qué hacer |
|---|---|---|
| **Fuentes sin sesgo** | Una cámara que pierde vehículos ocluidos cuenta de menos de forma sistemática; los históricos pueden ser de otro año o de otro tramo | Corregir el sesgo antes de fusionar (calibrarlo contra el aforo manual) o incluirlo en el modelo |
| **Errores independientes** | Si la calibración de la cámara y los históricos usan el mismo aforo, sus errores se correlacionan. El error compuesto del protocolo, √(5² + 15²) ≈ 15.8 %, también supone independencia | Estimar la covarianza en la calibración; con correlación, la fórmula cambia (*covariance intersection*) |
| **Misma magnitud y misma unidad** | Una capa de congestión por colores, como la de Google Maps, no mide veh/h. Por eso el protocolo v4 deja OpenStreetMap solo como topología y fusiona **visión con históricos** | Toda fuente nueva necesita un modelo de observación que la convierta en flujo, con su propia varianza |
| **Varianzas conocidas y estables** | σ_vis cambia de día a noche, con lluvia o con oclusión; σ_hist cambia según la franja horaria | Usar σₖ(t) por franja y por condición, como ya hace el protocolo para σ²_hist y σ²_est |

El clasificador de spam de M2 ([[proyecto-clasificador-spam-naive-bayes]]) hace la **misma suposición de independencia** entre palabras, y funciona bien aunque no se cumpla del todo. Pero ahí solo importa qué clase gana. En la tesis importa también la **varianza**, y la independencia mal supuesta la subestima.

## 4. Degradación controlada

Es la propiedad distintiva que declara el protocolo: si una fuente falla, **su peso pasa a cero y los demás se renormalizan**. Un peso cero equivale a una **varianza infinita** de esa fuente, no a una varianza nula.

- **Sin cámara:** q̂ = q_hist y σ̂² = σ²_hist. La estimación no se cae, pero la incertidumbre vuelve a la del histórico. En el ejemplo, sube de 33.6 a 120.
- **Lo que hay que medir:** el protocolo pide verificar el «incremento de varianza estimada al retirar sucesivamente cada fuente». Para eso, **la varianza posterior tiene que calcularse y guardarse**, no solo la media.
- **Con el filtro de Kalman** la degradación es gradual: tras perder la cámara, la varianza crece paso a paso según Q en vez de saltar de golpe, y la estimación sigue el patrón histórico.
- **La lectura de M5** ([[synchrocity-algoritmos-m5]]) la formaliza como [[teoria-de-percolacion]]: qué fracción de fuentes o nodos puede fallar antes de que la red deje de estimarse de forma útil.

## 5. Extensión a las intersecciones sin cámara (nivel 2)

En las 3 intersecciones sin cámara no hay q_vis. El protocolo las estima con **STGCN o DCRNN** sobre el grafo vial de 5 nodos, o con regresión, *kriging* espacio-temporal o ARIMA multivariado si los datos no alcanzan. Hay dos cosas que tener en cuenta:

- **STGCN y DCRNN no son bayesianos por sí mismos:** entregan un valor, no una varianza. Para mantener la coherencia del método, la varianza σ²_est hay que estimarla aparte: por franja horaria a partir de los residuos de la validación *leave-one-out*, con un conjunto de modelos o con *dropout* de Monte Carlo.
- **El *kriging* y los procesos gaussianos sobre el grafo sí son bayesianos:** dan media y varianza en cada nodo, y con 5 nodos pueden ser la opción más defendible. Es la alternativa que el propio protocolo prevé si el grafo resulta pequeño.

## 6. Validación

Lo que pide el protocolo y lo que esta página añade:

- **Métricas:** MAE, RMSE y MAPE frente al *ground-truth* de visión, con MAPE ≤ 15 % y validación *leave-one-out* entre los 2 nodos con cámara.
- **Jerarquía del *ground-truth*:** aforo manual, luego visión (CPE ≤ 5 %), luego STGCN (MAPE ≤ 15 %).
- **Calibración de la incertidumbre** (añadido): comprobar que el intervalo de ±2σ̂ contiene el valor de referencia cerca del 95 % de las veces, o que el NIS promedia 1. Un estimador con buen MAPE pero intervalos demasiado estrechos haría que la degradación controlada pareciera mejor de lo que es.
- **Qué cuenta como verdad:** la práctica de botnets de M5 ([[practica-deteccion-anomalias-botnets-m5]]) mostró cómo una referencia que mide otra cosa puede producir métricas engañosas. Antes de calcular el MAPE, el aforo y la visión deben cubrir el mismo acceso, carril, clase de vehículo y ventana de tiempo.

## 7. Antecedentes

- **En los 53 estudios del SLR no hay fusión bayesiana para control semafórico**: es el hueco que declara la tesis ([[oe1-sintesis-provisional-52-estudios]], [[slr-articulo-oe1]]).
- **Fuera del SLR sí existe para estimar el estado del tráfico** ([[marco-comparativo]]):
  - red bayesiana con V2X y Bluetooth (2019);
  - Kalman con vehículos flotantes en intersecciones semaforizadas (2019);
  - revisiones de fusión multifuente (2021 y 2022).

  Por eso la novedad no es la fusión en sí, sino **cámara propia + históricos municipales, dentro de una sombra digital que evalúa control**.
- **Referencias del protocolo** en `sombra digital/Referencias_PDF/`: R20 (STGCN, Yu 2018), R21 (DCRNN, Li 2018) y R19 (Google Traffic en Ecuador, García-Ramírez 2020).
- **Un antecedente intuitivo:** Zanella et al. (2014), en el piloto de Padova, infieren una congestión cruzando benceno, luz y humedad sin modelo probabilístico ([[zanella-2014-iot-smart-cities]]). Es la versión «a ojo» de lo que esta página formaliza.

## Conexión con la maestría

| Módulo | Pieza que aporta |
|---|---|
| M2 | Teorema de Bayes, gaussianas, independencia ([[fundamentos-de-probabilidad]], [[tarea-1-procesos-estocasticos]]) |
| M4 | Métricas de error y validación sobre datos no vistos ([[evaluacion-y-despliegue-modelos]]) |
| M5 | El grafo vial, la percolación y la degradación controlada ([[synchrocity-algoritmos-m5]]) |
| M7 | Filtro de Kalman, RLS, NIS y blancura de la innovación ([[filtro-de-kalman]], [[minimos-cuadrados-recursivos]], [[observadores-de-estado]]) |
| M8 | La calidad del dato en origen (códigos de estado OPC UA, marcas de tiempo, latencia): una fuente con dato «Uncertain» debería entrar con más varianza ([[m8-aplicada-a-synchrocity-opcua]]) |

## Pendiente para el OE3

1. Añadir al protocolo o al capítulo la **ecuación de la varianza posterior** σ̂² = 1/Σwₖ y reportarla en cada nodo y ventana.
2. Decidir entre la fusión estática (Ecuación 1 en cada ventana) y un **filtro de Kalman** con memoria temporal. El segundo encaja mejor con el «ciclo de predicción y actualización» que describe el protocolo.
3. Estimar σ_vis, σ_hist y σ_est **por franja horaria**, y su posible correlación, en el periodo de calibración.
4. Definir cómo obtener la varianza de STGCN/DCRNN, o justificar el *kriging* o un proceso gaussiano en su lugar.

## Fuentes

- Protocolo vigente: `sombra digital/Final/corregido_4_vigente/MCIE_Efrain_Alvarado_Final_4_corregido.pdf`, sección 4.3 (Fase 3, Ecuación 1, niveles 1 y 2, jerarquía del *ground-truth*).
- `M7_Modelado e identificacion/05_Kalman_Filter.pdf`, a través de [[filtro-de-kalman]].
- `M2_Procesos Estocasticos/e-mails/01_Intro.pdf`, a través de [[fundamentos-de-probabilidad]].

## Ver también

[[protocolo]], [[estado-del-arte]], [[marco-comparativo]], [[filtro-de-kalman]], [[minimos-cuadrados-recursivos]], [[teoria-de-percolacion]], [[synchrocity-algoritmos-m5]]

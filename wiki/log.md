# Bitácora

Registro cronológico append-only. Cada entrada empieza con `## [YYYY-MM-DD] tipo | Título` (tipo ∈ `ingest | query | lint | sintesis`). Grepeable: `grep "^## \[" wiki/log.md`.

## [2026-09-16] sintesis | Bootstrap del segundo cerebro

Se crea el esquema (`CLAUDE.md`) y el esqueleto de `wiki/` siguiendo el patrón LLM Wiki de Karpathy. Decisiones tomadas con el usuario:

- Wiki centralizado en `wiki/` (no descentralizado por módulo), para permitir síntesis transversal.
- Alcance inicial: los 8 módulos + tesis + Varios, ingesta progresiva priorizando lo más activo.
- Flujo de ingesta: una fuente a la vez, con discusión antes de escribir páginas.
- Función extra: además de wiki de referencia, también acompañante de estudio activo (`estudio/`) y hub reforzado para la tesis (`tesis/`).

Aún no se ha ingerido ninguna fuente cruda — todas las páginas de módulo y tesis son stubs con enlace a la carpeta cruda correspondiente, a la espera de la primera sesión de ingesta.

## [2026-09-16] ingest | M7 — 01_Intro.pdf (System Identification, Introduction)

Primera fuente ingerida del wiki. Deck de 55 slides (Luis Ismael Minchala Ávila) cubriendo: proceso de identificación de sistemas (4 pasos), formulación LS, identificación gráfica de sistemas FOPDT (Ziegler-Nichols/Miller/Analítico) con el ejemplo guía de una válvula de control proporcional, calidad del modelo y diseño experimental, y la familia completa de modelos lineales de series temporales (AR/MA/ARMA/ARX/ARMAX/OE/Box-Jenkins).

Páginas creadas: [[identificacion-de-sistemas]], [[metodo-minimos-cuadrados]], [[identificacion-grafica]], [[modelos-lineales-de-series-temporales]], [[calidad-del-modelo-y-diseno-experimental]], [[procesos-estocasticos-y-ruido-blanco]], [[luis-ismael-minchala]]. Actualizado: [modulos/m7-modelado-identificacion.md](modulos/m7-modelado-identificacion.md), [index.md](index.md).

Hallazgo relevante: el ejemplo guía de identificación gráfica (válvula de control proporcional, `valveProp.txt`) ya está resuelto en el vault dos veces — `M7_Modelado e identificacion/Practicas/valve_id_matlab/` (con informe, presentación y resumen ejecutivo) y `valve_id_julia/` — quedan como próxima fuente candidata a ingerir. También aparece `choi2/choi3 simulaciones/` con mínimos cuadrados recursivos y estimación AR vía Yule-Walker, que corresponde a contenido de clases 02–04 aún no ingeridas.

Nota técnica de flujo: `01_Intro.pdf` es un deck LaTeX Beamer con overlays (156 páginas PDF para 55 slides reales). Se extrajo texto con `pdftotext -layout` y se dedupitó por número de slide (regex `N / 55` en el pie de página, quedándose con la última — más completa — repetición de cada slide) antes de leer el contenido. Vale la pena repetir este mismo enfoque para el resto de los PDFs de clase con overlays en vez de usar Read con imágenes (mucho más barato en tokens).

## [2026-09-16] ingest | M7 — 02_LTI_systems.pdf (Time-Invariant Linear Systems)

Segunda fuente ingerida. Deck de 115 slides (237 páginas PDF con overlays, mismo tratamiento de deduplicación). Cubre la base de señales y sistemas LTI discretos (secuencias, convolución, ecuaciones en diferencias), respuesta en frecuencia y transformada de Fourier de tiempo discreto (con una nota explícita de la clase que conecta la validación de respuestas en frecuencia con la validación de modelos de identificación — `freqz` vs. `ar`/`n4sid`/`compare`), autocorrelación y periodograma de procesos estacionarios, y la formalización π/ψ-weights de la familia AR/MA/ARMA (con la que se extendió [[modelos-lineales-de-series-temporales]] en vez de duplicarla). Incluye un homework "Assignment no. 1" de 9 ejercicios, registrado en [estudio/pendientes.md](estudio/pendientes.md) sin fecha de entrega confirmada.

Páginas creadas: [[sistemas-lti-discretos]], [[respuesta-en-frecuencia-y-transformada-fourier]], [[autocorrelacion-y-espectro-de-procesos-estacionarios]]. Páginas extendidas: [[modelos-lineales-de-series-temporales]]. Actualizado: [modulos/m7-modelado-identificacion.md](modulos/m7-modelado-identificacion.md), [index.md](index.md), [estudio/pendientes.md](estudio/pendientes.md).

## [2026-09-16] ingest | M7 — Proyecto de identificación de válvula de control (valve_id_matlab + valve_id_julia)

Tercera fuente ingerida: el proyecto ya resuelto que el usuario había anotado en la sesión anterior, sobre el ejemplo guía de [[identificacion-grafica]]. Se leyeron los READMEs de ambas implementaciones (MATLAB/Octave y Julia) — no fue necesario abrir el informe .docx ni el código fuente porque los READMEs ya documentan datos, metodología y resultados numéricos completos. Ambas implementaciones dan resultados casi idénticos (validación cruzada). Miller gana en ajuste (FIT 56.6%/72.2%) sobre Analítico y Ziegler-Nichols; el sistema real resultó no lineal (satura), con histéresis, y limitado en velocidad (slew rate) más que en constante de tiempo — por eso ZN sobreestima τ. La sintonía PID final (IMC-PID, λ=2.66) supera claramente a ZN y Cohen-Coon en sobreimpulso e IAE.

Páginas creadas: [[proyecto-identificacion-valvula-control]] (entidad tipo proyecto, con todos los resultados numéricos), [[sintonia-pid]] (concepto nuevo: reglas IMC/ZN/Cohen-Coon, anti-windup, derivative kick). Página actualizada: [[identificacion-grafica]] (se reemplazó el placeholder "pendiente de ingerir" por los resultados reales). Actualizado: [modulos/m7-modelado-identificacion.md](modulos/m7-modelado-identificacion.md), [index.md](index.md).

Con esto, M7 lleva 3/8 fuentes y ya tiene una síntesis completa del ciclo identificación→modelo→control aplicado a un caso real — buen candidato para citar en [tesis/estado-del-arte.md](tesis/estado-del-arte.md) cuando se discuta la parte de control del gemelo digital de tráfico.

## [2026-09-16] ingest | M7 — 03_parametricModeling.pdf + choi3 simulaciones/

Cuarta y quinta fuente. Deck de 56 slides (150 páginas PDF, mismo tratamiento de deduplicación): ecuaciones de Yule-Walker, arquitectura general de modelado paramétrico, LS aplicado a ARX (formulación completa, interpretación geométrica, LS ponderado — se extendió [[metodo-minimos-cuadrados]] en vez de duplicar), mínimos cuadrados recursivos (RLS, con RELS/RAML para ruido coloreado), y señales de excitación PRBS. Incluye Activity no. 1, Activity no. 2 y Assignment no. 2 (registrados en [estudio/pendientes.md](estudio/pendientes.md)).

Se cruzó cada script de `choi3 simulaciones/` contra el deck: `yuleWalker_fo.m`/`yuleWalker_so.m` resuelven el método de Yule-Walker (aunque sobre datos sintéticos, no sobre el `ar.txt` que pide la Activity no. 1 — queda parcialmente pendiente), `idEx.m` resuelve completa la Activity no. 2, `minimos_recursivos.m` es una implementación RLS autocontenida y correcta (con PRBS de 255 muestras excitando 3 plantas ARX conocidas), y `ler.m` tiene un bug menor (referencia un archivo `data2.txt` inexistente). También se encontraron dos adelantos de clases futuras dentro de la misma carpeta: `rlc_diffEq.m` (espacio de estados, corresponde a `04_StateSpace.pdf` aún no ingerida) y `lsr_motor_simulink.slx` (no revisado, requiere Simulink).

Corrección: en el log anterior se había asumido que `choi2 simulaciones/` y `choi3/` (la carpeta, distinta de `choi3 simulaciones/`) correspondían a mínimos cuadrados recursivos — al revisar sus archivos (`movavg_v1.m`, `periodogram_ex1.m`, `fourieraudio.m`) corresponden en realidad a práctica de `02_LTI_systems.pdf` (Fourier/periodograma/media móvil). Corregido en [modulos/m7-modelado-identificacion.md](modulos/m7-modelado-identificacion.md).

Páginas creadas: [[ecuaciones-yule-walker]], [[minimos-cuadrados-recursivos]], [[senales-de-excitacion-para-identificacion]]. Páginas extendidas: [[metodo-minimos-cuadrados]] (formulación ARX, geométrica, ponderada, ejemplo resistencia), [[calidad-del-modelo-y-diseno-experimental]] (confirmación Monte Carlo de la ley 1/N). Actualizado: [modulos/m7-modelado-identificacion.md](modulos/m7-modelado-identificacion.md), [index.md](index.md), [estudio/pendientes.md](estudio/pendientes.md).

M7 queda en 5/8 fuentes.

## [2026-09-16] ingest | M7 — cierre completo (04_StateSpace, 05_Kalman_Filter, 06_Observers, 07_ModelValidation, choi2 simulaciones)

Sesión autónoma (usuario ausente, pidió continuar sin pausas con "absolutamente todo" de M6/M7/M8). Se terminó M7 con las 4 clases restantes más la práctica de DSP pendiente:

- **04_StateSpace.pdf** (43 slides): espacio de estados, formas canónicas, controlabilidad/observabilidad. Confirmó que `choi3 simulaciones/rlc_diffEq.m` es directamente el código de ejemplo de esta clase (con parámetros de circuito propios) — se corrigió la nota anterior que lo marcaba como "adelanto sin fuente".
- **05_Kalman_Filter.pdf** (29 slides): KF completo, con la derivación formal de que RLS (clase 3) es un caso particular del KF. La clase referencia archivos de ejemplo (`battmodel.m`, `ekf.m`) que no están en el vault — registrado como gap en pendientes.
- **06_Observers.pdf** (26 slides): observador de orden completo, Ackermann, caso de péndulo invertido con el hallazgo de que la observabilidad depende de qué variables se miden, no solo de cuántas.
- **07_ModelValidation.pdf** (22 slides): FIT%, validación cruzada, análisis de residuos — cierra el ciclo completo de identificación. Su tarea final reutiliza `valve.txt`, encadenándose con el ítem abierto del Assignment no. 2 de la clase 3.
- **choi2 simulaciones/**: se confirmó que es práctica de `02_LTI_systems.pdf` (convolución, media móvil, periodograma, audio), no de mínimos cuadrados recursivos como se había anotado antes por error.

Páginas creadas: [[espacio-de-estados]], [[controlabilidad-y-observabilidad]], [[filtro-de-kalman]], [[observadores-de-estado]], [[validacion-de-modelos]], [[practica-choi2-lti-dsp]]. Actualizado: [modulos/m7-modelado-identificacion.md](modulos/m7-modelado-identificacion.md) (10/10 fuentes, módulo completo), [index.md](index.md), [estudio/pendientes.md](estudio/pendientes.md) (4 ítems nuevos: Activity No.1 espacio de estados, Class activity observadores, tarea de validación, gap de archivos EKF faltantes).

**M7 queda completo**: las 7 clases teóricas más todos los proyectos aplicados encontrados en el vault (válvula, Yule-Walker/RLS, DSP) están ingeridos. Sigue M6 y M8.

## [2026-09-16] ingest | M6 — sílabo, Capítulo 1, serie de ejemplos Altium, Práctica 1

Sesión autónoma, continuación. M6 pasa de stub (0 fuentes) a completo: sílabo oficial (profesor Juan Diego Belesaca, 5 unidades, evaluación 20/30/20/30), `Capitulo1.pdf` (flujo esquemático→hardware→software, PCB THT/SMT, Altium, comparación ESP32/AVR/ARM), la serie propia de 8 ejemplos progresivos de Altium (`ejemplos/`, con diseño de capstone STM32F103 ya completamente especificado numéricamente), y la Práctica 1 real de clase (fuente dual 7805/7812).

Se detectó y documentó que `README6.md` y `README8.md` (untracked) **no son contenido nuevo**: `README6.md` es una copia accidental del índice raíz pegada en la carpeta del ejemplo 06; `README8.md` es el mismo contenido de `08-placa-entrenamiento-integradora/README.md` pero reformateado (posible exportación accidental). Quedó anotado como candidato de limpieza en [modulos/m6-diseno-electronico-sistemas-embebidos.md](modulos/m6-diseno-electronico-sistemas-embebidos.md).

Hallazgo relevante para la tesis: `espol tesis.pdf` (no leída en profundidad, 180 páginas) es una tesis de ESPOL 2023 sobre control PID + retroalimentación de estados + lógica difusa en plantas de temperatura/motor DC con microcontroladores — combina exactamente M6+M7 y es candidata fuerte para una ingesta dedicada futura.

Páginas creadas: [[juan-diego-belesaca]], [[flujo-de-diseno-electronico]], [[sistemas-embebidos-soc-esp]], [[proyecto-serie-ejemplos-altium]], [[practica-1-fuente-dual-7805-7812]]. Actualizado: [modulos/m6-diseno-electronico-sistemas-embebidos.md](modulos/m6-diseno-electronico-sistemas-embebidos.md), [index.md](index.md).

**M6 queda completo** (8 fuentes). Sigue M8; el usuario además pidió, para después, integrar M1–M5.

## [2026-09-16] ingest | M8 — Clase 1, Clase 2, registro de instalación OT-Lab

Sesión autónoma, continuación. M8 pasa de stub a completo: `Clase 1 - Redes industriales e Industria 4.0.pdf` (56 slides: fundamentos de red industrial, controladores, SCADA/DCS, modelos de conexión, Industria 4.0, casos reales de DataLights en Cuenca), `Clase 2 - Piramide CIM y redes de control vs datos.pdf` (74 slides: modelo de madurez de 4 etapas con el banco de control como hilo conductor, pirámide CIM vs. modelo Purdue con su actualización 2026/NAMUR NOA, redes de control vs. datos), y el registro real de instalación del entorno OT-Lab del usuario (Docker+WSL2+Ubuntu, con 2 problemas reales encontrados y resueltos).

Ambas clases usan el mismo banco de control físico (Controllino Mega + ESP32 PLC 14 + HMI Stone) como ejemplo recurrente en cada nivel/etapa — se documentó como entidad propia [[banco-de-control-ot-lab]] en vez de repetirlo en cada concepto.

Páginas creadas: [[pablo-barbecho]], [[banco-de-control-ot-lab]], [[entorno-ot-lab-docker]], [[redes-industriales-fundamentos]], [[industria-4-0]], [[piramide-cim-y-modelo-purdue]], [[redes-de-control-vs-redes-de-datos]]. Actualizado: [modulos/m8-informatica-industrial.md](modulos/m8-informatica-industrial.md), [index.md](index.md), [estudio/pendientes.md](estudio/pendientes.md) (Prueba U1 + Informe L1, cierre de Unidad 1).

**M8 queda completo.** Con esto, M6, M7 y M8 (todo lo pedido en esta sesión autónoma) están ingeridos.

## [2026-09-16] ingest | M1 — 5 clases, evaluaciones y proyecto final completos

Continuación autónoma (el usuario pidió, mientras estaba fuera, seguir con M1-M5 y luego también `tesis/`). M1 pasa de stub a completo: las 5 clases (fundamentos, redacción/LaTeX, planteamiento del problema/hipótesis, enfoques/estadística, PRISMA), ambas evaluaciones resueltas, el Trabajo 3 (máxima verosimilitud) y — el hallazgo más relevante de la sesión — el **Trabajo Final**: una revisión sistemática PRISMA de 28 papers IEEE reales (2020-2026) sobre DSP+comunicaciones para IoT en Smart Cities, con un plan de despliegue en Cuenca en 3 fases (la primera literalmente sobre el "Corredor del Tranvía"). Se cruzó explícitamente contra [tesis/estado-del-arte.md](tesis/estado-del-arte.md) como precursor directo.

Nota técnica: para C1-C5 (decks grandes de 85-277 páginas) se usó una variante del dedup de M7/M8: en vez de footer `N/Total` (ausente aquí), se agrupan páginas consecutivas por sus primeras 3 líneas de texto (mismo encabezado/título) y se conserva solo la última de cada grupo — recorta ~30-55% de páginas redundantes por overlays.

Dado el volumen de C1-C5 (cientos de páginas de slides mayormente introductorias/definicionales), se priorizó profundidad en el trabajo propio del usuario (evaluaciones, T3, TF) sobre transcripción exhaustiva de cada slide de teoría básica — criterio de "suficientemente bueno" del propio Karpathy pattern, documentado aquí para que quede explícito el trade-off.

Páginas creadas: [[latex-para-documentos-cientificos]], [[redaccion-y-comunicacion-cientifica]], [[planteamiento-del-problema-e-hipotesis]], [[enfoques-de-investigacion-y-recoleccion-de-datos]], [[muestreo-y-tamano-de-muestra]], [[estadistica-descriptiva-e-inferencial]], [[metodo-de-maxima-verosimilitud]], [[revision-sistematica-prisma]], [[santiago-gonzalez]], [[evaluaciones-si-eval1-eval2]], [[proyecto-final-iot-ciudades-inteligentes]]. Actualizado: [modulos/m1-sistemas-investigacion.md](modulos/m1-sistemas-investigacion.md), [index.md](index.md), [tesis/estado-del-arte.md](tesis/estado-del-arte.md).

**M1 queda completo.** Sigue M2.

## [2026-09-16] ingest | M2 — probabilidad, estadística y dos proyectos aplicados

Continuación autónoma. M2 pasa a completo: `01_Intro.pdf` y `02_DesDist.pdf` (mismo profesor que M7, decks extensos de 1500-1800 páginas por overlays — se usó la técnica de "primera línea única por página" para extraer un índice de ~200-237 temas sin necesidad de leer cada slide, dado que es contenido introductorio de probabilidad/estadística estándar bien conocido), el proyecto de identificación de vocales (MFCC+LDA, 90.9% accuracy sobre solo 53 muestras) y el detector de spam Naive Bayes (versión individual sin resultados + versión grupal completa con 98.89% accuracy sobre 5171 correos, con derivación matemática completa del MAP rule y Naive Bayes multinomial con suavizado de Laplace).

Se evitó deliberadamente recorrer `e-mails/Jupiter_proyectos/` (entorno vendorizado pesado, por instrucción de CLAUDE.md) más allá de listar su contenido de primer nivel.

Páginas creadas: [[fundamentos-de-probabilidad]], [[estadistica-descriptiva-y-momentos]], [[proyecto-identificacion-vocal]], [[proyecto-clasificador-spam-naive-bayes]]. Actualizado: [modulos/m2-procesos-estocasticos.md](modulos/m2-procesos-estocasticos.md), [index.md](index.md).

**M2 queda completo.** Sigue M3.

## [2026-09-16] ingest | M3 — curso completo de optimización matemática

Continuación autónoma. M3 pasa a completo: los 7 capítulos del curso de Optimización Matemática (Santiago Torres, PhD) — fundamentos/historia (Cap1-2), programación entera y modelado lógico vía un cuaderno de estudio interactivo ya elaborado con excelente calidad (Cap5, con Branch & Bound completo sobre California Mfg.), programación lineal con simplex/dualidad/sensibilidad (Cap4, Wyndor Glass Co.), no lineal/convexa con KKT (Cap6-7), y metaheurísticas (Cap8, con un ejemplo numérico completo de PSO). Cierra con el proyecto comparativo de 5 metaheurísticas (DE, BBO, PBIL, ACO, PSO) sobre el mismo TSP de 7 ciudades y un problema de optimización continua — resultado notable: los 4 algoritmos grupales lograron 100% de éxito en 30 corridas independientes sobre ambos problemas.

Nota técnica: para los pptx (no Beamer/PDF) se usó `python-pptx` para extraer texto de cada slide directamente — más simple y confiable que la deduplicación de overlays usada para los PDFs de M1/M2. Para los capítulos más extensos (Cap2 132 slides, Cap4 119 slides) se leyó el contenido completo pero se sintetizó con mayor densidad que en M7, dado que es teoría de optimización estándar bien documentada.

Páginas creadas: [[fundamentos-de-optimizacion]], [[programacion-entera-y-modelado-logico]], [[programacion-lineal-simplex-dualidad]], [[optimizacion-no-lineal-y-convexa]], [[algoritmos-metaheuristicos-optimizacion]], [[proyecto-algoritmos-metaheuristicos]]. Actualizado: [modulos/m3-matematicas-avanzadas.md](modulos/m3-matematicas-avanzadas.md), [index.md](index.md).

**M3 queda completo.** Sigue M4.

## [2026-09-16] ingest | M4 — curso completo de Ciencia de Datos (CRISP-DM + Altair AI Studio)

Continuación autónoma. M4 pasa a completo: las 17 lecturas del profesor Mauricio Espinoza Mejía (~510 páginas, texto limpio vía `pdftotext`, sin necesidad de dedup de overlays), organizadas en 5 bloques temáticos concatenados y sintetizados en 4 páginas de concepto siguiendo estrictamente las fases de CRISP-DM: (1) introducción/herramientas/comprensión de negocio-datos (Big Data, KDD/SEMMA/CRISP-DM, terminología Altair AI Studio, muestreo), (2) preprocesamiento (selección/limpieza/construcción/integración/formato, discretización, normalización/estandarización), (3) modelado (árboles de decisión con Gini/entropía/ratio de ganancia, KNN con múltiples métricas de distancia, regresión lineal con MAE/MSE/RMSE/R², regresión logística con odds/odds-ratio y ejemplo Titanic, K-means/K-means++ con SSE), (4) evaluación (optimización de parámetros en grilla, bagging, boosting/AdaBoost con ejemplo numérico completo, voto ponderado).

Todo el curso gira en torno a un único caso de estudio (consumo eléctrico doméstico, dataset UCI). Adicionalmente se examinaron los procesos `.rmp` de Altair AI Studio realmente entregados por el usuario (`Practica-8a`, `proceso 6a/7a/7b`, `Prueba 1/a-d`, identificando los operadores usados vía grep sobre el XML) y las respuestas docx correspondientes (valores numéricos reales calculados: voltaje promedio 240.840V, correlación consumo-costo de Pearson 0.9998, etc.), incluyendo el examen integrador sobre pérdidas económicas por sequía en 462 centrales hidroeléctricas (combina limpieza de datos, optimización de hiperparámetros vía Cross Validation + Grid, ensemble de votación Árbol+KNN, y cuantificación de impacto de negocio) — caso especialmente relevante por su cercanía al dominio profesional del usuario (sistemas eléctricos).

Nota de alcance: los 18 enunciados de práctica (`Enunciado Practica-N.pdf`) se catalogaron como serie única sin transcripción individual (mismo caso de estudio repetido, valor de síntesis bajo comparado con las respuestas y procesos realmente entregados); los libros de referencia (Kelleher/Tierney, Han/Kamber/Pei, Chisholm) se listan como bibliografía sin examinar en detalle; el repo externo "Ciencia Datos 2026" (fuera del vault) se referencia pero no se ingiere.

Páginas creadas: [[ciencia-de-datos-crisp-dm]], [[preprocesamiento-de-datos-crisp-dm]], [[modelos-de-clasificacion-y-regresion]], [[evaluacion-y-despliegue-modelos]], [[mauricio-espinoza]], [[practicas-rapidminer-consumo-electrico]]. Actualizado: [modulos/m4-ciencia-datos.md](modulos/m4-ciencia-datos.md), [index.md](index.md).

**M4 queda completo.** Sigue M5.

## [2026-09-16] ingest | M5 — teoría de grafos completa + hallazgo mayor: SynchroCity

Continuación autónoma. M5 pasa a completo: las 9 páginas teóricas interactivas del curso (Dr. Fabián Astudillo-Salinas, formato Gamma exportado a HTML, extraídas con un script de limpieza de tags) — BFS, DFS, Dijkstra, Floyd-Warshall, Ford-Fulkerson, Edmonds-Karp, Louvain, K-means, Percolación — cada una con teoría rigurosa, ejemplos numéricos trazados paso a paso e implementación completa en Julia. Se sintetizaron en 6 páginas de concepto.

**Hallazgo mayor de la sesión**: los assignments "sombra digital" de M5 (Dijkstra, Floyd-Warshall, Ford-Fulkerson/Edmonds-Karp, K-means, Louvain, Percolación) no son ejercicios genéricos — son 6 informes formales que aplican cada algoritmo directamente como estudio de factibilidad de un componente de la **arquitectura de tesis del usuario, SynchroCity**: una Sombra Digital (sincronización unidireccional física→virtual, explícitamente distinta de un Gemelo Digital) de tráfico urbano para Cuenca, con 3 pipelines de fusión de datos (colorimétrico Google Maps/Waze, temporal EMOV-EP/DGM, visión computacional YOLOv8+ByteTrack sobre dataset propio Cuenca-ITS), núcleo de Fusión Bayesiana, agente de aprendizaje por refuerzo DQN/PPO para Control Semafórico Adaptativo evaluado en SUMO/TraCI, y una propiedad de "degradación controlada" formalizada explícitamente como percolación de red. Director: Ph.D. Pablo Andrés Barbecho Bautista (mismo profesor de M8). Esta arquitectura, mucho más detallada que cualquier cosa disponible hasta ahora, se documentó en [[synchrocity-algoritmos-m5]] y se usó para actualizar sustancialmente `tesis/protocolo.md` (estado pasa de "pendiente" a "en-progreso") — la ingesta completa de los documentos crudos de `tesis/` queda pendiente para la fase dedicada.

Se ingirieron además dos proyectos aplicados de gran calidad: el **proyecto final** (capstone individual) de análisis de robustez de la red de datos real de la Universidad de Cuenca (177 nodos/209 aristas, 11 problemas en 5 fases, hallazgo de que Campus Paraíso no tiene la redundancia que el informe institucional le atribuye, propuesta de 5 intervenciones cuantificadas y comparadas contra alternativas ingenuas) y el proyecto **IEEE 24-bus** (planeamiento de expansión de transmisión eléctrica combinando MILP, flujo AC/DC, contingencias N-1/N-2, y centralidad de Brandes — el proyecto más alineado con el perfil de Ingeniero Eléctrico del usuario). También se documentó un pipeline propio de detección de anomalías/botnets en Julia (11 scripts progresivos: centralidad, z-score, SIR con intervención de cuarentena, articulación, Louvain) y su aplicación sobre el dataset social real de Facebook (SNAP, 4038 nodos).

Se evitó deliberadamente recorrer `Deteccion de Anomalias/` (repo git vendorizado, por instrucción de CLAUDE.md) — el tema ya queda cubierto de forma autocontenida por el pipeline Julia propio. `iot_23_datasets_small/`, `julia/ComplexNetworks/` (clon del repo del profesor) y los libros/PDFs de referencia se catalogaron sin examen detallado.

Páginas creadas: [[busqueda-en-grafos-bfs-dfs]], [[caminos-minimos-dijkstra-floyd-warshall]], [[flujo-maximo-ford-fulkerson-edmonds-karp]], [[deteccion-comunidades-louvain]], [[k-means-para-comunidades-redes]], [[teoria-de-percolacion]], [[proyecto-red-ucuenca]], [[proyecto-ieee-24-bus]], [[proyecto-julia-deteccion-anomalias-redes]], [[synchrocity-algoritmos-m5]]. Actualizado: [modulos/m5-redes-complejas.md](modulos/m5-redes-complejas.md), [tesis/protocolo.md](tesis/protocolo.md), [index.md](index.md).

**M5 queda completo — los 8 módulos M1-M8 quedan completos.** Sigue tesis/ (por instrucción explícita del usuario).

## [2026-09-16] ingest | tesis/ — protocolo formal completo de SynchroCity

Continuación autónoma (instrucción explícita del usuario: "y tesis también"). Se localizó y leyó el documento formal de tesis ("Denuncia del Tema de Tesis de Investigación", `tesis/sombra digital/actualizado_v3.pdf`, versión más reciente de 3 disponibles — firmada por estudiante y director el 13 de julio de 2026), mucho más completo y autoritativo que lo reconstruido indirectamente desde M5: título formal, pregunta de investigación, objetivo general + 5 objetivos específicos (OE1-OE5), metodología en 5 fases con fórmulas (fusión bayesiana ponderada por inversa de varianza, STGCN/DCRNN, MDP del agente RL), recursos (servidor DEET con RTX 3090, Jetson Orin Nano), cronograma de 3 semestres, tabla de riesgos/mitigaciones, resultados esperados con criterios de éxito cuantificados, consideraciones éticas LOPDP, y tabla comparativa contra 7 trabajos previos de la literatura.

Se reconstruyó la evolución del proyecto comparando `tesis-gemelos-digitales-cuenca-master/` (borrador de junio 2026, marco "Gemelo Digital" bidireccional) contra las versiones de julio 2026 (pivote formal a "Sombra Digital" unidireccional, con el nombre SynchroCity ya fijado) — documentado en `tesis/bitacora.md` como reconstrucción a partir de metadatos de archivo, marcada explícitamente como no narrada aún por el usuario.

Se verificó la autoría de 4 de los 9 papers de referencia del vault (primera página vía `pdftotext`): tres son del propio grupo de investigación del director (Barbecho Bautista) — incluyendo un paper DQN de control semafórico (VTC2025-Spring) y RUTGe (generador de tráfico realista, VEHITS) — confirmando que buena parte de la "revisión de literatura" son en realidad papers-hermano del mismo laboratorio, no literatura externa genérica. Esto se documentó explícitamente en `tesis/estado-del-arte.md` en vez de tratarlos como fuentes independientes.

No se leyeron en profundidad: `informe_correcciones.pdf/tex` (detalle de correcciones del comité), material de difusión (`poster/`, `.pptx`), ni el contenido completo de los 9 papers PDF más allá de su primera página — quedan catalogados como pendientes explícitos en `bitacora.md`.

Actualizado: `tesis/protocolo.md`, `tesis/estado-del-arte.md`, `tesis/cronograma.md`, `tesis/bitacora.md`, [index.md](index.md).

**tesis/ queda con su núcleo (protocolo, estado del arte, cronograma, bitácora) completo.** Con esto se cierra el alcance solicitado explícitamente por el usuario (M1-M8 + tesis). Pendiente si el usuario lo solicita: `Varios/` y el detalle fino de los 9 papers de referencia / material de difusión de tesis.

## [2026-09-17] sintesis | M7 — 7 guías de estudio detalladas en español (.docx)

El usuario pidió el documento de `01_Intro.pdf` en español, detallado y explicado para alguien nuevo en la materia, en formato Word — y luego pidió extender lo mismo a los 7 PDFs del módulo. Como M7 ya estaba completamente ingerido en el wiki desde la sesión del 2026-09-16 (ver entradas anteriores), esta sesión no repitió la ingesta: en su lugar, a partir de cada PDF (extraído con `pdftotext -layout` + deduplicación de overlays por número de slide, según la técnica de este CLAUDE.md) se redactaron 7 documentos Word independientes (`skill:docx`, librería `docx` de Node), cada uno ampliando pedagógicamente el contenido original — no traducción literal sino desarrollo completo de cada derivación matemática, con notas "para principiantes", ejemplos resueltos paso a paso, tablas comparativas, glosario y referencias — y con enlaces cruzados explícitos entre los 7 documentos (cada uno cita en qué sección de los anteriores se apoya un resultado).

Los 7 archivos (`01_Intro_Identificacion_Sistemas_ES.docx` … `07_ModelValidation_ES.docx`) se guardaron en `M7_Modelado e identificacion/` junto a los PDF originales. Se documentaron en una nueva sección de [modulos/m7-modelado-identificacion.md](modulos/m7-modelado-identificacion.md); no se creó ninguna página de concepto nueva (el contenido ya estaba cubierto por las 17 páginas de concepto existentes de M7) ni se tocó `index.md` (los conceptos y fuentes que indexa no cambiaron, solo se añadió un derivado en español del mismo material).

**M7 sigue completo; se añadió material de estudio complementario en español.**

## [2026-09-17] lint | Barrido general del wiki (a pedido del usuario)

El usuario pidió un barrido general "por si acaso algo se me quedó pendiente". Se auditó todo `wiki/` de forma programática (script Python: extracción de todos los `[[wikilinks]]` y enlaces markdown `[texto](ruta.md)`, resolución contra el conjunto real de archivos) más una revisión dirigida de `estudio/pendientes.md` y de las conexiones cruzadas entre módulos que pide explícitamente este `CLAUDE.md` (M4↔M7, M5↔M8).

Hallazgos reales corregidos:

1. **Entidad faltante**: [[../entidades/fabian-astudillo-salinas]] (profesor de M5) se mencionaba en `proyecto-red-ucuenca.md` vía `[[fabian-astudillo-salinas]]` pero nunca tuvo página propia, a diferencia de los demás profesores (Minchala, Espinoza, Barbecho, Belesaca). Se creó la página, se enlazó desde `modulos/m5-redes-complejas.md` e `index.md`.
2. **2 enlaces rotos**: `flujo-maximo-ford-fulkerson-edmonds-karp.md` y `teoria-de-percolacion.md` enlazaban a páginas de proyecto individuales (`proyecto-flujo-maximo-ff-ek`, `proyecto-percolacion-sombra-digital`) que nunca se crearon — el contenido real quedó consolidado en `[[../entidades/synchrocity-algoritmos-m5]]`. Se corrigieron ambos enlaces, y de paso se agregó el mismo enlace a las otras 4 páginas de concepto de M5 (`busqueda-en-grafos-bfs-dfs`, `caminos-minimos-dijkstra-floyd-warshall`, `k-means-para-comunidades-redes`, `deteccion-comunidades-louvain`) que tampoco lo tenían, a pesar de que ese informe es, según el propio `CLAUDE.md`, "el puente más directo entre coursework y tesis de todo el vault".
3. **Cross-referencias M4↔M7 y M5↔M8 ausentes por completo**: ninguna de las 4 páginas de módulo mencionaba a la otra, a pesar de que `CLAUDE.md` las nombra explícitamente como ejemplo de "referencias cruzadas faltantes entre módulos afines" a revisar en lint. Se añadió un párrafo "Conexión con M4/M7/M5/M8" en cada una de las 4 páginas de módulo, señalando la relación real (M4↔M7: mismo problema de ajuste/validación de modelos con vocabulario distinto; M5↔M8: "redes" significa cosas distintas — grafos abstractos vs. redes OT físicas — pero se cruzan en robustez/percolación).
4. **`estudio/repaso.md` poblado**: 6 conceptos de M7 marcados para repaso (derivación de la ganancia de Kalman, RLS como caso particular de Kalman, dualidad control/observación de Ackermann, FIT simulación vs. predicción, decaimiento 1/√N de la varianza del estimador LS, periodicidad 2π de la respuesta en frecuencia discreta) — cumpliendo lo ofrecido en la sesión anterior.

Verificado sin hallazgos: enlaces markdown `[texto](ruta.md)` (ninguno roto), terminología "gemelo digital" residual (todas las menciones fuera de `bitacora.md` son contraste intencional con "sombra digital", no errores), vencimientos en `estudio/pendientes.md` (nada vencido — los rangos por semestre están vigentes o son futuros).

No corregido (fuera del alcance de un lint de wiki — son pendientes académicos reales del usuario, no del vault): varios ítems de `estudio/pendientes.md` siguen **abiertos** — en particular, el ítem 3 del Assignment no. 2 de M7 (aplicar LS a `valve.txt` con entrada escalón y senoidal) nunca se resolvió en el vault, y de eso depende también el Assignment de `07_ModelValidation.pdf` (70/30 split + FIT + análisis de residuos sobre ese mismo ajuste) — es la tarea de cierre de todo el ciclo de identificación de M7 y sigue sin resolver.

Actualizado: `entidades/fabian-astudillo-salinas.md` (nueva), `conceptos/flujo-maximo-ford-fulkerson-edmonds-karp.md`, `conceptos/teoria-de-percolacion.md`, `conceptos/busqueda-en-grafos-bfs-dfs.md`, `conceptos/caminos-minimos-dijkstra-floyd-warshall.md`, `conceptos/k-means-para-comunidades-redes.md`, `conceptos/deteccion-comunidades-louvain.md`, `modulos/m4-ciencia-datos.md`, `modulos/m7-modelado-identificacion.md`, `modulos/m5-redes-complejas.md`, `modulos/m8-informatica-industrial.md`, `estudio/repaso.md`, [index.md](index.md).

## [2026-09-17] sintesis | Borrador completo de tesis SynchroCity (Word) para sustentacion

El usuario pidio un desarrollo completo del tema de tesis "como si ya fuera a presentar la tesis definitiva", en formato Word, para sustentacion. Se genero `tesis/sombra digital/SynchroCity_Tesis_Borrador_2026-09-17.docx` (script docx-js) a partir integramente de contenido ya ingerido en el wiki -- sin releer las fuentes PDF crudas -- combinando [tesis/protocolo.md](tesis/protocolo.md), [tesis/estado-del-arte.md](tesis/estado-del-arte.md), [tesis/cronograma.md](tesis/cronograma.md), [tesis/bitacora.md](tesis/bitacora.md) y [entidades/synchrocity-algoritmos-m5.md](entidades/synchrocity-algoritmos-m5.md).

Estructura del documento: portada, resumen/abstract, indice, 6 capitulos (1. Introduccion -- planteamiento, justificacion, pregunta de investigacion, objetivos OE1-OE5, alcance y limitaciones; 2. Marco teorico y estado del arte -- taxonomia sombra vs. gemelo digital, tabla comparativa de trabajos relacionados, gaps; 3. Metodologia -- 5 fases mapeadas a OE1-OE5; 4. Resultados -- estado de avance, los 6 estudios de factibilidad algoritmica de M5 como resultados preliminares, metas cuantitativas de OE2-OE5 aun pendientes; 5. Cronograma y riesgos; 6. Conclusiones preliminares y trabajo futuro), referencias bibliograficas y anexos (glosario, recursos, trazabilidad de fuentes).

**Decision editorial explicita**: dado que el proyecto esta en S1 (jul-dic 2026, protocolo firmado 13-jul-2026) y las fases 2-4 no se han ejecutado aun, el Cap. 4 distingue resultados preliminares reales (los informes M5) de metas comprometidas pendientes de ejecucion -- se evito fabricar resultados empiricos (MAPE, CPE, reduccion de retraso) que todavia no existen. Las referencias bibliograficas se marcaron con nota de que anio/volumen/DOI deben verificarse contra las fuentes originales antes de la entrega definitiva, ya que el vault no tiene esos metadatos completos.

No se creo pagina nueva en `sintesis/` porque el documento en si (fuera del wiki) es la sintesis solicitada; no se toco `index.md` porque no se genero contenido nuevo de wiki, solo un documento derivado. Pendiente: cuando el usuario tenga resultados reales de OE2-OE5, reemplazar la seccion 4.3 del docx y considerar promover partes de este borrador a `sintesis/` o actualizar `tesis/bitacora.md` con la fecha de sustentacion real.

## [2026-09-18] sintesis | Correccion de mencion en documentos fuente de "sombra digital"

El usuario informo que ya no cursa la mencion "Procesamiento Digital de Senales y Comunicaciones" dentro de la Maestria en Ciencias de la Ingenieria Electrica, sino **"Electronica y Control"** (la que este wiki ya asumia correctamente por `CLAUDE.md`). Se pidio correr el cambio en los documentos relacionados con "sombra digital".

Se corrigio el encabezado de mencion en 6 archivos `.tex` fuente (`tesis/sombra digital/sombra_digital.tex`, `sombra_digital_corregido.tex`, `sd_tmp.tex`, `MCIE_Efrain_v7_logo/main.tex`, `tesis/Nueva carpeta/sombra_digital.tex` (hoy `tesis/sombra digital/correcciones/ronda-1_2026-07-03/fuente-latex/`), `tesis/poster/poster_sombra_digital.tex`) y se recompilo `MCIE_Efrain_v7_logo/main.tex` (identificado como la fuente real de `actualizado_v3.pdf` por coincidencia exacta de tamano de archivo) generando `tesis/sombra digital/actualizado_v3_mencion-EyC.pdf` (mismo contenido que v3, solo con la mencion corregida; se llamo v4 por error y se renombro) -- `actualizado_v3.pdf` se conservo sin sobrescribir. Detalle completo en [tesis/bitacora.md](tesis/bitacora.md).

No se toco `tesis/tesis-gemelos-digitales-cuenca-master/main.tex` (mismo texto de mencion antigua) por ser el borrador de junio 2026 ya superado, conservado deliberadamente como antecedente historico del framing de "Gemelo Digital". Se actualizo [tesis/protocolo.md](tesis/protocolo.md) para apuntar a `actualizado_v4.pdf` y dejar nota de la correccion.

## [2026-09-18] ingest | Correcciones del protocolo, material de difusion y papers de referencia

A pedido del usuario se ingirieron los tres bloques que figuraban como "pendiente de ingesta" en `tesis/bitacora.md`. Nuevas: [tesis/correcciones-protocolo.md](tesis/correcciones-protocolo.md), [tesis/material-difusion.md](tesis/material-difusion.md). Reescritas: seccion de papers de [tesis/estado-del-arte.md](tesis/estado-del-arte.md); [tesis/protocolo.md](tesis/protocolo.md) (aviso de que describe la linea v3 y seccion de version corregida); [tesis/bitacora.md](tesis/bitacora.md); [index.md](index.md); [estudio/pendientes.md](estudio/pendientes.md).

Hallazgos principales: (1) las correcciones de los revisores (Astudillo-Salinas 18 + GGG 40) estan aplicadas en `sombra_digital_corregido.tex` pero NO en `actualizado_v3.pdf`; el wiki habia tomado v3 como la version mas reciente, asi que sus datos (>=3 intersecciones, OE1-OE5, HBEFA 3.1) son de la linea sin corregir; (2) `references.bib` tiene entradas que contradicen los PDF reales (Gap-Fuzzy, AI-Powered, Bazan-Guillen, Quito) y varias marcadas "pendiente de verificacion" que sostienen la Tabla 1 del protocolo; (3) los "9 papers" son la lista de trabajos relacionados de `ITS_v1.pdf` (presentacion del DEET); 2 PDF de `tesis/` no eran papers (`carga vehiculos electricos.pdf` = protocolo de J. Quito) y otro estaba duplicado (`federated learning frameworks.pdf` = `smartcities-09-00012.pdf`); (4) el dashboard del poster son ilustraciones generadas, no resultados.

Ademas se completo la correccion de mencion (ver entrada anterior): se detectaron 6 `.docx`/`.pptx` mas con la mencion antigua que una primera revision habia omitido, y se corrigieron; el borrador Word del 2026-09-17 se actualizo con bibliografia verificada y una nota de version.

## [2026-09-18] sintesis | Reorganizacion de la carpeta de correcciones de la tesis

El usuario movio `tesis/Nueva carpeta` a `tesis/sombra digital/` con el nombre "correcciones" (quedo `Correciones`) y pidio revisarla y reorganizarla porque desde ahi continuara la tesis. Se renombro a `correcciones`, se organizo en `ronda-1_2026-07-03/` (9 comentarios + snapshot LaTeX verificado que compila) y `ronda-2_2026-07-22/` (informe Astudillo-Salinas + GGG, movidos desde `sombra digital/`), se aislaron 2 duplicados MD5-identicos y se escribio `LEEME.md` (linea de tiempo, estado por observacion, decisiones pendientes) y `_manifiesto-reorganizacion.txt`. Actualizados [tesis/correcciones-protocolo.md](tesis/correcciones-protocolo.md) (ahora por rondas; corrige que v3 incorpora la ronda 2 solo en parte), [tesis/protocolo.md](tesis/protocolo.md) y [tesis/bitacora.md](tesis/bitacora.md).

## [2026-09-18] sintesis | Version v4 del protocolo (dos formatos) y verificacion bibliografica

Pedido del usuario: "hazlo en ambos con todas las actualizaciones y correcciones del caso". Se creo `tesis/sombra digital/protocolo-v4/` con el contenido de `sombra_digital_corregido` (todas las observaciones de Astudillo-Salinas y GGG) en el formato corregido y en el formato MCIE v7 (26 pags. c/u). Verificacion de DOIs con Crossref: 11 no existen y ~10 apuntan a otros articulos (Kim, Garcia, Lv, Zheng, Zhou, Delgado, He, Pereira, Vargas-IEEE Access, Basile-Guillen, Li, Wang, Silva...); se retiraron junto con la Tabla 1 y el anexo PRISMA que dependian de ellas, reemplazandolos por trabajos verificados; el anexo PRISMA quedo como plantilla (OE1 sin ejecutar). Datos reales incorporados: GAD Cuenca (240+100 semaforos), red SUMO de Cuenca del grupo (114 km2, 361 semaforos, ciclo 90 s), conteos de movilidad 2023 (datos abiertos). Word rehecho: `tesis/sombra digital/SynchroCity_Tesis_Borrador_2026-09-18.docx`. Paginas wiki actualizadas: [tesis/correcciones-protocolo.md](tesis/correcciones-protocolo.md) (Ronda 3), [tesis/protocolo.md](tesis/protocolo.md), [tesis/estado-del-arte.md](tesis/estado-del-arte.md), [tesis/bitacora.md](tesis/bitacora.md), [estudio/pendientes.md](estudio/pendientes.md).

## [2026-09-18] lint | Depuracion del vault y carpeta reciclaje

El usuario pidio una limpieza de todo el contenido, dejando lo sobrante en `reciclaje/` para revisarlo despues. Se escaneo el vault (excluyendo `.git`, `.venv`, `node_modules`, etc.), se buscaron duplicados exactos por MD5, zips cuyo contenido existe identico fuera, versiones anteriores y temporales. Se movieron 65 elementos (954 MB) conservando rutas: 31+ de versiones anteriores de la tesis, 3 zips de instantaneas antiguas, 3 duplicados, `M2/respaldo/`, `Presentacion.mp4` duplicado en M5, 6 zips redundantes y 17 temporales. Se documento en `reciclaje/LEEME.md` (incluye la lista de candidatos NO movidos: `M2 vocalIdentification_proyecto_prueba`, `M5 baseProyectoFinal`, zips con `.git`, `household_power_consumption(2)`, etc., porque tienen contenido propio). Rutas del wiki actualizadas; las entradas historicas conservan las rutas de entonces. Convencion nueva documentada en `CLAUDE.md`.

## [2026-09-18] lint | Datos personales fuera del repositorio

El usuario hizo publico el repositorio y se detecto que la cedula y el telefono del estudiante estaban en 4 archivos versionados (portada del protocolo, snapshot de la ronda 1, borrador de junio y `wiki/tesis/protocolo.md`) y en 3 commits del historial. Se volvio a poner el repositorio en privado, se saco esos datos de los archivos (la portada del protocolo los lee de `protocolo-v4/datos_personales.tex`, archivo local ignorado por git; hay plantilla `datos_personales.ejemplo.tex`) y se reescribio el historial con `git filter-repo` para eliminarlos de todos los commits (hashes nuevos, push forzado; respaldo del repositorio previo en una carpeta local fuera del vault). El correo institucional se dejo. Los datos estuvieron visibles mientras el repositorio fue publico.

## [2026-09-18] lint | Repositorio recreado en GitHub

Tras reescribir el historial, el commit anterior a la limpieza seguia accesible por su SHA en GitHub. Para eliminarlo de inmediato se creo un repositorio privado nuevo con el historial limpio (14 commits, `main` = `9231b75`), se borro el repositorio antiguo y el nuevo se renombro a `chino111160/maestria`; el remoto local se reapunto sin cambios de URL. El repositorio antiguo no tenia issues, pull requests, secretos ni webhooks. Se verifico que `1cc0b07` ya no existe en GitHub. El permiso `delete_repo` del token de `gh` se concedio solo para esta operacion y se retiro despues. El respaldo local del repositorio previo (con los datos personales) queda fuera del vault, en la carpeta de documentos del usuario.


## [2026-09-19] ingest | M7 — Manual de Laboratorios APE (lectura parcial) y kit de la Práctica 1

A pedido del usuario ("¿qué tengo que hacer en la Práctica 1?") se leyó `M7_Modelado e identificacion/Manual de Laboratorios ape.pdf` (`pdftotext`, sin overlays): prefacio, cap. 1 y Práctica 1 completos, más el inicio de la Práctica 2; las Prácticas 3–5 y el anexo quedan sin leer en detalle. Se cruzó con el sílabo (`ModeladoEIdentificacionSistemas-...pdf`): el proyecto final es "identificación de un sistema dinámico a partir de datos reales", y APE pesa 30 %.

Se generó el kit de trabajo en `M7_Modelado e identificacion/Practicas/practica1_ape/`: 4 scripts MATLAB (prueba de vida del EPC, adquisición, análisis, Reto del ventilador — **no probados con el hardware**) y una plantilla de informe `.docx` con campos por completar (sin resultados inventados), tablas de la rúbrica y propuesta inicial para el documento de dataset/alcance del proyecto final.

Hallazgo sobre el manual: el Listing 2.1 carga `valve.txt`, inexistente en el vault (el archivo es `valveProp.txt`), y usa la columna 1, que es el voltaje de control (entrada) y no una salida; se usó la columna 3 (flujo) en `p1_analisis.m`.

Actualizado: [modulos/m7-modelado-identificacion.md](modulos/m7-modelado-identificacion.md) (nueva sección del manual), [estudio/pendientes.md](estudio/pendientes.md) (5 talleres APE: 10-nov, 14-nov, 17-nov, 24-nov y 1-dic-2026). No se creó página de concepto ni se tocó `index.md`.

## [2026-09-19] ingest | M7 — Práctica 2 del Manual APE: kit de trabajo, y pruebas del kit de la Práctica 1

A pedido del usuario ("¿qué tengo que hacer en la Práctica 2?") se leyó completa la Práctica 2 del `Manual de Laboratorios ape.pdf` (motor DC del EPC: caracterización estática, Yule-Walker AR/ARMA, Reto del freno, avance de proyecto) y se generó `M7_Modelado e identificacion/Practicas/practica2_ape/`: 8 archivos MATLAB y `Informe_Practica2_APE_plantilla.docx` (campos por completar, sin resultados inventados).

Hallazgos del manual (detalle en [modulos/m7-modelado-identificacion.md](modulos/m7-modelado-identificacion.md)): el Listing 3.2 calcula la velocidad como `mean(abs(y))*(2*pi*10)`, pero la media de un tren de pulsos de ciclo de trabajo fijo no depende de la velocidad, así que el kit cuenta flancos; y el Listing 3.1 usa `compare` sin horizonte, cuyo valor por defecto simula en lazo libre (verificado: FIT 4.1 % frente a 80.0 % a un paso sobre datos sintéticos).

Esta vez sí se pudo **probar en MATLAB R2025b** (con Data Acquisition, System Identification y Signal Processing Toolbox) toda la parte de análisis de ambos kits con datos sintéticos: todas las rutinas corrieron. La prueba destapó y corrigió dos problemas del kit de la Práctica 1: variables `sin`/`con` que tapaban la función `sin`, y un ajuste de la constante de tiempo con `fminsearch` que no convergía (ahora `fminbnd` sobre τ, recupera 40.3 s frente a 40 s sintéticos). Se añadió a ambos `*_prueba_de_vida.m` una verificación de que MATLAB ve los subsistemas analógicos.

**No se pudo probar la adquisición**: Windows registra la NI myDAQ pero no la tiene presente por USB (VID_3923 no presente), y MATLAB solo ve `DigitalIO` en `myDAQ1`. NI-DAQmx 23.5.0 y MATLAB DAQ Toolbox 25.2 instalados. Sigue pendiente verificar con la myDAQ conectada que aparecen `AnalogInput`/`AnalogOutput`.

Actualizado: [modulos/m7-modelado-identificacion.md](modulos/m7-modelado-identificacion.md), [estudio/pendientes.md](estudio/pendientes.md). No se creó página de concepto ni se tocó `index.md`.

## [2026-09-19] lint | Verificación de la Práctica 1 contra una myDAQ y una planta simuladas

A pedido del usuario se verificó el kit de `M7_Modelado e identificacion/Practicas/practica1_ape/` con datos sintéticos. Se construyó (fuera del vault, en el scratchpad) una myDAQ simulada (`daq`, `daqlist`) y una planta térmica de primer orden (τ = 40 s, τ = 20 s con ventilador, lógica inversa, ruido AR(1) y 60 Hz de red) para ejecutar de punta a punta `p1_prueba_de_vida.m`, `p1_adquisicion.m` (con y sin ventilador), `p1_analisis.m` y `p1_reto_ventilador.m`. Pasaron las comprobaciones de muestras (18000), instante y valor del pico, lógica inversa del LED, guardado, τ recuperada (40.0 y 19.9 s) y pico del periodograma en 40 Hz (los 60 Hz de red aliasados a 100 Hz de muestreo).

Hallazgo de método, corregido: con τ ≈ 40 s, los últimos 30 s del enfriamiento **no son estacionarios** (deriva 1.6 °C; varianza cruda 0.2517 frente a 0.0244 sin tendencia) y la comparación del Reto sin quitar la deriva daba una conclusión invertida (varianza 4.63 sin ventilador frente a 0.14 con él). `p1_analisis.m` y `p1_reto_ventilador.m` ahora reportan la varianza cruda y la varianza sin tendencia y calculan ACF y periodograma sin tendencia. Si la planta real tiene una τ mucho menor, el problema desaparecerá por sí solo; hay que comprobarlo con la deriva medida.

Estado del hardware: NI-DAQmx 23.5.0 ya estaba instalado, pero Windows no tiene la myDAQ presente por USB (0 dispositivos VID_3923) y MATLAB solo ve `DigitalIO` en `myDAQ1`. La adquisición real sigue sin probarse. La plantilla `Informe_Practica1_APE_plantilla.docx` no se regeneró porque estaba abierta en Word; conviene añadirle a mano las columnas "varianza cruda / sin tendencia" de la tabla 3.3.

Actualizado: [modulos/m7-modelado-identificacion.md](modulos/m7-modelado-identificacion.md), [estudio/pendientes.md](estudio/pendientes.md).

## [2026-09-19] lint | Efecto de la corrección de la Práctica 1 sobre la Práctica 2 (datos simulados)

El usuario preguntó si corregir la Práctica 1 (quitar la deriva del tramo final del enfriamiento) altera algo de la Práctica 2. Solo afecta a `practica2_ape/p2_avance_proyecto.m`, porque es el único script de la Práctica 2 que consume los datos de la Práctica 1; los del motor (barrido, escalón, AR/ARMA, freno) usan datos propios y no cambian.

Se comparó, con 8 realizaciones de la planta térmica simulada (deriva media 1.58 °C), cuatro preprocesamientos antes del modelo AR/ARMA con separación 70/30: (1) solo restar la media de estimación, (2) `detrend` lineal de todo el tramo, (3) tendencia lineal ajustada solo en estimación y extrapolada, (4) ídem cuadrática. Resultados: dejar la deriva **infla el FIT de validación 4.6 ± 0.4 puntos** (ARMA 78.1 % frente a 73.5 %; positivo en las 8 realizaciones), sin cambiar el orden elegido (AR 6) ni la blancura de los residuos (≈2 de 20 rezagos fuera de banda en ambos). Estimar la tendencia solo con datos de estimación y extrapolarla empeora mucho (FIT 56 % AR, 11 de 20 rezagos fuera). Por eso `p2_avance_proyecto.m` gana el parámetro `gradoTendencia` (1 por defecto: `detrend` lineal del tramo completo antes de separar) y sus comentarios lo explican.

Límites: es simulación con una sola planta (τ = 40 s); con la planta real la deriva y su efecto pueden ser distintos. Para el informe, reportar el FIT con la tendencia quitada y mencionar cuánta deriva había.

Actualizado: `M7_Modelado e identificacion/Practicas/practica2_ape/p2_avance_proyecto.m`. La plantilla `Informe_Practica2_APE_plantilla.docx` no necesita cambios (ya incluye la fila "Eliminación de media o tendencia").

## [2026-09-19] ingest | Correcciones de la ronda 2 aplicadas sobre MCIE (4)

El usuario pidió aplicar `correcciones_ggg.pdf` e `informe_correcciones.pdf` a `MCIE___Efrain_Alvarado_Final (4)` y recibir `.tex` y `.pdf`. Antes verifiqué `protocolo-v4/formato-corregido.pdf` contra los dos informes (sin puntos sin aplicar salvo GGG 26, nota sobre el OE1) y medí el parentesco de versiones: v4 no desciende de MCIE (4) de forma directa (15 % de texto literal). MCIE (4) no tiene fuente LaTeX; se usó `ronda-1/fuente-latex/sombra_digital.tex` como base y se aplicaron los 58 puntos (`% [AST-n]`/`% [GGG-n]` en el `.tex`). No se reintrodujeron referencias inexistentes ni cifras PRISMA sin búsqueda real.

Actualizado: [tesis/correcciones-protocolo.md](tesis/correcciones-protocolo.md) (sección Ronda 4 y nota sobre archivos restaurados desde `reciclaje/`), [index.md](index.md). Entregable en `tesis/sombra digital/Final/` (`.tex`, `.pdf`, `LEEME.md`, `referencias.bib` y `_reconstruccion/` con la base, los bloques verificados de v4 y el script que regenera el `.tex`; movido ahí el 19-sep a pedido del usuario).

## [2026-09-19] lint | Reciclaje conciliado tras la restauración de archivos y pendientes de la ronda 4

El usuario restauró desde `reciclaje/` 34 de los 65 elementos (los 31 de «Tesis: versión anterior», dos zips y `_duplicados-verificados`); quedan 31 (926 MB). Se añadió la columna `estado` a `reciclaje/_manifiesto.tsv`, se actualizaron `reciclaje/LEEME.md` (elementos marcados ↩) y `restaurar.py` (`--listar` muestra el estado), se eliminaron las carpetas vacías de `reciclaje/tesis/sombra digital/` y se corrigieron los enlaces rotos del wiki (`protocolo`, `cronograma`, `material-difusion`) y de las guías de `correcciones/` y `protocolo-v4/`. Se añadió a `protocolo-v4/cuerpo.tex` la nota del OE1 (GGG 26): `formato-MCIE.pdf` recompilado; `formato-corregido.pdf` quedó sin actualizar por estar bloqueado. Se comprobó en la documentación de SUMO que existen clases `HBEFA4/…`.

Actualizado: [tesis/correcciones-protocolo.md](tesis/correcciones-protocolo.md), [tesis/bitacora.md](tesis/bitacora.md), [estudio/pendientes.md](estudio/pendientes.md), [tesis/protocolo.md](tesis/protocolo.md), [tesis/cronograma.md](tesis/cronograma.md), [tesis/material-difusion.md](tesis/material-difusion.md).

## [2026-09-19] ingest | Póster y PPTX alineados con el protocolo v4

El usuario pidió alinear el póster y la presentación con v4. Los PPTX eran imágenes planas (una por diapositiva) y las figuras clave del póster también eran raster, así que no bastaba un reemplazo de texto: se hizo `poster_sombra_digital_v4.tex` (figuras TikZ) y `SynchroCity_Digital_Shadow_v4.pptx` (diapositivas 5, 6, 7 y 9–14 reconstruidas; 1–4 y 8 conservadas como imagen). Se revisó cada diapositiva exportándola con PowerPoint. Hallazgo: el tablero de validación del póster original contenía cifras de resultados inventadas; se sustituyó por criterios de aceptación. Los originales no se modificaron.

Actualizado: [tesis/material-difusion.md](tesis/material-difusion.md), [tesis/bitacora.md](tesis/bitacora.md), [estudio/pendientes.md](estudio/pendientes.md).

## [2026-09-19] lint | Originales del póster y del PPTX movidos a reciclaje

A pedido del usuario se movieron a `reciclaje/` (misma ruta relativa, sin borrar): `tesis/poster/poster_sombra_digital.tex/.pdf` y `tesis/sombra digital/SynchroCity_Digital_Shadow_EyC.pptx`; además `SynchroCity_Digital_Shadow.pptx` (mención antigua, restaurado antes) volvió a `reciclaje/`. Se añadieron 3 filas al manifiesto, se corrigió el LEEME de `reciclaje/` (sección nueva, contadores, «vigente») y los enlaces de [tesis/material-difusion.md](tesis/material-difusion.md). Motivo: sustituidos por las versiones v4; los originales contienen cifras de resultados inventadas.

## [2026-09-22] query | Revisión de pendientes del ejemplo 08 (placa integradora)

El usuario capturó el capstone (ejemplo 08 de la serie Altium de M6) en Altium fuera de esta sesión (`PCB8.PcbDoc` con fecha 20/21-09-2026) y pidió revisar qué quedó pendiente. Se leyó el DRC generado (`Project Outputs for 08-placa-integradora/Design Rule Check - PCB8.drc`): 344 violaciones. Diagnóstico entregado al usuario: 6 nets con salto de capa sin vía (NRST ×2, GND, BTN3, OSC_OUT ×2), uno de los tramos de OSC_OUT además causa 3 short-circuits + 4 clearance por cruzarse con otras dos pistas sin conexión real, 12 net antennae (consecuencia de lo anterior más un stub suelto cerca del room DRIVER), y 315 violaciones cosméticas de silk (designadores solapados, concentrados en POWER y en los 4 canales repetidos de INPUT). Como `.PcbDoc` es binario propietario de Altium (restricción ya documentada en [[proyecto-serie-ejemplos-altium]]), no se editó el archivo — se dio un punch list priorizado para que el usuario lo resuelva en Altium.

Actualizado: [entidades/proyecto-serie-ejemplos-altium.md](entidades/proyecto-serie-ejemplos-altium.md) (estado del roadmap fila 08, nueva sección "Estado del PCB de 08").

## [2026-09-22] lint | Enlaces a fuentes crudas rotos en todo el wiki (renombrado de carpetas M1–M8)

El usuario pidió revisar `M7_Modelado e identificacion/`. Todo el contenido ya estaba ingerido y al día (solo `p2_avance_proyecto.m` tocado desde el 19-sep, ya reflejado en el log), pero **los 50 enlaces del wiki a esa carpeta apuntaban a `M7Modelado e identificacion/` (sin guion bajo)** — roto, porque la carpeta real es `M7_Modelado e identificacion/`. Se comprobó que el mismo patrón (`M<n> Nombre` → `M<n>_Nombre`) afecta **las 8 carpetas de módulo**: en algún momento se renombraron todas fuera de esta conversación, sin actualizar el wiki.

Corregido con reemplazo dirigido (solo ocurrencias seguidas de `/`, para no tocar texto de alias tipo `[[...|M4 Ciencia de Datos]]`) en las 23+ páginas afectadas de `conceptos/`, `entidades/`, `modulos/`, `estudio/pendientes.md` y este log. Además, dos reorganizaciones internas quedaron expuestas por el mismo chequeo: en M7, `valve_id_matlab/`, `valve_id_julia/`, `practica1_ape/` y `practica2_ape/` ahora viven bajo `Practicas/`; en M6, `ejemplos/` (serie Altium) también se movió bajo `Practicas/`. Se insertó el prefijo correspondiente en los enlaces afectados. Verificado programáticamente (extracción de todos los enlaces `../../M\d.../` del wiki + resolución contra el filesystem) que no queda ningún enlace roto de este tipo; los 3 falsos positivos del chequeo (nombres de archivo con paréntesis que confundían la regex) se comprobaron manualmente y sí existen.

Actualizado: 23 páginas de `wiki/conceptos/`, `wiki/entidades/`, `wiki/modulos/` y `wiki/estudio/pendientes.md` (solo rutas, sin cambios de contenido).

## [2026-09-22] ingest | M7 — horario oficial de clases (`modelado e identificacion.pdf`)

El usuario aclaró que la respuesta "no por ahora" a ingerir este PDF en la entrada anterior fue un error de selección — sí se quería ingerir. Se añadió como 11ª fuente de M7: horario de clases firmado electrónicamente el 22-jul-2025 por Fabián Astudillo Salinas, PhD. (director de la maestría, no docente de M7 — ver [[entidades/fabian-astudillo-salinas]]), 15 sesiones del 8-sep al 1-dic-2026, 49 horas totales. Confirma que las últimas 5 fechas (etiquetadas "tutorías" en el horario oficial) son exactamente los 5 Talleres APE ya registrados en `estudio/pendientes.md`.

Actualizado: [modulos/m7-modelado-identificacion.md](modulos/m7-modelado-identificacion.md) (nueva fuente ingerida, `fuentes: 11`, nota reemplaza al `Calendario ....html` roto), [entidades/fabian-astudillo-salinas.md](entidades/fabian-astudillo-salinas.md) (rol administrativo de director), [estudio/pendientes.md](estudio/pendientes.md) (nota de confirmación de fechas de los Talleres APE).

## [2026-09-22] lint | M8 — re-chequeo de enlaces rotos

El usuario pidió repetir el chequeo específicamente sobre M8 tras el lint vault-wide anterior. Los 7 enlaces a `M8_Informatica Industrial/` (ya corregidos con guion bajo en esa pasada) resuelven bien — no hubo reorganización interna tipo `Practicas/` en M8 (a diferencia de M6 y M7). Se verificaron también todos los wikilinks `[[...]]` de las 8 páginas etiquetadas `modulo: [M8]` contra los archivos reales del wiki: todos resuelven, salvo uno — [entidades/synchrocity-algoritmos-m5.md](entidades/synchrocity-algoritmos-m5.md) tenía `[[../../M8_Informatica Industrial/../entidades/pablo-barbecho|M8]]`, un wikilink que mezclaba una ruta de carpeta cruda con la sintaxis `[[...]]` (que Obsidian resuelve por nombre de archivo, no por ruta relativa) — probablemente un artefacto de copiar/pegar previo, no relacionado con el renombrado de carpetas. Corregido a `[[pablo-barbecho|M8]]`.

Actualizado: [entidades/synchrocity-algoritmos-m5.md](entidades/synchrocity-algoritmos-m5.md).

## [2026-09-22] lint | M1–M6 — chequeo completo de enlaces (wikilinks + markdown) en todo el wiki

El usuario pidió extender el chequeo de enlaces al resto de módulos. Esta vez, en lugar del grep dirigido a la ruta de carpeta usado en los lints anteriores, se escribió un script Perl (`check_links.pl`, en el scratchpad) que recorre las 89 páginas de `wiki/`, extrae **todos** los wikilinks `[[...]]` y enlaces markdown `[texto](ruta)`, y verifica cada uno contra el filesystem/el índice de nombres de página real (más robusto que los greps anteriores, que solo buscaban el patrón específico `M<n> Nombre/`).

Encontró 2 enlaces rotos **preexistentes, no relacionados con el renombrado de carpetas**: en [conceptos/evaluacion-y-despliegue-modelos.md](conceptos/evaluacion-y-despliegue-modelos.md) y [conceptos/modelos-de-clasificacion-y-regresion.md](conceptos/modelos-de-clasificacion-y-regresion.md), el texto del enlace citaba el PDF correcto pero el href apuntaba solo a `<../../M4 Ciencia de Datos>` (carpeta pelada, sin guion bajo ni archivo) — como ambos citan varios PDFs de esa carpeta a la vez (series 5a-h y 6a-b), se corrigió el href para apuntar a la carpeta `M4_Ciencia de Datos/` (con guion bajo y slash) en vez de a un archivo específico. El resto de resultados del script (8 líneas) son falsos positivos verificados a mano: 2 por paréntesis en nombres de archivo que truncan la regex de enlaces markdown (`... (PLEM).html`, `...(registro).docx`, ambos existen) y 6 por texto de este mismo log que usa `[[...]]` y `ruta.md` como ejemplo de sintaxis, no como enlaces reales.

**Con esto, el wiki completo (M1–M8 + tesis + estudio) quedó verificado sin enlaces rotos reales.**

Actualizado: [conceptos/evaluacion-y-despliegue-modelos.md](conceptos/evaluacion-y-despliegue-modelos.md), [conceptos/modelos-de-clasificacion-y-regresion.md](conceptos/modelos-de-clasificacion-y-regresion.md).

## [2026-09-22] lint | M1–M6 — resto de pendientes de lint (huérfanas, contradicciones, referencias cruzadas)

El usuario pidió revisar el resto de módulos por otros pendientes de lint (más allá de enlaces rotos), siguiendo la lista de la sección Lint de `CLAUDE.md`.

**Páginas huérfanas**: script Perl adicional (`orphans.pl`, scratchpad) que construye el grafo de enlaces entrantes de las 89 páginas. Solo [estudio/repaso.md](estudio/repaso.md) queda sin enlaces entrantes fuera de `index.md` — esperado, es una lista funcional de repaso, no una página de concepto. Todas las páginas de módulo tienen ≥1 referencia entrante desde `conceptos/`/`entidades/`. Sin huérfanas reales.

**Contradicción/artefacto de redacción**: en [modulos/m1-sistemas-investigacion.md](modulos/m1-sistemas-investigacion.md), la entrada de `C1_Fundamentos...pdf` tenía un wikilink colgante sin sentido (`Ver [[identificacion-de-sistemas|conceptos M7 relacionados]]... *(concepto propio: ver módulo)*`) inmediatamente seguido de la nota "sin página de concepto dedicada" — se contradecía a sí misma. Corregido, se quitó el fragmento.

**Conceptos mencionados 2+ veces sin página propia**: barrido de términos en negrita repetidos ≥4 veces en `conceptos/`+`entidades/`+`modulos/` sin resultados relevantes — el wiki ya está bien cubierto en este eje.

**Referencias cruzadas faltantes entre módulos afines**: el barrido anterior (19-sep) solo había cubierto M4↔M7 y M5↔M8. Se identificaron y documentaron 5 pares más, todos con evidencia concreta (páginas de concepto compartidas o proyectos que ya cruzan ambos módulos), añadiendo un párrafo `**Conexión con M<n>**` en ambas páginas de módulo de cada par:
- **M1↔M2**: mismo terreno (estadística descriptiva/muestreo) con vocabulario de metodología de investigación vs. probabilidad.
- **M2↔M7**: 3 páginas de concepto ([[procesos-estocasticos-y-ruido-blanco]], [[autocorrelacion-y-espectro-de-procesos-estacionarios]], [[modelos-lineales-de-series-temporales]]) ya estaban etiquetadas `modulo: [M7, M2]` pero no aparecían en la sección "Conceptos generados" de M2 — se añadieron ahí también. Mismo profesor ([[entidades/luis-ismael-minchala]]) en ambos módulos.
- **M3↔M5**: puente ya evidenciado por [[entidades/proyecto-ieee-24-bus]] (centralidad de grafos + PLEM/MILP).
- **M3↔M7**: mínimos cuadrados y RLS como caso particular de optimización convexa cuadrática.
- **M6↔M7**: circuito RLC en espacio de estados y el proyecto de la válvula (M7) son planta física real, el mismo tipo de sistema que M6 lleva a PCB/hardware; reforzado por `espol tesis.pdf` (ya detectada en M6, combina control de M7 con hardware embebido).

**Vencimientos en `estudio/pendientes.md`**: todas las fechas conocidas (Talleres APE, hitos de tesis) son futuras respecto a hoy (2026-09-22) — nada que archivar todavía.

**Pendiente ya señalado y aún sin resolver** (no es responsabilidad del wiki, es limpieza de fuente cruda): `M6_Diseno electronico y sistemas embebidos/Practicas/ejemplos/06-esquema-jerarquico/README6.md` y `.../08-placa-entrenamiento-integradora/README8.md` siguen presentes (duplicados/exportaciones accidentales, ya señalados en `m6-diseno-electronico-sistemas-embebidos.md` el 16-sep) — el usuario los puede borrar cuando quiera, el wiki no los toca.

Actualizado: [modulos/m1-sistemas-investigacion.md](modulos/m1-sistemas-investigacion.md), [modulos/m2-procesos-estocasticos.md](modulos/m2-procesos-estocasticos.md), [modulos/m3-matematicas-avanzadas.md](modulos/m3-matematicas-avanzadas.md), [modulos/m5-redes-complejas.md](modulos/m5-redes-complejas.md), [modulos/m6-diseno-electronico-sistemas-embebidos.md](modulos/m6-diseno-electronico-sistemas-embebidos.md), [modulos/m7-modelado-identificacion.md](modulos/m7-modelado-identificacion.md).

## [2026-09-22] ingest + lint | M7/M8 — re-chequeo completo y hallazgo urgente (Prueba U1 de M8)

El usuario pidió repetir sobre M7 y M8 el mismo lint amplio (más allá de enlaces) que se acababa de hacer para M1-M6.

**Conexión M7↔M8 no era solo temática — es el mismo hardware.** Al revisar `entidades/banco-de-control-ot-lab.md` (M8) para buscar cruces, su EPC (Entrenador de Planta de Control, motor DC + encoder de **36 pulsos/rev**) resultó ser literalmente el mismo equipo DataLights que usan las Prácticas 2-5 del Manual APE de M7 — confirmado porque `practica2_ape/velocidad_encoder.m` (ingerido el 19-sep, antes de conocer el banco de M8) ya documentaba un encoder de **36 ppr** de forma independiente. Añadido `**Conexión con M8**`/`**Conexión con M7**` en ambas páginas de módulo y una nota en `banco-de-control-ot-lab.md`.

**Hallazgo urgente**: al revisar por qué `formato_horario_profesores Pablo Barbecho-signed.pdf` estaba catalogado como "sin contenido de curso" en `m8-informatica-industrial.md` (16-sep), se comprobó que la descripción estaba **mal** — es el horario oficial completo de M8 (firmado 22-jul-2025 por el mismo director que firma el de M7), 15 sesiones del 9-sep al 25-nov-2026. Cruzado con la hoja de ruta de [[entidades/pablo-barbecho]] (S1=9-sep, S2=16-sep, sin ambigüedad para las dos primeras), esto fija que **S2 — "cierra U1: prueba + informe L1" — cayó el 16-sep-2026, seis días antes de hoy**. `estudio/pendientes.md` tenía este ítem como "pendiente, fecha no confirmada" sin alertar que ya había pasado. Corregido con fecha exacta y marca ⚠️ pidiendo confirmar con el profesor si ya se rindió. Mapeo de S3 en adelante **no se infirió** (el calendario tiene 15 fechas para 16 sesiones — no hay base sólida para asignar las siguientes sin inventar).

**Resto del lint** (huérfanas, conceptos repetidos, vencimientos): sin novedades adicionales a las ya cubiertas en el barrido de M1-M6 de esta misma sesión — M7 y M8 no tienen páginas huérfanas ni contradicciones nuevas.

Actualizado: [modulos/m7-modelado-identificacion.md](modulos/m7-modelado-identificacion.md) (`**Conexión con M8**`, `fuentes` sin cambio), [modulos/m8-informatica-industrial.md](modulos/m8-informatica-industrial.md) (horario re-ingerido como fuente #4, `**Conexión con M7**`), [entidades/pablo-barbecho.md](entidades/pablo-barbecho.md) (columna Fecha en la hoja de ruta, nueva fuente), [entidades/banco-de-control-ot-lab.md](entidades/banco-de-control-ot-lab.md) (nota de hardware compartido), [estudio/pendientes.md](estudio/pendientes.md) (fecha confirmada + alerta de vencimiento en la fila de Prueba U1).

## [2026-09-22] query | Re-chequeo de `tesis/sombra digital/` a pedido del usuario

El usuario pidió revisar de nuevo la carpeta `tesis/`, en especial `tesis/sombra digital/`. Se comparó el listado completo de archivos y sus fechas de modificación contra lo ya documentado en [[tesis/bitacora]], [[tesis/correcciones-protocolo]], [[tesis/protocolo]] y [[tesis/material-difusion]] (última ingesta real: 2026-09-19).

**Sin novedad de contenido**: ningún archivo de `tesis/sombra digital/` (ni del resto de `tesis/`) tiene fecha de modificación posterior al 2026-09-19 — no hay fuente nueva que ingerir.

**Hallazgo de estado (no de contenido)**: se confirmó que `protocolo-v4/formato-corregido.pdf` sigue **desactualizado** respecto a su propia fuente — `cuerpo.tex` se corrigió el 19-sep a las 20:44 (nota GGG-26 sobre el OE1) pero el PDF quedó con timestamp del 18-sep 14:59, es decir de antes de esa corrección; `formato-MCIE.pdf` sí se recompiló el 19-sep y ya la incluye. Esto coincide exactamente con lo que ya señalaba `estudio/pendientes.md` (ítem "urgente antes de sustentar" #8: "recompilar formato-corregido.pdf, bloqueado por otro programa el 19-sep") — se verifica que el bloqueo sigue sin resolverse, no es necesario cambiar la redacción.

No se generaron páginas nuevas ni se modificó contenido existente: la revisión confirma que el wiki ya refleja el estado real de la carpeta. Detalle de la respuesta dada al usuario: estructura de la carpeta (versión vigente `protocolo-v4/` + `Final/` como reconstrucción de MCIE (4) con las 58 correcciones), y los 6 puntos aún abiertos (recompilar `formato-corregido.pdf`; decidir v3 vs. v4 como línea oficial; STGCN/DCRNN como núcleo o extensión; HBEFA 4.2 vs. 3.1; ejecutar la búsqueda PRISMA real de OE1; verificar FI y SCATS con EMOV-EP).

## [2026-09-22] ingest | `formato-corregido.pdf` recompilado tras instalar MiKTeX

El usuario pidió cerrar y recompilar `protocolo-v4/formato-corregido.pdf`, bloqueado desde el 19-sep. La máquina no tenía ninguna distribución LaTeX (verificado: sin `pdflatex`/`bibtex` en PATH, sin MiKTeX/TeX Live en `Program Files` ni en el perfil de usuario, sin WSL configurado). Con permiso explícito del usuario se instaló **MiKTeX** vía `winget install MiKTeX.MiKTeX` y se recompiló: `pdflatex` → `bibtex` (34 entradas, sin warnings) → `pdflatex` ×2. Resultado: 26 págs., sin referencias sin resolver, sin avisos de "rerun" pendiente — ya no había lock de otro programa. El PDF ahora incluye la nota GGG-26 (justificación del OE1) que se había corregido en `cuerpo.tex` el 19-sep pero no se había podido propagar al PDF de ese formato. `formato-corregido.pdf` y `formato-MCIE.pdf` quedan sincronizados con el mismo `cuerpo.tex`.

Actualizado: [tesis/correcciones-protocolo.md](tesis/correcciones-protocolo.md) (seguimiento 22-sep), [tesis/bitacora.md](tesis/bitacora.md) (entrada nueva), [estudio/pendientes.md](estudio/pendientes.md) (ítem 8 cerrado).

## [2026-09-22] ingest | M7 — Activity no. 1 (Yule-Walker sobre `ar.txt`) resuelta en MATLAB y Julia

El usuario mostró la slide de la Activity no. 1 (`03_parametricModeling.pdf`, slide 8) y el `ar.txt` real (ubicado en `Practicas/Actividad 1 Yule Walker/`, subcarpeta no catalogada antes) y pidió el script adaptado en MATLAB y Julia.

Se explicó primero paso a paso qué pide cada viñeta de la actividad (estimación AR(p), varianza/espectro del modelo, síntesis con dos condiciones iniciales, análisis del error, barrido de horizontes N=5,10,15), y luego se escribieron dos scripts nuevos en esa carpeta: `actividad1_yulewalker.m` y `actividad1_yulewalker.jl`, ambos con la misma lógica (funciones auxiliares para ACF muestral, PACF vía recursión de Levinson-Durbin —para elegir el orden `p`, que la slide no fija—, resolución de Yule-Walker por matriz de Toeplitz, síntesis AR y análisis de error). La convención de ACF (promediar todos los rezagos sobre el mismo rango `1:N-pmax`) replica deliberadamente la de `choi3 simulaciones/yuleWalker_so.m` del profesor, no la forma "más correcta" de rango decreciente, para mantener consistencia con el método de la clase.

**El script de MATLAB se probó de punta a punta** (`matlab -batch`, headless, MATLAB R2026a disponible en este equipo) contra el `ar.txt` real: corrió sin errores, seleccionó `p=2` por PACF, `φ=[0.898,-0.614]` (estacionario, raíces complejas |raíz|≈1.28>1), `σ²_a≈0.00915`, y produjo estadísticas de error y MSE por horizonte con valores razonables. **El script de Julia es una traducción 1:1 no ejecutada** — no hay Julia instalado en este equipo; se le advirtió esto al usuario explícitamente.

Actualizado: [conceptos/ecuaciones-yule-walker.md](conceptos/ecuaciones-yule-walker.md) (Activity no. 1 marcada resuelta, nuevas fuentes), [modulos/m7-modelado-identificacion.md](modulos/m7-modelado-identificacion.md) (nueva entrada de trabajo derivado), [estudio/pendientes.md](estudio/pendientes.md) (fila de Activity no. 1 actualizada a resuelto).

## [2026-09-22] query | `actividad1_yulewalker.jl` verificado tras instalar Julia

El usuario instaló Julia (extensión de VSCode) y pidió probar el `.jl` que había quedado sin ejecutar. La extensión de VSCode sola no trae el runtime — se buscó `julia.exe` en rutas típicas y no apareció hasta que el usuario confirmó explícitamente que había terminado la instalación; entonces sí se encontró (`~/.julia/juliaup/julia-1.13.0+0.x64.w64.mingw32/bin/julia.exe`, también accesible como `julia` en PATH vía alias de WindowsApps).

Se instalaron las dependencias del proyecto (`Pkg.add` sobre `DelimitedFiles`, `Statistics`, `LinearAlgebra`, `Random`, `Printf`, `Plots` — esta última tardó varios minutos en precompilar, corrida en background) y se ejecutó `julia --project=. actividad1_yulewalker.jl` contra el `ar.txt` real: **corrió sin errores**. La parte determinística coincide exactamente con la corrida de MATLAB de la sesión anterior (p=2, φ=[0.8982,-0.6139], σ²_z=0.02127, σ²_a=0.00915) — confirma que las dos implementaciones son consistentes entre sí. Las estadísticas del error y el MSE por horizonte difieren entre MATLAB y Julia porque cada uno usa su propio generador de números aleatorios para el ruido sintético (mismo seed=1, pero algoritmos de RNG distintos) — es lo esperado, no un error.

Actualizado: [conceptos/ecuaciones-yule-walker.md](conceptos/ecuaciones-yule-walker.md), [modulos/m7-modelado-identificacion.md](modulos/m7-modelado-identificacion.md), [estudio/pendientes.md](estudio/pendientes.md) — las tres páginas ya no marcan el `.jl` como "sin ejecutar".

## [2026-09-22] sintesis | Revisión visual de las 6 figuras de la Actividad 1 (MATLAB + Julia)

El usuario pidió abrir y revisar las figuras que generan los dos scripts. Se añadió `exportgraphics`/`savefig` en los 6 puntos de cada script (carpeta `figs/` nueva en `matlab/` y en `julia/`, no versionada) y se re-corrieron ambos para producir PNGs, revisados uno por uno.

**Hallazgo principal**: la ACF del error de síntesis (`e_t = z_t - ze_t`) sale significativamente fuera de la banda de 95% en el rezago 1 (≈0.5-0.6) y de nuevo en 3-4, **en ambos lenguajes y en ambas condiciones iniciales** — reproducible, no es ruido de una corrida particular. Se explicó por qué es el comportamiento *esperado* (no un fallo de ajuste): `e_t` es la diferencia de dos realizaciones independientes del mismo AR(2), así que hereda su misma estructura de autocorrelación; solo el error de predicción a un paso (no el de síntesis libre) debería salir blanco. También se notó que el MSE por horizonte (N=5,10,15) no crece monótonamente en ninguno de los dos lenguajes — artefacto de promediar pocos puntos de una sola realización, no una mejora real del modelo con horizontes largos. El resto de figuras (PACF, espectro, series sintetizadas) se ven como se espera de un AR(2) estacionario con raíces complejas y son visualmente casi idénticas entre MATLAB y Julia (coincide la parte determinística; difiere la realización estocástica).

Actualizado: [conceptos/ecuaciones-yule-walker.md](conceptos/ecuaciones-yule-walker.md) (nueva sección "Hallazgo al revisar las figuras").

## [2026-09-22] sintesis | Análisis del error para el informe: bug del espectro corregido, tablas exactas en MATLAB y Julia

El usuario pidió separar el análisis del error (punto 4 de la actividad) para pegarlo en su informe. Al redactarlo se detectó que **faltaba el espectro de potencia del error** (punto 4-iii): la función `analyzeError`/`analyze_error` solo calculaba estadística descriptiva y ACF. Se añadió un periodograma manual (DFT directa, sin toolbox/paquete extra — `fft` base en MATLAB, suma manual en Julia para no añadir FFTW como dependencia) como tercer panel de las figuras `04_error_*`/`05_error_*` en ambos scripts. Al graficarlo apareció un segundo bug menor: el punto `f=0` (componente DC, ≈0 tras centrar la señal) colapsaba la escala logarítmica del periodograma — corregido excluyéndolo del rango graficado.

Se re-corrieron ambos scripts tras cada fix (2 iteraciones) y se capturaron los valores exactos de ACF (antes solo estimados a ojo de las figuras) agregando un `fprintf`/`println` temporal del vector `r_e`. Con eso se armaron las tablas completas de estadística descriptiva + ACF para MATLAB y Julia (ambas condiciones iniciales), documentadas en [conceptos/ecuaciones-yule-walker.md](conceptos/ecuaciones-yule-walker.md). Se confirmó que el periodograma del error tiene un patrón no plano (más potencia en frecuencias bajas) en ambos lenguajes, consistente con la ACF. También se notó que Julia marca más rezagos significativos (6, 7, a veces 8) que MATLAB (solo 1, 3, 4) — variabilidad muestral esperada de una sola realización de ruido de N=100, no una discrepancia entre lenguajes; si acaso refuerza que el error nunca sale blanco, con cualquier semilla.

Actualizado: [conceptos/ecuaciones-yule-walker.md](conceptos/ecuaciones-yule-walker.md) (sección "Análisis del error de síntesis" reescrita con tablas exactas en ambos lenguajes y la corrección del periodograma documentada).

## [2026-09-22] sintesis | Redacción completa de la Activity no. 1 para el informe (puntos 1, 2, 3, 5)

El usuario pidió terminar de redactar el resto de la actividad (ya se había hecho el punto 4, error de síntesis, en la entrada anterior). Se capturaron valores exactos adicionales agregando `fprintf` temporales al script de MATLAB: precisión completa de `φ` (6 decimales), raíces características del polinomio `1-φ1·x-φ2·x²` (vía `roots`, para verificar estacionariedad numéricamente en vez de solo describirla cualitativamente), y el pico exacto del espectro teórico (frecuencia y magnitud). Se re-corrió una vez más para capturarlos.

Se redactaron los puntos 1 (estimación AR(p) + verificación de estacionariedad por raíces complejas), 2 (varianza y espectro del modelo, con la coincidencia numérica entre el ángulo de las raíces y la frecuencia del pico espectral como chequeo de consistencia), 3 (síntesis con dos condiciones iniciales, descripción cualitativa de las Figuras 3) y 5 (tabla de MSE por horizonte en MATLAB y Julia, con la misma explicación de no-monotonicidad ya dada para el punto 4). Reestructurada la página en `## Resultados de la Activity no. 1, por punto` con subsecciones `### 1`–`### 5` (el punto 4 se re-anidó de `##` a `###` para mantener jerarquía consistente, y sus sub-secciones de `###` a `####`).

Actualizado: [conceptos/ecuaciones-yule-walker.md](conceptos/ecuaciones-yule-walker.md) — página ahora cubre los 5 puntos de la actividad con valores numéricos exactos y verificados en ambos lenguajes.

## [2026-09-22] lint | Activity no. 1 de M7 marcada completa en pendientes.md

Con los 5 puntos ya redactados y documentados, se actualizó la fila de `estudio/pendientes.md` de "resuelto (falta revisar p y redactar informe)" a "completa" — el texto del informe ya está escrito y solo falta que el usuario lo pegue en su entrega y confirme el orden p=2.

Actualizado: [estudio/pendientes.md](estudio/pendientes.md).

## [2026-09-22] ingest | Informe Word de la Activity no. 1, con marco teórico extendido para principiante

El usuario pidió el informe en Word, más detallado en la parte teórica, aclarando que es nuevo en el tema. Se generó `Practicas/Actividad 1 Yule Walker/Informe_Actividad1_YuleWalker.docx` (14 páginas) con el skill `docx`: portada, introducción, objetivos, marco teórico de 12 subsecciones (procesos estocásticos, estacionariedad, ACF, AR(p), derivación completa de Yule-Walker paso a paso, PACF + Levinson-Durbin, raíces características y estacionariedad, varianza/espectro, síntesis, periodograma, asimetría/curtosis, y la justificación teórica completa de por qué el error de síntesis no es blanco), metodología, los 5 puntos de resultados con las 6 figuras de MATLAB (a pedido del usuario, elegido como corrida "oficial" del informe frente a Julia o ambas) y todas las tablas ya calculadas en sesiones anteriores, discusión/conclusiones, referencias y anexo.

**Dependencias faltantes instaladas con permiso explícito** (mismo patrón que MiKTeX/Julia en sesiones previas): Node.js (`winget install OpenJS.NodeJS.LTS`, para la librería `docx`) y LibreOffice (`winget install TheDocumentFoundation.LibreOffice`, para convertir el `.docx` a PDF/imágenes y revisarlo visualmente antes de entregarlo — `soffice.py` del skill falló en Windows por asumir sockets Unix, se llamó a `soffice.exe` directo).

**3 bugs de formato encontrados y corregidos durante la revisión visual página por página**: (1) dos fórmulas multilínea usaban `"\n"` dentro de un `TextRun` — Word lo ignora y las junta en una sola línea (advertencia explícita de la guía del skill, pasada por alto la primera vez) — corregido con `TextRun({break: 1})`; (2) la lista numerada de la sección de Metodología continuaba la numeración de la lista de Objetivos (empezaba en "6." en vez de "1.") por compartir la misma `reference` de `numbering` — corregido con dos referencias de numeración independientes; (3) la tabla de ACF (12 columnas, rezagos 0-10) partía los valores en dos líneas por columnas demasiado angostas, y además le faltaba la negrita en los valores significativos que el texto decía que tendría — se reescribió como tabla transpuesta (rezago por fila) con negrita condicional automática.

Actualizado: [conceptos/ecuaciones-yule-walker.md](conceptos/ecuaciones-yule-walker.md) (nueva sección "Informe entregable"), [modulos/m7-modelado-identificacion.md](modulos/m7-modelado-identificacion.md), [estudio/pendientes.md](estudio/pendientes.md) (Activity no. 1 → "entregada").

## [2026-09-22] ingest | Segunda versión del informe en formato IEEE (doble columna)

El usuario pidió el mismo informe también en formato IEEE. Se generó `Informe_Actividad1_YuleWalker_IEEE.docx` (4 páginas): título/autor/afiliación a una columna, luego cuerpo a dos columnas (`SectionType.CONTINUOUS` en docx-js para no forzar salto de página entre ambos bloques), Times New Roman 10pt, Resumen/Índice de Términos, secciones I-V numeradas con números romanos, subsecciones A-K en el marco teórico, "Fig. n"/"TABLE n" con la convención de caption arriba/abajo de IEEE, referencias `[n]` con sangría francesa. Mismo contenido que la versión Word extensa, condensado a la densidad típica de un paper (motivo: varios entregables del programa, M7 y M8, piden explícitamente "formato IEEE doble columna" — confirmado como estándar de facto de la maestría).

Se reutilizó el patrón de verificación visual (build → PDF con LibreOffice → JPEG por página → revisión) y **reapareció el mismo bug de la tabla ACF** (12 columnas) que en la versión Word — la columna IEEE es aún más angosta (~3.5in) así que el problema era peor. Se resolvió con la misma solución (tabla transpuesta, rezago por fila) ya usada antes, reutilizada tal cual.

Actualizado: [conceptos/ecuaciones-yule-walker.md](conceptos/ecuaciones-yule-walker.md) (nueva subsección "Versión en formato IEEE"), [estudio/pendientes.md](estudio/pendientes.md) (menciona ambas versiones).

## [2026-09-22] ingest | Assignment no. 1 de `02_LTI_systems.pdf` resuelto (MATLAB + Julia)

El usuario mostró las 3 slides del Assignment no. 1 (9 problemas: autocorrelación manual, simulación AR(2), propiedades de sistemas, convolución/respuesta al escalón, LCCDE, periodicidad, respuesta en frecuencia, transformadas de Fourier de dos ventanas) y pidió resolverlo en MATLAB y Julia, en `Practicas/Assignment no. 1/{matlab,julia}/`.

Se escribieron `assignment1.m` y `assignment1.jl`, cubriendo los 9 problemas en orden: los numéricos (1,2,4,5,7,8,9) con simulación/cálculo directo más verificación cerrada-vs-numérica donde aplica; los puramente analíticos (3, 6) resueltos en `disp`/`println` con la justificación completa. **Discrepancia detectada en el enunciado del problema 2**: pide simular N=300 en (a) pero comparar contra N=200 en (b) sin haberlo generado — se generaron N=70, N=200 y N=300 para que la comparación tenga sentido tal como está escrita.

**2 bugs reales encontrados y corregidos durante el desarrollo/verificación en MATLAB** (antes de tocar Julia): (1) dos funciones locales (`simulateAR2`, `acfEst`) quedaron definidas en medio del script, violando la regla de MATLAB de que las funciones locales de un script deben ir todas al final — se movieron a la sección de funciones auxiliares; (2) en el problema 9, la función anónima `Rfun = @(w) arrayfun(@(wi) evalR(wi,M9), w9freq)` capturaba `w9freq` del scope exterior en vez de usar su propio parámetro `w` — dio una diferencia de 5.0 respecto al cálculo directo (en vez de ~1e-15) hasta corregirla a `arrayfun(@(wi) evalR(wi,M9), w)`. La traducción a Julia corrió sin errores a la primera (reutilizando el entorno de paquetes ya instalado en `Actividad 1 Yule Walker/julia/` vía `--project=`), con el mismo patrón de verificación numérica dando ~1e-15 en todos los problemas.

Ambos scripts probados de punta a punta (`matlab -batch` y `julia --project=`), 11 figuras generadas y revisadas visualmente por lenguaje (PACF/dispersión de P1, ACF de P2, propiedades P3 solo texto, escalón P4, LCCDE P5, periodicidad P6, respuesta en frecuencia P7, ventanas P8-P9).

Actualizado: [conceptos/sistemas-lti-discretos.md](conceptos/sistemas-lti-discretos.md) (nueva sección "Assignment no. 1 resuelto" con resumen de las 9 respuestas), [modulos/m7-modelado-identificacion.md](modulos/m7-modelado-identificacion.md) (nueva entrada de trabajo derivado), [estudio/pendientes.md](estudio/pendientes.md) (Assignment no. 1 → resuelto).

## [2026-09-22] ingest | Informe Word del Assignment no. 1 (marco teórico + 9 resultados)

El usuario pidió el informe de este assignment también. Se generó `Informe_Assignment1_LTI.docx` (13 páginas) con el mismo flujo que el informe de Yule-Walker (skill `docx` + verificación visual página por página con LibreOffice): portada, introducción, objetivos, marco teórico de 9 subsecciones, metodología, resultados de los 9 problemas con las 11 figuras y todas las tablas, discusión/conclusiones, referencias, anexo.

**Corrección de estilo tras la primera revisión visual** (no un bug de renderizado, sino una elección de notación pobre): varias fórmulas usaban sintaxis tipo LaTeX cruda copiada mentalmente del enunciado (`Σ_{k=0}^{N}`, `e^{jω}`), que Word muestra tal cual como texto con llaves y guiones bajos — se ve como código, no como una fórmula tipeada. Se reescribieron todas: sumatorias sin límites explícitos en el símbolo (el rango se describe en la prosa o entre paréntesis junto al símbolo, p. ej. "Σ(zₜ-z̄)(zₜ₊ₖ-z̄)  (t=1,…,N-k)"), y exponentes entre paréntesis en vez de llaves (`e^(jω)` en vez de `e^{jω}`) — mismo criterio de notación ya usado en el informe de Yule-Walker, aplicado esta vez de forma sistemática con un `sed` sobre el script antes de la corrida final.

Actualizado: [conceptos/sistemas-lti-discretos.md](conceptos/sistemas-lti-discretos.md) (nueva sección "Informe entregable"), [estudio/pendientes.md](estudio/pendientes.md) (menciona el informe).

## [2026-09-22] ingest | Versión IEEE del Assignment no. 1 + corrección de datos de autor en ambos informes IEEE

El usuario pidió la versión IEEE del informe del Assignment no. 1 y, en el mismo mensaje, dio su nombre completo y correo institucional (Efraín Adolfo Alvarado Plasencia, `efrain.alvarado@ucuenca.edu.ec`) — hasta ahora la portada de los informes solo tenía "Efraín Alvarado" sin correo.

Se generó `Informe_Assignment1_LTI_IEEE.docx` (4 páginas, doble columna) reutilizando las funciones auxiliares del script IEEE de Yule-Walker, esta vez escribiendo las fórmulas con paréntesis desde el inicio (sin necesitar el paso de corrección de notación de la versión Word). Verificado visualmente página por página, sin bugs nuevos.

Se aprovechó para corregir la portada de **ambos** informes IEEE (este y el de Yule-Walker) con el nombre completo y el correo, regenerando y reverificando la portada del de Yule-Walker (`Informe_Actividad1_YuleWalker_IEEE.docx`) antes de reenviarlo.

Actualizado: [conceptos/sistemas-lti-discretos.md](conceptos/sistemas-lti-discretos.md) (nueva subsección "Versión en formato IEEE"), [conceptos/ecuaciones-yule-walker.md](conceptos/ecuaciones-yule-walker.md) (nota de corrección de autor), [estudio/pendientes.md](estudio/pendientes.md) (menciona ambos informes del Assignment no. 1).

## [2026-09-22] ingest | Ambos informes en LaTeX real (IEEEtran) + hallazgo: los .docx largos desaparecieron

El usuario pidió los dos informes (Yule-Walker y Assignment no. 1) en LaTeX. Se escribieron `Informe_Actividad1_YuleWalker.tex` e `Informe_Assignment1_LTI.tex` (clase `IEEEtran`, mismo contenido que las versiones IEEE en Word pero con matemática LaTeX real vía `amsmath` — ecuaciones numeradas, referenciables con `\eqref`, sin el paso de corrección de notación que hizo falta en Word). Compilados con `pdflatex` (MiKTeX, ya instalado en sesiones previas), 2 pasadas cada uno para resolver referencias cruzadas.

**Un ajuste real tras la primera compilación** del Assignment no. 1: la ecuación de $W(e^{j\omega})$ generaba un *overfull hbox* (línea demasiado larga para la columna angosta de IEEEtran) — se partió en dos líneas con el entorno `multline`. La tabla de ACF de 11 rezagos (que en Word necesitó una tabla transpuesta para no verse cortada) se resolvió más simple en LaTeX con el entorno `table*` (que ocupa las dos columnas), sin perder precisión ni necesitar reformatear.

**Hallazgo al revisar las carpetas antes de limpiar los archivos auxiliares de LaTeX**: en ambas carpetas, el `.docx` largo (no-IEEE) ya no está — en su lugar hay un `.odt` con el mismo nombre base, con fecha anterior a esta sesión (22:31 para Yule-Walker). Todo indica que el usuario abrió esos `.docx` en LibreOffice Writer (instalado en esta misma sesión para verificar los informes) y los guardó, quedando convertidos a ODT. No se tocaron esos archivos ni se intentó "recuperar" el `.docx` — se le avisó al usuario para que decida.

Actualizado: [conceptos/ecuaciones-yule-walker.md](conceptos/ecuaciones-yule-walker.md) (nueva sección "Versión en LaTeX real" + nota del `.odt`), [conceptos/sistemas-lti-discretos.md](conceptos/sistemas-lti-discretos.md) (misma estructura).

## [2026-09-23] ingest | Taller 1 de M8 (Docker + ot-lab): reinstalación del entorno, laboratorio verificado y ejercicios resueltos

El usuario pidió revisar Docker y WSL. Se encontró que el entorno del registro del 9-sep ya no existía: no había ninguna distro en WSL y *Plataforma de máquina virtual* estaba deshabilitada. Se reinstaló: `wsl --install --no-distribution` + reinicio, Ubuntu 26.04 y la integración de Docker con Ubuntu activada en `settings-store.json`. Después se ingirió `Taller1_Docker_otlab_INI.pdf` (35 diapositivas; su gemelo `taller 1 Gestion de contenedores de docker.pdf` no tiene capa de texto) y el taller se resolvió completo en la misma sesión:

- **ot-lab** clonado en `~/ot-lab` (WSL): 9/9 servicios en *Up* y 4/4 comprobaciones superadas (Modbus `[25, 72, 0]`, `Tanque1.Nivel` 59.6, Conpot "S7-200"), además de pub/sub MQTT y webs con HTTP 200.
- **Tres problemas del compose**: puerto 50000 reservado por Windows (→ `4850:50000`); **puertos de Conpot erróneos en los 3 compose del repositorio** (publicaban 502/102/80/161, pero escucha en 5020/10201/8800/16100); la red se llama `ot-lab_ot-lab`, así que los `--network ot-lab` de la diapositiva 31 y de la guía fallan.
- **Ejercicios 1–3**: imagen `ubuntu_ot:v1` (120 MB), 5 nodos con ping por nombre, retos A/B (el B muestra que las bridge distintas están aisladas también por IP) y `T1_evidencias.tgz`. Hallazgo: con `sleep infinity` tal cual la diapositiva, `07_compose.log` sale vacío; se agregó un `echo` al arrancar.
- Entregables y nota para el profesor en `M8_Informatica Industrial/Taller1_entrega/`. **Falta el `docker push`**, que requiere la cuenta del usuario. No se pudo crear la nota como Claude Doc (se denegó el permiso para escribir en el servicio externo); quedó como `.md` local.

Páginas creadas: [[taller-1-docker]], [[contenedores-docker]]. Actualizadas: [entidades/entorno-ot-lab-docker.md](entidades/entorno-ot-lab-docker.md) (reescrita con el estado actual y la historia), [entidades/banco-de-control-ot-lab.md](entidades/banco-de-control-ot-lab.md) (Conpot simula un S7-200, no un S7-300), [modulos/m8-informatica-industrial.md](modulos/m8-informatica-industrial.md), [index.md](index.md), [estudio/pendientes.md](estudio/pendientes.md).

## [2026-09-23] ingest | Taller 1 de M8: imagen publicada en Docker Hub

`docker push` de `chino111160/ubuntu_ot:v1` (ya había sesión iniciada en Docker Desktop). Se verificó borrando la etiqueta local y volviéndola a bajar de Hub; el repositorio es público. Se agregó `04_push.log` a las evidencias y se re-empaquetó `T1_evidencias.tgz` (también copiado a `Taller1_entrega/`). Actualizado: [[taller-1-docker]], [index.md](index.md), [estudio/pendientes.md](estudio/pendientes.md).

## [2026-09-23] ingest | Taller 1 de M8: ingreso a Ignition y capturas

Ingreso a Ignition automatizado con Playwright (contenedor `mcr.microsoft.com/playwright/python` en la red `ot-lab_ot-lab`). Tres ajustes hasta que funcionó: Ignition nunca queda con la red inactiva (conexiones abiertas), así que hubo que esperar a `load`; el "Log In" de la cabecera es un enlace, no un botón; y el login es de dos pasos, además de que un patrón `log ?in` coincidió con "EXIT LOGIN". Resultado: sesión `admin` en Ignition standard 8.3.9, gateway vacío. En esta versión **no aparece el diálogo de Quick Start** que describe la diapositiva 32. Capturas reales de Windows Terminal hechas con `PrintWindow`, porque las ventanas lanzadas desde segundo plano abren minimizadas. Entregable del Taller 1 completo, solo falta subirlo. Actualizado: [[taller-1-docker]], [estudio/pendientes.md](estudio/pendientes.md).

## [2026-09-23] ingest | M8 — Taller4_otlab_puesta_en_marcha_INI.pdf: recorrido explicado del cap. 4 + fix del puerto de Conpot

El usuario pidió "desarrollar este PDF paso a paso, explicado muy detalladamente" porque es nuevo en el tema — sobre el laboratorio `ot-lab` que ya estaba en marcha desde las tres entradas anteriores (9/9 contenedores llevaban 5-10 h `Up`). Se identificó primero que este PDF (36 diapositivas, "TALLER 4 · GUÍA DEL DOCENTE" pero mismo contenido que la sección D del Taller 1) es una versión ampliada del mismo capítulo 4 de la guía, con una comprobación 5 nueva (Ignition). En vez de reinstalar, se usó el laboratorio ya corriendo para recorrer en vivo las 5 comprobaciones, explicando cada concepto desde cero (qué es un contenedor, Modbus vs. OPC UA, honeypots, modo trial de Ignition).

**Hallazgo real durante la comprobación 4**: `docker-compose.windows.yml` ya tenía el mapeo correcto de Conpot (`"18800:8800"`, con comentario explicando el bloqueo `ERR_UNSAFE_PORT` de Chrome en el puerto 10080 — corrección que databa de una sesión anterior, ver [[entorno-ot-lab-docker]]), pero el contenedor **corriendo** seguía con el mapeo viejo (`10080:8800`): nunca se había recreado tras esa edición. Se corrigió con `docker compose -f docker-compose.windows.yml up -d --force-recreate conpot` (sin tocar los otros 8 servicios) — lección de proceso: editar un compose no basta, hay que recrear el servicio afectado.

Comprobaciones reverificadas: (1) 9/9 `Up`; (2) Modbus `[25, 72, 0]`, con explicación del desfase de offsets 0-based vs. la convención histórica `4xxxx`; (3) OPC UA `Tanque1.Nivel = 75.81`; (4) Conpot responde y ahora es visible en el navegador vía `localhost:18800`. La (5), Ignition, quedó con instrucciones dadas al usuario para confirmarla él mismo en su navegador — pendiente de confirmación.

Actualizado: [[taller-1-docker]] (nueva sección del recorrido), [[entorno-ot-lab-docker]] (detalle técnico del segundo fix de Conpot), [modulos/m8-informatica-industrial.md](modulos/m8-informatica-industrial.md), [index.md](index.md).

**Cierre same-day**: el usuario confirmó la comprobación 5 (entró a `localhost:8088` con `admin/lab1234!`) — las 5 comprobaciones de la lámina 27 del PDF quedan superadas. Actualizado: [[taller-1-docker]], [estudio/pendientes.md](estudio/pendientes.md).

## [2026-09-24] sintesis | M8 — prácticas de capítulo 5: Modbus/OPC UA, SCADA en Ignition, Wireshark, seguridad con Conpot

El usuario pidió explorar de inmediato, sobre el laboratorio `ot-lab` ya en marcha, las 4 áreas que el propio Taller 4 anuncia como "próximas sesiones" (lámina 36): profundizar Modbus/OPC UA, construir una pantalla SCADA, capturar tráfico con Wireshark, y practicar seguridad con el honeypot. Se hizo todo en la misma sesión, explicando cada paso para alguien nuevo en el tema.

**Modbus/OPC UA**: se escribió `Tanque1.Valvula` (aceptado) y se intentó escribir `Tanque1.Nivel` (rechazado, `BadUserAccessDenied` — los permisos viven en el nodo OPC UA). Se escribió directamente un holding register de `modbus-sim` sin ninguna verificación de por medio — demostración concreta de que Modbus no tiene control de acceso. Se armó y envió a mano, con un socket TCP crudo en PowerShell (sin librería), una petición Modbus completa de 12 bytes, decodificando la respuesta byte a byte.

**SCADA con Ignition**: primera pantalla construida de punta a punta (servidor OPC UA propio → conexión en Ignition → tag → `Numeric Label` en vivo), guiada únicamente por capturas de pantalla del usuario (Ignition Designer es una app de escritorio, sin acceso directo). Se resolvieron dos errores reales: `Error_Configuration` por no completar la selección del nodo OPC en el navegador, y un fallo al arrastrar 2 tags de distinto tipo de dato seleccionados a la vez.

**Wireshark**: instalado en Windows vía `winget`, pero su instalador silencioso omitió Npcap (el driver de captura) — se instaló aparte, a mano. Hallazgo de red real: el tráfico a `localhost` en WSL2 es invisible para cualquier captura del lado Windows (ni siquiera la interfaz de loopback especial de Npcap lo vio, posiblemente por falta de reinicio del equipo). Se resolvió capturando dentro de la red Docker con `netshoot`+`tcpdump` — con dos intentos fallidos antes de descubrir que un contenedor de captura en la misma red bridge no ve tráfico entre otros dos contenedores; hace falta `--network container:<contenedor>` para compartir la interfaz de uno de los extremos reales de la conversación. El `.pcap` resultante se abrió y decodificó (`Decode As → MBTCP`) en el Wireshark de Windows.

**Seguridad con Conpot**: un escaneo `nmap -sV` (usando los puertos internos correctos tras un primer error con los puertos publicados al host) no identificó el servicio con certeza, pero dejó una firma clara en el log (HTTP/1.0 sin headers, datos Modbus inválidos) frente a una petición legítima. Efecto colateral real no buscado: el escaneo dejó conexiones a medio terminar que colgaron por completo el HTTP de Conpot (arquitectura de un solo hilo cooperativo) — recuperado con `docker compose restart conpot` sin afectar los otros 8 servicios. Ciclo completo de incidente en miniatura: reconocimiento → efecto colateral → detección → respuesta → verificación.

Páginas creadas: [[protocolos-modbus-opcua-practica]], [[seguridad-en-redes-ot]]. Actualizado: [[taller-1-docker]] (nueva sección "Capítulo 5"), [[entorno-ot-lab-docker]] (Wireshark/Npcap/Ignition Designer instalados, hallazgo de captura en WSL2), [modulos/m8-informatica-industrial.md](modulos/m8-informatica-industrial.md), [index.md](index.md).

## [2026-09-27] ingest | M6 — Práctica 2: shield Arduino con buck TPS562201, contorno y headers verificados en Altium

Sesión larga guiando al usuario paso a paso dentro de Altium Designer (que corre en su máquina, fuera de mi control directo — todo por indicaciones y capturas de pantalla) para desarrollar la Práctica 2 real de M6: shield de Arduino Uno con regulador buck TPS562201 (12V→5V) y banco de 2 LED de alta potencia a 12V. Se generó primero `BOM_y_calculos_practica2.md` (mismo rigor que la Práctica 1) verificando contra datasheets reales: divisor de realimentación del TPS562201 (Rfbt=56.2k/Rfbb=10k → 5.08V con VFB=768mV real), datasheet del LED Cree XLamp MK-R (no Luminus como sugería el nombre de búsqueda inicial), e inductor Murata DFE252012PD-3R3M=P2.

El contorno de la placa (2600×2100 mil con dos chaflanes) se resolvió con una técnica de calibración por píxeles: se identificó que las cotas de la guía coinciden con el dibujo de referencia estándar de la comunidad Arduino (Matthew Beckler), se renderizó el PDF a 600 DPI y se midieron los píxeles con Python (Pillow/numpy), calibrando contra las 4 perforaciones de montaje con coordenadas explícitas — resultado verificado por doble chequeo matemático (suma de cotas = altura total) y coincidencia exacta con las etiquetas legibles de la guía. El contorno se importó a Altium como DXF generado con `ezdxf` (un DXF escrito a mano fue rechazado por el importador — le faltaban secciones obligatorias).

Se resolvieron en vivo varios problemas de flujo de trabajo en Altium 26: el comando correcto es `Edit → Jump → New Location` (no "Location" a secas); "Place → Object From File" es para objetos OLE, no DXF (el correcto es `File → Import → DXF/DWG`); la búsqueda del panel Components normal no alcanza partes reales, hace falta el enlace "Manufacturer Part Search"; y SnapEDA bloqueó el acceso con un chequeo anti-bot de Cloudflare persistente, así que se abandonó esa vía en favor de Manufacturer Part Search (que si trae MPN reales con símbolo+footprint juntos). También se instalaron Git y Python+ezdxf+Pillow vía winget/pip durante la sesión.

Estado al cierre: contorno definido y verificado, J1–J4 colocados y verificados uno por uno (posiciones exactas confirmadas: J1 8-pin en (1100,100), J2 6-pin en (2000,100), J3 10-pin en (740,2000), J4 8-pin en (1800,2000)), U1 (TPS562201DDCT) colocado en el esquemático con footprint real, L1 guardado en la librería local con colocación en curso. Quedan pendientes: D1/D2, Cin/Cbst/Cout, Rfbt/Rfbb, P1, símbolos de J1-J4, conexionado, footprints de PCB para U1/L1/LED, ruteo, DRC/ERC, Draftsman e informe. El usuario corrigió el tono de las respuestas (voseo argentino inapropiado — usuario ecuatoriano, usar "tú"), guardado como memoria de feedback.

Página creada: [[practica-2-shield-arduino-tps562201]]. Actualizado: [modulos/m6-diseno-electronico-sistemas-embebidos.md](modulos/m6-diseno-electronico-sistemas-embebidos.md), [index.md](index.md).

## [2026-09-29] query | Reconciliación con la sesión fork: Práctica 2 estaba mucho más avanzada de lo registrado

El usuario tiene dos sesiones de chat separadas con el mismo nombre "M6_Diseno electronico y sistemas embebidos" (una y su "(fork)"), ambas operando sobre los mismos archivos reales del proyecto Práctica 2 en disco. Preguntó si se podían fusionar sin perder información; se explicó que no existe fusión nativa de conversaciones, pero que no hace falta porque lo importante ya vive en `wiki/` — y se ofreció revisar la sesión fork para confirmar que no faltara nada.

Al revisar el historial de la sesión fork (823 mensajes, vía `list_events`) se encontró que esa sesión completó, el 28-sep, todo lo que en la entrada anterior de este log quedó marcado como pendiente: esquemático completo, ruteo, y un informe técnico completo en Word. Se verificó contra el DRC real en disco (`Design Rule Check - Practica_2.drc`, 28-sep 13:31): **0 violaciones eléctricas**, solo 4 cosméticas de silk-to-solder-mask en Rfbb/Rfbt. También existen ya el BOM, las vistas 2D/3D, y el ZIP de entrega para ENOVA. Queda pendiente del lado del usuario solo exportar el informe a PDF (la automatización de Word desde Claude Code falló) y confirmar la fecha con el profesor.

Se corrigió [[practica-2-shield-arduino-tps562201]] para reflejar el estado real y verificado (antes decía incorrectamente que faltaban D1/D2, Cin/Cbst/Cout, Rfbt/Rfbb, ruteo y DRC — todo eso ya estaba hecho en la otra sesión). Se documentó también, como aviso general, que ambas sesiones comparten los mismos archivos de proyecto en disco y por eso hay que verificar el estado real en disco antes de asumir que una sola conversación refleja el progreso completo de un proyecto de Altium compartido entre sesiones.

Además, en esta misma sesión se detectó y corrigió un error propio: un `git commit` sin restringir a rutas se llevó de encima 116 archivos que ya estaban en el índice de git desde antes (renombrados de M6, artefactos de compilación de LaTeX de la tesis, HTML guardados de M7), no solo los 4 archivos del wiki que se querían commitear. Corregido con `git reset --soft HEAD~1` (no se perdió nada) y un commit nuevo acotado por ruta.

Actualizado: [[practica-2-shield-arduino-tps562201]] (sección de estado reescrita completa).

## [2026-09-29] ingest | Actividad no. 2 de M7 resuelta y verificada (mínimos cuadrados, MATLAB + Julia + informe IEEE en LaTeX)

Se resolvió la Activity no. 2 de `03_parametricModeling.pdf` (slides 26–27): aproximar $y_0=\tan(u_0\cdot0.9\cdot\pi/2)$ mediante un modelo polinomial $\hat y(t)=\sum_i\theta_iu_0^i(t)$, lineal en los parámetros pese a no serlo en la entrada, estimado por mínimos cuadrados ordinarios. Flujo completo: explicación paso a paso en español no técnico (a pedido explícito, el usuario es nuevo en el tema), script MATLAB verificado en modo headless (`matlab -batch`, corregido un warning de interpretación LaTeX en un `ylabel`), y script Julia — que primero falló por completo con `Plots.jl` bloqueado por una política de **Windows Smart App Control** nueva en el equipo (no estaba presente el 22-sep, durante la Actividad 1). El usuario mismo reescribió el script de Julia para usar solo biblioteca estándar + exportación a CSV, graficando con un script auxiliar en Python — resultado verificado: coeficientes `θ̂` y ECM idénticos a MATLAB hasta la precisión reportada, y las tres figuras coincidentes punto a punto.

Hallazgo central para el informe: el ECM decae de forma prácticamente geométrica al aumentar el orden `n` (de 0.438 en n=1 a 6.2e-5 en n=8, sin estancamiento), porque `tan(x)` es analítica en el dominio evaluado y el polinomio LS actúa como una serie de Taylor truncada y reajustada — a diferencia de la Actividad 1 (sistema con ruido, donde exceder el orden verdadero produce sobreajuste), aquí no hay ese límite porque `y0` es determinística. El error se concentra sistemáticamente cerca de `u0≈1`, donde la curvatura de `tan` es mayor.

A pedido explícito del usuario ("dame ahora el Assignment no. 1 y el Yule Walker en LaTeX" fue la sesión anterior; esta vez "dame el informe en tex pero para formato IEEE"), el informe se entregó directamente en LaTeX/IEEEtran (sin pasar por Word primero, a diferencia de la Actividad 1) — 3 páginas, compilado con `pdflatex` dos pasadas, corregidas dos advertencias de overfull hbox (una ecuación partida en dos, una tabla de 9 columnas movida a `table*` a dos columnas), verificado visualmente página por página antes de entregar.

Archivos: `M7_Modelado e identificacion/Practicas/actividad 2/{matlab,julia}/actividad2_minimos_cuadrados.{m,jl}`, `Informe_Actividad2_MinimosCuadrados.{tex,pdf}`.

Página actualizada: [[conceptos/metodo-minimos-cuadrados]] (sección "Activity no. 2" reescrita con resultados reales y verificados, antes solo mencionaba el script `idEx.m` sin resolver). Actualizados también: [modulos/m7-modelado-identificacion.md](modulos/m7-modelado-identificacion.md), [estudio/pendientes.md](estudio/pendientes.md) (Activity no. 2 marcada entregada; Assignment no. 2 reclasificado como "parcialmente abierto").

Nota de entorno guardada en memoria (fuera del wiki, para futuras sesiones): el bloqueo de Smart App Control a `Plots.jl` es sistémico en este equipo — el patrón a seguir en scripts de Julia futuros es stdlib + CSV + Python para graficar, no reintentarlo con `Plots.jl` directamente.

## [2026-09-30] query + ingest | M8 — repaso de Taller 1 (Bloques A-D) e incidente real: 3/9 servicios de ot-lab caídos por compose equivocado

Sesión iniciada como auditoría ("¿qué falta en M8?"): se confirmó que todo lo detectado como faltante ya había sido ingerido en sesiones previas (23/24-sep) — `taller-1-docker.md`, `contenedores-docker.md`, `entorno-ot-lab-docker.md` y `banco-de-control-ot-lab.md` ya cubrían el Taller 1 completo, el `Taller4_otlab_puesta_en_marcha_INI.pdf` y las prácticas de capítulo 5. El usuario pidió entonces un repaso completo del Taller 1, bloque por bloque (A: conceptos VM vs. contenedor, cliente/daemon/registro, imágenes/capas; B: volúmenes y redes, profundizado dos veces a pedido explícito; C: Compose/YAML; D: instalación de ot-lab), explicado paso a paso por ser nuevo en el tema — sin hallazgos nuevos frente a lo ya documentado.

Al llegar al Bloque D, el usuario pidió verificar si el laboratorio ya estaba instalado en su equipo. Se encontró que sí, pero con **3 de 9 servicios caídos**: `mosquitto` y `modbus-sim` en `Exited (127)` (referencia de bind mount interna de Docker Desktop/WSL2 colgada tras algún reinicio), y `node-red` en reinicio en bucle (**96 reinicios**, `EACCES` por una carpeta `nodered-data` creada por Docker como `root:root` en vez de con el volumen con nombre correcto). Causa raíz (vía `docker inspect`, comparando fechas de creación de contenedores y tipos de mount): alrededor del 26-sep, `node-red` y `fuxa` se habían recreado usando `docker-compose.yml` (versión Linux/macOS, bind mounts) en vez de `docker-compose.windows.yml` (la correcta para este equipo, volúmenes con nombre). Se verificó que no había trabajo real en riesgo (la carpeta bind de FUXA y el volumen con nombre sin usar tenían el mismo contenido "de fábrica", con marcas de tiempo a menos de 2 h de diferencia el mismo día) antes de corregir con `docker compose -f docker-compose.windows.yml up -d --force-recreate mosquitto modbus-sim node-red fuxa`. Resultado: 9/9 en *Up*, `ignition` y `node-red` en `(healthy)`.

Actualizado: [[entidades/entorno-ot-lab-docker]] (nueva sección con el incidente, fuentes, fecha de estado), [index.md](index.md).

## [2026-09-30] ingest | M8 — Taller 5 completo (Modbus, OPC UA, SCADA, tráfico, honeypot), resuelto por el usuario paso a paso

Nueva fuente: `Taller2_Practicas_guiadas_otlab_INI.pdf` (70 diapositivas; título interno "Taller 5 — Guía del docente", mismo desajuste nombre-de-archivo/título-interno que ya se vio con `Taller4_...`). El usuario pidió, tras un repaso conversacional del contenido, hacer las 5 prácticas él mismo tecleando cada comando en su terminal (no que Claude las ejecutara), con explicación paso a paso por ser nuevo en el tema — un cambio de modalidad respecto a las sesiones previas del taller.

**Bloque 1 (Modbus)**: práctica 1a con el "PLC del ejemplo" y los dos retos completos (bits: parada de emergencia atómica con FC 15; palabras: modo verano con FC 16, más la pregunta de valores fuera de rango — confirmado con evidencia real que **pymodbus** rechaza `write_register(2, 70000)` antes de enviar nada, no el esclavo). Práctica 1b: `monito.st` subido a OpenPLC vía su API HTTP directamente (sin diálogo de archivo del navegador), maestro Modbus configurado y confirmado sondeando cada 100 ms con `docker logs` en DEBUG. **Hallazgo no buscado**: al reconfigurar `server.json` sin detener antes el programa de OpenPLC, un coil leyó un valor distinto al declarado porque OpenPLC (otro maestro activo) lo reescribió casi al instante — interferencia real de dos maestros compitiendo por el mismo esclavo.

**Bloque 2 (OPC UA)**: los 2 servidores verificados con cliente en contenedor (sin UaExpert, que pide cuenta); `Valvula` confirmada como única variable escribible; conexión `OPC_PLC` creada en Ignition con el asistente completo, llegando a 3/3 Connected Servers (reutilizando `opcua-py-lab` ya existente en vez de duplicar).

**Bloque 3 (SCADA)**: Device Connections a OpenPLC y ModbusSim, 3 tags OPC creados a mano (`HR1/HR2/HR3` → `[ModbusSim]HR1..3`), vista Perspective `PRINCIPAL` con 3 `Label`, verificada en una sesión web real (no en el Designer) con una escritura en vivo desde Python reflejándose en pantalla sin refrescar — el criterio de éxito exacto de la guía. El trial de Ignition expiró dos veces durante la sesión (ventanas de 2h), resuelto con "Log In to Reset".

**Bloque 4 (tráfico)**: captura de la firma de sondeo de OpenPLC (cada 100 ms exactos) con `netshoot`+`tshark`. Comparación cifrado vs. claro con dos conexiones OPC UA reales en Ignition (no UaExpert): sin cifrar se lee `Double: 76.88...` en texto plano; con `Basic256Sha256`/`SignAndEncrypt` (deshabilitando la conexión sin cifrar para no mezclar tráfico) solo son legibles 4 bytes de cabecera (`MSGF`), el resto es ilegible. Estadísticas de Wireshark real (Conversations, I/O Graph) mostrando la fase de handshake vs. el régimen periódico estable. `nmap` sobre `172.28.0.0/24` con 2 hallazgos reales: la lista de puertos de la guía omite el 1880 de Node-RED (aparece "sin servicios" sin estarlo), y el host `172.28.0.1` con casi todo abierto es la puerta de enlace del bridge de Docker, no un contenedor.

**Bloque 5 (honeypot)**: reconocimiento con `nmap --script modbus-discover,s7-info` contra los puertos internos reales de Conpot (5020/10201, no 502/102) — sin resultado de los scripts, pero el log reveló `Connection reset by peer`, la conexión se cortó a medio protocolo. Ataque simulado con `pymodbus` instalado nativo en WSL (`pip3 install pymodbus --break-system-packages`, corriendo fuera de la red de contenedores como pide la guía) contra el puerto publicado; excepción `134/2` correlacionada byte a byte con el log de Conpot (`04d2` hex = 1234 decimal, el mismo valor enviado). El origen registrado (`172.28.0.1`) resultó ser la misma puerta de enlace del hallazgo de `nmap` — mismo mecanismo de NAT visto desde dos ángulos distintos.

**Queda pendiente**: el bloque extra (+2h, FUXA y Node-RED con MQTT).

Página creada: [[entidades/taller-5-practicas-guiadas-otlab]]. Actualizado: [[conceptos/protocolos-modbus-opcua-practica]] (SCADA con Modbus, cifrado OPC UA en captura), [[conceptos/seguridad-en-redes-ot]] (correlación forense, hallazgo del NAT), [[entidades/entorno-ot-lab-docker]] (Python nativo + pymodbus instalados), [[entidades/banco-de-control-ot-lab]], [modulos/m8-informatica-industrial.md](modulos/m8-informatica-industrial.md), [index.md](index.md). Evidencia (scripts, salidas, capturas de pantalla, `.pcap`) en `M8_Informatica Industrial/Taller_2_entrega/`.

## [2026-10-01] ingest | M8 — Taller 5, bloque extra (FUXA + Node-RED + MQTT)

Completado el bloque extra del Taller 5 (`Taller2_Practicas_guiadas_otlab_INI.pdf`), que había quedado pendiente de la sesión del 30-sep. Sesión interrumpida a mitad de camino por un reinicio del equipo: Docker Desktop no arrancó solo, 2 de 9 servicios (`modbus-sim`, `mosquitto`) quedaron `Exited` y se recuperaron con `docker compose -f docker-compose.windows.yml up -d`; la configuración de FUXA y Node-RED sobrevivió intacta en sus volúmenes.

**FUXA** (SCADA open-source, `localhost:1881`): conexión ModbusTCP, tag `Nivel` enlazado a un Circular Gauge, probado en vivo en la vista `/lab` leyendo `72` directo del simulador.

**Node-RED** (`localhost:1880`): instalados `node-red-contrib-modbus` y `node-red-contrib-opcua`. Construida la cadena Modbus/OPC UA → Node-RED → MQTT → suscriptor externo. Hallazgo real documentado en detalle: el nodo `OpcUa-Client` lee el Node-ID desde `msg.topic` (no `msg.payload`, aunque sea lo intuitivo) y trae 3 salidas — con ninguna conectada a un `debug`, el nodo lee con éxito en silencio, sin error ni resultado visible (diagnosticado exportando el flujo a JSON para inspeccionar los `wires` reales en vez de confiar en el canvas visual). Los 3 Node-IDs de `Tanque1` (`ns=2;i=2/3/4` para Nivel/Temperatura/Valvula) se descubrieron navegando el árbol con un nodo `OpcUa-Browser` dedicado, no vienen documentados de antemano. Segundo hallazgo: la `Temperatura` del simulador oscila en un ciclo periódico (no es ruido aleatorio) — relevante como fuente de datos realista para pruebas de control/detección de anomalías.

Tras fricción repetida con el editor visual de Node-RED (nombres de nodo duplicados, confusión payload/topic, pérdida accidental de un nodo), el usuario pidió explícitamente que Claude tomara el control del navegador para terminar la parte final (duplicar lecturas de Temperatura/Valvula, nodo `function` de consolidación a JSON, nodos `mqtt out`/`mqtt in`) — hecho vía la API HTTP de administración de Node-RED (`POST /flows`) en vez de arrastrar nodos a mano, con verificación final por un suscriptor MQTT externo (`mosquitto_sub` contra el contenedor `mosquitto`, fuera del propio flujo de Node-RED) que confirmó el JSON `{"nivel":..., "temperatura":..., "valvula":...}` llegando real al tópico `ot/nodered/tanque1`.

No se hizo la comparativa final de frecuencia de sondeo por Wireshark (I/O Graph) entre Ignition/FUXA/Node-RED — la guía la marca como tarea autónoma opcional.

Página creada: [[conceptos/mqtt-publicar-suscribir]]. Actualizado: [[entidades/taller-5-practicas-guiadas-otlab]] (nueva sección Bloque Extra, reemplaza "Lo que falta"), [modulos/m8-informatica-industrial.md](modulos/m8-informatica-industrial.md), [index.md](index.md).

## [2026-10-02] ingest | M8 — Taller 5, comparativa de frecuencia de sondeo (Ignition vs. FUXA vs. Node-RED)

Cierre de la tarea opcional que la guía del Taller 5 deja al final del bloque extra. Captura de 60 s en el espacio de red de `modbus-sim` (`netshoot` + `tshark`, con los tres clientes sondeando a la vez; OpenPLC sigue detenido) y análisis con `tshark` y con el Wireshark de Windows (`Decode As… TCP 5020 → Modbus/TCP`, `mbtcp`, I/O Graphs).

Resultado: Ignition cada 1.00 s (60 peticiones), FUXA cada 3.00 s (21), Node-RED cada 10.00 s (6), todas FC 3 y sin variación al centésimo. El tráfico total se repite cada 30 s (mínimo común múltiplo). Conexión TCP persistente en los tres (0 `SYN` en 60 s), lo que matiza una frase de la Práctica 4c ("Modbus abre/cierra conexiones": es decisión del cliente, no del protocolo — corregida en la entidad). Cada cliente usa un Unit ID distinto (Ignition 0, FUXA 1) y el servidor responde igual: confirma que un Modbus TCP puro no filtra por Unit ID. El Transaction ID (Ignition ~10 118, FUXA ~41) delata cuánto lleva conectado cada cliente.

Incidentes de proceso: `tshark` no escribe en una carpeta montada tras soltar privilegios (se capturó en `/tmp` y se copió); la tabla de la ventana I/O Graphs resultó incómoda de editar (la ventana se cerró varias veces), así que la gráfica separada por cliente se generó con Python/matplotlib desde los mismos tiempos. Por indicación del usuario, Claude terminó esta parte (gráfica, copia de la captura a la carpeta de entrega, documentación y commit) tras la fase guiada de captura y análisis, que el usuario hizo a mano.

Actualizado: [[entidades/taller-5-practicas-guiadas-otlab]] (nueva subsección de la comparativa y corrección de la Práctica 4c), [[conceptos/protocolos-modbus-opcua-practica]] (sección sobre quién sondea y cada cuánto), [index.md](index.md). Evidencia en `M8_Informatica Industrial/Taller_2_entrega/` (`COMPARATIVA_sondeo_resultado.md`, `capturas/sondeo_modbus_3_clientes.pcap` y `_grafica.png`).

## [2026-10-02] ingest | M8 — Taller 5: informe de entrega, MQTT en claro y cadena MQTT restaurada

Redactado el informe de la entrega, `Taller_2_entrega/Informe_Taller5_OT-Lab.docx` (8 páginas, Word, generado con `docx-js` y revisado exportándolo a PDF con Word): objetivo y entorno, los 5 bloques con sus entregables (tablas de antes/después de los retos de bits y palabras, bytes predichos de FC 02/15/04/16, respuestas a las dos preguntas de reflexión), bloque extra con la comparativa de sondeo, tabla de problemas y conclusiones. Declara de forma explícita los dos tramos que ejecutó Claude directamente (final de Node-RED y gráfica por cliente). Aclarado en el informe que los bytes de los retos se comprobaron por la lectura posterior del estado y no a nivel de trama.

La guía pedía además, como entregable extra, una captura de MQTT con un `PUBLISH` legible, que faltaba. Al hacerla salió vacía: la cadena MQTT de Node-RED se había perdido porque el editor del navegador, con una copia anterior a los cambios por API, la sobrescribió al desplegar (se confirmó listando los nodos con `GET /flows`). Se restauró sobre el flujo actual (y se puso el inject de Nivel a repetir cada 10 s para que el JSON salga completo) y se repitió la captura: `PUBLISH` `0x30` hacia `ot/nodered/tanque1` con el JSON legible, 18 paquetes en 25 s. Evidencia: `capturas/mqtt_publish_1883_claro.pcap` y `mqtt_publish_analisis.txt`.

Corregida una imprecisión propia en la entidad: la respuesta `134/2` del honeypot es la excepción sobre la función 06 (0x80+6) con código "dirección de datos ilegal", no una "función ilegal".

Actualizado: [[entidades/taller-5-practicas-guiadas-otlab]] (entregable extra de MQTT, incidente de la cadena, mención del informe), [[conceptos/mqtt-publicar-suscribir]] (MQTT en claro y lección del editor desactualizado).

## [2026-10-02] ingest | M8 — Taller 5: informe en formato IEEE (PDF para entregar)

A pedido del usuario, el informe del Taller 5 se rehízo en formato IEEE: `Taller_2_entrega/Informe_Taller5_OT-Lab_IEEE.pdf` (clase `IEEEtran` en modo conferencia, dos columnas, español, 4 páginas, 14 referencias), con la fuente en `Taller_2_entrega/informe_ieee/Informe_Taller5_IEEE.tex` y las figuras en `img/`. Misma plantilla que el informe de la válvula de M7. Autor y correo según datos del usuario (Efraín Adolfo Alvarado Plasencia, efrain.alvarado@ucuenca.edu.ec). Contenido condensado del Word: se mantienen los bytes predichos, la correlación del honeypot, el MQTT en claro y la comparativa de sondeo, y la tabla de problemas pasó a una lista. Conserva la declaración de qué tramos ejecutó Claude directamente. El PDF y el `.tex` quedan fuera de git (`.gitignore` excluye PDF; la carpeta `Taller_2_entrega/` no está versionada).

## [2026-10-02] lint | Repositorio al día: cambios pendientes de otras sesiones commiteados y subidos

Revisión de los 136 cambios pendientes que otras sesiones habían dejado en el árbol (112 ya en el índice, sin commit) y cierre en 6 commits por grupo, con rutas explícitas: configuración de `.obsidian`; M6 (renombre de la carpeta a `M6_Diseno…`, 45 archivos, y entrega de la Práctica 2); M7 (mudanza de `valve_id_julia/` a `Practicas/Valve/valve_id_julia/`, Actividad 2 de mínimos cuadrados e informe IEEE de la válvula); fuentes LaTeX de la tesis; la entrega del Taller 5 de M8; y este cierre. Revisado antes de commitear: sin claves ni datos personales reales (la cédula y el teléfono solo como marcadores; los datos verdaderos siguen en `datos_personales.tex`, ignorado) y repositorio privado.

Comprobación de enlaces del wiki (rutas y `[[enlaces]]`, 96 páginas): sin enlaces rotos reales tras corregir 4 enlaces a `valve_id_julia/` en `sintonia-pid`, `identificacion-grafica` y `proyecto-identificacion-valvula-control`; las coincidencias que quedan son ejemplos de sintaxis en este mismo log y barras de escape de tablas.

Quedaron fuera de git, y ahora en `.gitignore`: artefactos de compilación de LaTeX de la tesis (25), la imagen de firma, la página guardada `Cableado EPC–myDAQ.html` (1,5 MB de código de ejecución de un artefacto de Claude) y la página guardada de FUXA (9 MB). La convención quedó anotada en `CLAUDE.md`.

## [2026-10-05] query | M6 Práctica 2: contorno corregido, informe y ZIP rehechos, y revisión contra el PCB real

El usuario notó que el borde de la placa en Altium no coincidía con el dibujo de la guía. Era cierto: el contorno del 27-sep (hexágono con chaflanes en las esquinas derechas) venía de leer mal una cota; el correcto es un octágono `(0,0)→(2600,0)→(2600,50)→(2700,150)→(2700,1500)→(2600,1600)→(2600,2100)→(0,2100)`, con la esquina superior derecha recta y el borde derecho saliente hasta 2700 mil. Se midió ampliando el PDF a 600 DPI. Redefinirlo dentro de Altium falló varias veces (líneas viejas bloqueadas en Mechanical 1, máscara de resaltado, importación DXF mezclada), así que se editó el `.PcbDoc` directamente (contenedor OLE: vértices como texto en `Board6/Data`, pistas en `Tracks6/Data`) sobre una copia; Altium abrió el archivo sin problemas y el DRC dio 0 violaciones eléctricas y las mismas 4 cosméticas de silk.

Revisión del entregable contra el `.PcbDoc` real: el informe afirmaba dos clases de ancho de pista de 30 mil y vías por la capa inferior, pero el PCB tiene las 112 pistas en la capa superior, de 10 mil, sin vías; y los footprints genéricos incluyen también capacitores, resistencias y P1. Se corrigió el texto del informe (con las limitaciones reales: el tronco de 12 V de ≈1,9 A necesitaría ≈29 mil según IPC-2221 y con 10 mil subiría ≈57 °C) y se cambiaron las capturas 2D/3D. El ZIP de entrega se rehízo con el PCB y el DRC finales (el primer intento llevaba un `.PcbDoc` anterior al último guardado y un DRC del 28-sep). El usuario eliminó la carpeta duplicada `practica_21`, que nunca estuvo en git.

Pendiente del usuario: exportar el informe a PDF, decidir si repite la Fig. 1 con la placa completa, confirmar la fecha con el profesor, y (opcional) ensanchar las pistas de potencia en Altium y repetir DRC y ZIP.

Actualizado: [[practica-2-shield-arduino-tps562201]] (contorno corregido, técnica de edición del `.PcbDoc`, estado y limitaciones reales).


## [2026-10-05] query | M6 Práctica 3: tres hojas de un esquemático jerárquico rehechas en Altium

El usuario abrió `practica_3` sin enunciado y pidió «rehacer este esquemático en mi proyecto» a partir de tres PDF exportados de Altium (`Sch_Prac3-Part1/2/3.pdf`, hojas de un proyecto jerárquico de 5 hojas de referencia). Se recrearon como `Fuente_Sv_12v.SchDoc` (nombre elegido por el usuario; fuente con 7805/7812), `Amplificador.SchDoc` (dos canales con LM386N-1) y `Microcontrolador.SchDoc` (dsPIC30F4011 + DAC0808 + escalera R-2R + dos seguidores LM324, en A3 a pedido del usuario) dentro de `practica_3.PrjPcb`.

Como Altium no se controla desde aquí, los `.SchDoc` se generaron escribiendo directamente el flujo `FileHeader` del contenedor OLE (registros `|RECORD=n|…`): se copiaron bloques de `practica_1/Sheet1.SchDoc` y se convirtieron los símbolos de `Miscellaneous Devices.IntLib` y `Miscellaneous Connectors.IntLib` (SchLib comprimido con zlib; pines binarios a texto; rotación y espejo aplicados a mano). El LM386, el LM324, el DAC0808 y el dsPIC se dibujaron como símbolos propios, sin huella. Se validó cada hoja con un script que reconstruye las redes y un render con matplotlib, y luego en Altium con el usuario: tres rondas de capturas detectaron y corrigieron una línea diagonal (vértices `X10+` de la resistencia sin desplazar), pines de potencia dibujados en naranja (tipo *Power* → *Passive*) y nombres de pin invisibles en el dsPIC (faltaba el bit `0x08`). Resultado: el proyecto compila con «Compile successful, no errors found»; solo quedan avisos (huellas de los símbolos propios, power-objects locales, redes sin fuente, etiqueta `DC1` fuera de rejilla, una línea sin conectar en el bus inferior).

Creado: [[practica-3-fuente-amplificador-microcontrolador]]. Actualizados: [[m6-diseno-electronico-sistemas-embebidos]], `index.md` y `estudio/pendientes.md`. Pendiente del usuario: guardar el proyecto, mover la etiqueta `DC1` y confirmar con el profesor qué se entrega.
## [2026-10-05] query | M6 Práctica 3, cuarto paso: hoja superior, tornillos, R* quitada y corrección de tipos de E/S

El usuario avisó de un cuarto paso: `Sch_Prac3-Part4.pdf` resultó ser la impresión del proyecto jerárquico completo (5 páginas): hoja superior `Gerarquico`, las tres hojas ya rehechas (idénticas a las partes 1 a 3) y `MontajeScrew` con cuatro tornillos PTH1–PTH4 y el puerto `GNDMount`. Se comprobó que los nombres de los puertos de las tres hojas ya hechas coincidían con las entradas de la hoja superior y se escribieron `SCH_Padre.SchDoc` (la hoja vacía que había creado el usuario) y `MontajeScrew.SchDoc`.

Antes, a pedido del usuario, se quitó del microcontrolador la resistencia sin numerar `R*` (25 Ω) del pin 3 del dsPIC (línea DAC0), que aparece en el PDF pero no tiene equivalente en las otras siete líneas DAC; como el usuario ya había guardado y renombrado la hoja (`Circuito Microcontrolador.SchDoc`), se editó ese archivo guardado en lugar de regenerarlo, tras comprobar que reescribir el flujo reproducía el original byte a byte y que la red DAC0 quedaba pin 3 ↔ A1 del DAC0808.

La primera compilación con la jerarquía dio 2 errores (*Net GND PS / VCC12 contains multiple Output Sheet Entrys*): los puertos `GND_2`, `VCC_12`, `DAC1` y `DAC2` del amplificador se habían definido como *Output* y chocaban con la salida de la fuente. Se pusieron como *Input* en el amplificador y en la hoja superior; la compilación siguiente quedó solo con avisos (huellas de símbolos propios, power-objects locales, redes sin fuente, etiqueta `DC1` fuera de rejilla, línea sin conectar en el bus). Los símbolos de hoja y sus entradas, escritos de memoria, se dibujaron bien a la primera.

Actualizados: [[practica-3-fuente-amplificador-microcontrolador]] (cinco hojas, R* quitada, lección sobre E/S de puertos), [[m6-diseno-electronico-sistemas-embebidos]], `index.md` y `estudio/pendientes.md`. Aparte, a pedido del usuario se exportó a PDF el informe de la Práctica 2 (`Alvarado_Efrain_Practica_2.pdf`, formato IEEE, 4 págs.) con Word.

## [2026-10-06] query | M6 Práctica 2: placa final (J1/J2 corregidos y pistas anchas), informe rehecho y ZIP regenerado

Se retomó la Práctica 2 con la placa que había quedado sin probar en Altium (J1/J2 recolocados y pistas de potencia ensanchadas, editadas por script el 5-oct). Al abrirla, el DRC dio **0 violaciones de espaciado, cortocircuitos y redes sin rutear**, pero **42 de ancho de pista**: Altium 26 define el ancho por capa y no leyó el `MAXLIMIT=50mil` que se había escrito en el archivo. Se puso `Max Width = 50mil` en las capas Top y Bottom desde el cuadro de reglas. Además, las etiquetas J1 y J2 aparecían en sus posiciones antiguas (Altium no leyó las posiciones de texto escritas) y se arrastraron a mano. Al guardar, `File Save Failed` por un bloqueo del archivo; se guardó con `Save As` como `Practica_2_Final.PcbDoc`. DRC final (6-oct 05:12): 0 violaciones eléctricas y las 4 cosméticas de serigrafía de siempre.

Se midieron los anchos reales por red en el archivo (109 pistas en capa superior, sin vías): +12 V y GND ensanchadas en su mayor parte (30/20/15 mil), con 2337 mil y 1300 mil todavía a 10 mil; +5 V, SW, BST y FB enteras a 10 mil. Con esos datos se reescribieron los párrafos de ruteo, DRC, limitaciones y mejoras del informe, se actualizaron las posiciones de J1/J2, y se reemplazaron las tres figuras: 2D y 3D recortadas de capturas del usuario (con el cono naranja del cursor 3D borrado) y la del reporte de DRC renderizada con Chrome headless a partir del HTML que genera Altium. El informe sigue en 4 páginas; se exportó a PDF con Word por COM. El ZIP de `subir_ENOVA/` se regeneró reutilizando las 26 entradas del anterior y sustituyendo la placa, `vistas 2 y 3D.docx` y los dos DRC (con la referencia al nombre del archivo ajustada a `Practica_2.PcbDoc`). Respaldos: `_respaldo/…_anterior_5oct.zip` e informe `…_anterior_5oct.docx/.pdf`.

Actualizados: [[practica-2-shield-arduino-tps562201]] (estado, anchos medidos, entrega y una sección nueva con las lecciones de editar el `.PcbDoc` desde fuera) y `estudio/pendientes.md`. Pendiente del usuario: confirmar la fecha con el profesor y subir PDF y ZIP a ENOVA. Quedan sin versionar `entrega/Practica_2_Final.PcbDoc`, `Practica_2_pistas_anchas.PcbDoc` y los DRC `…_Final`; y sin mover los restos `Practica_2.$$$` y `Practica_21.PcbDoc` de la carpeta `entrega`, que conviene pasar a `reciclaje/` cuando Altium esté cerrado.

## [2026-10-06] lint | Práctica 2: restos de guardado de Altium movidos a reciclaje

A pedido del usuario, con Altium ya cerrado, se movieron de `M6_Diseno electronico y sistemas embebidos/Practicas/practica_2/entrega/` a `reciclaje/` (misma ruta relativa, nada borrado) `Practica_2.$$$` (temporal del guardado fallido de las 5:08) y `Practica_21.PcbDoc` (copia que Altium encadenó al renombrar). Se comprobó el md5 de ambos tras el movimiento y se registraron en `reciclaje/_manifiesto.tsv` (categoría «Práctica 2: restos de guardado de Altium», estado «en reciclaje»); `restaurar.py --listar` los muestra y ahora hay 70 elementos registrados, 37 de ellos en la carpeta. `reciclaje/` está en `.gitignore`, así que no hay nada que versionar de ese movimiento. Siguen sin versionar `entrega/Practica_2_pistas_anchas.PcbDoc` (variante intermedia, superada por `Practica_2_Final.PcbDoc`) y las vistas previas `practica_3/__Previews/`.

## [2026-10-06] lint | Práctica 2: variante intermedia movida a reciclaje

A pedido del usuario se movió `practica_2/entrega/Practica_2_pistas_anchas.PcbDoc` (variante del 5-oct con pistas anchas pero J1/J2 todavía en su posición anterior, sin versionar) a `reciclaje/` con su misma ruta relativa y se registró en `_manifiesto.tsv` (md5 verificado). Es la última pieza sin versionar de la Práctica 2: la placa vigente es `Practica_2_Final.PcbDoc`, ya en git. Hay ahora 71 elementos registrados, 38 en la carpeta.

## [2026-10-06] ingest | M7 — Assignment no. 2, ítem 3: ARX por mínimos cuadrados sobre los datos de la válvula (MATLAB + Julia)

Al retomar los pendientes se empezó por el único ítem abierto de M7 que desbloquea otros: el ítem 3 del Assignment no. 2 (`03_parametricModeling.pdf`, slide 55): aplicar LS a los datos de la válvula y reportar parámetros y síntesis para un escalón de 5 V y una senoidal de 2.5 V de amplitud, 5 V de offset y 0.1 Hz. El enunciado dice `valve.txt`; el archivo del vault es `valveProp` (el `.txt` tiene 4 columnas, el `.csv` de `valve_id_matlab/data/` las 3 con encabezado — se usó el `.csv`).

Se estimó un ARX de primer orden para el flujo y la posición con dos variantes (A estricta con condiciones iniciales cero; B con constante y arranque desde el estacionario a 2 V), eligiendo el retardo por mínimo de `J`. Resultados idénticos en MATLAB y Julia en todos los dígitos impresos. En la posición, ganancia ≈0.99 rad/V y τ≈13–15 s, coherentes con la identificación gráfica (Miller) del proyecto de la válvula; en el flujo el modelo estricto da FIT −30.9 % y solo el B con constante llega a 67.4 %, porque la ganancia estática del flujo no pasa por el origen. La senoidal pedida llega a 7.5 V, fuera del rango medido (2–6 V): la síntesis es extrapolación.

Julia se ejecutó solo con biblioteca estándar y los gráficos salieron de `graficas_assignment2.py` (patrón ya anotado por el bloqueo de Smart App Control). Archivos en `M7_Modelado e identificacion/Practicas/Assignment no. 2/`. Falta redactar el informe del assignment.

Actualizado: [[conceptos/metodo-minimos-cuadrados]] (sección del ARX de la válvula), [modulos/m7-modelado-identificacion.md](modulos/m7-modelado-identificacion.md), [estudio/pendientes.md](estudio/pendientes.md).

## [2026-10-06] ingest | M7 — Assignment no. 2: informe IEEE en LaTeX (los tres ítems)

A pedido del usuario se redactó `Practicas/Assignment no. 2/Informe_Assignment2_Estimacion_Parametrica.tex`/`.pdf` (IEEEtran, 4 páginas, compilado en dos pasadas, revisado visualmente): ítem 1 (AR(2) por Yule-Walker y error de síntesis), ítem 2 (aproximación polinomial de `tan`) e ítem 3 (ARX de la válvula), con las figuras de las carpetas de cada actividad copiadas a `img/`. Al preparar el informe se corrigió una lectura propia de la entrada anterior: el flujo no queda "mal identificado"; con el modelo que incluye término constante sus parámetros (ganancia 0.219, τ≈8.1 s, retardo 5) concuerdan con la identificación gráfica (0.226, 8.5 s, 4.6 s), y solo el modelo estricto falla (FIT −31 %). Se quitó del texto una conjetura sin comprobar sobre saturación de la posición.

Actualizado: [modulos/m7-modelado-identificacion.md](modulos/m7-modelado-identificacion.md), [estudio/pendientes.md](estudio/pendientes.md).

## [2026-10-06] ingest | M7 — Assignment de validación (`07_ModelValidation.pdf`): validación cruzada y residuos del ARX de la válvula

Cierre del ciclo identificación→validación de M7. Se dividió `valveProp` (501 muestras) en estimación 1–350 y validación 351–501, se reajustó el ARX con constante solo en estimación (retardo `d` también elegido ahí) y se evaluó FIT en simulación libre y predicción a un paso en ambos conjuntos, más residuos de validación (autocorrelación y correlación cruzada con la entrada, τ=1..20, banda ±0.160, Ljung-Box con χ²₀.₉₅(20)=31.41). MATLAB y Julia dan resultados idénticos; la prueba de la lógica se hizo primero con un prototipo en Julia para decidir qué estructura proponer.

Hallazgos: la posición con ARX de 1.er orden falla ambas pruebas (Q=308, 11 de 20 rezagos de la correlación cruzada fuera de banda) y con 2.º orden las pasa (Q=28.8), con FIT de validación en simulación de 65.2 → 73.1 %; `n=3` no mejora, y se descartó `C(z)` porque no arregla la correlación con la entrada. El flujo con `n=1` pasa la prueba global (Q=25.7) pero con el rezago 1 en −0.34, atribuible a ruido de medición en el regresor. La brecha estimación→validación es de 12–14 puntos solo en simulación libre.

Informe `Informe_Validacion_ARX_Valvula.tex`/`.pdf` (IEEEtran, 3 págs., compilado y revisado visualmente). Actualizado: [[conceptos/validacion-de-modelos]] (sección de resolución), [modulos/m7-modelado-identificacion.md](modulos/m7-modelado-identificacion.md), [estudio/pendientes.md](estudio/pendientes.md).

## [2026-10-06] ingest | M7 — Class activity de `06_Observers.pdf`: control por asignación de polos con observador (motor DC, Ts=50 ms)

Resuelta la última actividad abierta de M7 que no dependía de equipo real. La planta `H·Gp(z)=(26.29z⁻¹+31.58z⁻²)/(1−1.245z⁻¹+0.3448z⁻²)` resultó tener polos reales 0.829/0.416, ganancia estática 579.9 y un cero en z=−1.20 (fase no mínima). Se usó una realización controlable (verificada contra la ecuación en diferencias, 2e-13), ley `u=−K·x̃+N̄·r` y observador de orden completo, con Ackermann implementado a mano en ambos lenguajes y chequeado con `acker()` en MATLAB (~1e-17). Como el enunciado no da especificaciones, se eligieron: controlador ζ=0.7, ts=0.4 s; observador ζ=0.7, ts=0.15 s, más variante deadbeat. Principio de separación verificado por autovalores del sistema aumentado.

Un hallazgo corrigió una hipótesis propia hecha durante el prototipo: el sobreimpulso de 17.5 % con observador no se debía al cero de la planta sino al error inicial del observador (con estado real el sobreimpulso es 4.5 %, el teórico de ζ=0.7). Con ruido de medición el deadbeat no resultó notablemente más sensible (ganancias del mismo orden), contra lo que sugiere la diapositiva; se reportó tal cual. Con +20 % de ganancia de planta queda 7.7 % de error de régimen (hace falta acción integral). El ruido usa un LCG fijo para que MATLAB y Julia usen la misma muestra; resultados idénticos. Para Julia, un error de ámbito global (`x` en un bucle de nivel superior) se resolvió moviendo la verificación a una función.

Informe `Informe_Control_Polos_Observador.tex`/`.pdf` (IEEEtran, 3 págs.). Actualizado: [[conceptos/observadores-de-estado]], [modulos/m7-modelado-identificacion.md](modulos/m7-modelado-identificacion.md), [estudio/pendientes.md](estudio/pendientes.md).

## [2026-10-07] ingest | M8 — Taller 1: informe en formato IEEE

A partir de la tarjeta del Taller 1 en la web del curso (recuadro «Informe» con un PDF de máx. 15 MB), se redactó el informe del Taller 1 en formato IEEE: `M8_Informatica Industrial/Taller1_entrega/Informe_Taller1_OT-Lab_IEEE.pdf` (`IEEEtran`, español, 3 páginas, 180 KB), con fuente `Taller1_entrega/informe_ieee/Informe_Taller1_IEEE.tex`. Se escribió solo con material ya existente (evidencias, capturas, `Nota_ot-lab_para_profesor.md`, esta página de wiki): imagen `ubuntu_ot:v1`, ping por nombre y por IP, retos A y B, `compose.yaml`, el hallazgo de `sleep infinity` con el registro vacío, las 5 comprobaciones de ot-lab, la lectura Modbus con su desfase de uno y los dos defectos del repositorio. Contrastadas las cifras con `evidencias/`; la figura de `verificar.sh` se recortó y pasó a ancho de página porque en una columna el texto era ilegible. Las 4 referencias están hechas de memoria.

Estado de M8 frente a la web: Taller 1 con informe, Taller 5 (la web lo muestra con 80 láminas y el PDF local tiene 70) con informe, y Taller 3 (PLC físicos) sin empezar. Actualizado: [[entidades/taller-1-docker]], [estudio/pendientes.md](estudio/pendientes.md).

## [2026-10-07] ingest | M8 — Script `modbus_reg.py` para leer o escribir un registro desde la terminal

A pedido del usuario («automatizar en la terminal 1 archivo para leer o escribir 1 registro en Python») se creó `M8_Informatica Industrial/Taller_2_entrega/evidencias/modbus_reg.py` (argparse + `pymodbus`, validaciones previas al envío, relectura tras escribir, códigos de salida). Probado primero con un servidor Modbus de prueba en un entorno aislado y después por el usuario contra `modbus-sim` real (lectura `[260, 500, 800]`, escritura de HR1 confirmada con relectura).

Dos correcciones propias registradas: (1) el diagnóstico «pymodbus no está instalado» era erróneo — estaba en `~/.local` (3.15.0) y el error PEP 668 vino de reinstalarlo; el desvío por un entorno virtual y por `sudo` fue innecesario; (2) la restauración sugerida (`72`) no correspondía: el valor original de HR1 es 500 según `server.json` (config del reto de palabras, no la línea base `[25, 72, 0]`). Captura de una lectura del script con `tshark`: una conexión TCP por ejecución desde `172.28.0.1`, Transaction ID 1. Detalle en [[entidades/taller-5-practicas-guiadas-otlab]].

## [2026-10-07] sintesis | Plan de repaso de M8 (ot-lab) por bloques

El usuario pidió repasar desde el principio todas las prácticas de M8. Se acordó un plan de 9 bloques (0 mapa de ot-lab, 1 Docker, 2 Modbus, 3 OPC UA, 4 Ignition, 5 Wireshark/nmap, 6 Conpot, 7 Node-RED/MQTT/FUXA, 8 aportes propios), cada uno con idea breve, práctica en terminal hecha por el usuario y tres preguntas de comprobación. Quedó anotado en [estudio/repaso.md](estudio/repaso.md), con el Bloque 0 «en curso» para retomarlo en la siguiente sesión.

## [2026-10-07] ingest | M8 — Taller 5, reto de captura completa en Wireshark (lámina 32 de la web)

A partir de una captura de la web del curso (versión de 78 láminas; el PDF local, de 70, no trae este reto) se resolvió, paso a paso y con el usuario leyendo los bytes de cada paquete, el reto de repetir las nueve peticiones de los dos tableros (bits y palabras) en una sola sesión con captura. Resultado: tabla de 9 filas con FC, dónde viajan los datos, PDU de Query y Response y valor, comprobada contra la salida de `tableros.py` y contra la captura (`capturas/tableros.pcap`, 140 paquetes; los 9 pares son los paquetes 36 a 55). Preparación: `server.json` con los dos tableros a la vez (antes solo el de palabras), OpenPLC detenido, y `capturar_tableros.sh` para ejecutar las peticiones con la captura ya escuchando.

Hallazgos: (1) dos primeros intentos de captura fallaron porque el script corrió después de que terminara `tshark` (una sola terminal, ocupada) — el archivo solo traía el sondeo de Ignition, FUXA y Node-RED; (2) la fila 9, que escribe más allá de los registros declarados, **no** da excepción por `initializeUndefinedRegisters: true`, mientras que un servidor de prueba sin esa opción respondió `0x90` con excepción 2; (3) la sesión usó una sola conexión TCP (`172.28.0.1:36278`, 26 paquetes en 4,9 ms) y el Transaction ID avanzó de 1 a 9; (4) reglas de lectura útiles: `PDU = Length − 1`, `Len TCP = 7 + PDU`, coil ON = `FF00`, escritura simple con eco y múltiple con solo `FC + inicio + cantidad`.

Pendiente a cargo del usuario: captura de pantalla con los 9 pares visibles y exportar `tableros.pcapng` (con otro nombre si solo exporta sus 18 paquetes). Actualizado: [[entidades/taller-5-practicas-guiadas-otlab]], [estudio/pendientes.md](estudio/pendientes.md). Evidencia en `M8_Informatica Industrial/Taller_2_entrega/` (`RETO_wireshark_tableros_resultado.md`, `evidencias/tableros.py`, `evidencias/capturar_tableros.sh`, `capturas/tableros.pcap` y `.pcapng`).

## [2026-10-07] ingest | M8 — Informe IEEE del reto de captura en Wireshark

A pedido del usuario («un informe máximo de 3 hojas en formato IEEE») se redactó el informe del reto de captura completa: `M8_Informatica Industrial/Taller_2_entrega/Informe_Reto_Wireshark_Tableros_IEEE.pdf` (`IEEEtran`, español, 3 páginas, 171 KB), con fuente en `Taller_2_entrega/informe_reto_wireshark/`. Secciones: introducción, montaje y método, resultados (tabla ancha de las 9 peticiones y una figura con la anatomía de la Query del paquete 44 y la Response del paquete 49 dibujada con los bytes reales), análisis (reglas de lectura, conexión única y Transaction ID, la fila 9 sin excepción, seguridad) y conclusiones. Corregido durante la revisión visual: en la tabla, los nombres largos de función se montaban sobre la columna de FC (no se partían); se permitieron cortes de línea y se reajustaron los anchos, y se unificó «Cuadro» frente a «Tabla». Las 4 referencias (especificación Modbus y guía de implementación TCP/IP, Wireshark y `pymodbus`) están hechas de memoria. No lleva la captura de pantalla de Wireshark porque el usuario aún no la ha tomado. Actualizado: [[entidades/taller-5-practicas-guiadas-otlab]].

## [2026-10-08] ingest | Práctica 3 — PCB (contorno DXF, librería de huellas, colocación y ruteo) con Altium automatizado por scripts

Se diseñó el PCB de la versión fiel de la Práctica 3 (`Practicas/practica_3/practica_3.PcbDoc`), esta vez **manejando el Altium abierto del usuario por scripts DelphiScript** lanzados desde la línea de comandos (`X2.EXE -RScriptingSystem:RunScript(ProjectName=…|ProcName=…)`), además de la edición directa de archivos. Detalle en [[entidades/practica-3-fuente-amplificador-microcontrolador]]. Resultado: contorno exacto del `BoardShape.dxf` (150 × 104,8 mm, arcos reales), `practica_3.PcbLib` con 17 huellas (copiadas intactas de las IntLib de la Práctica 1 más `DIP-40` y `MOUNT_M3` generadas por mí), 55 componentes colocados dentro del contorno con un optimizador de recocido simulado, 4 orificios M3 propuestos, ruteo automático Situs 113/113 conexiones, y **DRC con 0 violaciones**. Pendiente: la variante `corregido/` y el commit de los archivos de la práctica.

## [2026-10-08] ingest | Práctica 3 — PCB de la variante corregida

Mismo flujo que la versión fiel (ver entrada anterior), en `Practicas/practica_3/corregido/`: `practica_3_corregida.PcbDoc` + `.PcbLib` (19 huellas), 73 componentes, ruteo Situs 150/150 y DRC con 0 violaciones. Cambio relevante: huella compacta `RB5-10.5` para las electrolíticas pequeñas porque con `RB7.6-15` no cabían en el contorno. Actualizado: [[entidades/practica-3-fuente-amplificador-microcontrolador]]. Pendiente: commit de los archivos de la práctica (a petición).

## [2026-10-09] query | M7 — correspondencia con las tareas de ENOVA y paquete de entrega de la Tarea 1

A partir de capturas de ENOVA, se identificó a qué tarea corresponde cada trabajo ya resuelto: el Taller 1 de identificación gráfica de la válvula (proyecto de septiembre), la **Tarea 1 — Series temporales y sistemas LTI** (= Assignment no. 1, cierre 12-oct-2026; el texto de la tarea dice 5-oct, el sistema 12-oct) y la **Tarea 2 — LS/RLS sobre valve.txt** (= Assignment no. 2, cierre 19-oct-2026). Cada tarea pide PDF + ZIP con código y datos. Se comprobó contra las rúbricas que los informes cubren los criterios, y se detectaron dos huecos: el informe de la válvula muestra la construcción gráfica solo para el flujo, y el `valve.txt` de «Datos · S06» no está descargado para compararlo con `valveProp`.

Se armó el paquete de la Tarea 1 en `Practicas/Assignment no. 1/Tarea1_entrega/` (`Informe_Tarea1_LTI.pdf` y `Tarea1_LTI_codigo.zip` con scripts de MATLAB y Julia, 11 figuras y `LEEME.txt`). El ZIP se probó ejecutando MATLAB desde una copia limpia (sin errores, verificaciones ~1e-15). La Tarea 2 queda sin ZIP. Se corrigieron además rutas obsoletas a `Practicas/valve_id_matlab/` (ahora en `Practicas/Valve/valve_id_matlab/`) en [[conceptos/identificacion-grafica]], [[conceptos/sintonia-pid]] y [[entidades/proyecto-identificacion-valvula-control]].

Actualizado: [estudio/pendientes.md](estudio/pendientes.md).

## [2026-10-09] sintesis | Plan de repaso general de todas las actividades

A pedido del usuario se organizó un repaso desde el principio de todas las actividades hechas, en bloques: hilo de M7 (A1–A8, de la identificación gráfica de la válvula hasta los observadores), M8 (B0–B8, ya planificado el 7-oct), M6 (C1–C3) y M1–M5 con la tesis (D). Plan guardado en [estudio/repaso.md](estudio/repaso.md); se empezó por el bloque A1.

## [2026-10-09] query | M7 — repaso por bloques (A1–A8) y corrección: las prácticas APE 1 y 2 sí se hicieron con el equipo real

Se inició un repaso de M7 en lenguaje sencillo y con ejemplos en MATLAB (carpeta `M7_Modelado e identificacion/Repaso/`, un `A#_ejemplo_simple.m` por bloque, todos ejecutados): A1 identificación gráfica de la válvula, A2 sistemas LTI, A3 Yule-Walker, A4 mínimos cuadrados, A5 ARX y RLS de la válvula, A6 validación, A7 control con observador, A8 prácticas APE. Los números de cada ejemplo coinciden con los de los informes. En A3 hubo que alinear la convención de la autocorrelación con la del curso (mismos datos para todos los rezagos) para reproducir φ₁=0.898 y φ₂=−0.614.

Al preparar A8 se encontró que las páginas del wiki estaban desactualizadas: las Prácticas 1 y 2 del Manual APE **ya se midieron con la myDAQ y el EPC reales el 25-sep-2026** (datos `.mat`, decenas de figuras y los informes `Informe_Practica1_APE_LLENO.odt` e `Informe_Practica2_APE_LLENO.odt` con resultados), mientras `pendientes.md` seguía diciendo «en preparación, sin probar con el equipo». Se corrigieron las dos filas. Quedan en esos borradores: fechas de entrega, casillas de seguridad, la sección 6 de la Práctica 1 (dataset del proyecto), la calibración del encoder contra un cronómetro y confirmar la fecha del taller (el informe dice 18-sep y el calendario 10 y 14-nov). El wiki de M7 todavía no resume estos resultados en la página del módulo.

Actualizado: [estudio/pendientes.md](estudio/pendientes.md), [estudio/repaso.md](estudio/repaso.md).

## [2026-10-09] ingest | M7 — `choi3 simulaciones/`: artículo de Minchala (2010) sobre RLS y archivos nuevos de la carpeta

La carpeta `choi3 simulaciones/` recibió archivos nuevos (todos con fecha del 9-oct): `Id_Min_cuadrados_recursivo.pdf`, `data.txt`, `ar.txt` y `singleHeater_modelsComparison.slx`. El PDF (5 págs., Ismael Minchala, ITESM, ago-dic 2010, hecho en SCILAB) resultó ser el artículo *«Identificación de procesos usando el método recursivo de mínimos cuadrados»* que la lámina 54 de `03_parametricModeling.pdf` pide reproducir, y es el reporte del experimento que implementan `minimos_recursivos.m` y `ler.m`: PRBS de un registro de 6 bits (63 muestras) aplicada a tres plantas ARX(2,2) consecutivas de 255 muestras cada una, y un estimador RLS con factor de olvido probado con `λ = 0.1, 0.5, 0.8, 0.98`.

Se verificó que el código reproduce la narración del artículo: con una copia de `minimos_recursivos.m` en el scratchpad (solo `gama` cambiado), en los cuatro casos el estimador converge a la primera planta; tras el cambio a la segunda tarda 8, 13, 24 y 221 muestras en quedar a ±0.05, y el sobreimpulso en los parámetros baja con `λ` mayor. Correcciones al wiki: la PRBS del código tiene 63 muestras repetidas 5 veces y truncadas a 255, no un LFSR de 8 celdas como decía `senales-de-excitacion-para-identificacion`; y `ler.m` carga `data2.txt` aunque su cabecera y la carpeta usan `data.txt`. `ar.txt` es idéntico al de la Actividad 1. `singleHeater_modelsComparison.slx` (Simulink, bloques de TCLab, modelos lineal y no lineal y un bloque de RLS) no se ejecutó: requiere Simulink y hardware.

Actualizado: [[conceptos/minimos-cuadrados-recursivos]] (sección nueva del artículo), [[conceptos/senales-de-excitacion-para-identificacion]], [modulos/m7-modelado-identificacion.md](modulos/m7-modelado-identificacion.md).

## [2026-10-09] ingest | M7 — paquete de entrega de la Tarea 2 de ENOVA (Assignment no. 2)

Se armó `Practicas/Assignment no. 2/Tarea2_entrega/` con `Informe_Tarea2_LS.pdf` (el informe IEEE de 4 páginas) y `Tarea2_LS_codigo.zip` (una carpeta por ítem: Yule-Walker sobre `ar.txt`, ajuste polinómico de `tan` y ARX de la válvula, cada una con MATLAB y Julia, datos, figuras y un `LEEME.txt`). Se probó ejecutando los tres scripts de MATLAB desde una copia limpia y los dos de Julia que no usan paquetes externos con sus scripts de Python: mismos números que los informes (φ₁=0.898208, φ₂=−0.613929; ECM de n=2,3,5; parámetros ARX y FIT de la válvula). El script de MATLAB de la Actividad 2 no creaba la carpeta `figs` y falló en la primera prueba desde copia limpia, así que se le añadió el `mkdir`. El ejecutor de prueba también falló una vez porque el script hace `clear` y borraba la variable de ruta; es un problema del ejecutor, no de la entrega.

Quedan abiertos: subir a ENOVA (cierre lunes 19-oct), confirmar que `valve.txt` de «Datos · S06» es el mismo archivo que `valveProp` (el LEEME lo afirma, no comprobado) y decidir si se agrega RLS. Actualizado: [estudio/pendientes.md](estudio/pendientes.md).

## [2026-10-09] query | M7 — comprobación del archivo de la válvula descargado de ENOVA para la Tarea 2

El archivo de datos de la Tarea 2 descargado de ENOVA llegó a Descargas con el nombre `valveProp.txt` (no `valve.txt`, como dice el enunciado): 501 filas, 19 038 bytes, idéntico byte a byte al `valveProp.txt` del vault y al de `choi1 simulaciones/`. Sus columnas 1, 3 y 4 (voltaje, flujo, posición; la 2 no se usa en el curso) coinciden con `valveProp.csv`, el que usan los scripts, en las 501 filas (diferencia máxima 0). Con eso, el ZIP de la Tarea 2 no necesita recalcularse y la afirmación de su `LEEME.txt` queda comprobada. Actualizado: [estudio/pendientes.md](estudio/pendientes.md).

## [2026-10-10] sintesis | Repaso de M8: se reempieza desde la terminal

El usuario pidió reempezar el repaso «desde el principio», declarándose principiante («no sé ni manejar PowerShell»). Se añadió al plan de [estudio/repaso.md](estudio/repaso.md) un **Bloque T (la terminal)** como prerrequisito y se actualizó el estado real de los Bloques 0 y 1: el 0 quedó explicado con el ejemplo de una planta lechera pero sin responder las preguntas de comprobación, y del 1 solo se ejecutó la Parte A (imagen, capas y contenedor con `--rm`). La demostración de Docker con `tesis/synchrocity-lab` se verificó (7 contenedores desde 3 imágenes, uno recreado en 1 s) y quedó apagada, pendiente de que el usuario la ejecute.

## [2026-10-10] sintesis | Repaso de M8: terminal y Docker completados desde cero

Siguiendo el pedido de reempezar desde cero, el usuario ejecutó él mismo, con un ejemplo de planta lechera, la terminal (PowerShell frente a Ubuntu, `pwd`, `ls`, `cd`) y seis pasos de Docker: contenedores con `hello-world`, su propio Dockerfile con `build` (`planta-lechera:v1`/`v2`, capas y caché), `tag`/`push`/`pull` contra una bodega local (`registry:2`), redes y DNS por nombre, y Docker Compose. Hubo dos tropiezos que sirvieron de lección: `cd ot-lab` desde `/mnt/c/...` (otra carpeta que la de Linux) y ejecutar la v2 sin haberla construido (Docker busca primero local y luego en Docker Hub). Actualizado el plan en [estudio/repaso.md](estudio/repaso.md): quedan la demostración con `tesis/synchrocity-lab` y el Bloque 2 (Modbus).

## [2026-10-12] ingest | Práctica 3 — PCB corregido en 4 capas (GND, 5 V, 12 V)

A pedido del usuario se pasó la variante `corregido/` a un apilado de 4 capas con planos de GND y de potencia partido 5 V / 12 V; ruteo 90/90 y DRC con 0 violaciones. Detalle y método en [[entidades/practica-3-fuente-amplificador-microcontrolador]]. La versión fiel queda en 2 capas. Pendiente: commit de los archivos de la práctica (a petición).

## [2026-10-12] ingest | Práctica 3 — paquete de entrega

Se armó `Practicas/practica_3/entrega/` con el ZIP y la carpeta `Alvarado_Efrain_Practica_3` (versión fiel y corregida, PDF de Altium, BOM en CSV, DRC y LEEME). Detalle y trampas del Smart PDF en [[entidades/practica-3-fuente-amplificador-microcontrolador]]. Pendiente: confirmar con el profesor qué versión entregar y subirlo a ENOVA; commit de los archivos de la práctica (a petición).

## [2026-10-12] ingest | Práctica 3 — informe según la guía, reglas de la Tabla 1 y limpieza

Se leyó `Guia_Practica3.pdf`: PCB de 2 capas con polígono de GND, reglas mínimas (Tabla 1), informe en formato paper y ZIP con el nombre del estudiante. La entrega pasó a ser la versión fiel (2 capas); la corregida de 4 capas queda como extra fuera del ZIP. Se aplicaron las reglas de la guía, se recoló con zonas por etapa, se creó el polígono de GND y se reenrutó (81/81, DRC 0). Informe `Informe_Practica_3.pdf` (4 págs.) y ZIP en `Practicas/practica_3/entrega/`. Limpieza: 13 elementos de Altium y copias redundantes movidos a `reciclaje/` (ver su manifiesto). Detalle en [[entidades/practica-3-fuente-amplificador-microcontrolador]].

## [2026-10-12] ingest | Práctica 3 — hojas renombradas según la guía y ZIP rehecho

Se renombraron las hojas de la versión fiel a `Gerarquico`, `fuente` y `Microcontrolador` (con respaldo previo), se verificó en Altium (compila sin errores, ECO sin diferencias), se regeneró el PDF y se rehizo `entrega/Alvarado_Efrain_Practica_3.zip` con la lista de materiales, el informe y las figuras actualizadas. Detalle en [[entidades/practica-3-fuente-amplificador-microcontrolador]].

## [2026-10-13] ingest | M7 — Activity No. 1 de `04_StateSpace` (intercambiador de calor): espacio de estados y control con dos válvulas en Simulink

A pedido del usuario se resolvió la actividad de la lámina 16 de `04_StateSpace.pdf` con un modelo de Simulink que controla las dos entradas (válvula de vapor y de agua) a la vez con una sola salida (temperatura). Como las dos funciones de transferencia comparten el denominador, el modelo de estado tiene dos estados (`x1=y`, `x2=ẏ`) y `B` con dos columnas; las dos válvulas actúan en el mismo punto, así que son actuadores redundantes de distinta potencia (1 y 6.5 °C por 1 %). El control usa una fuerza equivalente (realimentación de estado más integrador, con un observador porque solo se mide la temperatura) y la reparte entre las válvulas. Resultados verificados en la simulación y en el modelo en lazo abierto; ver [estudio/pendientes.md](estudio/pendientes.md).

Dos hechos del entorno aparecieron: la ruta `matlab` de esta sesión resolvía a R2026b, una instalación sin Simulink ni toolboxes, mientras que R2026a (ruta explícita) tiene Simulink y Control System Toolbox; y para que los `.slx` abran sin errores fuera del script hubo que escribir los valores numéricos dentro de cada bloque en vez de usar variables del espacio de trabajo.

## [2026-10-13] query | Entorno: dos instalaciones de MATLAB (R2026a completa y R2026b mínima)

Al pedir el usuario una descripción de las dos versiones instaladas se comprobó: **R2026a** (instalada el 22-sep-2026) tiene 116 productos, incluidos Simulink, Control System Toolbox, System Identification Toolbox, Signal Processing Toolbox y Data Acquisition Toolbox (la de las prácticas con la myDAQ). **R2026b** se instaló hoy 13-oct (instalador `matlab_R2026b_Windows.exe` descargado a las 18:11) y por ahora tiene solo MATLAB base: `ver` lista un único producto y no existen las carpetas de Simulink ni de otros toolboxes. Como R2026b quedó primera en el `PATH`, el comando `matlab` de la terminal ahora abre R2026b sin toolboxes; para trabajo con Simulink o toolboxes hay que usar la ruta completa `C:\Program Files\MATLAB\R2026a\bin\matlab.exe`. Los scripts de los repasos L1–L9 usan solo MATLAB base y corren en ambas; los `.slx` de la Actividad StateSpace 1 se guardaron con R2026a. Decisión sobre cuál conservar: pendiente del usuario.

## [2026-10-13] query | Intercambiador de calor: observador, integrador y reparto explicados con experimentos

A pedido del usuario (nuevo en el tema) se explicaron con detalle las tres piezas del control de la Activity No. 1 de `04_StateSpace`. Se escribió `Practicas/Actividad StateSpace 1/intercambiador_conceptos.m` (solo MATLAB base, simulación exacta con `expm`, Ts = 1 s) con tres experimentos y sus figuras en `figs/`: (A) observador arrancando mal, con tres velocidades y ruido en el termómetro: tarda 313, 115 y 31 s en converger y el ruido en la velocidad estimada crece de 0.00003 a 0.00143 °C/s (compromiso rapidez/ruido); (B) integrador con válvulas al 80 % de lo esperado y una pérdida de calor desde t = 2000 s: con integrador la temperatura queda en 10.000 °C y sin él en 7.80 °C (antes de la pérdida, 9.63); (C) reparto entre válvulas: con valvulas sin límite la temperatura es la misma con cualquier reparto y cambian las aperturas (vapor 10 %/agua 0, 5 %/0.77 % y 0/1.54 %), pero con valvulas limitadas a ±3 % el reparto «solo vapor» se queda en 3 °C mientras los otros dos llegan a 10 °C. Dos precisiones honestas: sin integrador la subida inicial es más rápida porque la alimentación directa de la referencia pide una apertura enorme (satura), no por ausencia del integrador; y en la figura del observador la temperatura real que se dibuja es la de la corrida con el observador del diseño.

## [2026-10-14] ingest | Taller 3 (OPC UA): `ot-lab` actualizado tras un forced update, tareas 1–4, 6 y 7, y repaso de Modbus en Wireshark

Se leyó `Taller3_OPCUA_INI.pdf` (29 págs.) y se creó [[entidades/taller-3-opcua-ot-lab]]. Antes de las prácticas hubo que **actualizar `~/ot-lab`**: el profesor reescribió el historial de GitHub (`forced update`), así que el `git pull` de la guía no servía; se hizo copia de seguridad (rama `respaldo-local` y `server.json.mio`), copia de los volúmenes de FUXA y Node-RED a las carpetas locales nuevas, `chown`, `git reset --hard origin/main` y `docker compose up -d --build`, con `mosquitto` y `modbus-sim` recreados por referencias de bind-mount obsoletas. Once contenedores en `Up`, incluidos `modbus-explorer` y `opcua-explorer`. El `server.json` nuevo es un tablero mínimo; el de los retos quedó en `modbus/server.json.mio`.

Las tareas 2, 3, 4, 6 y 7 las ejecutó Claude a petición, con evidencias en `Taller_3_entrega/evidencias/`: CSV de 30 mensajes, apertura de sesión de 8 mensajes (1 585 B), `GetEndpoints` 1 frente a 7 endpoints, suscripción **60 / 30 / 10** notificaciones en 60 s (muestreo por defecto, 2000 ms, deadband 5; sale del script propio porque el Explorador falla con Deadband: `TypeError ... datachange_filter`), Ignition 4/4 conectadas y reto `PLC1.Presion` con método `Reiniciar()`. Quedan la tarea 5 (UaExpert no está instalado), las capturas y el informe.

También se repasó Modbus leyendo `tableros.pcapng` en Wireshark sin descifrar bytes, a petición del usuario, que se sentía perdido. El informe del Taller 5 fue entregado por el usuario ese día; no se verificó contra la guía web de 80 láminas. Actualizados `estudio/pendientes.md`, `estudio/repaso.md` y `index.md`.

## [2026-10-15] sintesis | Repaso conceptual guiado del Taller 3 (OPC UA) en ocho capítulos

Tras cerrar las siete tareas del [[entidades/taller-3-opcua-ot-lab]], el usuario pidió empezar de nuevo con más fondo en los conceptos. Se explicaron ocho capítulos, de los protocolos industriales y Modbus hasta la seguridad de OPC UA y Docker, con esquemas y dos simuladores en el chat (suscripción con muestreo y deadband, selector de direcciones `localhost`/nombre). Detalle y estado en [[estudio/repaso]]. Los comprobantes de cada capítulo quedaron sin responder por el usuario.

## [2026-10-19] ingest | Práctica 4 — simulación SPICE en Altium 365 (rectificador, filtros, sumador con opamps)

Guía guia paractica 4.pdf. Se generaron Sheet1.SchDoc y Sumador.SchDoc en el proyecto de la nube P4_Simulacion, con modelos propios (diodo, inversor y opamp de un polo como subcircuito OPAMP_GBW.lib) porque Altium 26 no trae la librería de simulación. Se corrieron OP, transitorio, FFT, AC, barrido (R8, C4, R13) y Monte Carlo (5 % y 1 %); los resultados coinciden con la teoría (ver la página). Informe IEEEtran en entrega/informe_fuente/. Creado: [[practica-4-simulacion-spice-altium]]. Pendiente: confirmar ruta relativa del modelo y ZIP final.


## [2026-10-20] query | Repaso de la Tarea 1 (Assignment no. 1) retomado: Problema 3, propiedades de sistemas

El usuario envió la captura de los 9 enunciados (`02_LTI_systems.pdf`, slides 112–114) y pidió explicarlos paso a paso, con énfasis en teoría y aplicación; se retomó el repaso pausado el 9-oct (P1 y P2 ya vistos) y se explicó el P3: definición y prueba de cada propiedad (estable, causal, lineal, invariante, sin memoria) aplicada a `g[n]·x[n]` y a `x[n]+3u[n+1]`. `Repaso/Tarea1_P3.m` las prueba numéricamente con tres `g[n]` (acotada, `n`, constante) y el sistema afín: (a) siempre lineal, causal y sin memoria, invariante solo si `g` es constante, estable solo si `g` está acotada; (b) estable, causal, sin memoria, pero ni lineal (con x=0 sale 3u[n+1]) ni invariante. Conexión con el curso: el término constante del ARX de la válvula es justo una parte afín, y un `g[n]` que cambia en el tiempo es lo que persigue el RLS con factor de olvido. Actualizado `estudio/repaso.md`.

## [2026-10-20] query | Repaso de la Tarea 1: Problema 4, respuesta al escalón por convolución

Se explicó el P4 (`h[n]=a⁻ⁿu[-n]`, 0<a<1) paso a paso: voltear y desplazar el escalón, separar los casos n≥0 y n<0, serie geométrica; `s[n]=1/(1-a)` para n≥0 y `s[n]=a⁻ⁿ/(1-a)` para n<0. `Repaso/Tarea1_P4.m` lo comprueba con la suma directa para a=0.6 y 0.9 (error ~1e-15) y con la suma acumulada, y dibuja el «producto» que se suma para n=-3 y n=4. Puntos clave: h anticausal → la salida ya es no nula antes del escalón (sistema no causal); Σ|h|=1/(1-a) finito → estable; ganancia en continua H(1)=Σh=1/(1-a)=valor final de s[n]; conexión con el suavizado (usa datos futuros) y con obtener h a partir de un ensayo al escalón (`h[n]=s[n]-s[n-1]`). Actualizado `estudio/repaso.md`.

## [2026-10-20] ingest | Práctica 4 versión 2 — modelos de fabricante (1N4148WS, LM324, SN74HC04)

Se rehizo la práctica en `Practica_4/` con modelos de Diodes Inc. y TI (descargados con permiso del usuario). Hallazgos: los componentes de la nube del espacio de trabajo no traen modelo SPICE; Altium solo acepta `.lib`; con el LM324 real el transitorio queda limitado por el slew rate (0,31 V/µs) mientras que el AC da ganancia 2 y fH 712 kHz. Actualizado: [[practica-4-simulacion-spice-altium]]. Entregable en `entrega_v2/`.


## [2026-10-20] ingest | Práctica RLC: del circuito al control por realimentación de estados (7 lecciones)

Fuente: apuntes manuscritos de Efraín (hojas 1–5: modelo de estado, `e^(At)`, cambio de base, Laplace, estabilidad, matriz de falla y script discreto) y su borrador `modeloRLC.m`, que corresponde al ejemplo `rlcDiffEq()` de la clase 4. Se corrigió el borrador y se construyó en `Practicas/RLC/` una serie de scripts (`modeloRLC_completo`, `_discreto`, `_discreto1` hasta (8, 0.1), `_falla`, `_falla_control`, `_control_8_01`) y un mini-curso de 7 lecciones (`RLC_L1`…`RLC_L7`, una por mensaje, todas probadas con MATLAB R2026a). Puntos con números verificados: polos −100 ± 188.3j (ζ = 0.469, 18.9 % de sobreimpulso); solución exacta, `ode45`, discreta y por residuos coinciden a 1e-10; Euler se vuelve inestable desde T ≈ 4.4 ms y el ZOH nunca; una falla ΔR es invisible con i = 0 y se detecta en 1 ms en pleno transitorio; detector por muestra a 3σ = 100 % de falsas alarmas frente a 9 % con media móvil de 20; `K = [0.76 20]` pone polos en −200 ± 200j (20 Ω de resistencia virtual); llegar a (8, 0.1) en 20 ms exige u de mínima energía (máx. 9 V; 244 V en 2 ms) y, con R real = 50 Ω, corrección con polos −800 ± 800j baja el error de 3.17 a 0.19. Páginas nuevas: [[practica-rlc-espacio-de-estados]], [[control-por-realimentacion-de-estados]], [[deteccion-de-fallas-basada-en-modelo]]. Actualizadas: [[espacio-de-estados]], [[controlabilidad-y-observabilidad]], [[observadores-de-estado]], [[sistemas-lti-discretos]], `modulos/m7-modelado-identificacion.md`, `index.md` y `estudio/repaso.md`.

## [2026-10-21] ingest | Práctica observer_rlc: observador y control del RLC en Simscape Electrical

Fuente: ZIP con tres fotos de los apuntes de Efraín (20-oct-2026: diagrama Simscape + ADC + ruido + `fcn observador`, código del observador con `G`, `H`, `Ke`, análisis inverso/observabilidad, tiempo discreto y `c2d`) y su captura de Simulink. Se construyeron en `Practicas/observer_rlc/` dos modelos `.slx` generados por script: `observer_rlc_simscape` (observador en lazo abierto) y `control_observador_rlc_simscape` (control por realimentación de estados más observador). Se comprobó que T = 2 ms reproduce el `G` de los apuntes; la `Ke` leída (`1.5227`) es inestable y se calculó con `acker` para polos `0.5 ± 0.6j` (`[0.5227 0.0350]`). Resultados: Simscape coincide con `e^(At)` a 7.5e-8 V; con planta `R·0.9, L·1.5, C·1.1` y ruido de 0.05 V el error de `i` baja de 20 mA desde 14 ms; en lazo cerrado, los autovalores del sistema aumentado son la unión de los del controlador y el observador (principio de separación), el sobreimpulso baja de 29.6 % a 12.0 % y el modelo `.slx` coincide con el lazo discreto en MATLAB a 3.4e-8 V. Detalles: la fuente controlada está en `fl_lib`, y un solo MATLAB Function con `persistent` creaba un lazo algebraico (se resolvió con `Unit Delay`). Página nueva: [[practica-observer-rlc-simscape]]. Actualizadas: [[observadores-de-estado]], [[control-por-realimentacion-de-estados]], [[practica-rlc-espacio-de-estados]], `modulos/m7-modelado-identificacion.md`, `index.md` y `estudio/repaso.md`.

## [2026-10-21] ingest | Taller 3 (OPC UA): informe de la práctica 2 en formato IEEE

El usuario dio el taller por «listo para subirlo», pero en `Taller_3_entrega/` solo había evidencias (notas, CSV, scripts, capturas de Ignition) y la guía de estudio: **no existía el informe**, que es lo que pide la tarjeta de la web (un PDF). Se redactó `Informe_Taller3_OPCUA_IEEE.pdf` (`IEEEtran`, español, 5 páginas, 0,9 MB) con las tareas 1–7, el anexo con los 30 mensajes del Explorador y cinco figuras: un gráfico propio (secuencia de la sesión y sondeo frente a suscripción) y cuatro recortes de capturas (UaExpert, Explorador con la Válvula en ON y la llamada a `Reiniciar()`, propiedades de `Presion` e Ignition). Las capturas de UaExpert y del Explorador estaban en `Pictures/Screenshots`. Se corrigieron en la redacción tres imprecisiones propias (`BadUserAccessDenied` se vio en dos clientes, no en tres; el LED ya estaba en OFF al llamar desde UaExpert; las conexiones de Ignition). El informe declara qué ejecutó el usuario y qué ejecutó Claude, y que las referencias están hechas de memoria. Ver [[entidades/taller-3-opcua-ot-lab]].

## [2026-10-21] ingest | Informe del Taller 3 reescrito en lenguaje sencillo, sin mención a Claude ni al docente

El usuario consideró «perfecto» el informe de la práctica 2, pero pidió bajar los términos técnicos (es nuevo en el tema) y no mencionar a Claude ni al docente. Se reescribió `Informe_Taller3_OPCUA_IEEE.pdf` (6 páginas): se añadió una lista de cuatro ideas básicas (nodo, sesión, suscripción, certificado), se explicaron en llano los códigos de estado, el deadband y el muestreo, y se quitaron el nombre del docente del encabezado, la frase sobre la reescritura del historial «por el docente» y el párrafo que declaraba quién ejecutó cada tarea. **Se advirtió al usuario** de que, si el curso exige declarar el uso de herramientas de IA, esa declaración sigue siendo su responsabilidad; el informe del Taller 5 ya entregado sí la incluía. La versión anterior queda en `Taller_3_entrega/informe_ieee/version_tecnica/`. Ver [[entidades/taller-3-opcua-ot-lab]].

## [2026-10-21] ingest | Informe del Taller 5 reescrito en lenguaje sencillo, sin mención a Claude

El usuario pidió bajar el nivel técnico del informe del Taller 5 (`Informe_Taller5_OT-Lab_IEEE`) y no mencionar a Claude. Se reescribió el `.tex` conservando tablas, cifras, figuras y las 14 referencias: se explicaron en llano términos como tecnología operacional, bit y palabra, honeypot, NAT, sondeo, MQTT y los códigos de función de Modbus, y se simplificó la lista de problemas del entorno; se quitó el párrafo que declaraba el apoyo de Claude (el nombre del docente en el encabezado se mantuvo, porque el usuario no pidió quitarlo aquí). Sigue en 4 páginas. **Se advirtió al usuario** de que la versión ya entregada (14-oct, 18:26) incluía esa declaración, que el plazo ya cerró y que, si el curso exige declarar el uso de IA, esa responsabilidad es suya. La versión entregada queda en `Taller_2_entrega/informe_ieee/version_entregada/`. Ver [[entidades/taller-5-practicas-guiadas-otlab]].

## [2026-10-21] ingest | Informe del Taller 1 reescrito en lenguaje sencillo, sin mención al docente

El usuario pidió bajar el nivel técnico del informe del Taller 1 y no mencionar ni a Claude ni al docente. Este informe no citaba a Claude; sí nombraba al docente en el encabezado, en la frase que decía que los defectos del repositorio «se comunicaron al docente» y en la referencia del repositorio de ot-lab (autor). Se reescribió conservando cifras, tablas y figuras: se explicaron en llano imagen y contenedor, capas, DNS, red `bridge`, Compose, salida estándar y digest, y la referencia quedó sin autor. La dirección web de esa referencia conserva el usuario de GitHub del docente; se avisó al usuario y se ofreció quitarla. Sigue en 3 páginas. La versión entregada queda en `Taller1_entrega/informe_ieee/version_entregada/`. Ver [[entidades/taller-1-docker]].

## [2026-10-22] sintesis | Plan de repaso a fondo del protocolo MCIE_Final_4_corregido

A pedido del usuario se acordó un repaso en 10 bloques del documento `Final/MCIE_Efrain_Alvarado_Final_4_corregido` (contexto, arquitectura, vacío de investigación, objetivos, y las Fases 1-5, cronograma, criterios y limitaciones), con teoría de cada tema. Plan y estado en [estudio/repaso.md](estudio/repaso.md); Bloque 1 explicado en la sesión.

## [2026-10-23] query | Tarea 2 de ENOVA (LS/RLS sobre valve.txt): estado y revisión del paquete

A partir de una captura de ENOVA se verificó qué hay hecho: el paquete `Practicas/Assignment no. 2/Tarea2_entrega/` (`Informe_Tarea2_LS.pdf`, 4 págs., idéntico al informe fuente, y `Tarea2_LS_codigo.zip` con una carpeta por ítem, MATLAB y Julia, datos y `LEEME.txt`) cubre los cuatro criterios de la rúbrica (Activity 1 Yule-Walker, Activity 2 LS polinómico, LS sobre la válvula con síntesis de escalón de 5 V y senoidal de 2.5 V + 5 V a 0.1 Hz, y presentación). La captura mostraba el cierre el viernes 23-oct-2026 23:59 (el texto de la tarea decía el lunes 19-oct). No se pudo comprobar si ya está subido (la captura cortaba «Estado de la entrega»). Observaciones: el espectro del AR(2) se menciona en el texto del informe, pero su gráfico (`figs/02_espectro.png`) solo está en el ZIP; el título de la tarea dice «LS/RLS», pero el enunciado y la rúbrica piden solo LS, y el informe no incluye RLS.

## [2026-10-23] sintesis | Repaso a fondo del protocolo MCIE_Final_4_corregido completado (10 bloques)

Se completaron los 10 bloques del repaso (contexto, arquitectura, vacío de investigación, objetivos, PRISMA, visión por computadora, fusión y STGCN/DCRNN, SUMO/calibración/MDP, evaluación estadística, cronograma/criterios/limitaciones) con teoría y preguntas de comprobación; las respuestas las dio Claude porque el usuario no respondió por escrito. Hallazgos para la defensa señalados durante el repaso: STGCN/DCRNN son modelos de predicción temporal usados para inferir nodos sin sensor; Wilcoxon no prueba por sí solo un umbral del 20 % y faltan correcciones por comparaciones múltiples; el umbral de CO2 no es a priori; el cronograma concentra 10 actividades en S2 y el sometimiento a conferencia «Q3 2027» debe contrastarse con los plazos de VEHITS/ITSC; la interfaz web no figura en ningún OE. Plan y estado en [estudio/repaso.md](estudio/repaso.md).

## [2026-10-23] ingest | Tarea 2 (v2): informe simplificado y trabajo de RLS sobre valve.txt

A pedido del usuario («el informe está perfecto, pero supera mis conocimientos de principiante; déjalo más simple e incluye el RLS»). Se escribió `Practicas/Assignment no. 2/Informe_Tarea2_LS_RLS.tex` (5 págs., IEEE, glosario, explicaciones en palabras sencillas, gráfico del espectro del AR(2) agregado y trabajo 4 de RLS). Se creó `matlab/assignment2_rls_valvula.m` y `julia/assignment2_rls_valvula.jl` (modelo ARX 1.er orden con constante, d = 1 para la posición y d = 5 para el flujo, P0 = 1000·I, λ = 1 y 0.98). Resultados: con λ = 1 el RLS reproduce a LS (posición: a₁ 0.93521 contra 0.93522, b₁ 0.07329 contra 0.07328, c −0.04081 en ambos; flujo: 0.88383 / 0.02540 / 0.17546 contra 0.88385 / 0.02540 / 0.17542); entra al 10 % del estimado de LS desde la muestra 25 (posición) y 19 (flujo); los parámetros solo se mueven cuando cambia la entrada. MATLAB y Julia coinciden. Paquete `Tarea2_entrega/` reemplazado (PDF + ZIP con 4 carpetas y `LEEME.txt` actualizado), probado extrayendo el ZIP a una copia limpia y corriendo los cuatro scripts de MATLAB y el de Julia del trabajo 4; la v1 quedó en `entrega_anterior_v1/`. Actualizado `estudio/pendientes.md`. Conceptos relacionados: [[minimos-cuadrados-recursivos]], [[metodo-minimos-cuadrados]], [[proyecto-identificacion-valvula-control]].

## [2026-10-23] ingest | Tarea 2 (v2): ZIP de entrega solo con MATLAB

A pedido del usuario se rehízo `Tarea2_entrega/Tarea2_LS_codigo.zip` sin las carpetas `julia/` (31 entradas menos; quedan 36, cuatro carpetas de trabajo con `matlab/`, datos y figuras, y un `LEEME.txt` reescrito solo para MATLAB). En el informe se quitaron las dos menciones a Julia (resumen y conclusiones) para que el PDF no afirme algo que el ZIP no muestra; el informe sigue en 5 páginas. Probado extrayendo el ZIP a una carpeta limpia y corriendo los cuatro scripts de MATLAB sin errores. Los scripts de Julia se conservan en el vault (`Practicas/Assignment no. 2/julia/`, `Practicas/Actividad 1 Yule Walker/julia/`).

## [2026-10-26] ingest | Práctica 4 versión 3 — componentes genéricos de la guía (entrega principal)

Se encontró la librería *Simulation Generic Components* (instalada en `ProgramData\Altium\...\Mixed Simulation\Library`; se coloca con Simulate » Place Simulation Generic Component) y se rehizo la práctica con ella, siguiendo la guía (Bode en dB y fase, transitorio de filtros, Monte Carlo del pasa banda y del sumador). El opamp genérico es ideal (`1Meg` = ganancia), por lo que no muestra el límite de ancho de banda ni el slew rate; la versión con modelos de fabricante pasa a anexo. Actualizado: [[practica-4-simulacion-spice-altium]]. Entregable en `entrega_v3/`.


## [2026-10-26] ingest | Práctica 4: proyecto genérico subido a Altium 365
Subido como Practica_4_genericos desde C:\Altium (Make Project Available Online). Causa del fallo previo: GUID de servidor heredado del proyecto v1. Ver [[entidades/practica-4-simulacion-spice-altium]].

## [2026-10-26] ingest | Práctica 4: limpieza de la carpeta e informe simplificado
A pedido del usuario se dejó en practica_4/ solo la guía, Practica_4_genericos/ y entrega_v3/; entrega/, entrega_v2/, P4_Simulacion/ (v1, sigue en Altium 365), Practica_4/ (anexo de fabricante), la hoja de prueba y los subproductos de Altium pasaron a 
eciclaje/ (manifiesto actualizado, 60 + 15 + 15 + 26 archivos…). El informe se reescribió en lenguaje llano (4 págs.) sin el anexo y el ZIP se rehizo (113 MB). Ver [[entidades/practica-4-simulacion-spice-altium]].

## [2026-10-26] ingest | Ejercicio de integridad de potencia (Power Analyzer by Keysight)
A partir de la guía del tutor se analizó la placa de la Práctica 3 (redes DC1, +12, VCC; corrientes estimadas): todas aprobadas, peor caída 7,1 mV en VCC, +20–23 % a 85 °C. Proyecto subido a Altium 365 y entrega en Practicas/Practica_Int_Potencia/. Ver [[ejercicio-integridad-potencia-power-analyzer]].

## [2026-10-27] ingest | Ejercicio de codiseño ECAD-MCAD (Altium + Fusion)
A partir de la guía del tutor se hizo el flujo Push/Pull con MCAD CoDesigner sobre la placa de la Práctica 2: tres cambios mecánicos en Fusion, DRC (12 → 4 violaciones, las previas) y carcasa de 74,6 x 59,35 x 20 mm con 0 interferencias. Proyecto en Altium 365 y documento en Autodesk; entrega en Practicas/Practica_fusion/. Ver [[ejercicio-codiseno-altium-fusion]].

## [2026-10-27] sintesis | Guía de repaso de la Práctica 4
Se guardó el repaso guiado por capítulos de la Práctica 4 como [[guia-repaso-practica-4]] y se marcaron en [repaso.md](estudio/repaso.md) decibelios, FFT y Monte Carlo para reforzar. Incluye la corrección del ejemplo del filtro RC a 1 MHz (deja pasar el 85 %).

## [2026-10-27] lint | Depuración de tesis/sombra digital
A pedido del usuario se retiraron a `reciclaje/` (misma ruta, sin borrar; manifiesto actualizado) 49 archivos de compilación LaTeX, las versiones anteriores del protocolo de la raíz y las carpetas `MCIE_Efrain_v7_logo/`, `Nueva carpeta/` y `protocolo-v4/`. Se actualizaron las rutas en [CLAUDE.md](../CLAUDE.md), [protocolo](tesis/protocolo.md), [cronograma](tesis/cronograma.md), [estado-del-arte](tesis/estado-del-arte.md) y [correcciones-protocolo](tesis/correcciones-protocolo.md); la fuente vigente del protocolo es `Final/`. Los informes de M5 que viven en `sombra digital/` se dejaron en su sitio (no hay copia idéntica en M5).

## [2026-10-27] ingest | OE1 Act. 1.1: búsqueda PRISMA y primera pasada del cribado
Búsqueda ejecutada en Scopus, IEEE Xplore y ACM DL (WoS sin acceso), unión y deduplicación en 1 120 registros y primera pasada del cribado de título y resumen (480 Incluir, 253 Duda, 387 Excluir). Detalle y cifras en [bitacora](tesis/bitacora.md); pendientes actualizados en [pendientes](estudio/pendientes.md). Faltan segundo revisor, texto completo y extracción.

## [2026-10-27] ingest | OE1 Act. 1.1: primeros 40 textos completos
Evaluados en texto completo 40 PDF de acceso abierto (22 incluidos, 18 excluidos) y pre-llenada la hoja Extracción; ver [bitacora](tesis/bitacora.md).

## [2026-10-27] ingest | OE1 Act. 1.1: 58 textos completos más
Reubicados 58 PDF descargados en `Referencias_PDF/texto_completo/` (27 impresiones a PDF leídas con OCR de Windows) y evaluados en texto completo: 25 incluidos y 33 excluidos. Acumulado 105 de 733 (52 incluidos); ver [bitacora](tesis/bitacora.md).

## [2026-10-27] sintesis | OE1: síntesis provisional de los 52 estudios
Se cerró la lectura de texto completo (105 de 733, limitación declarada en el diagrama PRISMA) y se guardó la síntesis provisional como [oe1-sintesis-provisional-52-estudios](sintesis/oe1-sintesis-provisional-52-estudios.md): brechas (sin fusión bayesiana, poca validación en campo, 2 casos latinoamericanos).

## [2026-10-27] ingest | OE1: calidad Q1–Q8 de los 52 estudios
Puntuada la calidad de los 52 incluidos (media 4,97 de 8; Q8 la más baja) en la hoja Extracción y en `Busquedas/Calidad_propuesta.csv`; resumen en [oe1-sintesis-provisional-52-estudios](sintesis/oe1-sintesis-provisional-52-estudios.md).

## [2026-10-27] ingest | OE1: muestra del segundo revisor reducida a 50 registros
Se creó `Muestra_segundo_revisor_50.xlsx` (los 50 primeros de la muestra de 224), se actualizaron mensaje, instrucciones, guía y lista de pasos (entrega hasta el 6-nov) y `integrar_revisor2.py` admite muestras reducidas. La pasada de práctica de Claude no cuenta como kappa; ver [bitacora](tesis/bitacora.md).

## [2026-10-27] ingest | OE1: kappa provisional (revisor 2 simulado por Claude)
Se cargó en Cribado!L la pasada de práctica de Claude sobre los 50 registros de la muestra: kappa 0,85 (concordancia 0,94, 3 discrepancias). Es **provisional y no independiente**; se reemplaza con el revisor humano. Ver [bitacora](tesis/bitacora.md).

## [2026-10-27] ingest | OE1: diagrama PRISMA y tabla de los 52 en el Anexo 1 del protocolo
Actualizado el Anexo 1 de `tesis/sombra digital/Final/` (figura con cifras reales, conteo por base, tabla de 52 incluidos con calidad, observaciones; 52 entradas nuevas en referencias.bib). PDF de 42 págs. sin errores. Ver [bitacora](tesis/bitacora.md).

## [2026-10-27] ingest | OE1: Web of Science como desvío declarado y OpenAlex citado en el protocolo
Se actualizaron el cuerpo (Trabajos Previos y Fase 1) y el Anexo 1 de `tesis/sombra digital/Final/`; se añadió Priem et al. (2022) a referencias.bib. Ver [bitacora](tesis/bitacora.md).

## [2026-10-27] ingest | Cierre de OE1 (Act. 1.1)
A pedido del usuario se cierra OE1 con 105 de 733 informes evaluados y 52 incluidos; solo queda el kappa con un segundo revisor humano. Pendientes actualizados: el hito (1) de diciembre está cumplido y quedan los hitos (2) y (3). Ver [pendientes](estudio/pendientes.md).

## [2026-10-27] sintesis | Marco comparativo (Act. 2.1)
A partir de los 52 estudios incluidos se redactó [marco-comparativo](tesis/marco-comparativo.md): matriz de decisiones por componente (detección, borde, fusión, sombra digital, algoritmos, métricas, validación, contexto regional), 12 antecedentes clave y conexión con M4, M5, M7 y M8. Borrador por verificar con los PDF.

## [2026-10-28] ingest | OE1 cerrado con un solo revisor
Se cierra OE1 sin segundo revisor ni kappa (limitación declarada en el Anexo 1 del protocolo); el segundo revisor pasa a mejora opcional. Ver [bitacora](tesis/bitacora.md).

## [2026-10-28] ingest | Borrada la pasada simulada del revisor 2
Se vació Cribado!L (50 registros) y el aviso de Resumen_PRISMA!A41; el kappa de la hoja vuelve a «n < 10». Ver [bitacora](tesis/bitacora.md).

## [2026-10-28] sintesis | Búsqueda dirigida del marco comparativo (Act. 2.1)
Se consultó OpenAlex con 14 cadenas (fuera de PRISMA) para confirmar los vacíos del marco comparativo. Resultado: ByteTrack, homografía y fusión bayesiana (en estimación) sí existen en la literatura; hay una sombra digital de movilidad urbana (UM-DS, Málaga 2026) y un caso de DRL en Perú que las cadenas del OE1 no recuperaron. La novedad queda en la combinación y la validación en Cuenca. Ver [marco-comparativo](tesis/marco-comparativo.md).

## [2026-10-28] ingest | Literatura complementaria integrada
El Anexo 1 del protocolo suma el apartado 6 (Tabla 8, 9 trabajos de la búsqueda dirigida, fuera de los 52) y se actualizaron el estado del arte y la bitácora. Ver [bitacora](tesis/bitacora.md).

## [2026-10-28] ingest | OE1: 3 informes más y PDF con texto
Reemplazados 26 PDF en imagen por su versión con texto; evaluados R0673 y R0433 (incluidos) y R0692 (EC3). Acumulado 108 de 733 evaluados y 54 incluidos; actualizados el Anexo 1, la hoja y la wiki. Ver [bitacora](tesis/bitacora.md).

## [2026-10-28] sintesis | Verificación de los antecedentes clave
Contrastados 14 estudios contra su texto: 5 imprecisiones corregidas en [marco-comparativo](tesis/marco-comparativo.md) y porcentajes de mejora completados (30 de 54, mediana 32 
## [2026-10-28] sintesis | Verificación de los antecedentes clave
Contrastados 14 estudios contra su texto: 5 imprecisiones corregidas en [marco-comparativo](tesis/marco-comparativo.md) y porcentajes de mejora completados (30 de 54, mediana 32 %), también en el Anexo 1 del protocolo.

## [2026-10-28] ingest | Verificación de los 40 estudios restantes
Excluido R0629 por EC3 (cifras ajenas), corregidos simulador, algoritmo y país en varios estudios y 5 puntajes de calidad. Acumulado 108 evaluados y 53 incluidos; la validación en campo queda en 1 estudio. Ver [bitacora](tesis/bitacora.md).

## [2026-10-29] ingest | Prácticas OPC UA (manual con Prosys y UaExpert): práctica 1 y su informe

Se leyó `OPC UA/guia.pdf` (26 págs., solo imágenes; tres prácticas) y se hizo la **práctica 1**: servidor Prosys con el objeto `MultiTanque` (7 variables más `SetPoint_Alarma`), conexión con UaExpert (certificado autofirmado que hubo que marcar como confiable), navegación, atributos, escritura de `Remote` y reto del nivel contra la alarma. Prosys gratuito no admite crear nodos por OPC UA, así que las variables las creó el usuario en su ventana; los valores iniciales, el movimiento del nivel (onda 20–90, 75 s) y el registro en CSV los hizo un script. La Trend View de UaExpert comprimía la señal y no dibujó la línea fija del 80, de modo que la gráfica del informe se hizo con el CSV y así se declara. Informe IEEE de 4 páginas en lenguaje sencillo, sin mencionar a Claude ni al docente. Ver [[entidades/practicas-opcua-prosys-uaexpert]].

## [2026-10-29] ingest | Práctica 2 del manual OPC UA (scripting con Python) y su informe

Se hizo la práctica 2: `Datalogger.py` (código del manual) y el reto del termostato. La guía no cuadraba con el servidor Prosys gratuito (no existe `Ventilador_ON`, el umbral de 500 no se alcanza con sus variables y el nodo sugerido era `Sawtooth`), así que el usuario creó `Temperatura` y `Ventilador_ON` en Prosys y un script escribió la temperatura simulada (400–600). El termostato hizo 67 ciclos sin contradecir la regla `T > 500` (29 s con el ventilador encendido). Informe IEEE de 3 páginas, en lenguaje sencillo y sin mencionar a Claude ni al docente; declara que la temperatura es simulada y que la gráfica sale del CSV. Ver [[entidades/practicas-opcua-prosys-uaexpert]].

## [2026-10-29] ingest | Práctica 3 del manual OPC UA: archivos del usuario revisados y programas corregidos para el laboratorio

Se leyó la práctica 3 (gemelo digital y sistema real del multitanque, solo accesibles en el laboratorio) y se comprobó que desde este PC no se llega al sistema real (prueba TCP al 4840 fallida; el PC sale por Wi-Fi doméstico). Se probaron con copias los cuatro archivos del usuario en `OPC UA/practica3/ejercicios/`: no funcionaban (puerto 54840 reservado por Windows, NodeId equivocados, `ctrl.py` leía la variable equivocada y no abría válvulas). Se dejó una versión corregida y alineada con el manual en `practica3/programas/` (variables por nombre, solenoide ON/OFF con histéresis, rango 0–1, cm, protecciones para el sistema real) y se probó en casa contra un modelo propio (supuesto, no el gemelo) y contra Prosys. No hay datos del laboratorio, así que el informe de la práctica 3 queda pospuesto. Ver [[entidades/practicas-opcua-prosys-uaexpert]].

## [2026-10-29] sintesis | M8 aplicada a SynchroCity (capa OPC UA para la sombra digital)

A pedido del usuario se leyó el protocolo de tesis (v3 con observaciones del director) y se aplicó lo visto en M8 a SynchroCity. Se creó el prototipo en `M8_Informatica Industrial/OPC UA/sombradigital/` (servidor OPC UA solo lectura con 3 intersecciones simuladas, fusión por `1/σ²` con calidad StatusCode, registrador por suscripción, selector de plan con histéresis, Dockerfile y compose) y un documento en lenguaje sencillo. Probado en casa con datos simulados y con Docker Compose (servidor + registrador en contenedores). OPC UA no figura en el protocolo: es una propuesta. Ver [[sintesis/m8-aplicada-a-synchrocity-opcua]].

## [2026-10-29] sintesis | Registro del proyecto de computación cuántica

El usuario creó `cuantica/` en la raíz del vault para un proyecto de computación cuántica, solo local (añadida a `.gitignore`, commit d00562b). Se registró en el wiki con la página [[entidades/proyecto-cuantica|Proyecto de computación cuántica]] (estado pendiente, sin fuentes todavía) y en `CLAUDE.md`. Falta definir objetivo, alcance y herramientas con el usuario.

## [2026-10-29] sintesis | Corrección: cuantica/ es personal y versionada

El usuario aclaró que el proyecto de computación cuántica no debe ser solo local: es personal, en Qiskit, Cirq o PennyLane. Se quitó `cuantica/` de `.gitignore` y se actualizaron `CLAUDE.md`, el índice y [[entidades/proyecto-cuantica|su página]].

## [2026-10-29] ingest | ejemploMES: análisis y prueba contra el Prosys local

Se analizó `OPC UA/ejemploMES` (MES de una celda con FastAPI, SQLite, Celery/Redis y cliente OPC UA para el multitanque). Se corrieron sus pruebas (30 aprobadas) y una lectura de solo lectura contra el Prosys del usuario: el MES se negó porque `ns=3;i=1017` es `SetPoint_Alarma` y no `State`; se creó `State` (String) en 1020 y se usó `MULTITANK_NODE_IDS`. Luego, con Docker Compose en un proyecto aparte y el modelo propio de la práctica 3 animando los niveles, un trabajo de dos pasos terminó SUCCEEDED. No se tocó el servidor del laboratorio ni se modificó el proyecto. Hallazgos: el trabajo de ejemplo probablemente no es físicamente válido y VALIDATION.md contradice al README sobre poner a cero tras un timeout. Ver [[entidades/ejemplo-mes-multitanque]].

## [2026-10-29] ingest | ejemploMES: prueba de fallo (Remote=False → UNCERTAIN) y resolución

Sobre el Prosys local y el modelo propio de la práctica 3: un `Remote=False` en medio de un trabajo dejó el trabajo UNCERTAIN y la celda bloqueada, sin apagar la bomba; un segundo trabajo esperó en QUEUED hasta que un "operador" apagó los mandos, restauró Remote y resolvió el trabajo como FAILED, tras lo cual el segundo terminó SUCCEEDED. Antes hubo que detener dos procesos `prosys.py` del usuario que sobrescribían niveles con ceros. Ver [[entidades/ejemplo-mes-multitanque]].

## [2026-10-29] ingest | ejemploMES: prueba de timeout

Trabajo imposible de cumplir en 8 s contra el Prosys local con el modelo propio: terminó UNCERTAIN, no envió los comandos finales y la bomba siguió en 1,0 con el nivel subiendo (6,2 → 11,6 cm en 8 s). Se confirma que VALIDATION.md está equivocado sobre la puesta a cero tras un timeout. Resuelto a mano como FAILED. Ver [[entidades/ejemplo-mes-multitanque]].

## [2026-10-29] ingest | ejemploMES: prueba del estado FAILED (servidor caído)

Endpoint del MES apuntado a un puerto sin servidor: dos trabajos terminaron FAILED sin enviar mandos, la celda no se bloqueó y la cola avanzó sola; al restaurar el endpoint al Prosys, un tercer trabajo terminó SUCCEEDED con el historial intacto. Ver [[entidades/ejemplo-mes-multitanque]].

## [2026-10-29] ingest | ejemploMES: prueba de seguridad con certificados

Certificados autofirmados generados para la prueba (URI `urn:mes:client`). Contra el Prosys del usuario el MES fue rechazado (`BadSecurityChecksFailed`, certificado de cliente no confiado) y el usuario eligió no modificar la confianza de su Prosys. Con un servidor de prueba propio (asyncua, Basic256Sha256 + SignAndEncrypt, mismos 8 nodos) el MES conectó y ejecutó un trabajo completo desde Docker (SUCCEEDED); se verificaron los rechazos a un cliente no confiado, a un servidor falso fijado y a una conexión sin seguridad. Ver [[entidades/ejemplo-mes-multitanque]].

## [2026-10-29] ingest | DT_Multitanque: análisis estático del gemelo digital y Tankatwin

Se revisaron por dentro (sin ejecutar) `DTSistemaMultitanque.exe`, sus DLL, las capturas y el contenido de `4.6.rar` (Tankatwin, con modo servidor/twin y modo cliente/Shadow). Conclusión: el twin es un simulador y no sirve para el sistema real; Tankatwin en modo cliente es el candidato, sin verificar. Ver [[entidades/dt-multitanque-gemelo-digital]].

## [2026-10-30] ingest | DT_Multitanque: el usuario lo ejecutó; arranca en modo cliente hacia el sistema real

Con capturas del usuario y el `godot.log` de la app se comprobó que el twin arranca en modo cliente y se conecta solo a `10.21.162.10:4840` (sistema real, inaccesible desde casa), por lo que no abre puerto de servidor. Se corrige la conclusión previa (el `.exe` sí sirve para el sistema real). Ver [[entidades/dt-multitanque-gemelo-digital]].

## [2026-10-30] ingest | Práctica 3: control ON/OFF contra el gemelo digital (Modo Servidor)

Tras elegir Modo Servidor en el gemelo, mi controlador lo leyó en solo lectura y luego escribió mandos: setpoint 15 cm (equilibrio ~16 cm, sin ciclo) y setpoint 20 cm (ciclo 18,99–21,16 cm, periodo 85–89 s). Tanque 2 llegó a 14,3 cm. Sigue pendiente el sistema real. Ver [[entidades/practicas-opcua-prosys-uaexpert]] y [[entidades/dt-multitanque-gemelo-digital]].

## [2026-11-02] sintesis | MHS y MCP frente a IoT/IIoT

Página nueva sin fuente cruda a partir de prensa secundaria sobre el Model Hardware Standard de Anthropic (preview 2026-08-27) y MCP, comparados con OPC UA/MQTT, la pirámide CIM y SynchroCity. Pendiente verificar contra el anuncio oficial. Ver [[sintesis/mhs-mcp-e-iot-iiot]].

## [2026-11-02] ingest | MHS: verificación con el anuncio oficial de Anthropic

Se leyó el anuncio oficial del Model Hardware Standard y se añadió a la síntesis su arquitectura (driver, perfiles, límites de seguridad), mecanismos de control (MCP, CLI, API), socios, resultados autorreportados y límites declarados. Ver [[sintesis/mhs-mcp-e-iot-iiot]].

## [2026-11-02] sintesis | Prototipo sombra_mcp (servidor MCP de solo lectura sobre la sombra OPC UA)

Se construyó y probó `sombradigital/sombra_mcp/` (MCP 2.x + asyncua). Ver [[sintesis/mhs-mcp-e-iot-iiot]].

## [2026-11-04] ingest | Informe de la práctica 3 (OPC UA) con datos del gemelo digital

Se redactó el informe IEEE de 3 páginas con las dos corridas del gemelo (setpoint 15 y 20 cm), la tabla de errores de los programas de partida y el control ON/OFF con histéresis; la parte del sistema real queda explícitamente pendiente del laboratorio. Ver [[entidades/practicas-opcua-prosys-uaexpert]].

## [2026-11-04] ingest | Clase 13 LoRaWAN: práctica L10 y primer nodo del usuario

Se leyó la clase (págs. 24–27 teoría; práctica L10 en págs. 46–47) y las fotos de los nodos. Se instaló el CLI de Meshtastic y esptool en un entorno propio, el driver CP210x (Windows Update, con UAC) y se detuvo el servicio `odoo-iot` que ocupaba el COM3. El nodo 1 resultó ser un ESP32-S3 (8 MB) con firmware LoRaWAN US915 Clase A / OTAA de Heltec, no Meshtastic. Se hizo una copia verificada de su flash. Ver [[entidades/laboratorio-l10-lora]].

## [2026-11-04] ingest | Laboratorio L10: nodo 2 identificado y respaldado

El nodo 2 es otro ESP32-S3 de 8 MB (MAC distinta) con un firmware de transmisión periódica (`TX #n -> valor,contador`), no LoRaWAN. Copia de su flash verificada con dos lecturas idénticas, fuera de git. Ver [[entidades/laboratorio-l10-lora]].

## [2026-11-04] ingest | Laboratorio L10: observación del nodo 2 por serie

Escucha de 180 s sin enviar nada: 87 transmisiones numeradas sin saltos cada ≈2,05 s, valor aleatorio 18–34,5, sin RSSI ni parámetros de radio; constante 915 MHz en su binario. Falta comprobar si emite por radio. Ver [[entidades/laboratorio-l10-lora]].

## [2026-11-04] ingest | Laboratorio L10: firmware P2P propio compilado y cargado en el nodo 2

Se instaló PlatformIO (espressif32 8.0.0, core Arduino 3.3.x) y se escribió un firmware P2P con RadioLib para los dos nodos (versiones rx y tx). Compilan sin errores. Se cargó `tx` en el nodo 2 tras confirmar su MAC y con su copia verificada: el radio SX1262 arranca con los pines de la Heltec V3 y transmite con 43–44 ms en el aire a SF7. Falta cargar `rx` en el nodo 1. Ver [[entidades/laboratorio-l10-lora]].

## [2026-11-04] ingest | Laboratorio L10: receptor cargado en el nodo 1 y enlace P2P verificado

Se cargó la versión `rx` en el nodo 1 (MAC confirmada, copia de seguridad previa). El receptor se fijó en SF7/125 kHz/915 MHz de inmediato y recibe los paquetes del nodo 2 sin pérdidas; se corrigió el formato CSV (la coma de la carga) y se recargó. Faltan las medidas de la Parte 0 a distancia y con otros SF. Ver [[entidades/laboratorio-l10-lora]].

## [2026-11-04] ingest | Laboratorio L10: registrador de medidas y analizador

Se escribieron `registrar_enlace.py` (probado con el enlace real a corta distancia) y `analizar_medidas.py` (probado solo con datos simulados etiquetados): tabla, gráficas, mapa de cobertura y presupuesto de enlace con margen de desvanecimiento. Faltan las medidas de campo y verificar los supuestos. Ver [[entidades/laboratorio-l10-lora]].

## [2026-11-04] ingest | Informe L9-L10 (borrador) con la verificación a corta distancia

Borrador IEEE de 3 páginas: método, tiempos en el aire teóricos y medida real a <1 m (29 paquetes sin pérdidas). Quedan marcados como pendientes las medidas de campo, el presupuesto de enlace con datos reales, la Parte 1 (tablero del laboratorio) y la práctica L9 (sin enunciado). Se anotó que la diapositiva 26 da «×5,4» pero sus cifras (371 y 62 ms) dan 6,0. Ver [[entidades/laboratorio-l10-lora]].

## [2026-11-04] ingest | Laboratorio L10: ajustes persistentes en el firmware P2P

Se añadió persistencia (NVS, espacio de nombres propio) a los ajustes de radio y al rol, con los comandos SAVE y DEFAULTS. Probado en el nodo 1 con reinicios reales; la NVS original no se alteró. Falta recargar `tx` en el nodo 2. Ver [[entidades/laboratorio-l10-lora]].

## [2026-11-04] ingest | Laboratorio L10: transmisor con ajustes persistentes cargado en el nodo 2

Se cargó `tx` (con persistencia) en el nodo 2 y se probó con reinicios reales (SF9 se conserva; DEFAULTS devuelve SF7). El tiempo en el aire medido supera al calculado en 7–8 ms tanto en SF7 como en SF9. Se actualizó el informe L9-L10. Ver [[entidades/laboratorio-l10-lora]].

## [2026-11-04] ingest | Laboratorio L10: pantallas OLED verificadas; los nodos tienen batería

Una foto del usuario muestra las OLED funcionando (TX: enviados 172; RX: 263 recibidos, 0 perdidos, SNR 13,0) y que los nodos siguen encendidos con el USB desconectado, es decir, con batería interna. Falta una función de apagado. Ver [[entidades/laboratorio-l10-lora]].

## [2026-11-05] sintesis | Guía de estudio de LoRa y presupuesto de enlace

PDF de dos páginas con conceptos, fórmulas, seis ejemplos numéricos resueltos de presupuesto de enlace y cuatro ejercicios, para el usuario principiante. Ver [[entidades/laboratorio-l10-lora]].

## [2026-11-05] ingest | Laboratorio L10: prueba del apagado; el botón de la caja es RESET

La prueba real con el usuario mostró que el botón bajo la pantalla es el RESET y no el GPIO0: no hubo eventos de botón, la cuenta atrás no apareció y cada pulsación reinició el nodo. El apagado por serie (`OFF`) sí funciona. Ver [[entidades/laboratorio-l10-lora]].

## [2026-11-05] ingest | Laboratorio L10: decisión sobre el apagado

El usuario decidió no implementar el apagado por doble pulsación de RESET. Queda solo `OFF` por serie. Ver [[entidades/laboratorio-l10-lora]].

## [2026-11-05] ingest | Laboratorio L10: firmware actual en el nodo 1

Cargado `rx` actual en el nodo 1 (MAC confirmada). Probados el arranque, el escaneo (se fijó en SF7 al oír al nodo 2), `OFF` y el despertar por reset. Ver [[entidades/laboratorio-l10-lora]].

## [2026-11-05] ingest | Laboratorio L10: lista de comprobación de campo y correcciones del registrador

Lista de 2 páginas para las medidas de campo. Se corrigió el intervalo del PDR por tiempo (dependía del SF) y se creó `enviar_comando.py`. Se detectó y corrigió que el PDF mostraba `-opcion` y comillas sin espacio (no copiable). Ver [[entidades/laboratorio-l10-lora]].

## [2026-11-05] sintesis | Material de defensa de la tesis: guía de repaso v3 y presentación

Se prepararon, a partir del PDF de 30 páginas con las observaciones del director, la guía de repaso de 10 bloques (v2, y v3 ampliada para principiantes con Bloque 0, ampliaciones teóricas y glosario) y una presentación de 17 diapositivas con notas. Los archivos Word y PowerPoint quedan fuera de git. Ver [[tesis/bitacora]].

## [2026-11-06] ingest | Protocolo corregido: nueva ruta de la versión vigente

El PDF, el `.tex` y `referencias.bib` de `MCIE_Efrain_Alvarado_Final_4_corregido` pasaron a `tesis/sombra digital/Final/corregido_4_vigente/` (el PDF vigente tiene 44 págs. e incluye el Anexo 1 con la búsqueda real, 1 489 → 53). Se actualizaron las rutas en `CLAUDE.md`, `estudio/repaso.md` y `tesis/bitacora.md`. Para recompilar el `.tex` hay que copiar junto a él `imagenes/` y `datos_personales.tex`. Ver [[tesis/protocolo]].

## [2026-11-06] ingest | Trabajo de validación (valve.txt): informe en lenguaje sencillo y ZIP solo con MATLAB

Tras una captura de ENOVA («Trabajo de validación — valve.txt», cierre 6-nov-2026 23:59) se comprobó que el trabajo estaba resuelto desde el 6-oct (informe IEEE de 3 págs. y scripts) pero sin paquete de entrega. Se revisó el informe contra los cinco criterios de la rúbrica (cubre los cinco), se reescribió en lenguaje sencillo (`Informe_Validacion_Simple.tex`/`.pdf`: glosario de términos, explicaciones en palabras, sin Julia) y se armó `Tarea_validacion_entrega/` con el PDF y `Tarea_validacion_codigo.zip` (script `assignment_validacion.m`, `valveProp.csv`, 3 figuras, `.mat` y `LEEME.txt`). Resultados del informe, reproducidos ese día con el script de Julia: posición n = 1 con Q = 308.0 (9 barras fuera; correlación cruzada Q = 94.5, 11 fuera) y n = 2 con Q = 28.8 (2 fuera; 10.4, 0 fuera), FIT de validación en simulación 65.2 → 73.1 %; flujo n = 1 con Q = 25.7. Incidencia: `matlab -batch` seguía diciendo «license has expired» (error 10) aunque el usuario la había renovado, y `license_info.xml` indica licencia en línea (`onlinelicensing`); el ZIP lleva el script tal como se verificó el 6-oct, sin nueva prueba. Actualizado `estudio/pendientes.md`. Conceptos: [[validacion-de-modelos]], [[metodo-minimos-cuadrados]], [[proyecto-identificacion-valvula-control]].

## [2026-11-06] query | Trabajo de validación: informe aún menos técnico

El usuario pidió una versión menos técnica (nivel principiante) y que el resumen no empezara con «Este informe comprueba, con palabras sencillas». Se reescribió `Informe_Validacion_Simple.tex` con una analogía de estudiar para un examen, términos cotidianos («datos de estudio», «datos del examen», «lo que sobra» en lugar de residuo, «nota Q», «más memoria» para el orden 2) y sin la fórmula de Ljung-Box ni la forma general del ARX. Se conservaron todas las tablas, cifras y los cinco criterios de la rúbrica; 3 págs., sin referencias rotas. Se reemplazaron el PDF y el `LEEME.txt` (también más sencillo) del paquete `Tarea_validacion_entrega/`; el ZIP conserva el mismo script de MATLAB.

## [2026-11-06] query | Kitchenham frente a PRISMA 2020 en el Anexo 1 y guía de repaso v6

Pregunta del usuario: si la revisión PRISMA 2020 del PDF corregido es la del curso de M1 y si coincide con las guías de Kitchenham. Hallazgos: C5 no nombra PRISMA ni Kitchenham (estructura de tipo Kitchenham); el PDF cita PRISMA 2020 y no a Kitchenham; imprecisión de «cuatro fases» (PRISMA 2020 tiene tres bloques); sin registro de protocolo ni segundo revisor. Se corrigió [revision-sistematica-prisma](conceptos/revision-sistematica-prisma.md) (que llamaba PRISMA al contenido de M1), [m1-sistemas-investigacion](modulos/m1-sistemas-investigacion.md), el [índice](index.md) y la [bitácora](tesis/bitacora.md). Se generó la guía v6 (versión corregida con fórmulas y apartado Kitchenham) y una propuesta de redacción en `tesis/sombra digital/Final/MCIE_corregido/`.

## [2026-11-06] sintesis | Presentación de sustentación y copia del .tex con Kitchenham

Se aplicó la oración de Kitchenham y PRISMA 2020 a una copia del `.tex` del protocolo corregido (recompilado, 45 págs.) y se preparó `SynchroCity_sustentacion_protocolo.pptx` (23 diapositivas con notas, ~30 min) a partir de él. Detalle en la [bitácora](tesis/bitacora.md); entrada en el [índice](index.md). Archivos locales en `tesis/sombra digital/Final/MCIE_corregido/`.

## [2026-11-06] sintesis | Cronograma en tres etapas (nov 2026 – dic 2027)

El cronograma de la tesis pasa a tres etapas entre noviembre de 2026 y diciembre de 2027 (E1 nov–feb, E2 mar–jul, E3 ago–dic). Se actualizaron la copia del `.tex`, la presentación de sustentación y la guía de repaso v6 en `MCIE_corregido/`, y en el wiki [cronograma](tesis/cronograma.md), [protocolo](tesis/protocolo.md), el concepto de revisión sistemática, los pendientes y la [bitácora](tesis/bitacora.md).

## [2026-11-07] ingest | Proyecto final de M6 (FreeRTOS en ESP32 con Wokwi) y esqueleto del Tema 6

El usuario pidió cuál de los seis temas del enunciado conviene a la tesis; se recomendó el Tema 1 por encaje técnico y el Tema 6 por encaje con su perfil, y el usuario eligió el 6. Se leyó el enunciado completo (PDF sin capa de texto, leído como imagen) y se verificó la sintaxis de `wokwi.toml`, escenarios y GDB en la documentación de Wokwi (la documentación no menciona SystemView ni Tracealyzer). Se creó la página [proyecto-final-m6-rtos-verificacion-ia](entidades/proyecto-final-m6-rtos-verificacion-ia.md) y el esqueleto local `M6_.../Proyecto_Final_RTOS/` (plantillas de diseño, especificación, verificación, bitácora e informe IEEE; scripts; sin firmware ni decisiones de diseño, a propósito). Sin compilar ni simular: las herramientas no están instaladas.

## [2026-11-07] ingest | Esqueleto alternativo del Tema 1 (planificación de tiempo real, variante RTA)

A pedido del usuario se preparó el Tema 1 junto al del Tema 6: `M6_.../Proyecto_Final_RTOS_Tema1/` (plantillas de diseño, especificación, verificación, investigación, bitácora e informe IEEE; guía de teoría en lenguaje sencillo; calculadora `scripts/rta.py` probada contra el ejemplo clásico con R = 1, 3, 10). Sin tareas ni firmware elegidos por nadie, porque la rúbrica evalúa las decisiones propias previas al uso de la IA. Se creó el concepto [planificacion-tiempo-real-rta](conceptos/planificacion-tiempo-real-rta.md) y se actualizó la [entidad del proyecto final](entidades/proyecto-final-m6-rtos-verificacion-ia.md). En ambas plantillas de informe se corrigió `\url` sin el paquete `url`; las dos compilan.

## [2026-11-07] ingest | Instalación de Wokwi (CLI y extensión de VS Code)

Con la autorización del usuario se instalaron `wokwi-cli` 0.29.1 (script oficial `install.ps1`, leído antes de ejecutarlo: baja el binario de GitHub a `~/.wokwi/bin` y lo agrega al PATH del usuario) y la extensión *Wokwi for VS Code* 4.1.0. Pendiente del usuario: activar la licencia de la extensión (F1, «Wokwi: Request a new License») y crear el token de la CLI. Detalle en [proyecto-final-m6-rtos-verificacion-ia](entidades/proyecto-final-m6-rtos-verificacion-ia.md).

## [2026-11-07] ingest | Práctica 5, Parte 1 (nodo de monitoreo del tablero con FreeRTOS)

Se leyó la guía (PDF sin capa de texto, leído como imagen) y se generó `Practicas/practica_5/01_clase1/` con las plantillas de prompt de la guía: proyecto ESP-IDF, `diagram.json` y `wokwi.toml` de Wokwi, `main.c` con tres tareas (Tabla 3 completada: prioridades 3/2/1, stack 3072) y README con la lista de verificación. Comprobado: `wokwi-cli lint` sin errores, conteos de `xTaskCreate` y `vTaskDelayUntil`, ausencia de `delay(` y `adc1_get_raw`, y la fórmula del NTC. **No se compiló ni simuló**: el comando de Docker fue bloqueado por el sistema de permisos y no se rodeó. Página nueva: [practica-5-nodo-monitoreo-freertos](entidades/practica-5-nodo-monitoreo-freertos.md).

## [2026-11-07] ingest | Compilación de la Práctica 5, Parte 1

Con la autorización explícita del usuario se compiló `Practicas/practica_5/01_clase1/` con la imagen `espressif/idf:v5.3` en Docker: sin errores ni advertencias, `clase1.bin` de 0x2f100 bytes. Sigue sin simularse (falta el token de la CLI de Wokwi o la licencia de la extensión). Detalle en [practica-5-nodo-monitoreo-freertos](entidades/practica-5-nodo-monitoreo-freertos.md).

## [2026-11-07] ingest | Simulación de la Práctica 5, Parte 1 en Wokwi

El usuario activó la licencia de la extensión de VS Code y simuló el proyecto; por su captura: circuito completo, `T_corriente` cada 100 ticks exactos, panel correcto en reposo (0,0 A, 24,0 °C, LED y relé apagados) y sin reinicios hasta 1:34. Pendientes de la lista: sobrecorriente, calentamiento, 2 minutos completos. Detalle en [practica-5-nodo-monitoreo-freertos](entidades/practica-5-nodo-monitoreo-freertos.md).

## [2026-11-07] ingest | Práctica 5, Parte 1 verificada con Wokwi CLI

Con un token de Wokwi CI creado por el usuario (el primero se reemplazó porque quedó visible en una captura) se simuló el proyecto por línea de comandos: escenario de reposo y sobrecorriente, variante con el NTC a 60 °C para el relé, y una corrida de 121 s. Todo cumple la lista de verificación de la guía. Hallazgo: el NTC no tiene controles de automatización en Wokwi CLI. Detalle en [practica-5-nodo-monitoreo-freertos](entidades/practica-5-nodo-monitoreo-freertos.md).

## [2026-11-09] ingest | Práctica 5, Partes 2 y 3 (borrador provisional)

Sin las guías de las Partes 2 y 3, se dedujeron de la Parte 1 y de los parámetros del usuario. Parte 2: mutex, consola única por cola, pulsador con interrupción y antirrebote; verificada con Wokwi CLI. Parte 3: T_monitor mide stack, ciclos, CPU y heap; los stacks de 3072 B se ajustaron a 2048 a 2816 B (≈22 % menos) y se re-verificó. Tres interpretaciones mías por revisar (50 ms = carga simulada, núcleos 0/1, prioridades corregidas a Rate Monotonic) y un conflicto abierto (temperatura a 30 s frente a 1 s). Detalle en [practica-5-nodo-monitoreo-freertos](entidades/practica-5-nodo-monitoreo-freertos.md).

## [2026-11-11] sintesis | Mecánica cuántica básica (primera página de conceptos de cuántica)

Consulta del usuario sobre qué sabe el wiki de cuántica: solo existía la página del proyecto, sin conceptos. Se creó [[conceptos/mecanica-cuantica-basica]] (postulados, qubit y esfera de Bloch, bra-ket, puertas, Bell/CNOT, medición y NISQ, conexiones con M3/M4/M7/SynchroCity). Es conocimiento general, sin fuente cruda (`fuentes: 0`). Se enlazó desde [[entidades/proyecto-cuantica]] y el índice. Siguiente: página de programación cuántica.

## [2026-11-11] sintesis | Programación cuántica: circuitos y frameworks

Segunda página de cuántica: [[conceptos/programacion-cuantica-circuitos]] (modelo de circuito, comparación Qiskit/Cirq/PennyLane, algoritmos variacionales, parameter-shift, limitaciones). El código del estado de Bell en los tres frameworks y el gradiente por parameter-shift se ejecutaron en un venv temporal (qiskit 2.6.2, aer 0.18.2, cirq-core 1.7.0, pennylane 0.45.1) y los resultados coinciden con lo esperado. Hallazgos: endianness distinta (Qiskit little-endian), formato de histograma distinto, API de primitivas en Qiskit 2.x. `cuantica/` sigue vacía; falta definir objetivo.

## [2026-11-11] sintesis | Objetivo de cuantica/ definido

El usuario definió el objetivo de [[entidades/proyecto-cuantica]]: aprender los fundamentos de computación cuántica, ejecutando solo en simuladores. Se añadió una ruta de aprendizaje propuesta de seis pasos (por confirmar). La conexión con SynchroCity y la maestría queda como etapa opcional final. `cuantica/` sigue vacía.

## [2026-11-11] ingest | cuantica/: entorno y primer script (qubit y Bloch)

Se creó `cuantica/.venv` (ignorado) con `requirements.txt` y el script `01_qubit_bloch.py` (paso 1 de la ruta). Se ejecutó: las coordenadas de Bloch, la distinción |+>/|-> por fase relativa, HH = I y Rz como fase global dieron lo esperado. Detalle en [[entidades/proyecto-cuantica]]. Primera fuente real de la carpeta.

## [2026-11-11] ingest | cuantica/: paso 2, Bell y entrelazamiento

Script `cuantica/02_bell_entrelazamiento.py` ejecutado: los cuatro estados de Bell tienen entropía de entrelazamiento de 1 bit (el producto |+>|+>, 0), Phi+ da ZZ=XX=+1 y YY=−1, las marginales son 50/50 (no-señalización) y 2000 shots dan solo 00 y 11. Detalle en [[entidades/proyecto-cuantica]]; teoría en [[conceptos/mecanica-cuantica-basica]].

## [2026-11-11] ingest | cuantica/: paso 3, Deutsch-Jozsa, teleportación y Grover

Script `cuantica/03_algoritmos_pequenos.py` ejecutado: Deutsch-Jozsa distingue constante de balanceada con una consulta; la teleportación llega a fidelidad 1,0 solo con las correcciones; Grover sobre 8 elementos alcanza 0,945 con 2 iteraciones y baja con más (coincide con la fórmula teórica). Detalle en [[entidades/proyecto-cuantica]]. Un primer intento falló por imprimir «θ» en la consola de Windows (cp1252); se cambió a ASCII.

## [2026-11-11] ingest | cuantica/: paso 4, QFT, estimación de fase e idea de Shor

Script `cuantica/04_qft_fase_shor.py` ejecutado: la QFT hecha a mano coincide con la DFT; la estimación de fase es exacta para φ diádica y converge como 2⁻ᵗ para φ=1/3; con U|y>=|7y mod 15> las fases propias 0, 1/4, 1/2, 3/4 llevan al orden r=4 y a los factores 3 y 5. Detalle en [[entidades/proyecto-cuantica]]. Limitación: no es un Shor completo.

## [2026-11-11] ingest | cuantica/: paso 5, VQE y QAOA con PennyLane

Script `cuantica/05_vqe_qaoa_pennylane.py` ejecutado: VQE converge a la energía exacta (error 7,7e-8) y parameter-shift coincide con backprop; QAOA MaxCut (5 nodos) sube la razón de aproximación de 0,82 a 0,93 con p=1..3 sin garantizar el óptimo. Detalle en [[entidades/proyecto-cuantica]]; teoría en [[conceptos/programacion-cuantica-circuitos]]. Puente a SynchroCity (QUBO) solo como hipótesis.

## [2026-11-11] ingest | cuantica/: paso 6, ruido y mitigación

Script `cuantica/06_ruido_mitigacion.py` ejecutado con Qiskit Aer: canales depolarizante, de amplitud y de fase sobre la esfera de Bloch; decaimiento T1 conforme a la teoría; caída de fidelidad de Bell con la profundidad; ZNE con plegado de CX y corrección de lectura por matriz de calibración. Cierra la ruta de seis pasos de [[entidades/proyecto-cuantica]]. Cautela: el ruido es sintético y depolarizante, favorable a la extrapolación.

## [2026-11-11] sintesis | QUBO semafórico con QAOA

Script `cuantica/07_qubo_semaforico.py` (paso 7, opcional) y página [[sintesis/qubo-semaforico-qaoa]]. Juguete sintético de 8 intersecciones: QAOA baja el costo esperado de 64,8 a ~53,5 pero no mejora con p; el recocido simulado halla el óptimo en 99 % de intentos. Se detectó y corrigió un error propio: la instancia no es «frustrada», es submodular y se reduce a min-corte (verificado en el script). Conclusión para la tesis: formulación QUBO válida, sin evidencia de ventaja cuántica.

## [2026-11-11] ingest | Curso IBM «Basics of quantum information», Lección 1

Primera fuente externa de `cuantica/` (Nielsen & Chuang no está en el vault, se eligió el curso web de IBM Quantum Learning). Lección 1 «Single systems» leída por un subagente (resumen parafraseado). Contrastada con [[conceptos/mecanica-cuantica-basica]] y [[conceptos/programacion-cuantica-circuitos]]: respalda estado, Born, unitariedad y puertas; no cubre Bloch, no-clonación, entrelazamiento ni ruido, que quedan marcados como sin respaldo en una sección «Fuentes y verificación». Nueva página [[entidades/curso-ibm-basics-of-quantum-information]] con el estado de las lecciones 2 a 4.

## [2026-11-11] ingest | Curso IBM «Basics of quantum information», Lección 2

Lección 2 «Multiple systems» leída por un subagente (la página «Quantum information» llegó truncada, ~17 % solo por resumen y no usado). Respalda estado producto/entrelazado, Bell, CNOT, medición parcial, no-señalización y el orden de Qiskit (qubit 0 a la derecha). Hallazgos para corregir/matizar en [[conceptos/mecanica-cuantica-basica]]: el curso no define la traza parcial (la entropía de entrelazamiento de mi script no tiene respaldo aquí) y no menciona universalidad ni la puerta T. Estado de lecciones en [[entidades/curso-ibm-basics-of-quantum-information]].

## [2026-11-11] ingest | Carpeta cuantica/curso-ibm/

A pedido del usuario se creó `cuantica/curso-ibm/` con un README y las notas parafraseadas de las lecciones 1 y 2 del curso de IBM (lecciones 3 y 4 pendientes). No es copia del curso: son las notas del subagente ordenadas, con URLs. Enlazada desde [[entidades/curso-ibm-basics-of-quantum-information]].

## [2026-11-11] ingest | Curso IBM «Basics of quantum information», Lección 3

Lección 3 «Quantum circuits» leída por un subagente (cuatro páginas completas, sin código de Qiskit). Respalda la convención de orden de Qiskit, fase global, no-clonación y mediciones proyectivas. Matiz aplicado a [[conceptos/mecanica-cuantica-basica]]: la no-clonación demostrada es para clonación perfecta con unitarias, no «ninguna operación». Siguen sin respaldo Bloch, hermiticidad de las Pauli y universalidad de {H,T,CNOT}. Notas en `cuantica/curso-ibm/leccion-3-quantum-circuits.md`.

## [2026-11-11] ingest | Curso IBM «Basics of quantum information», Lección 4 (curso completo)

Lección 4 «Entanglement in action» y página del examen leídas por un subagente (completas). Respaldan teleportación, superdensa y CHSH (3/4 clásico, cos²(π/8) cuántico); el circuito de `cuantica/03_algoritmos_pequenos.py` es compatible. Matices: la fidelidad 0,5 sin corrección es un promedio sobre resultados; la no-señalización la respalda la Lección 2, no la 4. Con esto el curso queda leído entero; siguen sin respaldo Bloch, Pauli hermíticas, universalidad, traza parcial y ruido. Notas en `cuantica/curso-ibm/leccion-4-entanglement-in-action.md`.

## [2026-11-11] ingest | Curso IBM «Foundations of Quantum Error Correction», Lección 1

Segundo curso de la serie. Portada y Lección 1 (cuatro páginas) leídas por un subagente. Respalda la discretización de errores, los códigos de repetición y de Shor y el uso de operadores de Kraus; no respalda T1/T2, NISQ ni mitigación, que siguen siendo conocimiento general en [[conceptos/mecanica-cuantica-basica]]. La cifra de equilibrio 0,0323 del código de Shor se verificó numéricamente. Notas en `cuantica/curso-ibm-qec/`; ficha [[entidades/curso-ibm-foundations-quantum-error-correction]]. Lecciones 2 a 4 pendientes.

## [2026-11-11] ingest | cuantica/: paso 8, corrección de errores

Script `cuantica/08_correccion_errores.py` ejecutado: repetición de 3 qubits con ancillas, código de fase y Shor de 9 qubits (decodificador ideal por estabilizadores). Las cifras del curso de IBM se reproducen exactamente: equilibrio 0,5 (3 qubits) y 0,0323 (Shor), 0 de 36 pares de errores Y corregidos. Un error propio corregido sobre la marcha: la tabla de correcciones usaba Y en vez de Z en el código de fase. Detalle en [[entidades/proyecto-cuantica]] y [[entidades/curso-ibm-foundations-quantum-error-correction]].

## [2026-11-11] ingest | Curso IBM de corrección de errores, Lección 2 (estabilizadores)

Lección 2 leída por un subagente (cuatro páginas completas). Respalda por fin la hermiticidad de las Pauli y los ocho generadores del código de Shor de mi script 08; define código estabilizador (k = n − r, distancia, corrección hasta (d−1)/2); los Clifford no son universales. Se añadió la parte 5 al script `08_correccion_errores.py`: la fuerza bruta de `[[n,k,d]]` da `[[9,1,3]]` para Shor y `[[5,1,3]]` para el código de 5 qubits con los generadores del curso. Siguen sin respaldo: universalidad de {H,T,CNOT}, Bloch, T1/T2, NISQ, mitigación. Notas en `cuantica/curso-ibm-qec/leccion-2-stabilizer-formalism.md`.

## [2026-11-11] ingest | Curso IBM de corrección de errores, Lección 3 (construcción de códigos)

Lección 3 leída por un subagente (cuatro páginas completas): códigos CSS, toroidal `[[2L², 2, L]]`, superficie, color y «gross». Nuevo script `cuantica/09_css_toricos.py` (paso 9): por fuerza bruta sobre GF(2), Shor y Steane son CSS, el código de 5 qubits no lo es, y el toroidal da `[[8,2,2]]` y `[[18,2,3]]` con 2L² − 2 generadores independientes, como el curso. El decodificador por emparejamiento y el umbral de ≈ 10 % no se verificaron. Esta lección no respalda ninguno de los puntos pendientes de [[conceptos/mecanica-cuantica-basica]]. Notas en `cuantica/curso-ibm-qec/leccion-3-quantum-code-constructions.md`.

## [2026-11-11] ingest | Curso IBM de corrección de errores, Lección 4 (curso completo)

Lección 4 y examen leídos por un subagente (completos; diagramas no vistos). Respalda propagación de errores en CNOT, puertas transversales, Eastin–Knill, T por teleportación con estados mágicos, destilación y teorema del umbral. Nuevo script `cuantica/10_tolerancia_fallos.py` (paso 10) que lo comprueba: Steane transversal (H, S†, CNOT) sí, T no; T por teleportación con fidelidad 1; concatenación en el modelo de capacidad de código. No se simularon destilación, extracción tolerante de síndrome ni el umbral a nivel de circuito. Con las ocho lecciones leídas de los dos cursos siguen sin respaldo: universalidad de {H,T,CNOT}, Bloch, T1/T2, NISQ, mitigación y traza parcial. Notas en `cuantica/curso-ibm-qec/leccion-4-fault-tolerant-quantum-computing.md`.

## [2026-11-11] ingest | Fuentes de NISQ, mitigación de errores y matrices de densidad

Búsqueda de fuentes para los puntos pendientes. Tres lecturas parciales por subagentes: Preskill 2018 (NISQ; ≈ mitad leída literalmente), Cai et al. 2023 (mitigación; ≈ 27 % leído) y cuatro páginas de matrices de densidad del curso de IBM *General formulation of quantum information* (de 20). Quedan respaldados: parametrización de Bloch, matriz de densidad, traza parcial, definición y rango de NISQ, mitigación frente a corrección, extrapolación a ruido cero y corrección de lectura. Siguen sin fuente: T1/T2, universalidad de {H,T,CNOT}, entropía de entrelazamiento y los canales de Kraus (páginas de canales sin leer). Detalle y cobertura en [[entidades/fuentes-nisq-ruido-y-matrices-de-densidad]]; consolidado en [[conceptos/mecanica-cuantica-basica]].

## [2026-11-11] ingest | Curso IBM General formulation, lección Quantum channels

Cuatro páginas leídas por un subagente (texto vía extractor: fórmulas transcritas). Respaldan canal CPTP, Kraus, Stinespring, Choi y los canales reset, dephasing y despolarizante. No aparecen amortiguamiento de amplitud, bit-flip ni T1/T2. Nuevo script `cuantica/11_canales_kraus.py` (paso 11) que lo comprueba (su parte 7, amortiguamiento de amplitud y T1, es derivación propia). Notas en `cuantica/curso-ibm-general/leccion-2-quantum-channels.md`; ficha en [[entidades/fuentes-nisq-ruido-y-matrices-de-densidad]].

## [2026-11-11] ingest | T1/T2 y amortiguamiento de amplitud (Krantz 2019, doc de Qiskit Aer)

Dos lecturas por subagentes: Krantz et al. 2019 (versión ar5iv, parte literal y parte por resumen) y las cuatro páginas de ruido de la doc de Qiskit Aer 0.18.2. Respaldan T1, T2, Tφ, T2 ≤ 2T1 y los Kraus de amortiguamiento de amplitud y de fase; la doc no da la conversión desde t, T1, T2 (la derivé yo) y confunde la población de |0>/|1> en `excited_state_population` (resuelto numéricamente: |1>). Nuevo `cuantica/12_relajacion_t1_t2.py` (paso 12). Siguen sin fuente la universalidad de {H,T,CNOT} y la entropía de entrelazamiento. Ficha: [[entidades/fuentes-nisq-ruido-y-matrices-de-densidad]], adenda 5.

## [2026-11-11] ingest | Universalidad de {H,T,CNOT} (Boykin 1999, Dawson y Nielsen 2005)

Dos lecturas parciales por subagentes (ar5iv). Respaldan la universalidad aproximada de {H, T, CNOT} con la rotación de ángulo irracional λπ (cos λπ = cos²(π/8)) y el teorema de Solovay–Kitaev (longitud O(log^c(1/ε)), c ≈ 3,97). Los apéndices de Boykin y las secciones 5.2 a 7 de Dawson-Nielsen no se leyeron literalmente; CNOT + SU(2) universal queda como cita de Barenco et al. Nuevo `cuantica/13_universalidad.py` (paso 13). Sigue sin fuente la entropía de entrelazamiento. Ficha: [[entidades/fuentes-nisq-ruido-y-matrices-de-densidad]], adenda 6.

## [2026-11-11] ingest | Entropía de entrelazamiento (Plenio y Virmani 2007)

Lectura parcial por subagente de Plenio y Virmani (ar5iv; literal ≈ 41 % del texto: secciones II a IV y parte de V). Respalda E = S(ρ_A) = S(ρ_B) en puros, forma de Schmidt, log d para el maximalmente entrelazado y 0 para separables; aclara que el artículo no restringe S a puros sino que la fija para puros y construye otras medidas para mixtos. Las páginas de la doc de Qiskit (`entropy`, `entanglement_of_formation`) dieron 404. Nuevo `cuantica/14_entropia_entrelazamiento.py` (paso 14). Ficha: [[entidades/fuentes-nisq-ruido-y-matrices-de-densidad]], adenda 7.

## [2026-11-11] lint | Repaso final de las páginas de concepto de cuántica

Repaso línea por línea de [[conceptos/mecanica-cuantica-basica]] y [[conceptos/programacion-cuantica-circuitos]] contra las fuentes leídas. Se corrigieron el cuerpo y el frontmatter (fuentes 10 y 2), la definición de T2, la universalidad aproximada, y se marcaron como conocimiento general sin fuente Shor, Grover, la irreversibilidad de la medición, la generalización de ventaja en control/ML, los barren plateaus y las comparaciones de frameworks. Se comprobó ejecutando el orden de bits en los tres frameworks, 17 GB a 30 qubits y 1/√shots. Se añadió un bloque «Repaso final» a cada página.

## [2026-11-11] ingest | Curso IBM General formulation, lección General measurements

Cuatro páginas leídas por un subagente (extractor: fórmulas transcritas; sin código de Qiskit). Respaldan POVM, Naimark, medición parcial, discriminación de estados (Helstrom–Holevo y condición de Holevo–Yuen–Kennedy–Lax) y tomografía de un qubit por Paulis y por la medición tetraédrica. Nuevo `cuantica/15_mediciones_povm.py` (paso 15): comprueba los ejemplos del curso, la construcción de Naimark, Helstrom en 200 casos aleatorios y la convergencia de la tomografía. Quedan sin leer 8 páginas del curso (introducción de matrices de densidad, purificaciones, fidelidad, examen). Notas en `cuantica/curso-ibm-general/leccion-3-general-measurements.md`; ficha: [[entidades/fuentes-nisq-ruido-y-matrices-de-densidad]], adenda 8.

## [2026-11-11] ingest | Curso IBM General formulation, purificaciones y fidelidad

Cuatro páginas leídas por un subagente (extractor: fórmulas transcritas; sin código de Qiskit): introducción, purificaciones y fidelidad de la lección 4, más la introducción de matrices de densidad. Respaldan purificación, Schmidt, equivalencia unitaria, fidelidad (sin cuadrado), Fuchs–van de Graaf, medición suave y Uhlmann. Nuevo `cuantica/16_purificacion_fidelidad.py` (paso 16). El curso queda con 16 de 20 páginas leídas (falta el examen y alguna página sin listar). Notas en `cuantica/curso-ibm-general/leccion-4-purifications-and-fidelity.md`; ficha: [[entidades/fuentes-nisq-ruido-y-matrices-de-densidad]], adenda 9.

## [2026-11-11] lint | Corrección del recuento de páginas del curso General formulation

Las entradas anteriores daban 20 páginas como total del curso; la lista real suma 17 (matrices de densidad 5, canales 4, mediciones 4, purificaciones y fidelidad 3, examen 1). Lecturas: 8, 12 y finalmente 16 de 17 (falta el examen). Corregido en la ficha de fuentes y en [[conceptos/mecanica-cuantica-basica]]; las entradas anteriores del log se dejan como están (append-only).

## [2026-11-11] ingest | Curso IBM General formulation, página del examen

Leída por un subagente (solo instrucciones, sin preguntas): 20 preguntas, 16 aciertos para la insignia foundational por Credly, sin límite de tiempo declarado, bloqueo temporal tras dos intentos fallidos. No realizado. Con esto las 17 páginas del curso están leídas (parcialmente por extractor; ver [[entidades/fuentes-nisq-ruido-y-matrices-de-densidad]], adenda 10).

## [2026-11-11] ingest | Curso IBM Fundamentals of quantum algorithms, Lección 1

Portada y las cinco páginas de la Lección 1 (modelo de consultas, Deutsch, Deutsch–Jozsa con Bernstein–Vazirani, Simon) leídas por un subagente, completas; circuitos como imágenes no vistos; Qiskit 2.1.1 en la página de Deutsch. Respaldan U_f, el retroceso de fase, los conteos de consultas (1 frente a 2^{n−1}+1, error 2^{−k+1}) y el post-procesado de Simon (n+10 ejecuciones). Nuevo `cuantica/17_algoritmos_consulta.py` (paso 17). Cubre parte de lo que hacía mi script 03 (Deutsch–Jozsa); Grover, QPE y Shor esperan a las lecciones 3 y 4. Ficha: [[entidades/curso-ibm-fundamentals-of-quantum-algorithms]]; notas en `cuantica/curso-ibm-algoritmos/`.

## [2026-11-11] ingest | Curso IBM Fundamentals of quantum algorithms, Lección 2

Cuatro páginas leídas por un subagente, completas; sin Qiskit (solo SymPy y `math.gcd`); circuitos como imágenes no vistos. Respaldan el coste como tamaño del circuito, el conjunto de puertas elementales (universal, sin prueba), la Toffoli, la simulación de lo clásico (circuito Q de calcular-copiar-deshacer), la medida diferida y los costes aritméticos. La página no enuncia ninguna reducción factorización–mcd ni la reducción a periodo (eso queda para la Lección 3). Nuevo `cuantica/18_fundamentos_algoritmicos.py` (paso 18); tres de sus comprobaciones son débiles y están marcadas como tales en las notas. Ficha: [[entidades/curso-ibm-fundamentals-of-quantum-algorithms]].

## [2026-11-11] ingest | Curso IBM Fundamentals of quantum algorithms, Lección 3

Cuatro páginas leídas por un subagente, completas; sin Qiskit; circuitos como imágenes no vistos. Respaldan el problema y el circuito de QPE con sus cotas (4/π² y 1/4), la QFT de m² puertas, la reducción de factorización a búsqueda de orden, M_a y sus autovectores, las fracciones continuas con el mcm de los denominadores, el coste O(n³) y el algoritmo clásico envolvente (probabilidad de no fallar ≥ 1/2, afirmada sin demostración completa). Nuevo `cuantica/19_fase_y_shor.py` (paso 19); la QPE se calcula con álgebra exacta, no con controlled-M_a compilada. En la sección 7 de [[conceptos/mecanica-cuantica-basica]], Shor y QPE pasan a tener fuente; Grover sigue pendiente de la Lección 4. Ficha: [[entidades/curso-ibm-fundamentals-of-quantum-algorithms]].

## [2026-11-11] ingest | Curso IBM Fundamentals of quantum algorithms, Lección 4

Seis páginas leídas por un subagente, completas; sin Qiskit; la ruta con `/en/` y `grovers-algorithm` da 404 (la correcta es `grover-algorithm`). Respaldan la operación G y su rotación de 2θ, t = ⌊π/(4θ)⌋, las cotas de éxito (1 − 1/N, 1 − s/N, s/N), O(√(N/s)) consultas, el caso de s desconocido y la optimalidad asintótica (afirmada). Nuevo `cuantica/20_grover.py` (paso 20); no reproduce que duplicar T falle ni verifica la cota inferior. En la sección 7 de [[conceptos/mecanica-cuantica-basica]], Grover pasa a tener fuente; queda sin fuente el álgebra lineal cuántica. Ficha: [[entidades/curso-ibm-fundamentals-of-quantum-algorithms]].

## [2026-11-11] ingest | Página del examen del curso IBM Fundamentals of quantum algorithms

Leída completa por un subagente, sin iniciar sesión ni abrir el examen. 20 preguntas, mínimo 16, bloqueo temporal tras dos intentos fallidos, insignia de nivel intermedio vía Credly (se comparten nombre, correo e insignia). No indica tiempo, temas ni costo. Examen no realizado. Ficha: [[entidades/curso-ibm-fundamentals-of-quantum-algorithms]].

## [2026-11-11] ingest | Curso IBM Quantum Machine Learning, lecciones 1 y 2

Portada y lista de lecciones leídas por un subagente (instructor y versión de Qiskit no aparecen); Introduction y Classical ML review leídas completas por otro, sin ver vídeos ni diagramas AVIF. Respaldan: alcance CQ, la advertencia de que el entrelazamiento no es paralelismo exponencial, la dequantización, la única prueba de existencia citada (Liu–Arunachalam–Temme, 2021), SVM primal y dual, kernel cuántico, QNN y re-subida de datos, y el formato del examen (20 preguntas, mínimo 70 %). Nuevo `cuantica/21_qml_fundamentos.py` (paso 21, datos sintéticos; no se descargó el CSV del curso). Ficha: [[entidades/curso-ibm-quantum-machine-learning]]. Descubierto al explorar el catálogo de IBM Training: hay otros cursos sin leer (Variational Algorithm Design, Quantum diagonalization, Tools for quantum advantage).

## [2026-11-11] ingest | Curso IBM Quantum Machine Learning, lección 3 (Data encoding)

Página leída por un subagente, **truncada**: ~63 % del texto literal (hasta la mitad de la sección del feature map Z); el resto llegó solo como resumen generado y se marca como segunda mano. Respalda basis, amplitude, angle, phase, dense angle y efficient_su2; ZFM, ZZFM y PFM quedan de segunda mano (de ellos se comprobó ZFM y ZZFM en Qiskit). Nuevo `cuantica/22_codificacion_datos.py` (paso 22): la lista de amplitudes del curso coincide; los CX de `initialize` salen 1, 4, 11, 26 y 57 con 2 a 6 qubits (síntesis genérica, no un mínimo). Ficha: [[entidades/curso-ibm-quantum-machine-learning]].

## [2026-11-11] ingest | Curso IBM Quantum Machine Learning, lección 4 (Quantum kernel methods)

Página completa (39 490 caracteres, sin señal de truncado) leída por un subagente; imágenes no vistas; sin versiones de librerías. Respalda: kernel = probabilidad de todos 0 del circuito de solapamiento (el cuadrado del kernel), matriz por mitades 90 × 90 y 30 × 90, SVC precalculado, reglas de profundidad de dos qubits, ruido (1 − p)^N y la advertencia de que el 100 % de exactitud no implica ventaja. No usa QSVC ni kernels proyectados ni nombra la concentración de kernels. Nuevo `cuantica/23_kernels_cuanticos.py` (paso 23, datos sintéticos): `scikit-learn` no está instalado en `.venv`, se usó ridge con kernel precalculado como sustituto de SVC, sin comparación concluyente con un kernel gaussiano; observación propia del decaimiento ≈ 2⁻ⁿ del kernel medio. Ficha: [[entidades/curso-ibm-quantum-machine-learning]].

## [2026-11-11] ingest | Curso IBM Quantum Machine Learning, lección 5 (QVCs y QNNs)

El lector de páginas la cortaba en ~66 % (39 908 de 60 750 caracteres) y sus resúmenes de la parte final se tomaron por dudosos; se completó con el navegador integrado (texto de la página, 57 871 caracteres), y el resumen resultó ser correcto. Respalda: modelo f_θ(x) con Z^{⊗8}, ansatz 1 → 60 % y ansatz 2 → 100 %, escalado a 36 qubits con 72 parámetros y profundidades 11 y 5, 9 transpilaciones con profundidad de dos qubits 10, y que no se espera ventaja con estos datos. No da exactitud en hardware ni preguntas de comprobación. Nuevo `cuantica/24_qvc_qnn.py` (paso 24): ansatz 1 → 0,623 de prueba, ansatz 2 → 0,973, profundidades iguales a las del curso; reparto y semillas distintos (falta `scikit-learn`). Ficha: [[entidades/curso-ibm-quantum-machine-learning]]. Pendiente: el 37 % final de la lección 3 y el examen.

## [2026-11-11] ingest | Curso IBM Quantum Machine Learning, lección 3: se completa el 37 % final

El 37 % final de `data-encoding` (ZFM, ZZFM, PFM, revisión de mapas, hardware eficiente, referencias) se leyó con el navegador integrado, que da el texto completo de la página; la lección queda completa. Hallazgos: la fórmula del PFM de la página (exp(i Σ φ_S P)) es esquemática; `pauli_feature_map` de Qiskit 2.6.2 equivale a H y un producto de exponenciales exp(−i (α/2) φ_S P) por término (solapamiento 1,000000000000, α = 2 y α = 1). R_ZZ es máximamente entrelazante en π/2 (1 bit); los CX de ZZ y Pauli-XX para n = 3 a 9 son 6, 12, 20, 30, 42, 56 y 72 frente a 2 a 8 de efficient_su2 y 0 de ZFM, coherente con la afirmación de la página. La versión de Qiskit sigue sin conocerse. Sección 9 añadida a `cuantica/22_codificacion_datos.py` (el script se restauró desde git tras sobrescribirse por error mientras se ampliaba). Ficha: [[entidades/curso-ibm-quantum-machine-learning]].

## [2026-11-11] ingest | Curso IBM Variational Algorithm Design, lección 1

Portada y estructura (7 lecciones y examen) leídas con el navegador integrado; lección 1 (`variational-algorithms`) leída completa (6 353 caracteres, fórmulas parcialmente rotas en el texto extraído, sin código). Respalda: flujo híbrido con referencia, forma variacional, coste como combinación lineal de Paulis y optimizador clásico; el teorema variacional (⟨H⟩ ≥ λ₀, igualdad solo si el ansatz contiene el fundamental) y su generalización. Nuevo `cuantica/25_teorema_variacional.py` (paso 25): la cota se cumple; un ansatz producto sin CX no alcanza el fundamental; un punto inicial cercano al óptimo no redujo las evaluaciones de COBYLA (141 frente a 136), lo que la página solo sugiere como posible. Ficha: [[entidades/curso-ibm-variational-algorithm-design]]. Pendiente: lecciones 2 a 7 y examen.

## [2026-11-11] ingest | Curso IBM Variational Algorithm Design, lección 2 (Reference states)

Leída completa con el navegador integrado (4 529 caracteres, 5 celdas de código, sin imágenes de salida; ahora se extrae el LaTeX de las fórmulas). Respalda: estado de referencia U_R|0⟩ no parametrizado; tipos por defecto, clásico (X en el qubit 0 → |001⟩), cuántico ((|100⟩ + |111⟩)/√2), plantilla TwoLocal y específico de la aplicación (zz_feature_map); errata de notación en U_R. No mide el efecto de la referencia. Nuevo `cuantica/26_estados_de_referencia.py` (paso 26): estados y plantillas coinciden; la referencia de menor energía usó 108 evaluaciones frente a 137 de la de mayor energía, las cuatro alcanzan el fundamental en 20 de 20 inicios (señal débil). Ficha: [[entidades/curso-ibm-variational-algorithm-design]]. Pendiente: lecciones 3 a 7 y examen.

## [2026-11-11] ingest | Curso IBM Variational Algorithm Design, lección 3 (Ansätze and variational forms)

Leída completa con el navegador integrado (12 237 caracteres, con código, sin imágenes de salida). Respalda: ansatz U_A = U_V U_R, dimensionalidad 2^{2n}, compromisos velocidad/precisión/ruido, circuitos N-locales, TwoLocal, efficient_su2, QAOAAnsatz para max-cut y un VQC. Nuevo `cuantica/27_ansatz_y_formas_variacionales.py` (paso 27). **Error en la página:** el ejemplo de max-cut tiene corte máximo 4 con {0, 2} frente a {1, 3}, no «el nodo 0 frente al resto» (corta 3). `NLocal`, `TwoLocal` y `BlueprintCircuit` están en desuso desde Qiskit 2.1 (se eliminarán en la 3.0). La dimensión 2^{2n} es la de los unitarios, no la de los estados puros (2^{n+1} − 2). Ficha: [[entidades/curso-ibm-variational-algorithm-design]]. Pendiente: lecciones 4 a 7 y examen.

## [2026-11-11] ingest | Curso IBM Variational Algorithm Design, lección 4 (Cost functions)

Leída completa con el navegador integrado (Qiskit 1.1.0 en la página). Respalda: Sampler y Estimator, circuitos auxiliares por Pauli, Σ p λ = ⟨P⟩, coste de VQE (XX − 3YY, mínimo −4), mapeo de max-cut (corte 4 con coeficientes 0,5 y desplazamiento −2,5) y la curva 2 sin²(θ/2) − 1. Nuevo `cuantica/28_funciones_de_coste.py` (paso 28). Sin errores de la página; no reproducidos T-REx, ZNE ni hardware; no confirmados los coeficientes del hamiltoniano de código. Ficha: [[entidades/curso-ibm-variational-algorithm-design]]. Pendiente: lecciones 5 a 7 y examen.

## [2026-11-11] ingest | Curso IBM Variational Algorithm Design, lección 5 (Optimization loops)

Leída completa con el navegador integrado. Respalda: ejemplos SLSQP y BFGS (reproducidos al dígito), costo del optimizador global, bootstrapping, caída de la varianza del gradiente con el número de qubits. No respalda (en simulación exacta): vulnerabilidad a mínimos locales en el ejemplo de 2 qubits (100 % de éxito en 60 inicios) ni «COBYLA menos afectado por mesetas». Nuevo `cuantica/elementos/29_bucles_de_optimizacion.py` (paso 29; los scripts quedaron en `elementos/` por una reorganización ajena a esta sesión). Ficha: [[entidades/curso-ibm-variational-algorithm-design]]. Pendiente: lecciones 6 y 7 y examen.

## [2026-11-11] ingest | Curso IBM Variational Algorithm Design, lecciones 6 y 7 (Instances and extensions; Examples and applications)

Leídas completas con el navegador integrado. Nuevos `cuantica/elementos/30_vqe_ssvqe_vqd_qsr.py` y `cuantica/elementos/31_ejemplos_y_aplicaciones.py` (pasos 30 y 31). Lección 6: el VQD de la página da 5,61 como tercer valor, que no es un autovalor (−6, 4, 4, 6); β debe superar λ₁ − λ₀; el coste es un polinomio trigonométrico de grado 1 por parámetro. Lección 7, errores: con la referencia H + CX los parámetros 0 dan energía +2, no −6; los «eigenvalues» de VQD son valores del coste y con 4 092 disparos en el solapamiento las energías reales difieren; el primer excitado de H₂ de la página (−1,0323) no es el exacto (−1,2446); el max-cut usa coeficientes 1 con desplazamiento −2,5 (corte máximo 4, la página muestra −5,09). Resuelve la duda de la lección 4 sobre los coeficientes. No reproducido: el efecto «fundamental impreciso deja el excitado cerca del fundamental». Ficha: [[entidades/curso-ibm-variational-algorithm-design]]. Pendiente: examen (el usuario decide; no se realiza por él).

## [2026-11-11] ingest | Curso IBM Variational Algorithm Design, página del examen

Leída sin iniciar sesión. 20 preguntas, mínimo 16 correctas, dos intentos antes del bloqueo temporal; insignia por Credly con intercambio de nombre y correo. La página no incluye preguntas; el examen no se realiza ni se inicia sesión en IBM por el usuario. Ficha: [[entidades/curso-ibm-variational-algorithm-design]].

## [2026-11-11] ingest | Curso IBM Quantum Diagonalization Algorithms (portada)

Leída la portada y el índice: 6 lecciones (introduction, vqe, krylov, sqd-overview, sqd-implementation, skqd) y examen con insignia por Credly. Creadas la ficha [[entidades/curso-ibm-quantum-diagonalization-algorithms]] y la carpeta `cuantica/curso-ibm-diagonalizacion/`. Ninguna lección leída todavía.

## [2026-11-11] ingest | Curso IBM Quantum Diagonalization Algorithms, lección 1 (Introduction)

Leída completa (3 822 caracteres, sin código ni cifras). Respalda: nada que verificar; solo la descripción de VQE y SQD y la estructura del curso (examen de 20 preguntas, 70 %). Nuevo `cuantica/elementos/32_sqd_juguete.py` (paso 32), **ilustración propia**: proyectar un Ising de 10 qubits sobre bitstrings muestreados del fundamental exacto converge rápido si el estado es concentrado y casi no ahorra nada si es difuso. Ficha: [[entidades/curso-ibm-quantum-diagonalization-algorithms]].

## [2026-11-11] ingest | Curso IBM Quantum Diagonalization Algorithms, lección 2 (VQE)

Leída completa (43 758 caracteres; sin vídeo ni respuestas de las preguntas de comprobación). Respalda: energías fundamentales de los dos hamiltonianos, 4 parámetros del ansatz, principio variacional, escalado 1/ε² en disparos. Error de la página: `efficient_su2` de 4 qubits con 3 repeticiones da 32 parámetros, no 16. El resultado de hardware (−0,533 frente a −0,7029) no se explica por ruido de disparo (−0,702 simulado). Nuevo `cuantica/elementos/33_vqe_diagonalizacion.py` (paso 33). Ficha: [[entidades/curso-ibm-quantum-diagonalization-algorithms]]. Pendiente: lecciones 3 a 6 y examen.

## [2026-11-11] ingest | Curso IBM Quantum Diagonalization Algorithms, lección 3 (Krylov)

Leída completa (83 281 caracteres; sin vídeo, imágenes ni respuestas de las preguntas de comprobación; algunas fórmulas rotas). Respalda: ejemplo a mano, matriz 5×5, argumento del descenso, dt = 0,1745, ventaja de tiempo clásica a n ≳ 110 (una pasada). **Errores:** el ejemplo de hardware (Heisenberg con J = (1, 3, 2)) viola el supuesto del Hadamard eficiente (|0…0⟩ no es autoestado: ‖H|0⟩ − E|0⟩‖ = 6; diferencia 2,15 en H̃); el «exacto» 2,3915 es el mínimo de un bloque, no el fundamental (−35,108); la cota de Chebyshev del Apéndice II omite dt y no se cumple; la matriz de prueba no es semidefinida positiva. Nuevo `cuantica/elementos/34_krylov_cuantico.py` (paso 34). Ficha: [[entidades/curso-ibm-quantum-diagonalization-algorithms]]. Pendiente: lecciones 4 a 6 y examen.

## [2026-11-11] ingest | Curso IBM Quantum Diagonalization Algorithms, lección 4 (SQD, visión general)

Leída completa (24 552 caracteres; sin vídeo ni imágenes). Respalda: los tres casos del 8 × 8, la H ancha (−1,4267 frente a −2,2081), la cota superior (0 violaciones en 15 067 proyecciones aleatorias), 2³² y la fracción cubierta por el muestreo uniforme. Matices: la tolerancia al ruido solo vale con soporte completo (con soporte parcial el vector extra recibe amplitud 0,066); «sin varianza» es cierto dado el subespacio, pero el muestreo introduce variación (desviación 0,067 con 50 muestras en un Ising de 10 qubits); la dimensión 65 780 × 65 780 del N₂ coincide con C(26, 5), por espín (inferencia mía). Nuevo `cuantica/elementos/35_sqd_vision_general.py` (paso 35). Ficha: [[entidades/curso-ibm-quantum-diagonalization-algorithms]]. Pendiente: lecciones 5 y 6 y examen.

## [2026-11-11] ingest | Curso IBM Quantum Diagonalization Algorithms, lección 5 (SQD Implementation)

Leída completa (31 570 caracteres; sin figuras; hardware y PySCF/ffsim/qiskit-addon-sqd no ejecutados). Respalda: aritmética de orbitales/qubits, ejemplo a mano de recuperación de configuraciones, 1 kcal/mol = 1,594 mHa, cota superior. **Errores/matices:** el subespacio es el producto de cadenas α×β únicas (cuadrados perfectos 147² … 796²), no «máx. 500 vectores»; el SQD de la página (24 mHa) queda peor que el CCSD con el que se inicializa el ansatz (6,85 mHa); la línea de «precisión química» del código es 1 mHa frente a 1,6 mH del texto. Réplica propia en un Hubbard de 7 sitios: el error lo domina el tamaño del subespacio, la recuperación no mostró mejora clara. Nuevo `cuantica/elementos/36_sqd_implementacion.py` (paso 36). Ficha: [[entidades/curso-ibm-quantum-diagonalization-algorithms]]. Pendiente: lección 6 y examen.

## [2026-11-11] ingest | Curso IBM Quantum Diagonalization Algorithms, lección 6 (SKQD)

Leída completa (12 715 caracteres; sin figuras ni respuestas ocultas; hardware y qiskit-addon-sqd no ejecutados). Simulación propia sin ruido de la cadena XXZ de 22 espines (vector de estado, 100 000 disparos por circuito). **Número que no coincide:** la energía «exacta» de la página (−23,934184) no es el fundamental (−23,936013). Respalda: convergencia con r (error 0,108 → 0,0065 para r = 2 a 5), fundamental disperso (solapamiento de Néel 0,306), el aporte del muestreo de Krylov frente a un subespacio aleatorio, y que un dt pequeño empeora. Matiz: dt = 0,15 sobrepasa π/‖H‖ (0,131) sin perjudicar. Nuevo `cuantica/elementos/37_skqd.py` (paso 37). Ficha: [[entidades/curso-ibm-quantum-diagonalization-algorithms]]. Con esto las 6 lecciones quedan leídas; pendiente: el examen.

## [2026-11-11] ingest | Curso IBM Quantum Diagonalization Algorithms, página del examen

Leída la página de entrada: 20 preguntas, mínimo 16 correctas, dos intentos antes del bloqueo temporal, encuesta posterior, insignia por Credly (comparte nombre, correo e insignia). No se lanzó ni se realizó el examen y no se compartieron datos personales. Ficha: [[entidades/curso-ibm-quantum-diagonalization-algorithms]].

## [2026-11-11] ingest | Curso IBM Tools for Quantum Advantage, portada e índice

Leída la portada: curso sobre supresión, mitigación, detección y corrección de errores, con 7 lecciones (Introduction, Noise and errors, Error suppression, Error mitigation, Error correction I y II, Modern workflows) y un examen que sigue en desarrollo. Aún ninguna lección leída. Ficha: [[entidades/curso-ibm-tools-for-quantum-advantage]]. Notas en `cuantica/curso-ibm-ventaja/`.

## [2026-11-11] ingest | Laboratorio L10: banco virtual del docente (Partes I, III y V)

Instalado el banco `Practicas-Banco-Deet` (Docker, solo local, en `.gitignore`) y configurado ChirpStack v4 (US915 sub-banda 2, perfil clase A, decodificador JS, aplicación y dispositivo). Programas nuevos en `Laboratorio_L10_LoRa/programas_banco/` (esclavo Modbus del Controllino, nodo OTAA con trama de 9 B, flujo de Node-RED). Uplink decodificado 34,2 °C / 53,7 % con alarma de temperatura; autocorrector 7/7. Datos del enlace simulados por el banco. Incidencias: auto-actualización de Docker Desktop y CRLF de git rompiendo el script de PostgreSQL. Sin la AppKey en ningún archivo versionado. Ficha: [[entidades/laboratorio-l10-lora]]. Pendiente: Partes II y IV, retos, y los dos PDF nuevos (`TallerLoRa_P2P_INI`, `Banco3D_L10_LoRaWAN_INI`).

## [2026-11-11] ingest | Laboratorio L10: banco virtual, Parte II (unión y fallos provocados)

Observada la unión sana (JoinAccept a 5 s, DevAddr nueva en cada reunión) y provocados tres fallos: pasarela en FSB 1 (sin tramas), bridge en `us915_0` (ChirpStack aborta por región distinta) y AppKey equivocada (`Invalid MIC`). Banco restaurado y autocorrector 7/7. El mensaje «Join rechazado» del nodo es genérico: sale igual en los tres. Datos del enlace simulados. Ficha: [[entidades/laboratorio-l10-lora]]. Pendiente: Parte IV y retos.


## [2026-11-13] ingest | Práctica 2 APE (motor DC): informe sencillo y paquete de entrega

Tras una captura de ENOVA («Práctica 2: Análisis espectral y modelos AR/ARMA sobre datos reales del motor DC», cierre 14-nov-2026 23:59) se comprobó que el trabajo ya existía en `practica2_ape/` (datos reales del 25-sep e informe `.odt` en borrador) y se armó la entrega. Se reejecutaron en MATLAB los scripts de análisis (todas las cifras del borrador se reproducen) y se revisó la señal cruda: a 3 V el escalón da ~2100 pulsos/s (362 rad/s) y el barrido estático dio 138 rad/s, la discrepancia de calibración que el borrador solo anotaba. Dos afirmaciones del borrador se corrigieron: la τ del polo del AR (0.256 s) no coincide con el escalón real (63 % en ~0.03 s) y el ARMA se justifica por la blancura del residuo (Q 14.0 frente a 31.2) más que por el FIT. Nuevo: `p2_figuras_informe.m` (8 figuras y números), `Informe_Practica2_Motor_Simple.tex`/`.pdf` (IEEEtran, 5 págs.), `Practica2_entrega/` (PDF + ZIP solo MATLAB, probado desde copia limpia) y `p2_barrido_estatico_v2.m` para el taller. Actualizados `estudio/pendientes.md` y `modulos/m7-modelado-identificacion.md`. Conceptos: [[ecuaciones-yule-walker]], [[validacion-de-modelos]].

## [2026-11-13] ingest | Práctica 1 APE (planta térmica): informe sencillo y paquete de entrega

Tras una captura de ENOVA («Práctica 1: Adquisición y caracterización de series temporales reales», cierre 10-nov-2026 23:59, ya vencido) se comprobó que el trabajo ya existía en `practica1_ape/` (datos reales del 25-sep e informe `.odt` en borrador) y se armó la entrega. Al reejecutar el análisis en MATLAB varias cifras del borrador no coincidían con los datos: temperaturas (22.4 → 37.7 °C con máximo 38.25 °C, y 27.9 → 42.7 °C con ventilador, no 25 → 40.8 °C) y, sobre todo, la constante de tiempo sin ventilador, que el borrador daba como ≥ 1200 s (límite de búsqueda del ajuste con 60 s de datos) y de ahí un factor ≥ 38 del ventilador; con 120 s es ≈ 230 s (184 s con ambiente fijo) y el factor es 4.4–7.3. También se mostró que la ACF del tramo estacionario depende de la tendencia quitada (≈ 0.15 con recta, ≤ 0.07 con 2.º grado), lo que responde la P1 con datos propios. Nuevo: `p1_figuras_informe.m`, `Informe_Practica1_Temperatura_Simple.tex`/`.pdf` (IEEEtran, 4 págs.) y `Practica1_entrega/` (PDF + ZIP solo MATLAB, probado desde copia limpia). Actualizados `estudio/pendientes.md` y `modulos/m7-modelado-identificacion.md`. Conceptos: [[autocorrelacion-y-espectro-de-procesos-estacionarios]], [[procesos-estocasticos-y-ruido-blanco]].

## [2026-11-13] query | Práctica 1 APE: informe aún menos técnico

El usuario pidió una versión más sencilla (nivel principiante). Se reescribió `Informe_Practica1_Temperatura_Simple.tex`: título «Medir y Conocer una Señal de Temperatura Real», glosario con palabras cotidianas (ruido sin patrón, memoria de la señal, gráfica de frecuencias), sin la fórmula de la autocorrelación ni la banda del 95 %, y con explicaciones en palabras de la tendencia, el ruido y la constante de tiempo; se conservaron todas las cifras, tablas y los cinco criterios de la rúbrica (4 págs.). Se reemplazó el PDF de `Practica1_entrega/`; el ZIP no cambia.

## [2026-11-13] query | Práctica 2 APE: informe aún menos técnico

El usuario pidió el PDF de la Práctica 2 en lenguaje simple, como el de la Práctica 1. Se reescribió `Informe_Practica2_Motor_Simple.tex`: glosario con palabras cotidianas, sin chi-cuadrado, FFT ni la fórmula del FIT; AIC, polos, nota Q y Yule-Walker explicados en palabras; se conservaron todas las cifras, tablas, figuras, las respuestas P1–P3 y los cinco criterios de la rúbrica (5 págs.). Se reemplazó el PDF de `Practica2_entrega/`; el ZIP no cambia.

## [2026-11-14] query | Práctica 2 APE: cableado, calibración resuelta e informe actualizado

En el laboratorio, `p2_prueba_de_vida` daba ~2400 Hz constantes con 0, 1, 3 y 5 V: el motor giraba a tope sin obedecer a `ao0`. Por las fotos del montaje se vio que AGND de la myDAQ no estaba unido a GND del EPC; con ese cable el motor se detuvo a 0 V y los pulsos pasaron a ser de 0 a 5 V y crecientes con el voltaje. Se repitió `p2_barrido_estatico.m` (10 kHz): pendiente 138.5 rad/s/V (antes 54.28), arranque 0.42 V, 357.4 rad/s a 3 V contra 362 rad/s del salto, máximo 442.6 rad/s a 3.75 V y caída después, probablemente por saturación del conteo (~4 lecturas por pulso a 10 kHz; no confirmado). Se reemplazó `epc_p2_estatico.mat` (el viejo quedó como `epc_p2_estatico_2026-09-25_subcontado.mat`), se regeneraron figuras y PDF, se actualizó el texto del informe y de `LEEME.txt`, y se rehízo el ZIP de `Practica2_entrega/` (probado desde copia limpia). No se pudo establecer qué cableado había en septiembre, así que el informe no atribuye a la falta de tierra los pulsos débiles de entonces. Actualizados `estudio/pendientes.md` y `modulos/m7-modelado-identificacion.md`.

## [2026-11-14] ingest | Práctica 3 APE: scripts LS/RLS con PRBS y ensayo general

A partir del capítulo 4 del manual y de la captura de ENOVA (cierre 17-nov-2026 23:59, lab 18h00–21h00) se creó `Practicas/practica3_ape/`: LS y RLS propios verificados contra el sistema simulado (a1 = −0.7, b1 = 0.5), PRBS por LFSR (período 1023, balanceada), adquisición sincronizada a 20 kHz, análisis ARX con validación cruzada, Reto escalón contra PRBS y avance con la válvula de la Tarea 2 (ARX [1 1 2] de la posición, FIT libre 67.6 %; ARX [1 1 6] del flujo, 53.3 %). Se probó toda la cadena con un motor simulado (`_SIM`, no son datos reales). Pendiente: datos reales del lab, informe IEEE y ZIP. Conceptos: [[../conceptos/minimos-cuadrados-recursivos]].

## [2026-11-14] ingest | Práctica 3 APE: datos reales, alineación de la lectura, informe y paquete de entrega

El usuario tomó los datos en el lab (PRBS de identificación y de validación, y un escalón; 20 kHz). Hallazgo: la myDAQ no sincroniza `ao0` con `ai1`; la lectura arranca 985 muestras (49.2 ms) después de la salida, igual en ambos registros. Se escribió `p3_alinear.m` (estima el desfase con un ARX [1 2 0]; validado con un motor simulado de retraso conocido: 1050 estimado como 1047). Sin alinear: FIT −7 % y ganancia −14.9; alineado: ARX [1 1 1] 37.5 % y [1 2 0] 74.4 % en validación, polo 0.844. Reto: con el escalón cond(ΦᵀΦ) 3×10⁵–3×10⁶ contra 10³ (PRBS), FIT 23.6/31.0 %, incertidumbre 4.4× mayor. Se redactó `Informe_Practica3_Motor_PRBS.tex`/`.pdf` (5 págs., lenguaje sencillo, respuestas P1–P3, avance con la válvula) y se armó `Practica3_entrega/` (PDF + ZIP solo MATLAB, probado desde copia limpia). Cifras del informe contrastadas con la salida real de los scripts (se corrigieron cuatro: FIT sin alinear −7 y no −5, escalón 2 ventanas antes y no 3, zona lineal hasta 3.25 V, se quitó un sesgo no verificado). Hallazgo a revisar: τ del motor ≈ 0.09–0.12 s según los modelos con entrada, no 0.03 s como dice el informe de la P2. Conceptos: [[../conceptos/minimos-cuadrados-recursivos]]. Actualizados `estudio/pendientes.md` y `modulos/m7-modelado-identificacion.md`.

## [2026-11-14] ingest | Práctica 4 APE: modelo de estados, observador de Ackermann y filtro de Kalman (scripts y Parte A)

A partir del capítulo 5 del manual y de la ficha de ENOVA (cierre 24-nov-2026 23:59, lab 18h00–21h00) se creó `Practicas/practica4_ape/`. `p4_modelo_motor.m` toma los datos de la P3 (alineados 49.2 ms), estima con `ssest` un modelo de 2 estados **con término directo D** (sin D el FIT de validación cae de 74.9 % a 33 %) y lo pasa a forma canónica observable (x1 = velocidad). Polos 0.934 y 0.848, ganancia 99 rad/s/V; hay un cero en 0.932 casi cancelando el polo lento (ctrb numéricamente de rango 2 pero con valor singular mínimo 0.0018, obsv bien condicionada). Ackermann con polos [0.5 0.5]: Ke = [0.782; −0.542]. P2 (simulación con verdad conocida): polos en 0.05 amplifican el ruido 1.95×, 0.5 → 0.80×, 0.86 → 0.12× pero tardan 32 muestras en converger. P3: con un par no observable `acker` no da error, solo un aviso de matriz singular y devuelve Ke = [NaN Inf]. Hallazgo: a voltaje constante de 2 V el motor no gira a 293 rad/s (promedio de la PRBS) sino ~220 (recta estática), así que en la Parte B las variaciones se miden respecto a la velocidad de ese registro. `p4_kalman.m` (filtro del listing 5.3 con D, R por diferencias, Q = qI sintonizada con innovación normalizada = 1, Reto con Q/R, P1 con `dare`: el Kalman en régimen coincide con un Ackermann de esos polos) y `p4_avance_proyecto.m` (ARX de la válvula a estados de 2 y 6 estados, Kalman). Probado con un motor simulado (`_SIM`, no son datos reales). Pendiente: datos reales con `p4_adquisicion.m`, informe y ZIP. Conceptos: [[../conceptos/filtro-de-kalman]], [[../conceptos/observadores-de-estado]], [[../conceptos/controlabilidad-y-observabilidad]].

## [2026-11-14] ingest | Práctica 4 APE: datos reales, informe y paquete de entrega

El usuario tomó los datos con `p4_adquisicion.m` (2 V constantes 5 s y escalón 2→3 V). A 2 V el motor giró a 216.6 rad/s (recta estática 218.8; la PRBS de la P3 promediaba 293: no linealidad), el escalón subió +139 rad/s (el modelo da +99). R = 15.2 (rad/s)² por diferencias; Q = 3.16·I elegida con innovación normalizada = 1. Variación paso a paso: cruda 5.82, observador 4.01, Kalman 3.04 rad/s; los tres siguen el escalón igual de rápido (0.12–0.14 s). Reto: Q/R = 1e-4 ignora la medición (K≈0, no sigue el escalón), 1e4 copia la medición (K = [1 0]); K en régimen coincide con un Ackermann de los mismos polos (0.449 ± 0.291j). Se redactó `Informe_Practica4_Motor_Kalman.tex`/`.pdf` (4 págs.) y se armó `Practica4_entrega/` (PDF + ZIP solo MATLAB, probado desde copia limpia). Limitaciones declaradas: no hay velocidad verdadera (se mide suavidad), el ruido de conteo (±8.7 rad/s) deja dientes de sierra, ctrb al límite por un cero (0.932) que casi cancela el polo 0.934. Conceptos: [[../conceptos/filtro-de-kalman]], [[../conceptos/observadores-de-estado]].

## [2026-11-14] ingest | Práctica 5 APE: validación estadística de la válvula y scripts de Kalman con datos frescos

A partir del capítulo 6 del manual y de la ficha de ENOVA (cierre 1-dic-2026 23:59; sesión compartida con la sustentación del proyecto final) se creó `Practicas/practica5_ape/`. Se tomó la válvula de control como «modelo del proyecto final» (es el que arrastran los avances de las P3 y P4). `p5_validacion_valvula.m` (70/30, Toolbox: `arx`, `armax`, `oe`, `compare`, `resid`; Ljung-Box a 20 retardos): flujo ARX [1 1 6] FIT 68.2 % en identificación contra 51.4 % en validación (simulación; 83.8/76.5 % a un paso), residuos pasan blancura (Q = 25.5 < 31.4, solo ρ(1) = −0.35 fuera de banda); posición ARX [1 1 2] 76.8/67.7 % y **no** pasa (Q = 307.6, ρ(1) = +0.78), con ARX [2 2 2] sube a 73.0 % y Q = 31.0, ρ(1) = −0.12 (AIC −7.21 contra −5.71). OE da el mayor FIT de simulación (77.0 % en la posición con 2 parámetros) pero sus residuos no son blancos por construcción. Hallazgo: la brecha ident.-valid. del flujo no es sobreajuste (con 2 parámetros no hay de dónde) y no crece al subir el orden. `p5_adquisicion.m` y `p5_kalman_fresco.m` (error de predicción a un paso del Kalman de la P4 sobre una PRBS fresca, sin reajustar Q y R) quedan listos y probados con un registro sustituto; faltan los datos reales, el informe y el ZIP. Conceptos: [[../conceptos/filtro-de-kalman]], [[../conceptos/calidad-del-modelo-y-diseno-experimental]].

## [2026-11-14] ingest | Práctica 5 APE: datos frescos, informe y paquete de entrega

El usuario tomó la PRBS fresca de 10 s con `p5_adquisicion.m`. Filtro de Kalman de la P4 sin reajustar (R = 15.2, Q = 3.16·I): error de predicción a un paso 7.6 rad/s contra 34.0 de variación, innovación normalizada media 1.38, Ljung-Box Q = 81.0 (no blanco), ρ(1) = −0.31 (ruido de conteo del encoder); modelo solo 66.9 %, Ackermann 78.6 % y Kalman 77.5 % a un paso (el Kalman no gana en predicción, gana en suavizado). Se redactó `Informe_Practica5_Validacion_Kalman.tex`/`.pdf` (4 págs.) con Parte A, Reto de 7 estructuras (ARX, ARMAX, OE), Parte B y P1–P3, y se armó `Practica5_entrega/` (PDF + ZIP solo MATLAB, probado desde copia limpia). Conclusión de modelo: flujo ARX [1 1 6] (parsimonia), posición ARX [2 2 2] (el ARX [1 1 2] de las P3 y P4 estaba corto de orden); la brecha ident.–valid. del flujo no es sobreajuste sino cambio de nivel y ruido. Conceptos: [[../conceptos/filtro-de-kalman]], [[../conceptos/calidad-del-modelo-y-diseno-experimental]].

## [2026-11-14] ingest | Práctica 2 APE: corregida la constante de tiempo del motor (0.03 s → 0.08 s)

El informe de la P2 decía que el motor recorre 2/3 del salto en ~0.03 s. Ese número salía del registro original contado desde el instante del salto, sin sumar el desfase de 49 ms con que arranca la lectura de la myDAQ (hallazgo de la P3). Recalculado: registro de la P2 63 % en 0.03 s + 0.05 s = ~0.08 s (90 % en 0.11 + 0.05 = 0.16 s); saltos alineados de la P3 (1→3 V) 63 % en 0.06 s y 90 % en 0.16 s, y de la P4 (2→3 V) 0.08 s y 0.18 s. Se corrigieron resumen, sección del escalón, discusión del polo y conclusiones de `Informe_Practica2_Motor_Simple.tex`, se regeneró el PDF y se reemplazó `Practica2_entrega/Informe_Practica2_Motor_DC.pdf` (el ZIP no cambia). Si ya se subió a ENOVA, hay que reenviarlo. Actualizado `modulos/m7-modelado-identificacion.md`.

## [2026-11-15] sintesis | Música clásica para estudiar

Se guardó una selección de música clásica por tipo de tarea (concentración profunda, lectura y síntesis, arranque, repaso) con enlaces de búsqueda a YouTube y Spotify en [[estudio/musica-para-estudiar]].

## [2026-11-15] query | Dónde aprender música clásica

Búsqueda web de opciones para aprender e interpretar música clásica: Conservatorio José María Rodríguez y Artes Musicales de la U. de Cuenca (presencial) y recursos online (Alison, IMSLP, Musopen, MuseScore). Guardado en [[estudio/donde-aprender-musica-clasica]].

## [2026-11-16] sintesis | Partituras de sinfonías y guías de lectura

Se descargaron 18 partituras de IMSLP a `Musica_Clasica/` y se creó una guía por movimiento (Claude Doc) para cada una. Enlaces y notas en [[estudio/partituras-sinfonias-guias]].

## [2026-11-16] sintesis | Guías de sinfonías en Word

Se generaron los 17 Word de las guías por movimiento en `Musica_Clasica/` (junto al de Mozart 40). Documentado en [[estudio/partituras-sinfonias-guias]].

## [2026-11-16] sintesis | Beethoven 5, guía página por página

Lectura guiada de la Sinfonía n.º 5 (páginas 7 y 8 del PDF en detalle) y guía completa de las 98 páginas de música como doc y Word. Ver [[estudio/partituras-sinfonias-guias]].

## [2026-11-16] sintesis | Beethoven 5, guía detallada página por página

Guía de una fila por página para las 98 páginas de música (PDF 7–104), en Word (`Musica_Clasica/Beethoven_Sinfonia_5_Guia_detallada.docx`) y como doc en línea. Ver [[estudio/partituras-sinfonias-guias]].

## [2026-11-16] sintesis | Beethoven 1, guía detallada página por página

Guía de una fila por página (43 páginas) en Word, `Musica_Clasica/Beethoven_Sinfonia_1_Guia_detallada.docx`. Quedan 16 sinfonías sin guía detallada. Ver [[estudio/partituras-sinfonias-guias]].

## [2026-11-16] sintesis | Mozart 35, guía detallada página por página

Guía de una fila por página (36 páginas) en Word, `Musica_Clasica/Word/Mozart_Sinfonia_35_Guia_detallada.docx`. Quedan 15 sinfonías. Ver [[estudio/partituras-sinfonias-guias]].

## [2026-11-16] sintesis | Schubert 8, guia detallada pagina por pagina

Guia Word con una fila por pagina de musica (PDF 5-35, dos movimientos); mismas reservas de fiabilidad. Ver [[estudio/partituras-sinfonias-guias]].

## [2026-11-16] sintesis | Mozart 38, guia detallada pagina por pagina

Guia Word con una fila por pagina (40 paginas, tres movimientos); lectura de baja resolucion, mismas reservas. Ver [[estudio/partituras-sinfonias-guias]].

## [2026-11-16] sintesis | Haydn 94, guia detallada pagina por pagina

Guia Word con una fila por pagina (48 paginas, cuatro movimientos); lectura de baja resolucion, mismas reservas. Ver [[estudio/partituras-sinfonias-guias]].

## [2026-11-16] sintesis | Schubert 5, guia detallada pagina por pagina

Guia Word con una fila por pagina (48 paginas, cuatro movimientos); mismas reservas de fiabilidad. Ver [[estudio/partituras-sinfonias-guias]].

## [2026-11-16] sintesis | Mozart 40, guia detallada pagina por pagina

Guia Word con una fila por pagina (49 paginas, cuatro movimientos); lectura de baja resolucion, mismas reservas. Ver [[estudio/partituras-sinfonias-guias]].

## [2026-11-16] sintesis | Haydn 104, guia detallada pagina por pagina

Guia Word con una fila por pagina (50 paginas, cuatro movimientos); lectura de baja resolucion, mismas reservas. Ver [[estudio/partituras-sinfonias-guias]].

## [2026-11-16] sintesis | Mozart 41, guia detallada pagina por pagina

Guia Word con una fila por pagina (56 paginas, cuatro movimientos); lectura de baja resolucion, mismas reservas. Ver [[estudio/partituras-sinfonias-guias]].

## [2026-11-16] sintesis | Beethoven 2, guia detallada pagina por pagina

Guia Word con una fila por pagina (62 paginas, cuatro movimientos, con letras de ensayo); mismas reservas de fiabilidad. Ver [[estudio/partituras-sinfonias-guias]].

## [2026-11-16] sintesis | Beethoven 8, guia detallada pagina por pagina

Guia Word de 63 paginas de la Sinfonia n.o 8 (op. 93), con tabla PDF / que pasa / que buscar y aviso de fiabilidad. Ver [[estudio/partituras-sinfonias-guias]].

## [2026-11-16] sintesis | Beethoven 4, guia detallada pagina por pagina

Guia Word de 73 paginas de la Sinfonia n.o 4 (op. 60), con tabla PDF / que pasa / que buscar y aviso de fiabilidad. Ver [[estudio/partituras-sinfonias-guias]].

## [2026-11-16] sintesis | Beethoven 6, guia detallada pagina por pagina

Guia Word de 79 paginas de la Sinfonia n.o 6 «Pastoral» (op. 68), con tabla PDF / que pasa / que buscar y aviso de fiabilidad. Ver [[estudio/partituras-sinfonias-guias]].

## [2026-11-16] sintesis | Beethoven 3, guia detallada pagina por pagina

Guia Word de 89 paginas de la Sinfonia n.o 3 «Heroica» (op. 55), con tabla PDF / que pasa / que buscar y aviso de fiabilidad. Ver [[estudio/partituras-sinfonias-guias]].

## [2026-11-16] sintesis | Beethoven 7, guia detallada pagina por pagina

Guia Word de 89 paginas para la Sinfonia n.º 7 (Poco sostenuto y Vivace, Allegretto, Presto con dos Trios, Allegro con brio); anota que el PDF 72 esta girado 180 grados. Ver [[estudio/partituras-sinfonias-guias]].

## [2026-11-16] sintesis | Schubert 9, guia detallada pagina por pagina

Guia Word de 104 paginas para la Sinfonia n.º 9 en do mayor (Andante y Allegro ma non troppo, Andante con moto, Scherzo con Trio, Finale); numeracion impresa igual a la del PDF. Ver [[estudio/partituras-sinfonias-guias]].

## [2026-11-16] sintesis | Beethoven 9, guia detallada por paginas

Guia Word para la Sinfonia n.º 9 (189 paginas, filas agrupadas); ultima de las 18 sinfonias. Fiable en tempos, textos y dobles barras; PDF 1 a 26 sin revisar a fondo. Ver [[estudio/partituras-sinfonias-guias]].

## [2026-11-16] sintesis | Beethoven 9, PDF 1 a 26 revisados

Se rehicieron las filas del primer movimiento (PDF 1 a 26) de la guía detallada de la Novena de Beethoven: ahora una fila por página, basada en dinámicas, tempos y orquestación legibles. Ver [[estudio/partituras-sinfonias-guias]].

## [2026-11-16] ingest | Práctica 5, Partes 2 y 3 con las guías reales

Llegaron las guías de las Partes 2 y 3 y el Capítulo 5: el diseño real (cola, mutex, notificación desde la ISR, T_alarma; T_monitor, stacks, optimizaciones, energía) difería del borrador del 9-nov, que se retiró a `reciclaje/` y se rehizo. Parte 2 verificada con estrés de 123 s; Parte 3 con tabla 4, predicciones escritas antes de medir (varias fallaron, registradas) y energía con el datasheet del ESP32 v5.3. Hallazgo principal: la cola de 10 elementos hace que el panel nunca actualice la temperatura. Detalle en [practica-5-nodo-monitoreo-freertos](entidades/practica-5-nodo-monitoreo-freertos.md) y [medicion-recursos-freertos](conceptos/medicion-recursos-freertos.md).

## [2026-11-16] ingest | Práctica 5 compilada con ESP-IDF v6.1

Las tres partes compilan con v6.1 en sus carpetas reales (`esp_driver_gpio`, `build` como junction por MAX_PATH) y pasan los escenarios de Wokwi CLI. Stack usado ≈ la mitad que en v5.3. Detalle en [practica-5-nodo-monitoreo-freertos](entidades/practica-5-nodo-monitoreo-freertos.md).

## [2026-11-16] ingest | Práctica 5, Parte 3 remedida con ESP-IDF v6.1

Se entrega con v6.1, así que se remidieron los stacks (6304 B en total, T_panel 1280 B) y las optimizaciones; `OPT_TEMP_TIMER` resultó casi inútil en v6.1. La cuota de Wokwi CLI se agotó antes de repetir el escenario funcional con el build final. Detalle en [practica-5-nodo-monitoreo-freertos](entidades/practica-5-nodo-monitoreo-freertos.md).

## [2026-11-16] ingest | Práctica 5, informe técnico y ZIP

Informe de 3 páginas en IEEEtran y lenguaje llano (como la Práctica 4) y `Alvarado_Efrain_Practica_5.zip` en `practica_5/entrega/`. Wokwi CLI agotó la cuota del plan gratuito (54 de 50 minutos, ventana móvil de 30 días), por lo que el escenario funcional de la Parte 3 con el build final quedó sin repetir; en VS Code solo se vio el arranque y el panel en reposo. Ver [practica-5-nodo-monitoreo-freertos](entidades/practica-5-nodo-monitoreo-freertos.md).

## [2026-11-17] ingest | Proyecto final de M7: informe del motor DC y validación consolidada

Se asumió el **motor DC del EPC** como proyecto final (el curso no fija el sistema). Nuevo `Practicas/proyecto_final/`: `pf_validacion_motor.m` (cinco modelos ajustados solo con la PRBS de identificación y evaluados en identificación, validación y datos frescos de la Práctica 5), `Informe_Proyecto_Final_Motor_DC.tex/.pdf` (IEEE, 4 págs.) y `Proyecto_final_entrega/` con PDF + ZIP solo MATLAB, probado desde copia limpia. ARX [1 2 0]: FIT 75.5 / 74.3 / 71.1 %; ningún modelo pasa la prueba de blancura en datos frescos y la ganancia queda 30 % bajo la real. Pendiente: confirmar el proyecto y el formato con ENOVA, corregir τ≈0.03 s en el informe de la P1 y preparar la sustentación del 1-dic. Detalle en [m7](modulos/m7-modelado-identificacion.md) y [pendientes](estudio/pendientes.md).

## [2026-11-17] ingest | Práctica 1 APE: corregida la τ del motor en la tabla de dataset

La tabla de propuesta de dataset del informe de la P1 decía que el motor DC tiene τ≈0.03 s; se cambió a ≈0.08 s (mismo error y misma causa que en la P2: el 0.03 s no sumaba el desfase de 49 ms de la lectura). Recompilado `Informe_Practica1_Temperatura_Simple.tex` (4 págs.) y reemplazados los PDF de `practica1_ape/` y `Practica1_entrega/`; el ZIP no cambia. Ver [pendientes](estudio/pendientes.md).

## [2026-11-17] ingest | Proyecto final M7: guía real (Filtro de Kalman, plataforma A) y código en línea

Se leyó `Practicas/proyecto_final/pf_EPC.pdf` (guía A del proyecto final): el proyecto es un **filtro de Kalman aumentado en línea** sobre el motor DC del EPC (velocidad con mejor resolución + carga/freno como perturbación equivalente en la entrada), con R1–R8, rúbrica de 100 pts y hitos 20-nov / 24-nov / 1-dic. El informe del mismo día (identificación y validación sin Kalman en línea) solo cubre R2. Se escribió en `proyecto_final/`: `pf_modelo_aumentado` (observabilidad, K en régimen), `kf_paso`/`kf_offline`, `pf_kf_lazo` (lazo muestra a muestra con capa `pf_io_hardware` sobre ctr0 y `pf_io_simulado` solo para probar), `pf_calibrar`, `pf_escenario_en_linea`, `pf_analisis_escenario`, `pf_avance_offline`, `pf_prueba_hardware`, `LEEME_laboratorio.md` y `Enunciado_problema.md`. Hallazgos: con datos reales (P4/P5) el aumentado coincide con el KF de la P4 cuando no hay carga (RMSE 2.26 contra 3.84 de la medición cruda en el escalón; NIS 0.95 dentro del intervalo; en la PRBS fresca NIS 1.42 fuera); en la simulación, la ganancia del modelo PRBS (99 rad/s/V) sobrestima la carga en un factor 1.4, y se corrige calibrando la ganancia con la pendiente estática (138.51). **No probado con el equipo**: el encoder debe ir a ctr0 (distinto de las P2–P5, que usaban ai1). Detalle en [pendientes](estudio/pendientes.md).

## [2026-11-17] ingest | Proyecto final M7: se borra lo hecho y se reinicia desde cero

A pedido del usuario se eliminó de `Practicas/proyecto_final/` todo lo creado (código `pf_*.m`, informe, figuras, enunciado y guía de laboratorio); solo queda la guía del curso `pf_EPC.pdf`. El contenido anterior sigue en el historial de git (commits 6f406df, 74eb670, e0f5107, a08b5ba). Motivo práctico: el montaje no funcionó en el laboratorio (el motor no gira y el encoder da 0.00 V en `AI 1`; ver [pendientes](estudio/pendientes.md)). Lecciones que se conservan en la memoria del proyecto: la ganancia del modelo PRBS (99) subestima la estática (138.5); el contador `ctr0` no sirve con `readwrite` y el retorno del encoder va a `AI 1−`.

## [2026-11-18] ingest | Proyecto final M7: modelo, Kalman en línea y avance del 24-nov

Con el equipo real (EPC + myDAQ, solo terminales digitales) se hizo el modelo ARX de primer orden del motor (`a` = 0.7635, τ = 0.185 s, validación independiente 83.8 %), el Kalman aumentado en línea con estado [ángulo; x; carga d] y su análisis fuera de línea (R por segundas diferencias, Q justificada, NIS 0.73, blancura r(1) = −0.12, comparación con cruda, media móvil y Ackermann). Resultado honesto: el KF no reduce el ruido de velocidad frente al conteo (RMSE 2.55 vs 2.43 rad/s); su valor es estimar la carga, con los dos frenos visibles (d̂ mínima −0.46 y −0.44). Se redactó el enunciado (`proyecto_final/enunciado_pf.md`) y el informe de avance de 3 páginas (`proyecto_final/Avance_Proyecto_Final.tex`). Actualizado `estudio/pendientes.md`. Pendiente: frenos de distinto nivel, informe final, diapositivas, ZIP.

## [2026-11-18] ingest | Práctica 4: sección de avance del proyecto actualizada al motor con carga

El informe de la Práctica 4 (`practica4_ape/Informe_Practica4_Motor_Kalman.tex`, 4 págs.) cambia su «Avance del proyecto»: antes aplicaba el Kalman a una válvula; ahora resume el proyecto final real (modelo ARX validado 83.8 %, modelo aumentado con la carga, Kalman en línea, carga estimada en los dos frenos) con una tabla y una figura, y agrega una conclusión. Se rehízo `Practica4_entrega/Practica4_motor_codigo.zip` (sin los archivos de la válvula, con `proyecto_final/` y LEEME nuevo; probado desde copia limpia) y el PDF de entrega.

## [2026-11-18] ingest | Proyecto final M7: corrida base repetida y extensiones E1/E2/E4/E7 probadas en el equipo

Como el equipo solo estuvo disponible ese día, se repitió el escenario base con dos frenos guiados de distinto nivel (d̂ −0.165 y −0.233; NIS 0.64; RMSE cruda 1.93, Kalman 2.17, Ackermann con freno 2.87 contra 2.25 del Kalman) y se implementaron y probaron en hardware cuatro extensiones: E1 detección y aislamiento de fallas con CUSUM (0 falsas alarmas en 29 s, encoder congelado en 0.05 s, freno en 0.10–0.15 s), E2 control PI tolerante a fallas (encoder congelado 62.8 → 14.3 rad/s; actuador al 60 % compensado con d̂, recuperación 8.0 → 1.2 s), E4 Q adaptativa (NIS 1.03 contra 0.19) y E7 ventana en vivo (cuesta ~43 ms por refresco: 53 de 1600 periodos pasaron de 60 ms). Con E1+E2+E4 se alcanza el tope de +2.0. Scripts en `proyecto_final/pf_kalman/` (`pf_extensiones_en_linea/analisis/ventana.m`); código reorganizado en `modelos/`, `pf_kalman/`, `prueba/`. Se reescribió el avance (`proyecto_final/avance/Avance_Proyecto_Final.tex`, 4 págs.) con las cifras nuevas y una sección de extensiones, y se actualizó la «Avance del proyecto» del informe de la Práctica 4 más su ZIP (ahora con `proyecto_final/{modelos,pf_kalman}`; los tres análisis se probaron desde copia limpia). Pendiente: informe final IEEE, diapositivas, ZIP con README, video de respaldo.

## [2026-11-18] ingest | Proyecto final M7: revisión de la guía `pf_EPC.pdf`, K∞ y blancura de la identificación

Se leyó la guía completa del proyecto contra lo hecho y se encontraron dos huecos de la rúbrica base que no necesitan equipo. **K∞ (C2)**: `pf_kalman_analisis.m` (sección 8) resuelve la ecuación de Riccati con `dare` sobre el modelo aumentado a la velocidad de operación: K∞ = [0.909, 9.095, 0.0815]ᵀ (ángulo, velocidad, carga), igual a la ganancia media del filtro en línea en reposo (0.9096, 9.0985, 0.0816); polos del error 0.235±0.35j y 0.389 (módulos ≈0.4, constantes de tiempo ≈0.055 s, más rápidas que la planta, τ = 0.185 s): el filtro confía mucho en la medición del ángulo y por eso casi copia la velocidad cruda; un pulso de sorpresa mueve la velocidad 1.59 rad/s y la carga 0.014; rank(obsv) = 3 de 3. **Residuos de la identificación (R2/C1)**: `pf_modelo_analisis.m` (secciones 4 y 5): los residuos a 1 paso del ARX de 1.er orden NO son blancos (Ljung-Box 136.1 en B y 76.8 en C contra 37.7; r(1) = −0.19 y −0.11, r(2) ≈ +0.24 en ambos, patrón de ruido de diferencias de cuentas) pero no tienen correlación con la entrada (0 de 26 y 1 de 26 retardos fuera), es decir que no queda dinámica ligada a la entrada sin modelar. El 2.º orden casi no mejora (RMSE 21.5 → 21.1; ajuste libre en validación 83.8 → 83.7 %; AIC baja 26; segundo polo −0.19) y no vuelve blancos los residuos, así que se justifica el 1.er orden. Figuras en `modelos/figs_modelo/` y `pf_kalman/figs_kalman/`. El ZIP de la Práctica 4 se rehízo con los scripts nuevos (probado desde copia limpia). También se vio el video de respaldo (46 s): muestra el equipo y el freno, pero no la pantalla con la estimación ni el reloj, así que no cumple el requisito; hay que grabar otro. Desviaciones frente a la guía para justificar en el informe: PWM digital en DIO1 en vez de `ao0`, Ts = 50 ms en vez de 20 ms, y la guía pide resolución efectiva mejor que el conteo (no se logró; el valor está en la carga).

## [2026-11-18] ingest | Proyecto final M7: informe final IEEE (borrador completo) y avance con K∞ y residuos

Se redactó `Practicas/proyecto_final/informe_final/Informe_Final_Kalman_Motor.tex/.pdf` (IEEEtran, 7 págs., límite 8) con la estructura mínima de la guía: resumen, introducción, plataforma (con las desviaciones asumidas: PWM digital en DIO1 y Ts = 50 ms en vez de `ao0` y 20 ms), modelado e identificación (curva estática, ARX de 1.er orden 83.8 %, residuos y comparación con 2.º orden), diseño del estimador (modelo aumentado, observabilidad con det = Ts²·a·(b0+b1), R por segundas diferencias, Q con criterio, K∞), implementación en tiempo real, resultados (carga −0.165/−0.233; el KF no mejora la velocidad cruda: 2.17 vs 1.93; NIS 0.64 fuera del intervalo; barrido de Q), puntos adicionales E1/E2/E4/E7 en secciones propias, conclusiones con limitaciones y anexo de uso de IA. Se corrigió el comentario de observabilidad de `pf_kalman_en_linea.m` (faltaba el factor `a` en el determinante). El avance del 24-nov (`avance/Avance_Proyecto_Final.tex`, 4 págs.) incorpora ahora los residuos/orden del modelo y K∞. Pendiente: diapositivas, ZIP final con README, revisión del anexo de IA por el usuario, video de respaldo.

## [2026-11-18] ingest | Proyecto final M7: informe final reescrito en tono sencillo y diapositivas

A pedido del usuario («el informe no muy técnico, en un tono sencillo y simple») se reescribió `informe_final/Informe_Final_Kalman_Motor.tex` (7 págs.) con explicaciones llanas («sorpresa» por innovación, «desconfiado» por NIS bajo, CUSUM explicado como suma de desviaciones) y las mismas cifras y figuras. Se armaron además las diapositivas `proyecto_final/diapositivas/Diapositivas_Kalman_Motor.tex/.pdf` (Beamer 16:9, 14 láminas más 2 de respaldo sobre el efecto de Q/R y sobre E4/E7, siguiendo la estructura sugerida de 15 min). El PDF definitivo del informe quedó como `_nuevo.pdf` porque el anterior estaba abierto en un visor. Pendiente: guion de la sustentación, ZIP final con README y revisar el anexo de IA.

## [2026-11-18] ingest | Proyecto final M7: ZIP final con README y entrega reunida

Se armó `proyecto_final/entrega_final/` con los tres entregables que pide la guía: `Informe_Final_Kalman_Motor.pdf` (7 págs.), `Diapositivas_Kalman_Motor.pdf` (17 láminas con 2 de respaldo) y `Proyecto_Final_Kalman_Motor.zip` (scripts de `modelos/`, `pf_kalman/` y `prueba/`, los `.mat` medidos en el equipo y `README.txt` con requisitos, orden de ejecución, correspondencia script → figura, cableado y valores esperados; copia del README en `README_ZIP.txt`). Para que el README sea cierto, `pf_modelo_analisis.m` y `pf_kalman_analisis.m` ahora exportan las figuras del informe (antes salían de un script temporal): se borraron todas las figuras de una copia limpia del ZIP, se corrieron los cuatro análisis de MATLAB sin errores y las 11 figuras regeneradas coinciden pixel a pixel con las del informe (la de residuos varía de tamaño 1263×821 contra 1236×804, mismo contenido). Aclarado en el README que `pf_extensiones_en_linea.m` está con `usar_gui = true` y que la corrida limpia de E1/E2/E4 se tomó con la ventana apagada. Pendiente: que el usuario revise el anexo de IA y la nota sobre la demostración (sin equipo ni video).

## [2026-11-18] ingest | Proyecto final M7: diapositivas simplificadas al nivel del informe

A pedido del usuario se reescribieron las diapositivas (`proyecto_final/diapositivas/Diapositivas_Kalman_Motor.tex`) en lenguaje sencillo: sin matrices ni determinantes, con las ideas en palabras («sorpresa», «desconfiado», «cuánto corrige el filtro»), títulos más llanos y las mismas figuras y cifras. Siguen siendo 14 láminas más 2 de respaldo y la portada; se ajustaron las que se desbordaban. Se actualizaron el guion de la sustentación (nombres de láminas) y el PDF en `entrega_final/`.

## [2026-11-18] ingest | Proyecto final M7: guía de estudio en Word para la sustentación

A pedido del usuario (principiante en identificación de sistemas) se generó `Practicas/proyecto_final/guia_estudio/Guia_Estudio_Sustentacion_Kalman_Motor.docx` (64 págs., A4, hecho con docx-js desde `scratchpad/guia/`, revisado renderizándolo con Word). Contenido: panorama y cifras clave; teoría desde cero (motor y encoder, PWM, ARX, mínimos cuadrados, τ y K, validación, residuos y AIC, espacio de estados, observabilidad, Kalman con ejemplo numérico, Q/R, estado aumentado, ángulo vs velocidad, NIS, K∞/Riccati, referencias, CUSUM, PI/IMC, covariance matching); montaje y desviaciones; paso a paso del modelo y del filtro con código y las 12 figuras comentadas; extensiones E1/E2/E4/E7; mapa contra R1–R8, A1–A6 y rúbrica, con los cuatro huecos y el video; cronología y pruebas de vida; guion lámina por lámina, plan B sin equipo, ~35 preguntas con respuesta, glosario y archivo→figura. El `.docx` queda solo local (`*.docx` está en `.gitignore`). Detalle a corregir si se regeneran las figuras: la leyenda de `e4_adaptativo.png` muestra «data1…data4» (líneas verticales de las fallas de encoder sin nombre).

## [2026-11-18] sintesis | Informe L10 reescrito (más técnico, solo L10)

Reescrito el informe IEEE como `Informe_L10_LoRa_IEEE.tex` (5 págs.) en lugar del borrador L9-L10: ecuaciones, trama y OTAA, tiempos en el aire SF7–SF12, banco virtual (trama de 9 B, Node-RED, 7/7), unión y tres fallos por capas, y separación explícita de datos reales y simulados. Valores de memoria marcados `[verificar]`; campo, Parte IV y retos siguen `[PENDIENTE]`. Ficha: [[entidades/laboratorio-l10-lora]].

## [2026-11-18] ingest | Laboratorio L10: banco virtual, Parte IV (barrido de SF/posición y SF12 en radio)

Barrido automatizado de SF7 y SF9 en P1, P2 y P3 (20 envíos por celda, FCnt para asignar recibidos): PDR 100 % salvo P3 (SF7 60 %, SF9 95 %), coherente con el presupuesto de enlace con los parámetros del propio banco. SF12 en modo radio entre tablero 1 y 2: 21/21 recibidos, 991,2 ms calculados frente a ≈1027 ms cronometrados, invisible para la pasarela. Informe L10 ampliado a 6 páginas. Docker estaba apagado y se relevantó el banco; montaje de la Parte III restaurado (7/7). Ficha: [[entidades/laboratorio-l10-lora]]. Pendiente: retos 1 y 2, medidas de campo, PDFs nuevos y valores `[verificar]`.


## [2026-11-18] ingest | Taller 6 — Integración de los PLC físicos (Controllino + ESP32)

Ingerido `Taller3_PLC_fisicos_INI.pdf` (35 láminas; título interno Taller 6, web «Taller 3b»): plan de 4 h en 5 bloques, red física 192.168.10.0/24 con NAT o macvlan, firmware con OpenPLC/Tools40/ArduinoModbus, verificación con `mbpoll`, RS485 y pasarela RTU→TCP, MQTT en claro vs TLS, ejercicios E8–E14 con entregable de 4 piezas. No está hecho: exige hardware real; el banco virtual no lo sustituye. Ficha: [[entidades/taller-6-plc-fisicos]]. Fecha de entrega sin fijar en el material.

## [2026-11-18] ingest | Laboratorio L10: Reto 1 (envío por excepción) en el banco virtual

Grabación de 30 min con escenario sintético: 12 envíos, 12 recibidos, alarmas entregadas con 5–42 s de retraso. El primer intento falló en 12 de 13 envíos: la respuesta `DevStatusAns` (3 B) pendiente más la trama de 9 B supera los 11 B del DR0; se arregló con un reintento en DR1. Informe L10 con sección nueva (6 págs.); banco restaurado (7/7). Ficha: [[entidades/laboratorio-l10-lora]]. Pendiente: Reto 2 (presencial), campo y valores `[verificar]`.

## [2026-11-18] ingest | Laboratorio L10: Reto 2 (preparación del campo)

El Reto 2 exige hardware real (2 Heltec V3 + pasarela HT), así que solo se dejó listo lo previo: firmware RadioLib de los nodos (compila, sin probar en placa), registrador de RSSI/SNR/pérdidas desde MQTT (probado con el formato del banco virtual) y guía del día. Ficha: [[entidades/laboratorio-l10-lora]]. Pendiente: ejecutar el reto en el laboratorio, medidas de campo de la Parte 0 y valores `[verificar]`.

## [2026-11-18] lint | Laboratorio L10: valores `[verificar]` contrastados

DR0 = 11 B, permanencia de 400 ms, derivación de claves 1.0.x y SNR mínimos por SF confirmados con fuentes secundarias (TTN, Semtech FAQ, RadioLib, LoRaMac-node); no se pudo leer ninguna fuente primaria. Sin confirmar: tabla de sensibilidad del SX1262 y el comportamiento del RN2903 real. Las corrientes del cálculo de autonomía eran de la guía del banco, no supuestas. Informe recompilado (6 págs.). Ficha: [[entidades/laboratorio-l10-lora]].

## [2026-11-18] ingest | Laboratorio L10: medidas de campo de la Parte 0 (8-nov-2026) analizadas

Las medidas reales del 8-nov (100–335 m, SF7/9/12, con y sin nave) no se habían analizado. Corregido un fallo del analizador, n = 2,88 con PL(1 m) fijo, nave +16–28 dB, y un ruido implícito de −103,5 dBm (≈13,5 dB sobre el de la fórmula) que explica el PDR bajo con margen aparente. Informe con sección nueva (8 págs.). Pendiente: 400–600 m, ruido sin señal y confirmar el obstáculo de P4/P5 en SF9. Ficha: [[entidades/laboratorio-l10-lora]].

## [2026-11-18] ingest | Taller LoRa P2P (un mensaje entre dos nodos)

Ingerido `TallerLoRa_P2P_INI.pdf` (32 láminas): teoría CSS/SF, fórmula de tiempo en el aire (recalculada: 41,2 / 144,4 / 288,8 / 1155,1 ms, coincide), sketches con la librería de Heltec, lectura de RSSI/SNR, Entregables 1–2 y el reto de fragmentar ≈2000 caracteres (34 paquetes de 62 B: 4,0 / 23,7 / 95 s mínimos en SF7/10/12, cálculo propio). Contraste con la Parte 0: sensibilidades de Heltec concuerdan; la guía supone ruido de −117 dBm y lo medido da −103,5. Entregables sin hacer. Ficha: [[entidades/taller-lora-p2p]].

## [2026-11-18] ingest | Proyecto final M7: video de reproducción de las corridas grabadas
La guía de la plataforma A acepta un video de respaldo (≤ 3 min, sin cortes en el experimento, con el equipo, la pantalla con la estimación en línea y el reloj) si el equipo no puede trasladarse. Como el EPC ya no está disponible, no se puede grabar uno válido; se generó con `pf_kalman/pf_video_reproduccion.m` (MATLAB, `VideoWriter` MPEG-4) un video de 1:56 que reproduce muestra a muestra la corrida de 60 s con dos frenos (tiempo real) y la de 80 s de las extensiones E1/E2 (a velocidad ×2), con la carga estimada, las alarmas y el reloj de la corrida, y rotulado en cada cuadro como reproducción de datos grabados el 18-nov (no en vivo). Se corrigió además la leyenda «data1…data4» de la figura E4. El `.mp4` queda local (ignorado por `.gitignore`). Ver [[../modulos/m7-modelado-identificacion]].

## [2026-11-18] ingest | Guía oficial de la práctica L10 (ii-l10-guia-v2.pdf)
Ingerida la guía oficial de L10 (29 págs.; RN2903 con ESP32 PLC 14; 5 partes, reto, rúbrica de 100 + 10 y 10 entregables) en [[entidades/guia-l10-lorawan-oficial]]. Se comparó con lo hecho en el banco virtual: partes I–V y reto hechos con datos simulados; se añadieron al informe (9 págs.) los ítems 2, 4, 6, 7 y 8 del §i y las cuatro preguntas del §j (cálculos propios, no medidas; las hipótesis del §d no se escribieron antes y el informe lo dice). Quedan: ítem 5 (latencia de tres medios, necesita L7 y L9), serie WiFi en el tablero, foto con antena y croquis, repositorio con README e informe conjunto L9–L10 (fecha `[FECHA]` sin definir).

## [2026-11-18] ingest | Taller 3b (PLC físicos): plantilla del informe
Se armó la plantilla de un solo informe IEEE para el Taller 3b (`M8_Informatica Industrial/Taller3b_entrega/`, 3 págs., con marcas `[POR MEDIR]` y la hoja de evidencias E8–E14 en `LEEME.md`). El taller sigue sin hacerse: no hay datos medidos. Ver [[entidades/taller-6-plc-fisicos]].

## [2026-11-18] ingest | Taller 3b: plan del laboratorio y firmware de partida
Plan de laboratorio para el jueves 19-nov (`M8_Informatica Industrial/Taller3b_entrega/PLAN_laboratorio.md`) y los esqueletos de esclavo Modbus TCP del Controllino y del ESP32 tomados de la guía (`firmware/`, sin probar en placa). Ver [[entidades/taller-6-plc-fisicos]].

## [2026-11-18] ingest | Guía oficial de L10 movida a la carpeta de la práctica
`ii-l10-guia-v2.pdf` pasó de la raíz de `M8_Informatica Industrial/` a `M8_Informatica Industrial/Laboratorio_L10_LoRa/`. Se actualizó la ruta en `wiki/entidades/guia-l10-lorawan-oficial.md` y se añadió la fila en el `LEEME.md` de la carpeta.

## [2026-11-18] ingest | Reto 2 de la L10: plan del laboratorio
Se armó `M8_Informatica Industrial/Laboratorio_L10_LoRa/reto2_nodo/PLAN_laboratorio.md` a partir de las láminas 50–54 del banco 3D y del `LEEME.md` del reto: preparación en casa (puente UDP 1700, firewall, alta de `nodo-a`/`nodo-b`, claves por placa, predicciones escritas antes de medir), pasarela HT, unión OTAA, medidas en cuatro puntos con `reto2_registro.py`, evidencia y comparación con el banco virtual. Nada se probó con hardware; lo deducido va marcado «mío, sin probar».

## [2026-11-19] ingest | L10: laboratorio real con el ChirpStack compartido (guardado el 20-nov)
Material nuevo en Descargas (no versionado): `Guia_Gateway_Comun_Tenants.pdf`, `Guia_Configuracion_Paso_a_Paso.pdf` y el firmware `NodoHeltecL10.ino` (sin leer `credenciales.h`). El 19-nov se creó el tenant, el perfil y la aplicación en el ChirpStack del docente (`192.168.8.101:8089`) y el panel mostró un dispositivo activo en DR3. Se explicó la práctica completa con teoría; el usuario la deja ahí y continúa el **miércoles 25-nov-2026** (ver `estudio/pendientes.md`). El plan `reto2_nodo/PLAN_laboratorio.md` queda parcialmente superado: la pasarela es la común del docente y el firmware es el suyo.

## [2026-11-22] ingest | Curso IBM Tools for Quantum Advantage, lección 1 (Introduction)

Leída completa (3189 caracteres; conceptual, sin código ni figuras). Define ventaja cuántica y las cuatro familias de herramientas (supresión, mitigación, detección, corrección). Solo el twirling de Pauli es comprobable: respaldado con un qubit (chi diagonal tras el twirling, misma fidelidad de proceso, infidelidad de n² a casi lineal); matiz: no mejora el canal y pierde el sesgo del amortiguamiento de amplitud. Nuevo `cuantica/elementos/38_twirling_ruido.py` (paso 38). Ficha: [[entidades/curso-ibm-tools-for-quantum-advantage]]. Pendiente: lecciones 2 a 7.

## [2026-11-22] ingest | Curso IBM Tools for Quantum Advantage, lección 2 (Noise and errors)

Leída completa (76 532 caracteres; sin figuras ni respuestas ocultas; hardware no ejecutado). Verificada con Aer y NumPy (`cuantica/elementos/39_ruido_y_errores.py`, paso 39). **Errores:** el canal de desfase con p = 1 − e^{−t/T2} da coherencia ½(2e^{−t/T2} − 1), negativa para t > T2 ln 2; el cálculo de T1 («60 puertas», 0,392) no cuadra con sus propios números (4025 puertas por T1; 0,3776); en ECR dice que los Z del objetivo no se propagan al control, al revés que su tabla del CNOT y que Pauli.evolve; atribuye la no cancelación del ZZ a que conmuta con el eco, pero anticonmuta. Respalda: modelo T1 de Aer, Kraus de relajación, sobrerrotación coherente (⟨Z⟩ = cos 0,05 d), reglas del CNOT. Ficha: [[entidades/curso-ibm-tools-for-quantum-advantage]]. Pendiente: lecciones 3 a 7.

## [2026-11-22] ingest | Curso IBM Tools for Quantum Advantage, lección 3 (Error suppression)

Leída completa (53 538 caracteres; sin figuras ni respuestas ocultas; hardware no ejecutado). Verificada con NumPy y Qiskit (`cuantica/elementos/40_supresion_de_errores.py`, paso 40). **Errores:** el twirling de Pauli de un error ZZ solo da {I, ZZ}, no X, Y, X⊗Z, Y⊗X, y con el modelo de la página la fidelidad del GHZ es 1,0000 con y sin twirling (la explicación no cierra); «el primer retardo ≈ 100 puertas» es en realidad 20; «más de un 20 % mejor» solo desde el tercer punto; la tabla «DD(XY4)» imprime los datos de XX; la profundidad «de dos qubits» de 15 cuenta barreras (10 CZ). Respalda: XX refocaliza el Z estático, XY4 es identidad salvo fase, XX no cubre ruido en X, twirls del CNOT exactos, el twirling frena la acumulación coherente. Ficha: [[entidades/curso-ibm-tools-for-quantum-advantage]]. Pendiente: lecciones 4 a 7.

## [2026-11-22] ingest | Curso IBM Tools for Quantum Advantage, lección 4 (Error mitigation)

Leída completa (99 587 caracteres; sin figuras ni respuestas ocultas; hardware no ejecutado). Verificada con NumPy y Qiskit Statevector (`cuantica/elementos/41_mitigacion_de_errores.py`, paso 41). **Errores:** las cifras «2,9 % más cerca» y «0,4 % del ideal» de TREX no salen de sus datos (4,2 puntos; 5,67 % → 1,09 %) y el qubit que empeora es el 3, no el 16; los comentarios «Clifford» y «RZ(π/8) ≈ T» del circuito de PEC son falsos; el PEC a mano usa la ⟨Z⟩ ideal como calibración aunque α y β salen solo de p. Respalda: ejercicio de TREX, ajuste lineal de ZNE, 26 % del M3, PEC a mano (Monte Carlo 0,499), valores ideales 0,66514 y 0,71818. Matiz: el twirling de medida solo amortigua (0,89) y TREX reescala con la calibración. Ficha: [[entidades/curso-ibm-tools-for-quantum-advantage]]. Pendiente: lecciones 5 a 7.

## [2026-11-22] ingest | Curso IBM Tools for Quantum Advantage, lección 5 (Error correction I: detection and post-selection)

Leída completa (115 483 caracteres; sin figuras ni respuestas ocultas; hardware y `qiskit-paulice` no ejecutados). Verificada con Qiskit, Aer (método stabilizer) y NumPy (`cuantica/elementos/42_deteccion_de_errores.py`, paso 42). **Respalda** todo lo calculable: código `[[4,2,2]]`, carga de 20 qubits (220 puertas, profundidad 18, 48 CZ), CPC (232, 28), 6/60 detectados, red por la derecha (1104 CZ, 400 swaps) y la aritmética de las tablas de hardware. **Inexactitudes:** los 679 falsos aceptados del `[[4,2,2]]` no pueden venir sobre todo de errores de peso 2 (dejan paridad par; 92,8 % son impares); «cerca de R: qubit 9, 10» cuando R = Z₈Z₉. Matices: techo de Hellinger 0,9092 (medido 0,9071); eficiencia máxima de la escalera en P4. Ficha: [[entidades/curso-ibm-tools-for-quantum-advantage]]. Pendiente: lecciones 6 y 7.

## [2026-11-22] ingest | Curso IBM Tools for Quantum Advantage, lección 6 (Error correction II)

Leída completa (83 724 caracteres; sin figuras ni apartados plegados ni respuestas ocultas; sin hardware). Verificada con NumPy y Qiskit Statevector (`cuantica/elementos/43_correccion_de_errores_y_qldpc.py`, paso 43). **Respalda** casi todo: repetición, ajuste de superficie (d = 21, 881), tabla k d²/n, construcción BB (k = 12, H_X H_Zᵀ = 0, pesos 6/3), distancia exacta 6 de `[[72,12,6]]` y del toroidal de 144 (gross: d ≥ 7, el 12 citado), inyección de T, 35 del 15 a 1. **Matices:** la tabla de búsqueda mezcla X + Z con «por tipo»; el ejemplo de destilación usa 10⁻² frente al 10⁻³ de la parte 2; 288 frente a 2892 compara d = 12 con d = 11 (3444 con d = 12). No verificado: simulación circuital de Bravyi et al., hoja de ruta, resultados de 2026. Ficha: [[entidades/curso-ibm-tools-for-quantum-advantage]]. Pendiente: lección 7.

## [2026-11-22] ingest | Curso IBM Tools for Quantum Advantage, lección 7 (Modern workflows)

Leída completa (21 097 caracteres; visión general sin código; sin vídeo, figuras ni respuestas ocultas). Verificada con NumPy, SciPy y Qiskit (`cuantica/elementos/44_flujos_modernos.py`, paso 44); Samplomatic, Executor, NoiseLearnerV3 y los demás addons no están instalados. **Respalda:** retropropagación (Z₅ → ZZZZZZ, mismo valor esperado), cono de luz para errores de Pauli (0 casos fuera del cono), MPF de 2.º orden (error 0,0037 con profundidad 4 frente a 0,041 del Trotter simple). **Errores:** un canal no unitario tipo T1 sobre un qubit tras la última puerta no puede afectar a la medida de otro (no señalización; la página dice que sí); las etapas de transpilación van en Qiskit como layout, routing, translation. Omite el sobremuestreo del corte de circuitos. Con esto el curso queda leído completo salvo el examen (no realizado). Ficha: [[entidades/curso-ibm-tools-for-quantum-advantage]].

## [2026-11-22] ingest | Curso IBM Foundations of QEC, lección 2 (relectura directa)

Relectura directa de las cuatro páginas de `stabilizer-formalism` (el curso se había ingerido el 2026-11-11 por resumen de subagente). Verificada con NumPy y Qiskit (`cuantica/elementos/45_formalismo_estabilizador.py`, paso 45). **Respalda** todo lo calculable (conmutación, observables, medida con un control, dimensión y proyector, síndromes y distancia del Steane, Clifford, reparto 4^n/2^r, codificador). **Matiz:** la corrección de peso mínimo falla en 147 de 189 errores de peso 2 del Steane (d = 3). Sin errores de la página. Ficha: [[entidades/curso-ibm-foundations-quantum-error-correction]]. Pendiente: relecturas de las lecciones 3 y 4.

## [2026-11-22] ingest | Curso IBM Foundations of QEC, lección 3 (relectura directa)

Relectura directa de las cuatro páginas de `quantum-code-constructions`. Verificada con NumPy y networkx (`cuantica/elementos/46_codigos_css_y_toricos.py`, paso 46). **Respalda** Hamming y dual, CSS y espacio de código, Steane 21/21, toroidal (2L² − 2, k = 2, d = L = 3 y 4), criterio de lazos 1200/1200, rotado d = 3 y 5. **Matiz:** el umbral ≈ 10 % simulado con blossom es el de bit-flip (cruce en p ≈ 0,10, L = 4, 6, 8); con X, Y, Z equiprobables sería ≈ 0,15 por cuenta. No verificado: `[[19,1,5]]` de color. Ficha: [[entidades/curso-ibm-foundations-quantum-error-correction]]. Pendiente: relectura de la lección 4.

## [2026-11-22] ingest | Curso IBM Foundations of QEC, lección 4 (relectura directa)

Relectura directa de las cuatro páginas de `fault-tolerant-quantum-computing`; con ella termina la relectura directa de las lecciones 2 a 4 (el curso se había ingerido el 2026-11-11 por resumen de subagente). Verificada con NumPy (`cuantica/elementos/47_tolerancia_a_fallos.py`, paso 47). **Respalda** propagación en CNOT, Paulis transversales del Shor (peso 3), Clifford transversales del Steane (T^⊗7 no), T por teleportación y S con S|+⟩, destilador de 5 qubits (≈ 5 ε², aceptación 1/6), extracción de Shor y concatenación. **Matices:** el destilador de 5 qubits sirve para el estado T-type, no para T|+⟩; el ancilla de la extracción de Steane debe ser |+_L⟩ (con |0_L⟩ se destruye la superposición). Sin errores de la página. Ficha: [[entidades/curso-ibm-foundations-quantum-error-correction]].

## [2026-11-22] ingest | Curso IBM General formulation of QI, lección 1 (relectura directa)

Relectura directa de las cinco páginas de `density-matrices` (el curso se había ingerido el 2026-11-11 por un subagente con un extractor pequeño). Verificada con NumPy (`cuantica/elementos/48_matrices_de_densidad.py`, paso 48). **Respalda** todo lo calculable: condiciones de densidad, estados puros, I/2 para toda base ortonormal, teorema espectral, Bloch (qutrit no es bola), Bell, traza parcial y no señalización. **Aviso:** el orden de las entradas de las matrices sale desordenado en el texto extraído (la matriz de |v⟩⟨v|); el TeX de las etiquetas `annotation` es correcto. Sin errores de la página. Notas: `cuantica/curso-ibm-general/leccion-1-density-matrices.md` y README del curso (nuevo). Ficha: [[entidades/fuentes-nisq-ruido-y-matrices-de-densidad]]. Pendiente: relectura de las lecciones 2 a 4.

## [2026-11-22] ingest | Curso IBM General formulation of QI, lección 2 (relectura directa)

Relectura directa de las cuatro páginas de `quantum-channels`. Verificada con NumPy (`cuantica/elementos/49_canales_cuanticos.py`, paso 49). **Respalda** todo lo calculable: transposición no CP, reset y dephasing sobre la mitad de un Bell, los tres circuitos de Stinespring, los seis conjuntos de Kraus (Ω con 4), las Choi citadas, la recuperación de Φ desde J y la demostración de equivalencia con canales aleatorios (2→2, 2→3, 3→2). Sin errores de la página; confirmado que no menciona T1, amortiguamiento de amplitud ni bit-flip. Ficha: [[entidades/fuentes-nisq-ruido-y-matrices-de-densidad]]. Pendiente: relectura de las lecciones 3 y 4.

## [2026-11-22] ingest | Curso IBM General formulation of QI, lección 3 (relectura directa)

Relectura directa de las cuatro páginas de `general-measurements`. Verificada con NumPy (`cuantica/elementos/50_mediciones_generales.py`, paso 50, 90 comprobaciones). **Respalda** los ejemplos de medición, la medición como canal (Kraus, Choi), las mediciones parciales, el teorema de Naimark con POVM aleatorios (incluida la libertad de las no destructivas), Helstrom, HYKL (tetraedrica y trine óptimas) y la tomografía Pauli y tetraedrica (el estimador puede no ser PSD). Sin errores de la página. Ficha: [[entidades/fuentes-nisq-ruido-y-matrices-de-densidad]]. Pendiente: relectura de la lección 4.

## [2026-11-22] ingest | Curso IBM General formulation of QI, lección 4 (relectura directa)

Relectura directa de las tres páginas de `purifications-and-fidelity`; con ella termina la relectura directa de las cuatro lecciones del curso (ingerido el 2026-11-11 por subagente). Verificada con NumPy (`cuantica/elementos/51_purificaciones_y_fidelidad.py`, paso 51, 91 comprobaciones). **Respalda** purificaciones, Schmidt, equivalencia unitaria, superdense coding, el núcleo del argumento de bit commitment, HJW con la medición explícita, fidelidad (monotonía, Fuchs–van de Graaf), medición suave y Uhlmann. Sin errores de la página. Ficha: [[entidades/fuentes-nisq-ruido-y-matrices-de-densidad]].

## [2026-11-22] ingest | Curso IBM Fundamentals of quantum algorithms, lección 1 (relectura directa)

Relectura directa de las cinco páginas de `quantum-query-algorithms`. Verificada con NumPy y Qiskit (`cuantica/elementos/52_algoritmos_de_consulta.py`, paso 52, 59 comprobaciones, incluidos los fragmentos de código de la página). **Respalda** la puerta de consulta, Deutsch, Deutsch–Jozsa (error probabilístico 2^{−k+1}), Bernstein–Vazirani y Simon (probabilidades y post-procesado mod 2; la cota clásica solo como conteo). Sin errores de la página. Ficha: [[entidades/curso-ibm-fundamentals-of-quantum-algorithms]]. Pendiente: relectura de las lecciones 2 a 4.

## [2026-11-22] ingest | Curso IBM Fundamentals of quantum algorithms, lección 2 (relectura directa)

Relectura directa de las cuatro páginas de `quantum-algorithmic-foundations`. Verificada con NumPy y Qiskit (`cuantica/elementos/53_fundamentos_algoritmicos.py`, paso 53, 52 comprobaciones). **Respalda** los números de la página (RSA1024, RSA250 = p·q, gcd), las codificaciones, los circuitos booleanos (21n − 11, 9n − 5, 5n − 3), la potenciación modular, la medición diferida, Toffoli y las puertas AND/OR/FANOUT, Q con limpieza de basura y U|x⟩ = |f(x)⟩ con Q_f y Q_{f⁻¹}. **Matiz:** mi simulador copia cables en vez de invertirlos in situ, por lo que usa más qubits de trabajo que la página. Sin errores de la página. Ficha: [[entidades/curso-ibm-fundamentals-of-quantum-algorithms]]. Pendiente: relectura de las lecciones 3 y 4.

## [2026-11-24] ingest | Digital_Shadows: repositorio del grupo, demo en WSL y validación FUERA_DE_RED

Se preparó en WSL2 el repositorio `Digital_Shadows` del director (SUMO 1.12.0 obligatorio; con 1.28 el pipeline cae) y se ejecutaron las dos demos: visión (sonda causal PASS, 70 vehículos) y mensajes V2I (guardia PASS, 26 426 accesos, 0 violaciones). Los 740 FAIL de la validación eran ticks más allá del final de las aristas sin salida `-E3`, `-E5` y `-E6`; se reclasificaron como `FUERA_DE_RED` (error máximo 28,47 → 0,081 m) y el lanzador pasó a salir con código 0 (verificado con las dos ventanas SUMO-GUI reales). Cambios subidos a la copia del usuario. Páginas nuevas: [Digital_Shadows](entidades/digital-shadows-repositorio.md); bitácora e índice actualizados.

## [2026-11-24] ingest | Artículo del SLR (OE1) y PR al director

El submódulo `SLR/` (plantilla IEEE vacía) quedó como artículo de 5 páginas en inglés y en español con las cifras del Anexo 1 (53 estudios de 1 489 registros), contrastado con el PDF del protocolo sin contradicciones; PR [Pbarbecho/SLR---Efrain#1](https://github.com/Pbarbecho/SLR---Efrain/pull/1) abierto desde un fork propio. Páginas nuevas: [Artículo del SLR](entidades/slr-articulo-oe1.md); pendientes de tesis añadidos en [pendientes](estudio/pendientes.md).

## [2026-11-24] ingest | Digital_Shadows: SUMO no se actualiza (caída desde 1.18) y límites verificados

Se intentó subir SUMO a 1.28.0; el pipeline de visión hace caer SUMO desde la 1.18.0 (bisección con reproducción determinista de 982 comandos TraCI; 1.17.0 corre pero cambia `exit_frames` de 8 vehículos), así que se mantiene 1.12.0. Se verificó `--strict-net` en ejecución (21 238/22/740), se midió el margen de congelamiento (≤ 1,035 m) y se cotejó el artículo (sin mención de tramos fuera de red; Tabla II de visión no reproducida con el evaluador del repo). Páginas actualizadas: [Digital_Shadows](entidades/digital-shadows-repositorio.md) y [bitácora](tesis/bitacora.md).

## [2026-11-24] sintesis | Riesgo técnico: fijar SUMO 1.12.0

Se añadió a [cronograma](tesis/cronograma.md) un riesgo técnico fuera de la Tabla 3 del protocolo: SUMO se cae (segfault) desde la 1.18.0; mitigación, fijar 1.12.0 y seguir el issue [eclipse-sumo/sumo#19197](https://github.com/eclipse-sumo/sumo/issues/19197). Detalle en [Digital_Shadows](entidades/digital-shadows-repositorio.md).

## [2026-11-25] query | L10: estado de la entrega
En la web la tarjeta «Práctica L10» figura «cerrada» (plazo sáb 21-nov 09:00) con el informe del 18-nov 18:55: no se reemplazó tras el laboratorio del 19-nov. La tarjeta «Práctica L10 · banco 3D» de Extras tiene un enlace nuevo, `Guia_Lab_LoRaWAN_ChirpStack.pdf` (sin descargar ni leer). El firmware del docente se versionó el 21-nov en `Laboratorio_L10_LoRa/NodoHeltecL10/` (commit 425b187, `credenciales.h` fuera de git).

## [2026-11-25] ingest | L10: herramientas para el laboratorio real del 25-nov
Para cambiar los datos simulados del informe por medidas reales con el firmware del docente:
- `registro_serie.py` (nuevo): monitor serie con registro de las líneas `TX,...`, comandos del firmware y tiempo de unión.
- `reto2_registro.py` (ampliado): lee también el broker MQTT remoto (`--host`), suscrito solo a los DevEUI propios, con eventos crudos en `resultados/eventos/`.
- `paho-mqtt` 2.2.0 instalado en `.venv`.

Pruebas, todas sin hardware: el registrador con `loop://` y el registro MQTT con un broker falso local. No se sabe si el broker del docente acepta conexiones en el 1883.

`reto2_nodo/PLAN_laboratorio.md` lleva ahora un aviso: la pasarela común y el firmware del docente dejan sin efecto sus pasos 0, 2 y 3. Detalle en [laboratorio L10](entidades/laboratorio-l10-lora.md).

## [2026-11-25] query | L10: prueba del nodo desde casa
La placa con el firmware del docente es la de MAC `10:51:db:51:b2:8c`, el antiguo nodo 2. Desde casa no hay pasarela al alcance: 172 intentos de *join* fallidos (`-1116`), que es lo esperado. Configuración que imprime `?`: sub-banda 2, ADR encendido y periodo de 60 s. `registro_serie.py` lee la placa. El laboratorio pasa al jueves 26-nov. Ver [pendientes](estudio/pendientes.md).

## [2026-11-25] ingest | L10: segundo nodo con el firmware del docente
Proyecto `Laboratorio_L10_LoRa/nodos_pio/` en PlatformIO, con el `.ino` del docente y un entorno por placa (`nodo1` y `nodo2`), cada uno con su `credenciales.h` fuera de git.
- Al nodo 1 (`9c:13:9e:a0:71:24`), que tenía el P2P RX, se le cargó el firmware del docente con una AppKey nueva generada en local, tras confirmar la MAC con esptool.
- Arranca, muestra el DevEUI `9C139EFFFEA07124` e intenta el *join*. Desde casa falla, como es de esperar.
- Falta registrarlo en ChirpStack.
- Ninguna placa conserva el P2P.

## [2026-11-25] ingest | L10: nodos reales hacia el ChirpStack propio
Carpeta `Laboratorio_L10_LoRa/pasarela_real/` para usar la pila `l10` del banco con una pasarela física:
- un archivo extra de compose que publica el UDP 1700, sin modificar el repositorio de terceros;
- un script de prueba con un PUSH_DATA de Semtech;
- una guía de registro y del laboratorio.

Probado en local: PUSH_ACK, y el evento `stats` publicado en `us915_1/...`. El cortafuegos ya admite UDP a `com.docker.backend.exe`.

Sin probar: el acceso desde la LAN del laboratorio y el descendente del JoinAccept a través de Docker Desktop. Requiere permiso del docente para redirigir la HT común; al terminar hay que devolverla a `192.168.8.101`.

## [2026-11-25] ingest | Guía «Lab LoRaWAN ChirpStack» y despliegue propio
Se leyó la guía nueva de la web (cap. 11 del manual, 16 págs.): cada grupo con su propio ChirpStack v4 y su pasarela HT-M7603, en `us915_0`. Erratas anotadas.

Despliegue de la Parte II con `Laboratorio_L10_LoRa/chirpstack_guia/desplegar.ps1`:
- cinco contenedores con los nombres y puertos de la Tabla 11.8;
- plantilla del repositorio oficial `chirpstack-docker` (commit 91a7826), clonado con permiso del usuario;
- probado con un PUSH_DATA falso por `192.168.8.240:1700`.

El PC estaba en la Wi-Fi de la pasarela común (`HT-M7603-11DB`, IP 192.168.8.240). El puerto 1700 pasó de la pila `l10` a este despliegue. Página: [guía Lab ChirpStack](entidades/guia-lab-lorawan-chirpstack.md).

## [2026-11-25] ingest | Pasarela HT común apuntando al ChirpStack propio
A las 19:40 el usuario reconfiguró la pasarela común `40d63cfffe8411db` desde su web, `192.168.8.1`:
- **antes:** US915, Channels 8-15,65, servidor `192.168.8.101`, puertos 1700/1700, modo LoRaWan packet forwarder;
- **ahora:** Channels 0-7,64 y servidor `192.168.8.240`, la IP del PC en la Wi-Fi `HT-M7603-11DB`.

El puente publicó `state/conn` y `event/stats` en `us915_0/...` y ChirpStack actualizó la pasarela: está *online* en el despliegue de la guía. **Al terminar hay que restaurar la configuración anterior.**

## [2026-11-25] ingest | Laboratorio: ChirpStack propio con la pasarela compartida
Sesión de 19:40 a 20:45. En el ChirpStack propio quedaron registrados el perfil `Heltec V3 us915_0`, la aplicación «Heltec reales» y `nodo2`, con la AppKey verificada.

Se comprobó que las tramas reales de radio llegan a ChirpStack: un *uplink* de `nodo2` y JoinRequest de nodos de otros grupos.

No se logró el join propio, porque otros grupos devolvían la pasarela común a `192.168.8.101` a los 3–5 minutos de cada cambio. Los joins de `nodo2` (19:46, DR4/SF8; ~20:36, DR0/SF10) los atendió el servidor del docente.

El curso usa ya la sub-banda 1 (`.101` + Channels 0-7,64), y esa es la configuración a restaurar. Queda pendiente un turno pactado de unos 10 minutos. Detalle en [guía Lab ChirpStack](entidades/guia-lab-lorawan-chirpstack.md).

## [2026-11-25] ingest | Datos reales del laboratorio L10 compilados
Se juntaron los datos reales del 25-nov en `Laboratorio_L10_LoRa/resultados/datos_reales_20261125.md`. Archivos:
- `tx_nodo2_20261125.csv`: 21 ascendentes del nodo 2.
- `tramas_chirpstack_20261125.csv`: 23 tramas exportadas de Redis con el nuevo `chirpstack_guia/tramas_redis.py`.
- `informe_ieee/tablas_reales_20261125.tex`: tres cuadros (contenedores, que es la Tabla 11.8; ascendentes con ToA medido frente al calculado; tramas con RSSI y SNR).

Resultados:
- El ToA medido coincide con la fórmula a menos de 1 ms: DR3 56 ms, DR4 SF8/500 25–28 ms, DR0 370 ms.
- Intervalo medio entre envíos: 71,9 s.
- Unión OTAA en 49,6 s.
- RSSI del nodo 2 en la pasarela: −44 dBm; SNR 14–16 dB.

Temperatura y nivel son simulados por el firmware.

## [2026-11-25] ingest | Informe L10: datos LoRaWAN reales integrados
`Informe_L10_LoRa_IEEE.tex` pasó a 10 páginas. Cambios:
- **Montaje:** nueva subsección «Red LoRaWAN con radio real».
- **Resultados:** nueva subsección «LoRaWAN con radio real», con los cuadros de contenedores (Tabla 11.8), de ascendentes y de tramas recibidas.
- **Cuadro de procedencia:** filas nuevas para el campo P2P y para LoRaWAN real.
- **Resumen:** reescrito y con menos de 150 palabras.
- **Contribuciones, discusión, límites, pendientes y conclusiones:** actualizados.

Corrección importante: el ToA que imprime el nodo es el que calcula RadioLib (`getLastToA()`), no una medida; ya se presenta así.

El PDF compilado no se subió a la web: el plazo cerró el 21-nov.


## [2026-11-26] ingest | SUMO #19197: el mantenedor atribuye la caída a la red

Jakob Erdmann (`namdre`) respondió en [eclipse-sumo/sumo#19197](https://github.com/eclipse-sumo/sumo/issues/19197) que la red de Rusia tiene carriles internos con nombres y orden inconsistentes, que se modificó después de que netedit la escribiera y que debe reconstruirse con la última versión de netconvert/netedit.

Comprobado el mismo día:
- Al volver a guardar la red con `netconvert -s` (1.12.0 o 1.28.0), el repro deja de caer en 1.12, 1.17, 1.18 y 1.28.
- En la red original, la conexión `E1_1 → -E3_1` (por `:J5_20_0`) está fuera de secuencia.

Falta comprobar que la sombra de visión da los mismos resultados con la red regenerada y el visto bueno del director. Se actualizaron [Digital_Shadows](entidades/digital-shadows-repositorio.md) y el riesgo técnico de [cronograma](tesis/cronograma.md).

## [2026-11-26] ingest | Proyecto final M6 (Tema 6): verificación terminada y entrega lista

Se completó el proyecto final de Sistemas Embebidos, Tema 6: verificación del firmware generado por IA. La página es [Proyecto final M6](entidades/proyecto-final-m6-rtos-verificacion-ia.md).

Cómo se hizo:
- Claude Opus 5.5 generó el firmware del nodo de la Práctica 5 con un solo prompt.
- Se verificó en siete capas y en dos rondas.

Resultados:
- **Ronda 1.** El código de la IA pasó lo automático y la simulación, pero tenía dos problemas:
  - un efecto secundario no declarado (D4: el primer panel muestra 0.0 C);
  - una justificación con cita falsa sobre el ADC (D5), que la primera revisión manual aceptó.
- **Ronda 2 (seis defectos inyectados).**
  - cppcheck y clang-tidy detectaron 0 de 6; el compilador y MISRA, uno cada uno.
  - Los cuatro defectos de tiempo real pasaron también la simulación; solo los encontró la revisión manual.

Entregables:
- Informe IEEE de 4 págs., 12 diapositivas, bitácora de prompts en PDF, guion de sustentación y el ZIP `Efrain_Adolfo_Alvarado_Plasencia.zip`.
- Push a GitHub el 26-nov; el repositorio es privado, así que falta dar acceso al tutor.

Actualizados: [pendientes](estudio/pendientes.md), [M6](modulos/m6-diseno-electronico-sistemas-embebidos.md) e [index](index.md).

## [2026-11-26] query | Ensayo de la demo del proyecto final M6

Se ensayaron con el usuario las tres partes de la demo en vivo: la versión corregida, I1 (reinicio en bucle) e I2 (búsqueda de palabras clave). Todo salió como dice el guion: latencia de 18 µs, relé encendido a 59,4 °C, y `CONFLICT!` + `abort()` en I1.

Problemas encontrados y resueltos:
- En la terminal de VS Code, Windows bloqueaba los scripts: se ejecutan con `-ExecutionPolicy Bypass`.
- La terminal hereda el entorno de Git Bash (`MSYSTEM` y la ruta duplicada `Path`/`PATH`): ESP-IDF abortaba y ninja no encontraba `ccache`. Ahora se compila sin ccache.
- Las tildes salían rotas: se usa `Get-Content -Encoding UTF8`.
- La perilla del potenciómetro hay que arrastrarla; un clic no la mueve.

Ver [Proyecto final M6](entidades/proyecto-final-m6-rtos-verificacion-ia.md) y [pendientes](estudio/pendientes.md).

## [2026-11-26] sintesis | Guía de estudio del proyecto final M6 en Word

A pedido del usuario se escribió una guía de estudio detallada (42 páginas, en Word y en PDF) a partir de los dos enunciados de proyecto final de M6. Explica desde cero la teoría, la verificación por capas, el paso a paso, el código y la defensa del Tema 6. El proyecto de PCB, que aún no se empieza, va como anexo de teoría. Los generadores están en `Proyecto_Final_RTOS/guia_estudio/` (commit baf7ecd). También se corrigió en el guion la explicación de los tiempos del arranque de I1: son el mismo instante contado con relojes distintos, no un reinicio.

Ver [Proyecto final M6](entidades/proyecto-final-m6-rtos-verificacion-ia.md).

## [2026-11-26] lint | M6: el proyecto de PCB no es del usuario

El usuario aclara que su único proyecto final de M6 es el de RTOS (Tema 6). El enunciado `proyecto final pcd.pdf`, que está en la misma carpeta, no le corresponde. Se quitó de la guía de estudio el anexo sobre ese proyecto y se marcó como «no aplica» su fila en [pendientes](estudio/pendientes.md). Las entradas anteriores de esta bitácora que lo tratan como pendiente quedan corregidas por esta.

## [2026-11-26] sintesis | Diccionario explicado de términos del proyecto final M6

El usuario es nuevo en software y embebidos y desconocía la mayoría de los términos de la guía de estudio, así que pidió un documento más explicativo. Se generó en Word, con su PDF, «Fundamentos y términos técnicos explicados»: unas 74 páginas con 184 términos numerados.

- **Estructura de cada término:** frase, explicación, analogía con sistemas de potencia, dónde aparece en el proyecto y la trampa típica.
- **Partes:** 8, desde el bit hasta la IA, cerrando con el recorrido de una pulsación por todo el nodo.
- **Material de estudio:** 36 preguntas de autoevaluación con sus respuestas, una tabla de siglas, un índice alfabético y 10 figuras nuevas.

Ver [Proyecto final M6](entidades/proyecto-final-m6-rtos-verificacion-ia.md).

## [2026-11-27] ingest | Proyecto final M7: nuevas fechas de entrega y sustentación
El docente movió las fechas: la entrega en ENOVA (informe, ZIP, diapositivas y video opcional) cierra el **domingo 29-nov-2026 a las 23:59** y la sustentación es el **jueves 10-dic-2026 a las 10h30 en su despacho** (antes, ambas el mar 1-dic). Se actualizaron la fecha de la portada de las diapositivas (PDF, .pptx y .html), el guion de la sustentación y la guía de estudio en Word; el informe y el ZIP no citan fechas. Ver [[../modulos/m7-modelado-identificacion]].

## [2026-11-27] sintesis | Informe y diapositivas del proyecto final M6 en lenguaje sencillo

El usuario encontró demasiado técnicos el informe y las diapositivas y pidió simplificarlos. Se reescribieron sin cambiar los datos, la estructura IEEE (4 páginas, declaración de uso de IA, 13 referencias) ni el orden de las 12 diapositivas: cambian el lenguaje, los términos se explican al usarlos y se añade una tabla de términos en el informe. El ZIP de entrega se reconstruyó con los nuevos PDF. La versión técnica quedó en `reciclaje/` con su entrada en el manifiesto. Ver [Proyecto final M6](entidades/proyecto-final-m6-rtos-verificacion-ia.md).

## [2026-11-27] sintesis | Guion sencillo y PowerPoint con notas del proyecto final M6

El guion de sustentación del Tema 6 se reescribió en el mismo lenguaje sencillo que las diapositivas. Añade un glosario corto y conserva los tiempos, la demo, el plan B y las preguntas probables. Nuevo `diapositivas/generar_pptx.py`, que crea un PowerPoint de 12 diapositivas con el guion en las notas del orador; el `.pptx` no se versiona. Se hizo commit y push del informe, las diapositivas, el guion y el script. Ver [Proyecto final M6](entidades/proyecto-final-m6-rtos-verificacion-ia.md).

## [2026-11-28] ingest | Sesión 16 de M8: cierre del curso, prueba U5–U7 y enunciado del proyecto final
`M8_Informatica Industrial/Clase12_Cierre_Proyecto_INI.pdf` (59 láminas; título interno «Sesión 16 de 16»). El PDF ya estaba en la carpeta del módulo, idéntico al de Descargas. Trae tres bloques: el repaso de RA1–RA4, la prueba escrita U5–U7 (15 min, sin apuntes, con el desglose de una trama) y el enunciado del **proyecto final integrador (30 %)**.

- **Piso mínimo:** Modbus RTU por RS-485 con el ESP32 PLC 14 como esclavo (temperatura en un holding register) y el Controllino Mega como maestro (lógica y relé), más el HMI Stone por RS-232.
- **Extensiones:** al menos 2 de 5 (Modbus TCP, MQTT nativo a ThingsBoard, LoRaWAN, seguridad TLS/IEC 62443, HMI de varias páginas).
- **Rúbrica:** 8 + 5 + 2 + 4 + 3 + 5 + 3 = 30 %.
- **Entregables:** informe IEEE, repositorio y video de respaldo; defensa de 12 min.

Las fechas se publican en el aula virtual. La extensión LoRaWAN ya está casi hecha con el L10 del 28-nov. Hay tres puntos que aclarar con el docente: la sub-banda (la clase dice la 2 y la pasarela del laboratorio usa la 1), ChirpStack frente a The Things Stack, y que el programa Modbus del L10 tiene los papeles de maestro y esclavo invertidos respecto al piso mínimo. Nueva página [Proyecto final M8](entidades/proyecto-final-m8-integrador.md); se actualizaron la página de M8, el índice y pendientes (proyecto, prueba y cierre de la sesión real del L10).

## [2026-11-28] sintesis | Informe del L10 cerrado con lo medido hasta el 28-nov
A pedido del usuario, el informe IEEE del L10 se cerró con lo que había. Se agregaron dos secciones con datos reales del 28-nov en el ChirpStack del laboratorio (.219):
- **IV-J, prueba de distancia:** nodo2 en DR0, de 5 a 200 m, PDR 9/10, n = 4,0, y entre 8 y 29 dB de pérdida adicional por el cambio de nivel; el nodo1 quedó como referencia fija.
- **IV-K, prueba de ADR:** el servidor pasó de SF10 a SF7 y bajó la potencia de 22 a 2 dBm en seis tramas, pero al alejar el nodo no la volvió a subir, así que se perdieron tramas.

La sección «Retos pendientes» pasó a «Alcance final del trabajo»: el Reto 2 queda cubierto en parte por la prueba de distancia, y se enumera lo que no se hizo (ADR largo lejos de la pasarela, fragmentación P2P, ítem 5, serie WiFi, foto y croquis). Queda en 12 páginas y el resumen tiene 137 palabras. La copia para subir es `informe_ieee/Efrain_Alvarado_Informe_L10_final.pdf`; no se subió a la web. Se detuvo el registrador MQTT del ChirpStack propio. Ver [Laboratorio L10](entidades/laboratorio-l10-lora.md).

## [2026-11-28] sintesis | Proyecto final M8: borrador de la propuesta de arquitectura (hito 1)
Primer entregable del proyecto integrador: `M8_Informatica Industrial/Proyecto_Final_M8/propuesta/Propuesta_Arquitectura_M8.tex`, que compila a un PDF de 3 páginas en LaTeX IEEE. Incluye:
- el diagrama de la red, en 4 niveles CIM y 2 zonas IEC 62443;
- el piso mínimo, con el mapa de registros Modbus y el control con histéresis y estados seguros;
- la extensión 3, con una trama LoRaWAN v2 de 9 B;
- la extensión 4, con MQTT/TLS 8883, VLAN y Wireshark antes/después;
- una tabla de protocolos y evidencias, el plan, los riesgos y 5 preguntas para el docente.

Los integrantes y varios detalles quedan marcados «por definir». El proyecto es aparte del L10 (que ya se cerró), pero reutiliza su trabajo en la extensión 3. Ver [Proyecto final M8](entidades/proyecto-final-m8-integrador.md).

## [2026-11-28] sintesis | Informe L10 en lenguaje sencillo

A pedido del usuario («está muy técnico»), el informe del L10 (`M8_Informatica Industrial/Laboratorio_L10_LoRa/informe_ieee/Informe_L10_LoRa_IEEE.tex`) se reescribió con el mismo criterio que el proyecto de M6 del 27-nov. Se mantienen los datos, los cuadros, las figuras y el orden IEEE. Cambia la redacción: frases cortas, cada término explicado la primera vez que aparece, listas donde antes había párrafos largos y un glosario nuevo (Cuadro «Términos usados en este informe»). Ahora tiene 13 págs. y el resumen 146 palabras. La versión técnica quedó en `reciclaje/M8_Informatica Industrial/Laboratorio_L10_LoRa/version_tecnica/` (en el manifiesto). Sigue **sin subir** a la web hasta que el docente dé la fecha de reemplazo.

## [2026-11-30] sintesis | Revisión detallada, una por una, de las diapositivas del proyecto final M6

El día de la sustentación se revisaron con el usuario las 12 diapositivas del PowerPoint, una por una. Cada una recibió más detalle visual: leyenda de colores, errores típicos I1–I5, cola y candado, flecha «barato → caro», recuadros sobre la captura de D4, ✗/✓ en D5, encabezados de color en la tabla de la Ronda 2, «para verlo haría falta…», «qué demuestra» en la demo, «→ qué hice» en las limitaciones y ejemplos en la receta final. También se ampliaron las notas del orador, con comparaciones eléctricas (relé de protección, arranque escalonado de motores, interruptor al 95 %) y un apartado «si te preguntan». El guion se alineó con esas notas (≈ 14 min de exposición). `generar_pptx.py` acepta ahora una ruta de salida opcional, porque el `.pptx` estaba abierto en PowerPoint. Ver [Proyecto final M6](entidades/proyecto-final-m6-rtos-verificacion-ia.md).

## [2026-12-02] ingest | Programa «Ingeniería de Gemelos Digitales» y plan de estudio

Se ingirieron el folleto (`Gemelo Digital/curso.pdf`) y el temario (`curso0.pdf`) de un curso externo de Escuela Global que empieza el 5-dic. A pedido del usuario se armó un programa de estudio de 16 semanas con ejemplos prácticos en `Gemelo Digital/programa/` (README + 6 scripts SimPy/Pandas/SciPy + dashboard Streamlit, todos ejecutados con éxito en un `.venv` local). Se anotó la diferencia entre «gemelo digital» industrial y la sombra digital de la tesis, y el mapeo estación↔intersección. Ver [Programa Gemelos Digitales](entidades/programa-gemelos-digitales-escuela-global.md).

## [2026-12-02] ingest | Programa Gemelos Digitales desarrollado módulo por módulo
A pedido del usuario (basarse solo en los dos PDF, teoría extensa y ejemplos realmente ejecutados) se rehízo `Gemelo Digital/programa/`: seis documentos de módulo generados por `build.py` con salida real de 57 scripts, `gd.py`, datos sintéticos, figuras y dashboard Streamlit. Se reemplazó la carpeta `ejemplos/` anterior. Ver [Programa Gemelos Digitales](entidades/programa-gemelos-digitales-escuela-global.md).

## [2026-12-02] lint | Reorganización de carpetas: `tesis/` → `sombra digital/` y `Gemelo Digital/`
El usuario reorganizó el vault: el material de la tesis pasó a `sombra digital/` (protocolo, búsquedas, correcciones, póster, `synchrocity-lab`, Digital_Shadows) y los papers de referencia, el borrador de junio 2026 y el curso de Escuela Global quedaron en `Gemelo Digital/`; la carpeta `tesis/` ya no existe. Se actualizaron las rutas a fuentes crudas en `CLAUDE.md` y en las páginas del wiki (las entradas anteriores de este log conservan las rutas históricas). Convención nueva en `CLAUDE.md`: «sombra digital» solo para la tesis; «gemelo digital» como término general para cualquier otra aplicación.

## [2026-12-02] lint | Revisión de enlaces a fuentes crudas tras la reorganización
Se comprobaron los enlaces del wiki que apuntan a `reciclaje/`, `sombra digital/` y `Gemelo Digital/`: los de `reciclaje/tesis/...` siguen válidos (esa carpeta no se movió). Se corrigieron 3 rotos: `../../tesis/` en `estado-del-arte.md` y `protocolo.md`, y la ruta de `SynchroCity_Digital_Shadow_v4.pptx` en `material-difusion.md` (ahora en `sombra digital/flujo-maximo/`).

## [2026-12-02] sintesis | Revisión del informe L10 contra la guía y la rúbrica

El docente habilitó reemplazar el informe del L10 hasta el dom 6-dic-2026 20:05. Se contrastó el informe con los entregables y la rúbrica de `ii-l10-guia-v2.pdf`. Se añadieron `Laboratorio_L10_LoRa/README.md`, los anexos A y B del informe, los años de las referencias y el tiempo en el aire medido en el resumen. Sin claves en lo versionado. Siguen pendientes: capturas de la consola del servidor, foto y croquis, serie WiFi (L9) e ítem 5, segundo integrante. Ver [guía L10](entidades/guia-l10-lorawan-oficial.md).

## [2026-12-02] sintesis | Capturas de la consola de ChirpStack para el informe L10

Se levantó el ChirpStack propio (Docker Desktop, 5 contenedores) y el usuario inició sesión en su Chrome. Se tomaron capturas reales de la consola (eventos y detalle del nodo2, FCnt 17) y se añadieron al informe (Fig. 5, carga cruda frente al objeto decodificado). La consola solo conserva las últimas ~13 tramas por dispositivo, por lo que la unión del 28-nov (siete intentos del nodo2 entre las 11:12 y las 11:17, FCnt 0 a las 11:17:36) se incluyó como cuadro a partir de las tramas exportadas, no como captura. El informe queda en 14 págs. Ver [guía L10](entidades/guia-l10-lorawan-oficial.md).

## [2026-12-02] sintesis | Informe L10: croquis de posiciones e ítem 5 parcial

Se añadió al informe la Fig. 6 (croquis esquemático en TikZ de la prueba de distancia: 5 m en el mismo nivel; 20, 80 y 200 m en otro nivel; sin escala ni orientación, rotulado así) y el ítem 5 de §i como cuadro parcial: la fila de LoRaWAN se midió restando `ts_nodo` a la hora de llegada de 11 envíos del 28-nov (0,06–1,00 s, mediana 0,56 s, resolución de 1 s, por eso solo se afirma «menos de 1 s»); Modbus TCP y MQTT sobre WiFi quedan «sin medir» porque L7/L9 no aportan datos (L9 sigue «No habilitada todavía» en la web); se cita la referencia de 18,75 ms del bus RS-485. Se actualizó «Alcance final». Siguen faltando la foto del montaje con la antena (la debe dar el usuario) y la serie WiFi en el tablero de L9. PDF de entrega recompilado (14 págs.). Sin subir a la web.

## [2026-12-02] sintesis | Informe L10: foto del montaje con la antena

El usuario aportó la foto del banco 3 (WhatsApp 18.52.12). Se incluyó como Fig. 3 del informe, en la sección de la red con radio real, y se quitó de «Alcance final» (queda solo la serie WiFi del tablero de L9). El informe pasa a 15 págs.; PDF de entrega recompilado. Sin subir a la web.

## [2026-12-02] sintesis | L10: trabajo individual
El usuario confirmó que hizo el L10 solo, sin segundo integrante. Se quitó el «por definir» del README del repositorio y se anotó en `guia-l10-lorawan-oficial.md`.

## [2026-12-02] ingest | Guía oficial del proyecto final de M8 («Del campo al ERP») y comparación con la propuesta
Se leyó completa `ii-pf-presencial-v1.pdf` (24 págs.; texto extraído del original de Descargas, porque la copia de `Proyecto_Final_M8/` es una impresión a PDF solo-imagen). La guía pide Modbus TCP en el Controllino con protección local, pasarela OPC UA validada con UaExpert, nodo LoRaWAN (sub-banda 2, ChirpStack), tablero único en Node-RED y solicitudes de mantenimiento en Odoo sin duplicados, más pirámide CIM; 7 fases (27 h), 3 hitos y rúbrica de 100. Se creó `entidades/guia-pf-m8-del-campo-al-erp.md` con la comparación contra la propuesta del 28-nov: la propuesta (lazo RTU, HMI Stone, ThingsBoard, TLS e IEC 62443) ya no corresponde; se salvan la trama de 9 B y el decodificador del L10 y se resuelven las dudas de ChirpStack y sub-banda. Se añadió aviso en `proyecto-final-m8-integrador.md` y se actualizaron `index.md` y `estudio/pendientes.md`. La propuesta `.tex` no se modificó.

## [2026-12-03] sintesis | Informe L10: título oficial, fecha y lenguaje más sencillo
A pedido del usuario: título cambiado al nombre oficial de la práctica («Práctica L10: IIoT de largo alcance con LoRaWAN. Del enlace LoRa punto a punto a una red LoRaWAN con ChirpStack y Node-RED»), fecha «Diciembre de 2026», resumen reescrito en lenguaje llano (150 palabras, conserva el tiempo en el aire medido), párrafos «En pocas palabras» al inicio de Fundamentos, Montaje, Resultados y Discusión, analogías (correo postal, sobres, reserva de combustible), explicación de dB/dBm, de los registros Modbus, del ADR y del exponente n, 11 términos más en el glosario y una lista «Lo esencial» al final de las conclusiones. No se quitó ningún dato, tabla ni ecuación. 15 págs.; PDF de entrega recompilado. Sin subir a la web.

## [2026-12-03] sintesis | Programa de estudio del curso PLC y SCADA (Siemens & Rockwell)
Se leyó el folleto `Automatizacion/INDUSTRIAL CON PLC Y SCADA/INDUSTRIAL CON PLC Y SCADA.pdf` (GEM EDUCA, 18 págs., 12 unidades, inicio 7-dic) y, a pedido del usuario, se construyó un programa de estudio a partir de su contenido técnico en `Automatizacion/INDUSTRIAL CON PLC Y SCADA/programa/`. Tiene el mismo formato que el de Gemelos Digitales: 6 documentos por módulo con salida real de 16 scripts (`build.py`), la biblioteca `plc.py`, 5 figuras, calendario de 13 sesiones y proyecto integrador R1–R8 con un tanque guía. Los listados de SCL y Ladder no se probaron en PLC ni simulador. Se creó `entidades/programa-plc-scada-siemens-rockwell.md`, se enlazó desde M8 y se documentó en `CLAUDE.md` la carpeta `Automatizacion/` (adonde se movió `laboratorio/`).

## [2026-12-03] sintesis | Versión Word del programa PLC y SCADA
A pedido del usuario, «como el de Gemelo Digital»: `exportar_docx.py` une los 6 módulos con una presentación y el calendario en `Programa_PLC_SCADA.docx` (pandoc 3.9 vía pypandoc, índice de 2 niveles, ecuaciones OMML, figuras sin pie). Revisado exportándolo a PDF con Word: 66 págs. README y página de entidad actualizados.

## [2026-12-03] ingest | Plan de estudios del Máster Universitario en Ciberseguridad
Se leyó `Automatizacion/ciberseguridad/Plan de Estudios Master Universitario en Ciberseguridad_0_1.pdf` (4 págs.). Es un máster español sin universidad, fechas ni precio, con 6 bloques: auditoría (hacking ético, malware, incidentes y forense), gobierno y riesgo (COBIT, MAGERIT, NIST SP 800-30, minería de logs), sistemas (NIST CSF, SCADA/IoT/Smart Cities e infraestructuras críticas), protección de activos (criptografía, RGPD, ENS), optativas (CISA, DevSecOps y Kubernetes) y TFM. Se anotó la errata «ISO 23301» (probablemente ISO 22301). Tras comentarlo con el usuario se creó `entidades/programa-master-ciberseguridad.md`, con las conexiones a la seguridad OT de M8, a la detección de anomalías de M5 y a la superficie de ataque de la sombra digital. Se enlazó desde `seguridad-en-redes-ot.md` y M8. No se crearon páginas de conceptos nuevos (MAGERIT, CVSS, CISA) porque solo aparecen en esta fuente.

## [2026-12-03] ingest | Guía de prácticas OPC UA (copia con texto)
Se leyó `Automatizacion/laboratorio/OPC UA/Practicas OPC UA.pdf` (26 págs.) y sus cuatro scripts de `ejercicios/`. Es el mismo manual ya ingerido el 29-oct desde `M8_.../OPC UA/guia.pdf`, que era una impresión a PDF sin texto, y los scripts son idénticos a los de `practica3/ejercicios/`. Lo nuevo es la portada: autor Ing. Galo Guzmán-Guillén y materia de origen INGE-00107 de la carrera de Telecomunicaciones (mar–ago 2026). Se anotaron dos descuidos del manual (OE3 incompleto, figura 3.2 «Enter Caption»). Se actualizó `practicas-opcua-prosys-uaexpert.md` y se creó `galo-guzman.md`, que también es coautor de `ITS_v1.pdf` del grupo DEET.

## [2026-12-03] ingest | Manual de la mano robótica 5DOF
Se leyó `Automatizacion/laboratorio/mano/5DOF Robot Five Fingers Metal Manipulator Arm install.pdf` (39 págs., tutorial de ensamblaje en inglés traducido a máquina) y las dos fotos de producto de la carpeta. Es un kit de mano de aluminio con un micro servo de 9 g por dedo (Guo Hua A0090) y tendón de brida plástica. Lo útil: centrar el servo antes de montarlo, ajustar la brida en la posición extrema y no dejar los servos forzados contra el tope porque se calientan. El manual no trae datos eléctricos, cableado ni controlador. Tras comentarlo con el usuario se creó `entidades/mano-robotica-5dof.md`, con las conexiones a M6 (ESP32, FreeRTOS, potencia), a la visión por computadora (imitación de gestos) y a M7. Es la primera fuente de robótica del vault.

## [2026-12-03] ingest | TP3: Sistemas HMI/SCADA con WinCC y TIA Portal
Se leyó `Automatizacion/laboratorio/Projects/TP3.docx` con sus 5 capturas. Es un informe corto de Ismael Minchala (16-jul-2025), no del usuario: una CPU 1214C, un TP900 Comfort y una PC con WinCC RT Advanced en PROFINET, un renglón de marcha/paro con marcas `START` y `STOP`, y pantallas de control. Observaciones: el paro existe solo en el HMI (falta un paro físico NC), el contacto NC sobre la marca es correcto, y los colores rojo/verde chocan con ISA-101. Tras comentarlo con el usuario se creó `entidades/practicas-tia-portal-wincc-s7-1200.md`, pensada para la serie (TP6 y TP1 quedan pendientes), y se enlazó desde la página de Minchala y desde el programa de PLC/SCADA como ejemplo resuelto de la sesión 7.

## [2026-12-03] ingest | TP6: gestión de alarmas en WinCC
Se leyó `Automatizacion/laboratorio/Projects/TP6.docx` (6 págs., 15 capturas). Dice «Trabajo práctico de la Unidad 6 · Alumno: Luis Ismael Minchala Avila», así que la serie son entregas de Minchala **como alumno** de un curso de TIA Portal/WinCC, no material docente; se corrigió en su página y en la de los TP. El trabajo: CPU 1214C y TP900 Comfort; diez fallas enclavadas con cajas `SR` en bits de un DB; diez avisos de bit (Errors con acuse y Warnings sin él); la secuencia E → ES → acuse; y el histórico con avisos de sistema. Lecciones: restablecer y acusar son acciones distintas (ISA-18.2), los bits de la WORD son big-endian (`DBX4.x` = bits 8–15), el botón de reset es momentáneo, y la caja `SR` de Siemens da prioridad al reset, al revés que en IEC. En el programa de PLC y SCADA se añadió esa advertencia junto a la tabla de equivalencias del módulo 4, y el TP6 como caso real en los módulos 4 (big-endian) y 6 (estados de alarma). Se regeneraron los documentos y el Word.

## [2026-12-03] ingest | TP1: proyecto TIA Portal V15.1 (motor, recetas, usuarios)
`Automatizacion/laboratorio/Projects/TP1/` no es un informe sino un proyecto binario de TIA Portal V15.1. No se abrió en TIA: se extrajo el texto legible de `System/PEData.plf`, de la compilación de los dos HMI (`DownloadTask.xml`, `RtData.plf`) y de `XRef.db`. Es el proyecto de base del TP3: la misma 1214C, el TP900 y la PC station con WinCC RT Advanced, `START`/`STOP`/`MOTOR` y la pantalla «MOTOR CONTROL». Además trae recetas (`DB_Drinks`, receta «Drink», con un registro «Apple juice»; el DB pasó de 4 a 7 campos), administración de usuarios en runtime, «Close SCADA» y un `DB_WWW`. Las fechas van del 16-jul al 17-ago-2025. No se revisaron usuarios ni contraseñas; la lógica del OB1 y la transferencia de recetas quedan sin ver. Se añadió la sección TP1 a `entidades/practicas-tia-portal-wincc-s7-1200.md`, con las lecciones sobre recetas (estructura fija, lotes) y usuarios. La serie TP queda completa en lo que hay en el vault.

## [2026-12-03] lint | Renombrada la página de los TP de TIA Portal
A pedido del usuario, `entidades/trabajos-practicos-tia-minchala.md` pasa a llamarse `entidades/practicas-tia-portal-wincc-s7-1200.md`, con un título técnico («Prácticas de TIA Portal y WinCC sobre S7-1200»). Se actualizaron los enlaces en `index.md`, en `luis-ismael-minchala.md`, en `programa-plc-scada-siemens-rockwell.md` y en las entradas anteriores de este log. La autoría sigue indicada dentro de la página.

## [2026-12-03] ingest | tankatwin_simulator (Taller RT 2026)
Se extrajo y leyó `Automatizacion/laboratorio/TallerRT_2026/tankatwin_simulator.zip`, de Galo Guzmán. Es el modelo de dos tanques del multitanque (Torricelli, RK4, todo o nada con histéresis de ±0.5 cm sobre 10 cm) en siete versiones: Simulink, Python, C para Windows y Linux, Arduino, Linux de tiempo real (`mlockall`, afinidad a la CPU 2, `SCHED_FIFO` 80, `clock_nanosleep` absoluto) y código generado para el PLECS RT Box 1. Trae además `time_analysis.py` para jitter y *overrun*. Se analizó el CSV grabado de Linux normal: 10 000 muestras con 100 µs pedidos dieron 164.8 µs medios, un máximo de 779 µs y 176 ns de cómputo del paso. Se anotaron seis inconsistencias, entre ellas que los parámetros de MATLAB (A = 383 cm², salida 2 de 0.65 cm) no coinciden con los del código (429 cm², 0.75 cm). Tras comentarlo con el usuario se creó `entidades/tankatwin-simulator-tiempo-real.md`, enlazada desde el gemelo del multitanque, la página de planificación de tiempo real, Galo Guzmán, M6 y M7.

## [2026-12-03] ingest | Péndulo rotatorio Quanser QUBE-Servo (Simulink/QUARC)
Se leyeron los dos `.slx` de `Automatizacion/laboratorio/Pendulo/` (descomprimidos: XML de bloques, conexiones y configuración) y la captura `Q_qube2_swingup.png`. Los dos modelos son la misma plantilla para el estudiante (R2024b y R2026a). Corren con QUARC a 2 ms sobre una tarjeta `qube_servo3_usb`: es un QUBE-Servo 3, aunque el archivo diga «qube2». La plantilla convierte las cuentas del encoder (2048 por vuelta, α = 0 arriba), estima las velocidades con 50s/(s+50) y balancea con u = −K(x_ref − x) si |α| ≤ 10°; el levantamiento queda como una constante 0. La captura del modelo terminado muestra el levantamiento por energía (E en mJ), el cambio a 20°, la referencia de 45° y un saturador. Falta el script que calcula `K`. Tras comentarlo con el usuario se creó `entidades/pendulo-qube-servo-swingup.md`, enlazada desde realimentación de estados, observadores, el tankatwin_simulator y M7.

## [2026-12-03] ingest | Unidad VIII «Scripting y BBDD» (eLearning Total)
Se leyeron los dos PDF de `Automatizacion/laboratorio/Projects/lecs/VIII/`: texto con `pdftotext` y las diapositivas 6–13 del primero como imagen. Son material de un curso en línea de TIA Portal y WinCC con la marca «ELEARNING TOTAL» (metadatos: Julieta Ona, may/jun-2024). El primero trae ejemplos de VBScript en WinCC RT Advanced (`HmiRuntime.Screens(...).BackColor`, `ScreenItems(...).Width`) y deja ver la lista de scripts de un CRUD de motores con base de datos. El segundo trata SQL Server y ODBC; está incompleto y mezcla la instancia `WINCCPLUS` de WinCC Professional con WinCC Advanced. Como se guardaron el mismo día que el TP6, se infiere que este es el curso en que Minchala hizo los TP. Se añadió la sección «Unidad VIII» a `entidades/practicas-tia-portal-wincc-s7-1200.md`, con esa inferencia en la introducción.

## [2026-12-03] ingest | Proyectos TIA twoTank y OPC_Multitank (cliente OPC UA del multitanque)
Se extrajo el texto legible de `Automatizacion/laboratorio/Projects/twoTank/` y `OPC_Multitank/` (TIA V15.1), filtrándolo contra `twoTanks/`, que está casi vacío, y contra el TP1. Los dos conectan un S7-1500 como cliente OPC UA al servidor open62541 del gemelo del multitanque, con los mismos nodos que `dt-multitanque-gemelo-digital`. `OPC_Multitank` (1513-1 PN) usa `OPC_UA_Connect`, `OPC_UA_NamespaceGetIndexList` y `OPC_UA_ReadList` hacia `opc.tcp://DESKTOP-QQT551I:4840`. `twoTank` pasó de una 1214C a una 1512C y tiene un HMI TP900 con tendencias de niveles, flujos, PID, alarmas, recetas, registros rápido y lento y un VBScript de la Unidad VIII. Son de Minchala (jul–sep 2025). No se abrieron en TIA: quedan sin ver el OB1, la seguridad OPC UA y el PID. Tras comentarlo con el usuario se creó `entidades/proyectos-tia-multitanque-opcua.md`, enlazada desde el gemelo del multitanque, las prácticas de TIA y M8.

## [2026-12-03] ingest | OPC UA SMT y el ejemplo de Siemens 109762770 (cliente OPC UA en PLC)
Se extrajo el texto legible de `Automatizacion/laboratorio/OPC UA SMT/` (TIA V20, 8–9-sep-2025) y del ejemplo de Siemens `Projects/109762770_OPC_UA_PLC-Client_15_PROJ_V1_2/`; de este también se leyó el *NodeSet* `adsfas.xml`. `OPC UA SMT` es el cliente del multitanque en una 1511C-1 PN, programado paso a paso (Connect, NamespaceGetIndexList, NodeGetHandleList de lectura y de escritura, ReadList, WriteList), con comentarios en español. El ejemplo de Siemens tiene dos S7-1500 (cliente y servidor), un modelo de información «robot» hecho con SiOME 1.9.4, métodos y el cliente completo con ConnectionGetStatus y liberación de *handles*; se descargó el 4-sep-2025, el día en que empezó `OPC_Multitank`. Se añadieron dos secciones a `entidades/proyectos-tia-multitanque-opcua.md`, que queda ordenada por fechas y pasa a 4 fuentes.

## [2026-12-03] ingest | Project1 y explorer_v1 (proyectos TIA vacíos)
Se extrajo el texto legible de `Automatizacion/laboratorio/Projects/Project1/` (25-jun-2025) y `explorer_v1/` (7-jul-2025), ambos en TIA V15.1. `Project1` solo tiene una SIMATIC PC station sin configurar. `explorer_v1` tiene una CPU 1214C (FW V4.2, 192.168.0.1) con solo el OB1 vacío y la tabla de variables por defecto. Son anteriores al TP3 y parecen los primeros pasos del curso. No dan para una página: se anotaron como revisados y vacíos en la tabla de fuentes de `entidades/practicas-tia-portal-wincc-s7-1200.md`.

## [2026-12-03] ingest | mes.uasim (servidor Prosys de referencia del ejemploMES)
Se leyó `Automatizacion/laboratorio/MES/mes.uasim`, un proyecto del Prosys OPC UA Simulation Server 2026.2.0-38 (ZIP con XML), del 29-oct-2026. Su objeto `MultiTanque` trae los 8 nodos del contrato del MES en `ns=3;i=1010…1017`, con `State` como String en `i=1017`, así que el MES funciona sin el ajuste de `i=1020` que hizo falta ese día con el Prosys del usuario. Datos: puerto 53530, equipo `LABCONTROL-GGG`, conexión anónima y modo None permitidos, PubSub MQTT desactivado, niveles no simulados. `mes.zip` resultó una copia del ejemploMES ya ingerido. Se añadió la sección «Servidor de referencia» a `entidades/ejemplo-mes-multitanque.md`.

## [2026-12-03] ingest | Modelos RLS en Simulink (motor DC y TCLab)
Se leyeron, descomprimiéndolos y sin MATLAB, los dos `.slx` de `M7_Modelado e identificacion/choi3 simulaciones/`. `lsr_motor_simulink.slx` (Minchala, abr-2023) es una plantilla sin terminar: motor 20/(0.1s+1) con 50 ms de retardo y PI discreto (Ts = 50 ms) en lazo cerrado. Su bloque `LSR` devuelve la entrada y no compila (inicialización `persistent` inválida); el θ esperado es ≈ [0, 7.869, 0.6065]. `singleHeater_modelsComparison.slx` (TCLab/APMonitor, modificado en abr-2025) compara los modelos lineal y no lineal, el equipo real y un RLS completo. Ese RLS tiene un error (`1` en lugar de `eye(3)` en la actualización de P) y una ganancia mal escalada con γ ≠ 1. Se añadió la sección a `conceptos/minimos-cuadrados-recursivos.md` y se actualizó `modulos/m7-modelado-identificacion.md`. En `modulos/m6-...` se anotó que `espol tesis.pdf` ya no está en el vault.

## [2026-12-03] ingest | Zanella et al. (2014), Internet of Things for Smart Cities
Se leyó completo `M1_Sistemas de Investigacion/7 Zanella, A. et al. (2014).pdf` (IEEE IoT Journal 1(1), 11 págs.); la Tabla I se leyó como imagen. Hay dos copias idénticas (mismo MD5) en `proyecto final/papers/` y `proyecto final/14 papers/`. Contenido: 9 servicios urbanos con red, tráfico, retardo tolerable y factibilidad; el de tráfico tiene 5 min de retardo tolerable y es el más difícil. También la arquitectura de doble pila (XML/HTTP/IPv4 frente a EXI/CoAP/6LoWPAN, con proxy HTTP–CoAP de *polling* u *observe*) y el piloto Padova Smart City, que infiere una congestión cruzando benceno, luz y humedad. Se creó `entidades/zanella-2014-iot-smart-cities.md`, enlazada desde M1, el trabajo final de M1, `conceptos/mqtt-publicar-suscribir.md` y `tesis/estado-del-arte.md` (literatura complementaria).

## [2026-12-03] ingest | Práctica de detección de anomalías y botnets (M5)
Se leyeron como imágenes los dos PDF escaneados de `M5_Redes Complejas/`. `proyecto-Unidad1.pdf` (29-abr-2026, 20 págs., con copia idéntica en `Deteccion de Anomalias/documentos/`) es el enunciado de la práctica que resuelven los scripts en Julia: red corporativa de 20 nodos, centralidades, *score* compuesto con z > 1.5, SIR (β 0.3, γ 0.1), articulación y puentes, botnet sintética, rúbrica y datasets (CTU-13, IoT-23 y otros). Reproducido con NetworkX, coincide en densidad, centralidades, μ, σ y z, pero tiene dos errores: el Router-Core tiene grado 5 (no 4) y al quitarlo quedan 4 componentes [8, 6, 4, 1] (no 3 de [9, 7, 2]). `Detecccion de botnets.pdf` (11-may-2026, 16 págs.) aplica la idea a IoT-23 CTU-34-1 (Mirai, 1 M de flujos de Zeek): el bot queda primero con 0.98, ROC-AUC 0.93 y PR-AUC 0.83, pero hay un solo verdadero positivo porque las etiquetas incluyen a las víctimas del escaneo; Louvain da una sola comunidad (estrella). Se creó `entidades/practica-deteccion-anomalias-botnets-m5.md` y se actualizaron M5 y la página del proyecto en Julia.

## [2026-12-03] ingest | Tarea 1 de Procesos Estocásticos (M2)
Se leyeron solo los archivos de la Tarea 1 en `M2_Procesos Estocasticos/e-mails/Jupiter_proyectos/`, sin recorrer el entorno vendorizado: el enunciado (`tarea1.pdf`, 5-feb-2026, con una copia idéntica), el informe entregado en Word (9-feb), el cuaderno (sin ejecutar) y un script de DeepSeek. Todo se verificó en Python. Los problemas 1, 2, 3 y 5 están bien. En el 4 el informe da 0.00126, pero el valor binomial correcto es 0.0259, aunque la fórmula estaba bien en el cuaderno y el script. El extra 6 quedó sin resolver en el informe: se añadieron la fórmula exacta, la aproximación del TLC y la de Cramér (tasa 0.04325 frente a 3/70), porque 4n es una gran desviación. En el 7 (P = 1) se añadió la demostración de que T y N(m) no son independientes. Se creó `entidades/tarea-1-procesos-estocasticos.md` y se actualizaron M2 y `conceptos/fundamentos-de-probabilidad.md`.

## [2026-12-03] lint | Revisión general tras la sesión de ingestas
Se revisaron las 153 páginas con un script (enlaces wiki y markdown, ignorando el código; páginas sin enlaces entrantes; presencia en `index.md`; frontmatter). No hay páginas huérfanas ni fuera del índice, y el frontmatter está completo. Correcciones aplicadas:
- La notación de códigos cuánticos (`[[9,1,3]]`, `[[2L², 2, L]]`, etc.) estaba sin comillas invertidas en `proyecto-cuantica`, `curso-ibm-foundations-quantum-error-correction`, `mecanica-cuantica-basica` y este log, y Obsidian la tomaba por enlaces a notas inexistentes. Se encerró en comillas invertidas (23 casos; solo cambia el formato).
- Se quitó el enlace `chirpstack` de `guia-lab-lorawan-chirpstack.md`, que no tenía página.
- `estudio/pendientes.md`: se unió la fila mal titulada «Taller APE 4» (que describía la Práctica 5) con la fila duplicada de la Práctica 5, y las dos filas del L10 pasaron a una sección nueva «Archivado».
- Se enlazaron las páginas de módulo entre sí: M4→M7 y M5, M5→M8, M6→M7 y M8, M8→M5.

Quedan para el usuario: confirmar el estado de las entregas vencidas (APE 1, 2 y 5, Práctica 5 y proyecto final de M6, proyecto final de M7, pruebas U1 y U5–U7 de M8). También quedan propuestas como páginas nuevas los conceptos frecuentes sin página propia: fusión bayesiana (17 páginas), SUMO/TraCI (17), YOLO (11), homografía (8), métricas de centralidad (8) y aprendizaje por refuerzo (6). Los 4 enlaces que el script marca como rotos apuntan a archivos que existen fuera de `wiki/` (`CLAUDE.md` y los README de `cuantica/`).

## [2026-12-03] lint | Pendientes: cierre de las entregas de M6, M7 y M8
El usuario confirmó que de los módulos solo le faltan la sustentación final de M7 y el proyecto final de M8. En `estudio/pendientes.md` se pasaron a «Archivado» las otras 28 filas de M6, M7 y M8 (talleres APE 1–5, assignments y actividades de M7; prácticas y proyectos de M6; pruebas, talleres y prácticas de M8; el ejemplo EKF de M7), cada una marcada «Cerrado (confirmado por el usuario el 3-dic-2026)» y sin borrar las notas previas. En la tabla principal quedan el proyecto final de M7 (entregado; falta la sustentación del jue 10-dic, 10h30, en el despacho del docente), el proyecto final de M8 (cierre en la web el sáb 19-dic, 23:00) y las filas de la tesis.

## [2026-12-03] sintesis | Página de concepto: fusión bayesiana de datos
Se creó `conceptos/fusion-bayesiana-de-datos.md`, que el lint había señalado como el concepto más citado sin página propia (17 páginas). Reúne lo que estaba disperso: Bayes de M2, Kalman y RLS de M7, percolación y degradación controlada de M5, calidad del dato de M8, y la Fase 3 del protocolo vigente (sección 4.3 de `MCIE_Efrain_Alvarado_Final_4_corregido.pdf`, releída para esto). Contenido: la Ecuación 1 como media posterior gaussiana y como un paso de Kalman (ejemplo: 600 ± 120 y 700 ± 35 dan 692 ± 33.6); la varianza posterior σ̂² = 1/Σwₖ, que el protocolo no incluye; los cuatro supuestos (sin sesgo, independencia, misma unidad, σ conocidas) y cómo atenderlos; la degradación controlada como peso cero, equivalente a σ→∞; la falta de varianza en STGCN/DCRNN frente a *kriging* o procesos gaussianos; la validación de la incertidumbre (cobertura de ±2σ o NIS); antecedentes y pendientes del OE3. Al releer el PDF se corrigió `tesis/protocolo.md`, que decía «renormalización si σₖ→0»: el protocolo fija el peso de una fuente caída en cero, lo que equivale a σₖ→∞. Enlaces añadidos desde el protocolo, el estado del arte, `filtro-de-kalman`, `fundamentos-de-probabilidad`, `synchrocity-algoritmos-m5` e `index.md`.

## [2026-12-03] sintesis | Página de concepto: SUMO y TraCI
Se creó `conceptos/sumo-traci.md`, segundo concepto más citado sin página propia. Reúne la demo Digital_Shadows (sincronización causal con `moveToXY`, `FUERA_DE_RED`), las secciones 4.4 y 4.5 del protocolo vigente (releídas; se comprobó en la imagen de la pág. 14 que el GEH lleva raíz cuadrada), el riesgo de versión (issue #19197, la red es la causa) y el uso de SUMO en la revisión sistemática y en el grupo del director. Distingue los dos usos de TraCI: sincronizar (sombra) y controlar (evaluación). Hallazgo: `tesis/protocolo.md` resumía una versión anterior de la Fase 4 (Webster x < 1, HBEFA 3.1, agentes independientes); se añadió una nota con lo del PDF vigente (x < 0,85, HBEFA 4.2 corregido, agente centralizado o CTDE, evaluación como OE5). Sigue abierto el conflicto entre «SUMO 1.20» del protocolo y la 1.12.0 fijada. Enlaces añadidos desde protocolo, cronograma, estado del arte, marco comparativo, `digital-shadows-repositorio`, `taller-1-docker` e `index.md`.

## [2026-12-03] query | HBEFA 4.2 según la versión de SUMO
Se probó un vehículo por clase de emisión en las versiones de SUMO de PyPI (WSL, red de Rusia regenerada) y se leyó la página HBEFA4 de la documentación de SUMO y su *ChangeLog*.

Resultado:
- **La 1.12.0 de la demo no tiene HBEFA 4**; existe desde la 1.14 (la documentación dice «HBEFA in version 4.2»). Desde la 1.23 es el modelo por defecto y usa la pendiente de la vía.
- Las clases anteriores a Euro 1 existen (`PC_petrol_ltECE`, `ECE-15_*`, `MC_*_preEuro`).
- SUMO no corrige por altitud ni por azufre: esa corrección del protocolo va fuera de SUMO.
- El CO₂ de un mismo vehículo cambia entre versiones (1.17 → 1.18 y 1.26 → 1.27) por la dinámica del vehículo, así que todas las réplicas deben correr con una sola versión fijada.

Queda descartado quedarse en la 1.12.0 para la tesis. Detalle en [SUMO y TraCI](conceptos/sumo-traci.md) §4.

## [2026-12-03] query | Sombra de visión con la red regenerada y SUMO 1.28.0
Se corrió el `readout` de la sombra de visión de Digital_Shadows en tres copias del clon de WSL:
- A: 1.12.0 con la red original;
- B: 1.12.0 con la red regenerada con `netconvert -s`;
- C: 1.28.0 con la red regenerada.

En B y C el `lane_map.yaml` se volvió a derivar con el script del repo; pasan sus 5 controles y el ancla.

Resultados:
- **C corre completa, sin caída**, y su sonda pasa igual que en A (70 dibujados).
- Frente a A, B cambia 5 vehículos de la salida este, un efecto local de la red. C cambia 19: las salidas al sur tienen unos 140 fotogramas menos, igual que con 1.17, y las salidas al oeste entre 150 y 170 más. Ese es el efecto de la versión.
- Conclusión: con la red regenerada la 1.28 es utilizable, pero no reproduce las cifras del artículo, que dependen de 1.12.0 y la red original.

Detalle en [Digital_Shadows](entidades/digital-shadows-repositorio.md) y en [SUMO y TraCI](conceptos/sumo-traci.md).

## [2026-12-03] ingest | Oficio N.º 2311 a la Alcaldía: solicitud de video y datos históricos
Fuente: la foto del oficio entregado (4 imágenes de WhatsApp, con firmas y el sello de recepción del 23-nov-2026 a las 12h49) y el borrador `sombra digital/Carta_solicitud_Alcaldia.docx`, del que se tomó el Anexo 2, ilegible en la foto.

Se creó `tesis/solicitud-datos-alcaldia.md` con:
- las 6 peticiones;
- las 8 filas del Anexo 2, enlazadas con su uso en el OE2, el OE3 y SUMO;
- los compromisos de LOPDP y confidencialidad que condicionan el OE2 y el OE6;
- el estado del trámite.

También se actualizaron la bitácora (entrada del 23-nov), pendientes (nueva fila), la fila del riesgo de cámaras en el cronograma y el índice. Existe además un borrador anterior dirigido solo a la EMOV-EP (`Carta_solicitud_EMOV-EP.docx`, con el convenio sin completar), y no consta que se haya enviado.

## [2026-12-03] ingest | Conteos de Movilidad 2023 y red de OpenStreetMap de Cuenca
Con el visto bueno del usuario se descargaron dos fuentes a `sombra digital/Datos/`, fuera de git:
- los 45 `.ods` de «Conteos de Movilidad 2023» desde Cuenca en Datos (9,4 MB, CC No Comercial);
- un extracto Overpass de las vías del área urbana (22,7 MB).

Se escribió un lector propio de `.ods`, porque pandas falla con las celdas que tienen errores de fórmula, y el conversor `_scripts/conteos_2023_a_tabla.py`. De los conteos salen:
- 44 conteos vehiculares y 87 347 filas en formato largo;
- 526 257 vehículos en total;
- la convención de códigos 1 = recto, 2 = izquierda y 3 = derecha, rotulada en 6 archivos;
- 7 fechas dudosas;
- ningún croquis de accesos;
- ninguna de las dos intersecciones piloto.

Con netconvert 1.28.0 sale una red de prueba de 30 360 aristas y 403 cruces semaforizados, cuyos programas son los de 90 s por defecto. Huayna Cápac y Gran Colombia sale semaforizada; Américas y Ordóñez Lasso no. Cruzando los nombres de calle, 18 conteos caen en cruces semaforizados de OSM.

Se crearon las páginas `entidades/conteos-movilidad-2023.md` y `entidades/red-osm-cuenca.md`. Se añadió la lista de puntos para la reunión técnica en `tesis/solicitud-datos-alcaldia.md`, un pendiente en `conceptos/sumo-traci.md`, las entradas del índice y la convención de `sombra digital/Datos/` en CLAUDE.md.

## [2026-12-03] sintesis | Zona de estudio: las intersecciones de referencia se eligen por datos
El usuario decidió que Américas y Ordóñez Lasso, y Huayna Cápac y Gran Colombia, no son obligatorias: las intersecciones de referencia se eligen donde haya lo necesario, y pueden ser más de dos.

Se cruzaron los conteos de 2023 con la red de OSM: 30 tienen coordenadas y 16 están en cruces con semáforo. Se agruparon por distancia y salieron tres grupos:
- el corredor Miguel Vélez (80, 81, 82, 86 y 87), con 3 conteos del mismo día;
- 12 de Abril y Remigio Crespo con Edwin Sacoto (100 y 106);
- España con Benalcázar (70, 71 y 72).

Se creó `tesis/zona-de-estudio.md`. Se actualizaron `solicitud-datos-alcaldia.md` (puntos para la reunión), `conteos-movilidad-2023.md`, `red-osm-cuenca.md`, `bitacora.md` y el índice.

## [2026-12-03] lint | Scripts de datos abiertos versionados
Se versionó `sombra digital/Datos/_scripts/`; los datos siguen fuera de git (`.gitignore`: `sombra digital/Datos/*` con la excepción `!…/_scripts/`). Además del lector de `.ods` y del conversor, se pasaron a scripts los pasos que estaban en archivos temporales:
- `descargar_conteos_2023.py` y `descargar_osm.sh`, para las descargas;
- `red_osm_a_sumo.sh`, para la red SUMO;
- `ubicar_conteos_en_osm.py`, para ubicar los conteos en la red;
- `candidatas_zona_estudio.py`, para listar las vecinas de cada conteo;
- un `LEEME.md` con el orden de ejecución.

Se probó la cadena en WSL, sin repetir las descargas. El análisis anterior de candidatas leía mal la lista de nodos cuando había más de uno, y por eso se perdía dos intersecciones: ahora salen 32 con coordenadas y 18 con semáforo, no 30 y 16. Las dos que faltaban, 108 (Pasaje del Paraíso y Del Arupo, con 2 923 veh/h, la hora pico más alta) y 75 (Remigio Crespo y Lorenzo Piedra), se añadieron a `tesis/zona-de-estudio.md`.

## [2026-12-03] sintesis | El grafo de fusión no se limita a 5 nodos
El usuario decidió integrar todas las intersecciones que tengan datos útiles, en lugar de un grafo fijo de 5 nodos. En `tesis/zona-de-estudio.md` se añadió la sección «Cuántos nodos»:
- **Por qué conviene:** más vecinos por nodo para la fusión y el *leave-one-out*; STGCN y DCRNN dejan de ser extensión futura; y permite evaluar la coordinación entre intersecciones.
- **El límite:** los conteos de 2023 son de un solo día y en fechas distintas, así que un nodo necesita una fuente continua o vecinos que la tengan.
- **Cómo armarlo.**

Se actualizaron la bitácora y los puntos para la reunión (pedir los datos continuos de la EMOV-EP). Pendiente: cambiar «grafo híbrido de 5 nodos» en el protocolo, previa conversación con el director.

Se confirmó además que el extracto de OSM es del mismo día: `osm_base` 2026-12-03T22:01:05Z, descargado a las 17:02 hora de Ecuador.

## [2026-12-03] ingest | Ubicación manual de los conteos de 2023 que no salían por nombre
De los 12 conteos sin ubicar, se ubicaron 10 usando el extracto de OSM, consultas pequeñas a Overpass (que tuvo un 502 por saturación y se reintentó) y Nominatim:
- **3 exactas:** 109, 112 y 68. Fallaban por nombre alternativo o grafía distinta («Machucha» y «Ascasubi»).
- **4 probables:**
  - 69, Puente Fabián Alarcón: Panamericana Norte y Av. de las Américas, con 51 428 vehículos y 5 138 veh/h en la hora pico, el nudo más cargado;
  - 74, Redondel del Seguro Social;
  - 62, redondel de la Vía al Valle;
  - 77, Vía al Despacho y El Valle–Baguanchi.
- **3 aproximadas:** 67, 66 y 88; el 88 está en Challuabamba, fuera del área.
- **Sin ubicar:** el 83 (Los Laderos) y el 105 (Miguel Uzhca), que no están en OSM ni en Nominatim.

Las ubicaciones quedan en `_scripts/ubicacion_manual_conteos.csv` (versionado), y `ubicar_conteos_en_osm.py` ahora las usa y añade lat, lon, método, confianza y distancia. Resultado: 41 conteos en la red, 19 de ellos semaforizados.

Se actualizaron `entidades/conteos-movilidad-2023.md` (tabla de ubicación manual y corrección de la frase sobre el 83, que no estaba ubicado), `tesis/zona-de-estudio.md` (principio de crecimiento incremental de nodos y grupos nuevos), `entidades/red-osm-cuenca.md` (pendiente de ampliar el área) y `tesis/bitacora.md`.

## [2026-12-03] ingest | Área de OSM ampliada (Challuabamba, Ricaurte y vía a El Guabo)
A pedido del usuario se amplió el extracto de Overpass:
- **Área:** latitud de −2,945/−2,855 a −2,960/−2,800 y longitud de −79,065/−78,940 a −79,080/−78,890.
- **Descarga:** 37,8 MB, `osm_base` 22:37Z. Hicieron falta 4 intentos por respuestas 502.
- **Contenido:** 165 139 nodos y 615 semáforos, solo 3 más que en el área inicial.
- **Red regenerada con netconvert 1.28.0:** 26 s, 40 429 aristas, 406 cruces semaforizados y 375 programas, 374 de ellos con el ciclo de 90 s por defecto.
- **Pilotos del oficio:** igual que antes; Américas y Ordóñez Lasso sigue sin semáforo.
- **Conteos:** el 88 (Challuabamba) ya está en la red, con lo que son 42 conteos en la red y 19 semaforizados. El 105 sigue sin ubicar.

La consulta ahora está versionada en `_scripts/consulta_overpass.txt`, y `descargar_osm.sh` reintenta si Overpass responde 502. El extracto inicial se conserva localmente como `cuenca_urbana_vias_area_inicial.osm`. Se actualizaron `entidades/red-osm-cuenca.md`, `entidades/conteos-movilidad-2023.md` y `tesis/zona-de-estudio.md`.

## [2026-12-03] sintesis | Agenda de la reunión técnica con la DGM y la EMOV-EP
Se creó `tesis/agenda-reunion-dgm-emov.md`:
- **Parte A, para compartir:**
  - datos de la reunión, objetivo y 6 puntos en 75 min, con el resultado esperado de cada uno;
  - los compromisos del oficio;
  - el Anexo A, con los 44 conteos de 2023 ordenados por volumen, con fecha, accesos, volumen, hora pico, semáforo según OSM y estado de ubicación, y los avisos de fecha marcados.
- **Parte B, interna:** qué llevar, las preguntas de cada punto y las tareas posteriores (acta, croquis a `ubicacion_manual_conteos.csv` y correo de agradecimiento).

Se enlazó desde `solicitud-datos-alcaldia.md`, `estudio/pendientes.md` y el índice.

## [2026-12-03] sintesis | Selección de nodos aplazada hasta tener los datos de la DGM y la EMOV-EP
El usuario decidió no elegir los nodos del análisis hasta recibir los datos históricos y los videos de la DGM y la EMOV-EP. Con eso estará el cuadro completo. Las candidatas de `tesis/zona-de-estudio.md` quedan como propuesta de partida para la reunión. Se anotó en `zona-de-estudio.md` y `bitacora.md`.

## [2026-12-03] sintesis | Mapa de las intersecciones candidatas para la reunión
Se creó `_scripts/mapa_candidatas.py` (matplotlib). El mapa sale en `sombra digital/Reunion_DGM_EMOV/mapa_intersecciones_candidatas.png`, a 300 ppp y versionado; también hay un `.pdf` local para imprimir, fuera de git por la regla `*.pdf`.

Encima de la red vial de OSM muestra:
- los 42 conteos ubicados: azul si tienen semáforo según OSM y naranja si no (paleta validada con `validate_palette.js`); hueco si la ubicación está por confirmar; el área es proporcional al volumen;
- las dos intersecciones del oficio, como estrellas;
- los rótulos de los grupos y una ampliación del corredor Miguel Vélez.

Se revisó la imagen y se corrigieron los choques de etiquetas. Queda marcado en la guía interna de `tesis/agenda-reunion-dgm-emov.md`.

## [2026-12-03] lint | Material de datos y gestión municipal reubicado en `sombra digital/Desarrollo y produccion/`
A pedido del usuario se movieron a `sombra digital/Desarrollo y produccion/`, junto a `Digital_Shadows/` y `SLR/`, tres carpetas:
- `Datos/`: conteos, OSM, tablas derivadas y `_scripts/`;
- `Reunion_DGM_EMOV/`: el mapa de candidatas;
- `Oficios/`: las fotos del oficio N.º 2311.

Se actualizaron las reglas de `.gitignore` (`…/Oficios/`, `…/Datos/*` y la excepción `!…/Datos/_scripts/`), las rutas de `CLAUDE.md`, de `entidades/conteos-movilidad-2023.md`, `entidades/red-osm-cuenca.md`, `tesis/agenda-reunion-dgm-emov.md` y `tesis/solicitud-datos-alcaldia.md`, y las de `LEEME.md` y `mapa_candidatas.py`.

Los scripts usan rutas relativas y se comprobó que corren desde la nueva ubicación. Las entradas anteriores de este log conservan las rutas viejas, porque es append-only.

## [2026-12-03] lint | Depuración de `sombra digital/`: 18 elementos a `reciclaje/`
Se inventarió `sombra digital/`: 946 archivos, revisados por MD5 dentro de la carpeta y contra el resto del vault para los mayores de 100 KB, y se compararon los zips con sus carpetas. El usuario aprobó los 4 grupos propuestos, y se movieron 18 elementos (28,3 MB) a `reciclaje/` con la misma ruta y su fila en `_manifiesto.tsv`:
- **Duplicados exactos:**
  - el respaldo de la guía v3;
  - `obs-director_v3.zip` y `protocolo_kitchenham.zip`, idénticos a sus carpetas;
  - `Final/imagenes/` y `Final/datos_personales.tex`;
  - `correcciones/_duplicados-verificados/`.
- **Protocolos anteriores en `Final/`:** el original, `obs-director`, `obs-director_v2` y `MCIE_Final_4_corregido.zip` del 19-sep.
- **Guías de repaso** v1 a v4.
- **Sueltos:** `Manual de laboratorio SUMO.pdf` vacío, el OSM del área inicial y `correcciones/_obsoletos/`.

`correcciones/_duplicados-verificados/` y `_obsoletos/` ya se habían retirado y restaurado el 19-sep; esta vez el usuario decidió retirarlos.

Se dejaron, a propósito:
- `Busquedas/`, porque el SLR sigue en revisión y sus subcarpetas `union_con_*` repiten CSV de la raíz, pero como insumos propios;
- `Referencias_PDF/`: 7 de sus PDF están también en `Gemelo Digital/`, pero es la lista numerada R01–R34.

Se anotaron los cambios en `sombra digital/Final/LEEME.md`, `sombra digital/correcciones/LEEME.md`, `reciclaje/LEEME.md` y `entidades/red-osm-cuenca.md`. El único archivo versionado que salió es `Final/imagenes/logo.png`, idéntico al de `corregido_4_vigente/imagenes/`.

## [2026-12-03] lint | Depuración de Gemelo Digital

A pedido del usuario, con las 3 opciones aprobadas, se depuró `Gemelo Digital/`. Se retiraron 8 elementos (47,3 MB) a `reciclaje/Gemelo Digital/`, registrados en `_manifiesto.tsv` con el estado «en reciclaje (2026-12-03)». Todos se verificaron por MD5 antes de moverlos:
- `MCIE_Final_4_corregido.zip`: idéntico al que ya se había retirado de `sombra digital/Final/`.
- Siete papers duplicados de `sombra digital/Referencias_PDF/`: R01, R13 (`ITS_v1.pdf`), R24, R25, R26, R33 y R34 (`smartcities-09-00012.pdf`).

El prototipo de mayo se ordenó en `Gemelo Digital/prototipo_dashboard_2026-05/`:
- el HTML guardado del dashboard (`git mv`);
- sus 6 recursos (Bootstrap, Chart.js, socket.io, fuentes), en la subcarpeta `…_files/` que el HTML enlaza, con lo que vuelve a abrir con estilos. Esa subcarpeta queda en `.gitignore`;
- `reporte_gemelo_digital_cuenca.pdf`.

Se conservó a propósito `programa/.venv/` (873 MB), que usa `programa/`.

Se actualizaron `tesis/estado-del-arte.md` (dónde están hoy los PDF), `CLAUDE.md` (contenido de `Gemelo Digital/` y origen de los PDF del estado del arte) y `reciclaje/LEEME.md`.

## [2026-12-03] lint | Depuración de Automatizacion

A pedido del usuario se revisó `Automatizacion/` (17 GB, 391 archivos). Por MD5, **no había duplicados exactos**, ni dentro de la carpeta ni con el resto del vault. Con las 4 opciones aprobadas se retiraron 16 elementos (6,94 GB) a `reciclaje/Automatizacion/`, con el estado «en reciclaje (2026-12-03)»:
- 9 `~PEData.N` y un `write.lock` vacío: temporales de TIA Portal. Los `~PEData` estaban versionados y salen de git;
- `Projects/TP1.backup/` y `Projects/twoTank.backup/`: 8 zip de respaldo automático, solo con `RtData`;
- instaladores de lo que ya está instalado en el PC: LabVIEW 2025 (ISO), NI-DAQmx 25.8 (ISO), UaExpert 2.0.2 y Radmin VPN. Siguen ocupando disco en `reciclaje/` hasta que el usuario los borre.

Se borró la carpeta vacía `laboratorio/Matlab 2026a/`; `laboratorio/labview/` quedó vacía. Se conservaron los instaladores de lo que no está instalado aquí (TIA V20, PLCSIM, Anaconda, Arduino, Prosys, QUARC, TI, MinGW), los zip que no repiten su carpeta y la plantilla `.slx.r2024b` del péndulo.

Se actualizaron `entidades/proyectos-tia-multitanque-opcua.md`, `CLAUDE.md` (tamaño de los instaladores) y `reciclaje/LEEME.md`.

## [2026-12-03] lint | Depuración de Varios

A pedido del usuario se revisó `Varios/` (unos 1,1 GB). Con las 4 opciones aprobadas se retiraron 12 elementos (116,6 MB) a `reciclaje/`, con el estado «en reciclaje (2026-12-03)». Los duplicados se verificaron por MD5 antes de moverlos:
- las 9 partituras de `Varios/partituras_sinfonias/`, idénticas a las de `Musica_Clasica/PDF/` (la carpeta vacía se borró), y el PDF repetido de Beethoven 4 en `Musica_Clasica/PDF/`. Se actualizó `estudio/partituras-sinfonias-guias.md`;
- `Varios/tesis_ip/__pycache__/`;
- `efrain adolfo alvarado plasencia cv pdf.docx`, con el mismo texto que «… cv.docx».

`Varios/msig/` seguía versionado aquí (15 archivos, una instantánea vieja) pese a la regla de `.gitignore`: el commit a389b44 decía sacarlo, pero solo lo modificó. Ahora sale del índice con `git rm --cached`, igual que `Varios/Pagina web/index.html`, que tiene su propio repo (`Pagina-web`) y queda en `.gitignore`. Los archivos siguen en disco. Se actualizaron `CLAUDE.md` y `reciclaje/LEEME.md`.

## [2026-12-03] lint | Revisión de Musica_Clasica

A pedido del usuario se revisó `Musica_Clasica/` (161 MB: 18 PDF y 37 guías en Word). **No hay nada que retirar.** No quedan duplicados por MD5, porque los únicos ya se habían retirado al depurar `Varios/`. Las guías tampoco se repiten: hay una «de lectura» y una «detallada» por sinfonía, más la «página por página» de Beethoven 5, como las lista `estudio/partituras-sinfonias-guias.md`. Solo se actualizó la línea de duplicados de `Musica_Clasica/LEEME_guias_de_lectura.md`.

## [2026-12-03] lint | Revisión de cuantica

A pedido del usuario se revisó `cuantica/`: 53 scripts en `elementos/`, 8 carpetas `curso-ibm-*` con sus README y lecciones, y `.venv/` (688 MB, ignorado y en uso). **No hay nada que retirar.** No hay duplicados ni cachés fuera de `.venv`. Los scripts 45 a 53 repiten el tema de los 08 a 18, pero no los sustituyen: son la relectura directa de cada lección, mientras que los anteriores comprobaron las paráfrasis de los subagentes, y el wiki registra ambos como pasos distintos.

Lo que sí se corrigió fueron las **rutas viejas de los scripts**, que están en `elementos/`:
- 15 enlaces rotos `../NN_….py` en los README de `curso-ibm-algoritmos`, `-qec`, `-qml` y `-vad`;
- 55 menciones `cuantica/NN_….py` en 8 páginas del wiki: `proyecto-cuantica`, las 4 de cursos IBM, `fuentes-nisq-ruido-y-matrices-de-densidad`, `mecanica-cuantica-basica` y `qubo-semaforico-qaoa`.

El log conserva las rutas tal como se escribieron. Tras el cambio no queda ningún enlace roto a un `.py`.

## [2026-12-03] lint | Depuración de M1_Sistemas de Investigacion

A pedido del usuario se revisó `M1_Sistemas de Investigacion/` (190 MB). No había copias en el resto del vault. Con las 4 opciones aprobadas se retiraron 15 elementos (6,9 MB) a `reciclaje/`; los duplicados se verificaron por MD5:
- las copias sueltas de Zanella (2014) y Amara (2022) de la raíz, idénticas a las de `proyecto final/papers/`;
- los borradores intermedios del TF: la revisión sistemática 2.1 a 2.3, el «2.4 borrador», el borrador PRISMA de la raíz y `lista 28 papers_1.xlsx`, que estaba versionado y sale de git;
- las tres notas de clase redundantes con las páginas de concepto;
- 4 PDF de `14 papers/` repetidos en `papers/`. Se advirtió que esa carpeta queda incompleta (10 PDF).

Se mantienen el TF final, la iteración 2.4, el borrador PRISMA de `proyecto final/` y las listas vigentes. Se actualizaron `modulos/m1-sistemas-investigacion.md` (rutas, más una nota de depuración) y `entidades/zanella-2014-iot-smart-cities.md`, que ahora cita la copia de `papers/`.

## [2026-12-04] lint | Depuración de M2_Procesos Estocasticos

A pedido del usuario se revisó `M2_Procesos Estocasticos/` (1,8 GB). No había copias en el resto del vault. Con las 4 opciones aprobadas se retiraron 17 elementos (669 MB) a `reciclaje/`, con el estado «en reciclaje (2026-12-04)»:
- **el `01_Intro.pdf` viejo de `Jupiter_proyectos/`** (1615 págs., 2-feb), porque el vigente y citado es `e-mails/01_Intro.pdf` (1774 págs., 4-feb);
- **los dos `Efrain_alvarado.zip` y `02_MH.zip`**: se comparó su contenido con la carpeta extraída, archivo por archivo, y solo se diferencian en `.ipynb_checkpoints`, `.DS_Store` y cachés. `01_BP.zip` y `03_IntroPandas.zip` se quedan porque traen los cuadernos originales sin resolver;
- **los 3 `.venv` de Coursera** (Linux, Python 3.9);
- **11 copias idénticas por MD5**: `tarea1_09022026.pdf`; `p1/Archive/emails.csv`, que estaba versionado y sale de git; los PDF del reporte y del algoritmo de `auxiliares/`; y 6 archivos de `_prueba/auxiliares/`.

Se actualizaron `modulos/m2-procesos-estocasticos.md`, que ahora describe los tres laboratorios de `Jupiter_proyectos/` y trae una nota de la depuración, y `entidades/tarea-1-procesos-estocasticos.md`.

## [2026-12-04] lint | Depuración de M3_Matematicas Avanzadas

A pedido del usuario se revisó `M3_Matematicas Avanzadas/` (1,4 GB). **No había duplicados exactos**, ni dentro ni fuera de la carpeta. Lo que parecía copia no lo es:
- las tres versiones de `capítulo 61.docx` tienen texto distinto;
- `Copia de ejercicios g2 solver.xlsx` tiene 6 hojas más que el original;
- los dos PDF de álgebra lineal son libros distintos (614 y 571 págs.).

Con las 3 opciones aprobadas se retiraron 5 elementos (38 MB) a `reciclaje/`, con el estado «en reciclaje (2026-12-04)»:
- `trabajos.zip` y `Trabajo Final.zip`: coinciden con sus carpetas salvo 4 `.docx`, que en disco son más nuevos;
- `work/node_modules/` y `prototipo/.venv/`;
- un candado `.~lock…#` de LibreOffice.

Se corrigió en `modulos/m3-matematicas-avanzadas.md` la descripción de `work/`: no son paquetes de Julia, sino la carpeta de trabajo de los informes de grupo con sus `node_modules` de npm. También se aclaró que las «copias» son versiones distintas.

Nota: el mayor ocupante es `Introduccion a la investigacion de operaciones.pdf` (1,3 GB), un «Imprimir a PDF» de 1010 págs. del Hillier. No es duplicado, pero comprimido ocuparía mucho menos.

## [2026-12-04] lint | Archivo suelto del submódulo SLR

A pedido del usuario, se retiró a `reciclaje/` el archivo `sombra digital/Desarrollo y produccion/SLR/=6.5`. Tenía 20 bytes, solo con el texto «==== Q y validacion»: una salida redirigida por error. No pertenecía al submódulo, que queda sin cambios pendientes. Se quitó de `.gitignore` la regla que lo ignoraba.

En la misma consulta se aclaró que esa carpeta **es** un clon del repo del director (`origin` = `Pbarbecho/SLR---Efrain`; `fork` = `chino111160/SLR---Efrain`). El trabajo del SLR está en la rama `slr-oe1-prisma` (commits `56328b9` y `35b90bd`), propuesta en la PR #1; `main` sigue con el «Initial Overleaf Import». Ver [[entidades/slr-articulo-oe1]].

## [2026-12-04] sintesis | El repo SLR pasa a ser el hogar del OE1 final

Por decisión del usuario, el OE1 final, es decir, la revisión sistemática definitiva, se desarrolla en el submódulo `sombra digital/Desarrollo y produccion/SLR/`, en la rama nueva `oe1-final` del fork. La PR #1 queda intacta.

Commits en el submódulo:
- **`d4821a2`:**
  - `slr_oe1.tex`, documento maestro con el **Anexo 1 íntegro**: 6 secciones, 5 tablas, PRISMA y 75 citas. Compila con `pdflatex`, `bibtex` y dos `pdflatex` más, y da 21 págs. sin errores ni referencias indefinidas;
  - `CAMBIOS.md`;
  - `refs.bib`, que pasa de 44 a 100 entradas: todo `referencias.bib` del protocolo, más `kitchenham2007guidelines`;
  - `datos/`, con los insumos trasladados desde `sombra digital/`: `Busquedas/`, la hoja de extracción, el protocolo de la revisión, las guías de cribado y de pasos, y el material del segundo revisor, más un `LEEME`.
- **`145b0f9`:** los CSV derivados de `Busquedas/` no se versionan, igual que antes en el repo principal.

En el repo principal salen del índice `sombra digital/Busquedas/` (52 archivos), `Hoja_extraccion_revision_OE1.xlsx` y `Mensaje_segundo_revisor.md`, que ahora viven en el submódulo. Se quitaron sus reglas de `.gitignore`. Se actualizaron `entidades/slr-articulo-oe1.md` (nuevo rol y archivos), `tesis/bitacora.md`, `tesis/marco-comparativo.md` (ruta), `index.md` y `CLAUDE.md`.

Los commits del submódulo **no se han subido** al fork. Hay que subirlos antes que el repo principal, porque el puntero apunta a `145b0f9`.

## [2026-12-04] lint | Depuración de M4_Ciencia de Datos

Sin duplicados grandes ni copias en el resto del vault. A pedido del usuario pasaron a `reciclaje/` dos duplicados exactos (MD5): `household_power_consumption(1)/`, que solo tenía una copia de `tarifas_mensuales.csv`, y `proceso 7a.rmp`, idéntico a `proceso 6a.rmp`. Se conservan los tres archivos de Household Power, porque son versiones distintas del dataset (columnas y número de filas diferentes). Actualizadas [[modulos/m4-ciencia-datos]] y [[entidades/practicas-rapidminer-consumo-electrico]].

## [2026-12-04] lint | Depuración de M5_Redes Complejas

A pedido del usuario pasaron a `reciclaje/` 27 elementos (47,4 GB):
- los 4 zip que repetían su carpeta;
- el `.venv` de `Deteccion de Anomalias/`;
- la copia suelta de `proyecto-Unidad1.pdf`;
- 21 capturas de IoT-23 que no usa ningún código ni informe. Quedan la 34-1 y la 1-1.

Se detectó que el repo anidado `Deteccion de Anomalias/` tiene 6 archivos versionados que faltan en disco desde antes de junio; se pueden recuperar con `git restore`. Actualizadas [[modulos/m5-redes-complejas]] y [[entidades/practica-deteccion-anomalias-botnets-m5]].

## [2026-12-04] lint | Depuración de M6_Diseno electronico y sistemas embebidos

A pedido del usuario pasaron a `reciclaje/` 20 elementos (170 MB):
- el `build/` del Tema 1;
- 13 carpetas `History/` de Altium;
- los PDF de la raíz que repetían los de `practica_3/` y `practica_4/`;
- `Practicas/ejemplos_respaldo_2026-09-20/`.

Las otras carpetas `build/` son *junctions* a `C:\b\…`, fuera del vault (1,2 GB con compilaciones viejas). Se dejaron porque Wokwi las necesita. Actualizadas [[modulos/m6-diseno-electronico-sistemas-embebidos]] y [[entidades/practica-4-simulacion-spice-altium]].

## [2026-12-04] lint | Depuración de M7_Modelado e identificacion

A pedido del usuario pasaron a `reciclaje/` 7 elementos (25,3 MB):
- el Ljung repetido (`!Ljung_…`);
- tres zip cuyas carpetas ya tienen todo (los `matlab.zip` de los Assignments 1 y 2, y `valve_id_matlab.zip`);
- dos copias sueltas del informe de la Práctica 1;
- un candado viejo de Word.

`proyecto_final/` no se tocó, porque la sustentación es el 10-dic. Actualizada [[modulos/m7-modelado-identificacion]].

## [2026-12-04] ingest | Interfaz web de SynchroCity: requisitos y maqueta

El usuario preguntó dónde estaba la maqueta `SynchroCity_maqueta_interfaz.html`; tenía abierta una copia idéntica (MD5) en Descargas. A pedido suyo, la maqueta y `SynchroCity_requisitos_interfaz.md` pasaron con `git mv` de `sombra digital/Final/MCIE_corregido/` a `sombra digital/Desarrollo y produccion/Interfaz_web/`. Página nueva: [[tesis/interfaz-web]], con las 5 pantallas y sus requisitos, los RF/RD/RN, los principios, el plan E2–E3, las preguntas abiertas y la relación con el dashboard de mayo, el prototipo OPC UA, `synchrocity-lab` y Digital_Shadows. Se señaló que el borrador supone 5 nodos, superado por la decisión del 3-dic. Actualizados [[index]] y [[tesis/bitacora]].

## [2026-12-04] sintesis | Formulación QUBO general (N intersecciones) y sección cuántica del Word de gemelos-digitales
Se añadió a `Gemelo Digital/gemelos-digitales_contenido.docx` la sección 8 «Computación cuántica aplicada al control semafórico». Incluye la clasificación de los 53 scripts de `cuantica/`, la distinción entre criptografía poscuántica y computación cuántica, la formulación QUBO/Ising/QAOA para una red general de N intersecciones con Kᵢ planes, el tamaño y la dificultad del problema, los resultados del juguete de 8 intersecciones y la lectura crítica. No se movió ni se integró código. La formulación general se resumió en [QUBO semafórico](sintesis/qubo-semaforico-qaoa.md), y se actualizaron [proyecto-cuantica](entidades/proyecto-cuantica.md) e `index.md`.

## [2026-12-04] sintesis | QUBO semafórico general: constructor (paso 54) y experimento de frustración y escalado (paso 55)
Se hicieron los puntos 1 y 2 del orden anotado en «Pendiente». La biblioteca `cuantica/elementos/qubo_red.py` construye el QUBO de una red cualquiera y lo resuelve con fuerza bruta, corte mínimo, ILP, búsqueda local, recocido y QAOA. El paso 54 la verifica: reproduce el paso 7, el QAOA propio coincide con PennyLane, el corte mínimo es exacto sin frustración, la penalización one-hot funciona y el ILP resuelve 400 intersecciones en 0,9 s. El paso 55 compara redes con y sin frustración de N = 6 a 20: QAOA supera al azar hasta unas 5000 veces, pero pierde contra el recocido y cae más rápido con N; la frustración no volvió difíciles las redes. Conclusión: para redes semafóricas bastan los métodos clásicos sobre el mismo QUBO. Ver [QUBO semafórico](sintesis/qubo-semaforico-qaoa.md).

## [2026-12-04] sintesis | QUBO semafórico: optimizadores de QAOA (paso 56), topología real de Cuenca (paso 57) y página del repositorio gemelos-digitales
Se hicieron los puntos 3, 4 y 5 del pendiente de [QUBO semafórico](sintesis/qubo-semaforico-qaoa.md).
- **Paso 56:** el estancamiento de QAOA en el paso 7 se debía a no normalizar el costo. INTERP es el mejor optimizador: P(óptimo) 0,59 a p = 6 con unas 20 veces menos evaluaciones.
- **Paso 57:** QUBO sobre la red SUMO de OSM (375 semáforos y 777 corredores), con costos provisionales de Webster según la jerarquía vial. La red sale frustrada sola. El ILP da el óptimo en 0,4 s, con un 5,2 % menos costo que sin coordinar, y un 12,4 % menos en la subred de 16 semáforos de Miguel Vélez, donde QAOA con p = 3 acierta el 1,8 % de los disparos y el recocido el 26 % de las corridas.
- **Página nueva:** [repositorio-gemelos-digitales](entidades/repositorio-gemelos-digitales.md). Se corrigió la ruta del Word, que ahora está en `Gemelo Digital/gemelos-digitales/`.
- **Biblioteca `qubo_red.py`:** acepta aristas de tipo `matriz`.

## [2026-12-04] sintesis | Sección 8 del Word de gemelos-digitales actualizada con los pasos 54 a 57
Se regeneró `Gemelo Digital/gemelos-digitales/gemelos-digitales_contenido.docx`, ahora de 14 páginas y con la tabla de contenido actualizada en Word.
- **8.3 y 8.4:** la formulación aparece como implementada y verificada; Cuenca (375 semáforos) es inalcanzable para QAOA pero se resuelve con programación entera en 0,4 s; la frustración surge sola con la geometría real.
- **8.5:** recoge los cinco experimentos (pasos 7, 54, 55, 56 y 57).
- **8.6:** corrige la afirmación de que «QAOA no mejora al subir p» y propone el QUBO resuelto con métodos clásicos como nivel supervisor.
- **Secciones 9 y 10:** también se ajustaron. Se comprobó el resultado visualmente convirtiéndolo a PDF con Word.

El generador (`doc_gemelos.js`) vive fuera del vault, en el scratchpad de la sesión.
Ese mismo día el generador se guardó en el repositorio, en `Gemelo Digital/gemelos-digitales/docs/generar_contenido_docx.js`, con el uso en su cabecera. Se comprobó que regenera el Word desde esa ubicación. Queda sin commitear en ese repositorio.

## [2026-12-04] sintesis | Anexo de computación cuántica en el programa de gemelos digitales
Se agregó `Gemelo Digital/programa/Anexo_Computacion_cuantica.md` (fuera del temario de Escuela Global) con la formulación QUBO para N intersecciones, un ejemplo ejecutado de 8 qubits y los resultados de los pasos 55 a 57. Se añadió al índice del `README.md` del programa y se regeneró `Programa_Gemelos_Digitales.docx` (150 págs., anexo al final). Página actualizada: [[entidades/programa-gemelos-digitales-escuela-global]].

## [2026-12-04] ingest | Proyecto final M7: diapositivas cortas para la sustentación
A pedido del usuario, la presentación de 17 láminas se resumió a 13 en lenguaje sencillo (`proyecto_final/diapositivas/Diapositivas_Kalman_Motor_Sustentacion.tex`/`.pdf`): problema, equipo, modelo, carga como estado, predecir y corregir (R, Q, K∞), tiempo real, prueba de 60 s, velocidad, consistencia (NIS), extensiones, conclusiones y preguntas. Guion de 15 min en `Guion_Sustentacion_13.md`. La versión larga, la entregada en ENOVA, queda como respaldo. Ver [[../modulos/m7-modelado-identificacion]].

## [2026-12-04] ingest | Proyecto final M7: diapositivas cortas en PowerPoint con notas
Versión en PowerPoint de las 13 láminas de la sustentación (`proyecto_final/diapositivas/Diapositivas_Kalman_Motor_Sustentacion.pptx`), con notas del orador en lenguaje sencillo por lámina (tiempo + qué decir; la última trae preguntas probables con respuesta corta). Verificada abriéndola en PowerPoint (13 láminas, notas presentes). El `.pptx` no se versiona.

## [2026-12-05] lint | Convención de carpetas de gemelo digital
Acordado con el usuario: `Gemelo Digital/` para gemelos digitales en general (curso de Escuela Global y `programa/`) y `Gemelo Digital/gemelos-digitales-tesis/` para el gemelo digital de la etapa anterior de la tesis (repositorio `chino111160/gemelos-digitales`, con protocolos de referencia, cronograma, dashboard de mayo y borrador de junio). `curso.pdf`, `curso0.pdf` y `programa/` se devolvieron a `Gemelo Digital/`. Rutas actualizadas en `CLAUDE.md`, [[entidades/repositorio-gemelos-digitales]], [[tesis/cronograma]], [[tesis/bitacora]], [[tesis/interfaz-web]], [[entidades/proyecto-cuantica]] y [[sintesis/qubo-semaforico-qaoa]]; `.gitignore` ignora la carpeta nueva.

## [2026-12-05] lint | Inventario del repositorio de la tesis movido
`gemelos-digitales_contenido.docx` pasó de `Gemelo Digital/` a `Gemelo Digital/gemelos-digitales-tesis/`, según la convención de carpetas del mismo día. Rutas actualizadas en `CLAUDE.md`, [[entidades/repositorio-gemelos-digitales]], [[entidades/proyecto-cuantica]] y [[sintesis/qubo-semaforico-qaoa]].

## [2026-12-05] sintesis | Adelanto del gemelo digital complementario de SynchroCity (IoT y cuántica)
A partir del protocolo vigente con Kitchenham (45 págs.) y de lo ya hecho (M8, L10, `sombra_mcp`, pasos 54 a 57 de `cuantica/`), se redactó `Gemelo Digital/gemelos-digitales-tesis/docs/Adelanto_GD_complemento_SynchroCity.md`. El gemelo cierra el lazo que la Fig. 4 del protocolo deja como «futuro GD» sin cambiar el alcance de la tesis. Página nueva: [[sintesis/gemelo-digital-complemento-synchrocity]].

## [2026-12-05] sintesis | Gemelo complementario: contrato de datos y supervisor QUBO (tareas 1 y 2)
En `Gemelo Digital/gemelos-digitales-tesis/fase7_gemelo/`:
- contrato v0.1 (tópicos y 6 esquemas, validador propio);
- `topologia.py` (subred de Miguel Vélez y ciudad, en orden fijo);
- `costos.py` (importa `qubo_red.py`);
- `supervisor.py` (MQTT; degradación por Bad o TTL, histéresis del 2 %);
- `sombra_simulada.py` y `prueba_punta_a_punta.py`.

Resultados: 25 de 25 pruebas OK; reproduce el paso 57 en la subred (67,0 → 58,7). Broker propio `gd_mqtt` en el puerto 1885.

Hallazgo: la cifra del paso 57 para la ciudad completa dependía de `PYTHONHASHSEED`. Con orden fijo da 3007,9 → 2858,2 (−5,0 %); el script 57 sigue sin corregir. Páginas: [[sintesis/gemelo-digital-complemento-synchrocity]], [[sintesis/qubo-semaforico-qaoa]], [[entidades/repositorio-gemelos-digitales]].

## [2026-12-05] lint | Repositorio gemelos-digitales-tesis creado en GitHub
El remoto `chino111160/gemelos-digitales` ya no existía, así que no se pudo renombrar. Se creó `chino111160/gemelos-digitales-tesis` (privado, vacío) y se apuntó a él el remoto de `Gemelo Digital/gemelos-digitales-tesis/`.

Revisión del historial (15 commits): sin cédula, teléfono ni firmas. Contiene el nombre del autor en `reporte_gemelo_digital.pdf`, una `SECRET_KEY` de Flask de demostración y la imagen de ejemplo de Ultralytics. Los PDF de protocolos están sin versionar. Push pendiente de aprobación.

Aparte: el usuario decidió dejar público `chino111160/synchrocity`, que expone su cédula y su teléfono en `sombra_digital.tex`, `sd_tmp.tex` y dos PDF; se le advirtió.

## [2026-12-05] sintesis | Gemelo complementario: QUBO desde SUMO y banco HIL (tareas 3 y 4)
En `Gemelo Digital/gemelos-digitales-tesis/fase7_gemelo/` (commit 9a66f74, sin push):
- **Tarea 3** (`sumo_costos/`): el QUBO se identifica desde SUMO en la subred de Miguel Vélez. El diagnóstico de ruido obligó a bajar de 1200 a 600 veh/h (confiabilidad de −0,16 a 0,83). R² de validación cruzada 0,78; los costos de Webster provisionales dan ρ = −0,03 con SUMO. Con 10 demandas no vistas, el óptimo identificado mejora un 3,2 % (p = 0,027), sin diferencia con el mejor plan aislado (p = 0,63).
- **Tarea 4** (`banco_hil/`): controlador emulado con Modbus TCP, guardia de borde con las protecciones de §3.3, bitácora HMAC, SUMO de planta por TraCI y sketch del Controllino sin probar en placa. 33 de 33 pruebas OK. Hallazgo: la guardia exige un sondeo de 1 s de controlador como máximo, para no perderse el todo rojo.

Páginas: [[sintesis/gemelo-digital-complemento-synchrocity]], [[sintesis/qubo-semaforico-qaoa]], [[entidades/repositorio-gemelos-digitales]], [[entidades/taller-6-plc-fisicos]].

## [2026-12-05] sintesis | Gemelo complementario: nodo LoRaWAN y MCP de recomendación (tareas 5 y 6)
En `Gemelo Digital/gemelos-digitales-tesis/fase7_gemelo/` (commit e92a977, sin push):
- **Tarea 5** (`lora/`):
  - tramas de 9 B (conteo) y 7 B (aire) en DR0 de US915, con 370,7 ms en SF10;
  - codec de ChirpStack, igual al de Python;
  - puente ChirpStack v4 hacia `cuenca/iot/<nodo>/conteo`, con pérdidas por FCnt;
  - nodo simulado;
  - firmware RadioLib de conteo, que compila sin haberse probado en placa.
- **Tarea 6** (`mcp_gemelo/`): MCP de solo lectura con 6 herramientas. El supervisor publica la explicación de cada plan: con los flujos de referencia, 11 de 16 planes en Miguel Vélez y 147 de 375 en la ciudad se deben a la coordinación.
- **Pruebas:** 22 de 22, más las de las tareas 1 a 4.
- **Corrección:** `jsonschema` no cargaba por una rueda de `rpds-py` para Python 3.12 en el venv de 3.14, no por el Control de aplicaciones.

Páginas: [[sintesis/gemelo-digital-complemento-synchrocity]], [[entidades/repositorio-gemelos-digitales]], [[entidades/laboratorio-l10-lora]], [[sintesis/mhs-mcp-e-iot-iiot]].

## [2026-12-06] ingest | Tarea 7 del adelanto: QUBO robusto con σ

Se implementó el criterio de costo esperado y robusto (E[t] + λ·DE[t] por término) en `fase7_gemelo/robusto.py`, integrado al supervisor con `--robusto`. El experimento fuera de muestra (subred de 16 y ciudad de 375) da mejoras de hasta 0,25 % con λ = 0, λ > 0 baja la cola pero sube la media y el voto es peor. 11 pruebas OK. Páginas: [[sintesis/gemelo-digital-complemento-synchrocity]], [[sintesis/qubo-semaforico-qaoa]], [[entidades/repositorio-gemelos-digitales]].

## [2026-12-06] ingest | Tarea 8 del adelanto: puente OPC UA → MQTT

Se añadió la tarea 8 al adelanto y se implementó `fase7_gemelo/puente_opcua/`: lee la sombra de M8 por OPC UA (solo lectura) y publica el contrato de flujos. 16 pruebas OK con el servidor real, incluida la caída de cámara y la caída del servidor. Límite: un flujo por intersección no ve desvíos entre ejes. Smart App Control bloqueó el venv de 3.14; se creó `.venv312`. Páginas: [[sintesis/gemelo-digital-complemento-synchrocity]], [[sintesis/m8-aplicada-a-synchrocity-opcua]], [[entidades/repositorio-gemelos-digitales]].

## [2026-12-06] ingest | Tarea 9 del adelanto: calibración de la histéresis del supervisor

El adelanto no tenía tarea 9; se añadió una: medir el `--histeresis` (2 % por defecto) del supervisor. `fase7_gemelo/experimento_histeresis.py` simula un día de 96 ciclos con ruido de fusión y lo compara con un oráculo. Subred: 2 % es razonable (cambios 3 a 5 veces menores, casi sin vaivenes, ≤ 0,34 % de costo extra). Ciudad de 375 semáforos: 2 % cuesta 0,64 % y 0,5–1 % basta. Límite: el costo real de un cambio de plan no está medido y el modelo de costos es provisional. 10 pruebas OK; supervisor sin cambios.

## [2026-12-06] ingest | Tarea 10 del adelanto: costo de cambiar de plan en SUMO

El adelanto no tenía tarea 10; se añadió una: medir en SUMO la penalidad por cambio de plan que dejó abierta la tarea 9. `wsl_runner.py` conmuta de programa en plena simulación con WAUT; 340 corridas pareadas en la subred sin calibrar. Resultado: un cambio de plan cuesta ≤ 0,017 veh·h por semáforo (IC 95 %), indistinguible de cero; es una cota inferior porque SUMO no modela la transición de un controlador real. Con eso la histéresis se justifica por razones operativas y no por pérdida de tiempo. 11 pruebas OK; supervisor sin cambios.

## [2026-12-06] ingest | Tarea 11 del adelanto: el supervisor en lazo con SUMO

El adelanto no tenía tarea 11; se añadió una: comprobar en SUMO si el supervisor baja el costo sobre una demanda que cambia en el día. `lazo_sumo.py` arma un día de 7200 s con nivel y marea, mide flujos por ventana con plan fijo, decide con la regla del supervisor (Webster y histéresis) y corre la agenda de planes con WAUT; 20 semillas pareadas. Resultado: no baja el costo frente al plan fijo medio y queda 4,9 % peor que el mejor plan fijo, ni siquiera con información adelantada; el límite es el modelo de Webster, que no predice SUMO. Falta un costo calibrado (OE4). 16 pruebas OK; supervisor sin cambios.

## [2026-12-06] ingest | Tarea 12 del adelanto: ¿falla la información o falla el modelo?

El adelanto no tenía tarea 12; se añadió una para comprobar la inferencia de la tarea 11. `lazo_heuristica.py` repite el lazo con SUMO con una regla sin modelo de costos (60 % del verde al eje con más flujo) y su contraria como control, sobre los mismos 20 días. La regla gana 4,5 % al plan de Webster con el mismo flujo medio y el control pierde 11 %: falla el modelo, no la información. La parte dinámica casi no aporta con un ciclo de retraso. La regla es la línea base que un costo calibrado debe superar. 11 pruebas OK; supervisor sin cambios.

## [2026-12-06] ingest | Tarea 13 del adelanto: ¿dónde falla Webster? calibrar la coordinación contra SUMO

El adelanto no tenía tarea 13; se añadió una para localizar el componente culpable de la tarea 12. `lazo_calibrar.py` pone un parámetro al peso de la coordinación (λ) y otro a las capacidades (κ) del QUBO, los calibra en SUMO con 10 días y los valida con otros 10. El culpable es la coordinación: λ = 0,25 baja el costo −4,6 % frente al modelo original y alcanza a la regla del eje dominante sin superarla; κ casi no importa. Falta un modelo de coordinación cierto en SUMO (desfases reales, OE4). 12 pruebas OK; supervisor sin cambios.

## [2026-12-06] ingest | Tarea 14 del adelanto: sensibilidad a la marea de demanda

El adelanto no tenía tarea 14; se añadió una para comprobar que las tareas 11 a 13 no dependieran de la marea inventada. `lazo_marea.py` repite el lazo con SUMO con marea de amplitud 0, 0,3, 0,6 y 0,9. Webster original pierde 3 a 5 % contra la regla del eje dominante en las cuatro, el QUBO calibrado la iguala y la regla dinámica con retraso no mejora a la estática; el eje dominante cambia casi igual sin marea, así que el cambio viene del ruido de conteo. El límite pasa a ser el modelo de demanda. 12 pruebas OK; supervisor sin cambios.

## [2026-12-06] ingest | Tarea 15 del adelanto: desfases de onda verde en la red de SUMO

El adelanto no tenía tarea 15; se añadió una: la red de SUMO tenía los 16 semáforos con desfase 0 (sin onda verde posible). `lazo_ondas.py` calcula desfases que alinean los 38 corredores con tiempo de recorrido d/v y mide el costo en SUMO. Con v = 6 m/s (calibrada en 10 días, validada en otros 10) bajan el costo −4 a −8 % en todos los planes; con 10 y 14 m/s lo empeoran. Con ellos el Webster original gana más (−7,6 %) y alcanza a la regla del eje dominante sin superarla. El OE4 debe incluir los desfases en el costo de coordinación. 11 pruebas OK; supervisor sin cambios.

## [2026-12-06] ingest | Tarea 16 del adelanto: desfases con tiempos de recorrido medidos

El adelanto no tenía tarea 16; se añadió una para quitar la velocidad supuesta de la tarea 15. `lazo_tiempos.py` mide en SUMO el tiempo de recorrido por arista, calcula el camino más rápido de cada corredor y ajusta los desfases. La velocidad efectiva medida (5,2 a 5,5 m/s) coincide con la hallada barriendo (6) y los desfases rinden igual (−0,31 a −0,55 veh·h/h frente a desfases en 0); volver a medir y reajustar no mejora. La coordinación sigue sin superar a la regla del eje dominante. 13 pruebas OK; supervisor sin cambios.

## [2026-12-06] ingest | Tarea 17 del adelanto: supervisor dinámico con ondas verdes

El adelanto no tenía tarea 17; se añadió una para juntar el lazo dinámico (tareas 11 a 14) con los desfases de onda verde (15 y 16). `lazo_ondas_dinamico.py` corre el día de 7200 s en las semillas 11 a 20 con y sin desfases. Todas las variantes bajan de costo con ondas, pero el QUBO dinámico sigue sin superar a la regla estática del eje dominante. Actualizados la síntesis, la entidad del repositorio, el README y el adelanto.

## [2026-12-06] ingest | Tarea 18 del adelanto: recalibrar la coordinación con ondas verdes

El adelanto no tenía tarea 18; se añadió una para repetir la rejilla de λ y κ de la tarea 13 con los desfases de la tarea 16. `lazo_calibrar_ondas.py` halló que el mejor λ baja a 0 y que con λ = 0 el QUBO coincide con la regla del eje dominante: el término de coordinación no ayuda ni con onda verde posible. Actualizados la síntesis, la entidad, el README y el adelanto.

## [2026-12-06] ingest | Tarea 19 del adelanto: techo de un plan fijo

El adelanto no tenía tarea 19; se añadió una para medir el margen sobre la regla del eje dominante. `lazo_techo.py` busca el plan por descenso por coordenadas con SUMO como oráculo, en la red con ondas verdes: solo −0,7 % en semillas no vistas (p 0,065). Casi no hay margen en elegir mejor el plan fijo. Actualizados la síntesis, la entidad, el README y el adelanto.

## [2026-12-06] ingest | Tarea 20 del adelanto: techo de los desfases

El adelanto no tenía tarea 20; se añadió una para medir el margen en los desfases, ya que en los planes casi no lo hay (tarea 19). `lazo_techo_desfases.py` busca los desfases por descenso por coordenadas con SUMO como oráculo: −3,8 % frente a los medidos (p 0,002) en semillas no vistas. El margen está en los desfases, no en los planes. Actualizados la síntesis, la entidad, el README y el adelanto.

## [2026-12-06] ingest | Tarea 21 del adelanto: ¿sobreajuste de los desfases?

El adelanto no tenía tarea 21; se añadió una para comprobar la generalización de los desfases de la tarea 20. `lazo_generaliza_desfases.py` los prueba en semillas 21 a 30 y mareas 0 a 0,9: −6,3 a −6,9 % frente a los medidos, sin señal de sobreajuste. Actualizados la síntesis, la entidad, el README y el adelanto.

## [2026-12-06] ingest | Tarea 22 del adelanto: modelo de ondas de dos parámetros

El adelanto no tenía tarea 22; se añadió una para ver si un modelo barato recupera el margen de los desfases (tareas 20 y 21). `lazo_modelo_ondas.py` añade un retraso común y un exponente de peso al modelo de coseno: cierra solo el 17 a 33 % de la brecha y sin significación; la superficie del costo en el retraso es rugosa. Actualizados la síntesis, la entidad, el README y el adelanto.

## [2026-12-06] ingest | Tarea 23 del adelanto: presupuesto de la búsqueda de desfases

El adelanto no tenía tarea 23; se añadió una para medir cuánta simulación necesita la búsqueda de desfases de la tarea 20. `lazo_presupuesto.py` la repite con 2, 5 y 10 semillas y hasta 3 barridos: con 2 semillas y un barrido (64 corridas) ya se logra −3,8 a −3,9 % y más presupuesto no mejora de forma consistente. Actualizados la síntesis, la entidad, el README y el adelanto.

## [2026-12-06] ingest | Tarea 24 del adelanto: búsqueda alterna de planes y desfases

El adelanto no tenía tarea 24; se añadió una para ver si los planes ganan margen con los desfases ya afinados. `lazo_alternar.py` busca de nuevo los planes con SUMO y reajusta los desfases: cambia 1 de 16 semáforos y no hay mejora significativa en días no vistos. Todo el margen está en los desfases. Actualizados la síntesis, la entidad, el README y el adelanto.

## [2026-12-06] ingest | Tarea 25 del adelanto: supervisor dinámico con los desfases afinados

El adelanto no tenía tarea 25; se añadió una para repetir el lazo dinámico de la tarea 17 con los desfases de la tarea 20. `lazo_dinamico_techo.py`: el beneficio de los desfases (−0,20 a −0,39 veh·h/h) se conserva en las 9 variantes, pero ser dinámico no gana a la regla estática. Actualizados la síntesis, la entidad, el README y el adelanto.

## [2026-12-06] ingest | Tarea 26 del adelanto: desfases con otro nivel de demanda

El adelanto no tenía tarea 26; se añadió una para probar los desfases de la tarea 20 con 900 y 400 veh/h. `lazo_nivel.py` (con demanda base nueva, semillas 31 a 50): los desfases trasladados conservan −4,7 a −4,9 % frente a los medidos y rebuscarlos con presupuesto mínimo no los mejora. Actualizados la síntesis, la entidad, el README y el adelanto.

## [2026-12-06] ingest | Tarea 27 del adelanto: longitud del ciclo

El adelanto no tenía tarea 27; se añadió una para ver si el ciclo de 90 s supuesto era buena elección. `lazo_ciclo.py` reescala las fases de verde a 60 y 120 s: los desfases buscados bajan el costo con los tres ciclos (−5,7 a −10,8 %) y el de 60 s cuesta 6 % menos que el de 90 s en esta red. Un primer reescalado erróneo se detectó con el control a 90 s y se corrigió. Actualizados la síntesis, la entidad, el README y el adelanto.

## [2026-12-06] ingest | Tarea 28 del adelanto: ciclo óptimo según la demanda

El adelanto no tenía tarea 28; se añadió una para ver si el ciclo de la tarea 27 depende de la carga. `lazo_ciclo_nivel.py` (ciclos de 45 a 120 s, 400 y 900 veh/h): el mejor ciclo crece con la demanda (45 y 60 s) pero queda por debajo de 90 s en todos los niveles. Actualizados la síntesis, la entidad, el README y el adelanto.

## [2026-12-06] ingest | Tarea 29 del adelanto: la escalera completa

El adelanto no tenía tarea 29; se añadió una para juntar los ingredientes de las tareas 11 a 28 en una comparación acumulada. `lazo_escalera.py` (400, 600 y 900 veh/h): desde plan 0, ciclo de 90 s y desfases en 0 se baja −17 a −19 %; el plan de la regla no aporta nada, el ciclo es el peldaño mayor y los desfases suman otro tanto. Actualizados la síntesis, la entidad, el README y el adelanto.

## [2026-12-06] ingest | Tarea 30 del adelanto: autoajuste a ciegas

El adelanto no tenía tarea 30; se añadió una para quitar el sesgo de selección de la tarea 29. `lazo_autoajuste.py` elige el ciclo y afina los desfases con 3 semillas, sin mirar la validación, en dos niveles nuevos (500 y 750 veh/h): elige el ciclo que la validación habría elegido (45 s) y baja −19 a −20 %. El óptimo está en el borde de la rejilla. Actualizados la síntesis, la entidad, el README y el adelanto.

## [2026-12-06] ingest | Tarea 31 del adelanto: ciclos más cortos y verde mínimo

El adelanto no tenía tarea 31; se añadió una para atender el límite de la tarea 30 (óptimo en el borde de la rejilla). `lazo_ciclo_corto.py` amplía los ciclos a 25-90 s y calcula el verde mínimo de cada uno: sin restricción la curva se aplana por debajo de 45 s; con un verde mínimo de 15 s (supuesto) solo son factibles 60 y 90 s, se elige 60 s y la mejora es −15 %. Actualizados la síntesis, la entidad, el README y el adelanto.

## [2026-12-06] ingest | Tarea 32 del adelanto: autoajuste empaquetado

El adelanto no tenía tarea 32; se añadió para empaquetar el procedimiento de las tareas 29 a 31. `autoajuste.py` (Python puro) hace la búsqueda de desfases y la elección de ciclo con verde mínimo; `sumo_costos/autoajuste_sumo.py` lo conecta a SUMO y escribe `datos/programa_coordinacion.json` como recomendación (`escribe_al_controlador: false`). 19 pruebas sintéticas y 22 con SUMO: a 500 veh/h reproduce los costos de la tarea 30, descarta 45 s (12,7 s de verde mínimo) y elige 60 s con 132 evaluaciones. Límites: los de las tareas 29 a 31; sin probar contra un controlador real.

## [2026-12-06] ingest | Tarea 33 del adelanto: vigencia de la recomendación

El adelanto no tenía tarea 33; se añadió para probar cuánto dura la recomendación de la tarea 32 si cambia la demanda. `lazo_vigencia.py` afina los desfases a 500 veh/h y los aplica sin reafinar a 400-900 veh/h: conserva −13 a −16 % frente a la línea base; reafinar solo gana de forma significativa a 600 veh/h (+2,2 %). 17 pruebas OK. Límites: un solo programa de partida, ciclo fijo de 60 s, solo cambia el nivel de demanda, red sin calibrar.

## [2026-12-06] ingest | Tarea 34 del adelanto: cambio del patrón direccional

El adelanto no tenía tarea 34; se añadió para atender el límite de la tarea 33. `lazo_marea.py` afina los desfases con marea 0,6 y los aplica sin reafinar a mareas 0-0,9 (500 veh/h): conserva −15,6 a −16,0 %; reafinar con 3 semillas no ayuda y a marea 0 y 0,3 es peor (sobreajuste). 17 pruebas OK. Límites: un solo programa y nivel, marea sintética, plan fijo, red sin calibrar.

## [2026-12-06] ingest | Tarea 35 del adelanto: validación de extremo a extremo (cierre)

El adelanto no tenía tarea 35; se añadió como cierre de la serie. `validar_programa.py` lee `programa_coordinacion.json` (tarea 32) y lo aplica a 10 días nuevos (semillas 11-20): −15,8 % frente a la línea base (p < 0,001), gana en las 10 semillas; la regla sola no aporta (−0,1 %). 8 pruebas OK. Límites: los de la serie; sin probar contra un controlador real.

## [2026-12-09] sintesis | Presentación corta del proyecto M7: rediseño de las láminas 10, 11 y final

A pedido del usuario se quitó la lámina de puntos adicionales (E1, E2, E4, E7) de la versión corta de 13 láminas y las conclusiones se ampliaron a dos: «10. Lo que se logró» (cuatro tarjetas: modelo 83.8 %, tiempo real, carga −0,165/−0,233, velocidad que no mejora) y «11. Limitaciones y qué sigue», con una lámina final nueva que repite el hilo del trabajo. Se regeneraron PDF y PPTX (con notas) y se actualizó `Guion_Sustentacion_13.md` (unos 15 min). Las extensiones quedan solo en la versión larga y en el informe. Además se hizo un ensayo guiado lámina por lámina de la sustentación del 10-dic (10h30), con preguntas probables por lámina.

## [2026-12-11] ingest | Proyecto final M8: guía de la variante virtual y comparación
Se leyó `ii-pf-virtual-v1.pdf` (24 págs.) y se añadió a `entidades/guia-pf-m8-del-campo-al-erp.md` la tabla presencial/virtual y el estado del banco local. Mismo alcance y rúbrica; la virtual permite trabajar individualmente y sin banco físico, está dirigida a quienes cursan a distancia y reutiliza el montaje LoRaWAN del L10.

## [2026-12-11] ingest | Proyecto final M8: Fase 0 del entorno virtual
Banco virtual preparado (L13, L11, L10) y entorno de trabajo creado en `Proyecto_Final_M8/virtual/`. Siete contenedores, Node-RED con datos en la carpeta del proyecto, Odoo con la base `banco`. La pasarela OPC UA espera el PLC de bombeo (192.168.1.20), que es la Fase 1.

## [2026-12-11] ingest | Proyecto final M8: Fase 1, PLC de bombeo
Tablero 2 cableado por la interfaz del banco, programa del ESP32 PLC escrito, cargado y probado (diez registros, protección por sobrepresión con rearme). Aviso para la Fase 3: la antena del tablero 1 no está puesta.

## [2026-12-11] ingest | Proyecto final M8: Fase 2, OPC UA
Objeto `Bombeo` publicado y validado con UaExpert; capturas y estado de la pasarela en `Proyecto_Final_M8/virtual/evidencias/`.

## [2026-12-11] lint | Proyecto final de M7: sustentación realizada

El usuario confirmó que sustentó el 10-dic-2026. El proyecto queda cerrado en `estudio/pendientes.md`.

## [2026-12-11] ingest | Proyecto final M8: Fase 3, LoRaWAN
Tanque del tablero 1 hasta MQTT (autocorrector 7/7). Corregido el bloqueo de envíos en DR0 por una respuesta MAC pendiente. Evidencias `F3_*` en `Proyecto_Final_M8/virtual/evidencias/`.

## [2026-12-11] ingest | Proyecto final M8: Fase 4, Node-RED
Tablero único con los caminos OPC UA y LoRaWAN (autocorrector 7/7); probada la caída y recuperación de la pasarela OPC UA. Flujo exportado en `Proyecto_Final_M8/virtual/evidencias/`.

## [2026-12-11] ingest | Proyecto final M8: Fase 5, Odoo
Solicitudes de mantenimiento automáticas desde Node-RED con antirrepetición; ensayo en B-101 y TR-01 sin duplicados. Evidencias en `Proyecto_Final_M8/virtual/evidencias/`.

## [2026-12-11] ingest | Proyecto final M8: Fase 6, pruebas y borrador del informe
Prueba extremo a extremo, fallo de cable (OPC UA conserva `Good` con el PLC perdido) y tiempos de los dos caminos. Informe IEEE en borrador en `Proyecto_Final_M8/virtual/informe/`; pendientes predicciones, repositorio y validación.

## [2026-12-11] ingest | Proyecto final M8: repositorio y aceptación del docente
Repositorio privado `chino111160/m8-del-campo-al-erp` con la carpeta `virtual/` (sin claves). El docente acepta la variante virtual hecha en solitario.

## [2026-12-11] ingest | Proyecto final M8: preparación de la variante presencial
Carpeta aparte `Proyecto_Final_M8/presencial/` (programas, flujo, Odoo propio, scripts y hoja de banco), probada con equipos simulados. Hallado un fallo en el Explorador OPC UA del ot-lab con variables `UInt16` por pasarela Modbus. Detalle en [[entidades/guia-pf-m8-del-campo-al-erp]].

## [2026-12-11] lint | Proyecto final M8: propuesta del 28-nov a reciclaje
`Proyecto_Final_M8/propuesta/` pasó a `reciclaje/` (sustituida por la guía vigente); enlaces actualizados.

## [2026-12-11] sintesis | Esquema de la red del proyecto final M8 presencial
Se genera `presencial/ARQUITECTURA_red_presencial.pdf`: diagrama de la arquitectura (nodo TR-01 por radio, estación EB-01 por cable, Node-RED, dashboard y Odoo arriba), tabla de bloques con direcciones y ubicación de credenciales (sin valores) y recorrido del dato con analogías. Enlazado desde [guia-pf-m8-del-campo-al-erp](entidades/guia-pf-m8-del-campo-al-erp.md).

## [2026-12-11] sintesis | Simulación completa del proyecto final M8 presencial
Se crea `presencial/simulacion/` y se ejecuta el sistema de punta a punta con Controllino y nodo LoRa falsos sobre OPC UA, Node-RED, tablero y Odoo reales. Verificadas las reglas R1 y R2, el anti-repetición y el aviso «SIN DATOS». Detalle en [guia-pf-m8-del-campo-al-erp](entidades/guia-pf-m8-del-campo-al-erp.md).

## [2026-12-11] sintesis | Informe de la simulación del proyecto final M8 presencial
Se redacta `presencial/simulacion/INFORME_simulacion.pdf`, se detiene la simulación y se restaura el ot-lab; se borran de Odoo las 2 solicitudes de prueba. Corregido el orden de carga del acceso a Odoo en `arrancar.ps1`.

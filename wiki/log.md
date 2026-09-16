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

Hallazgo relevante: el ejemplo guía de identificación gráfica (válvula de control proporcional, `valveProp.txt`) ya está resuelto en el vault dos veces — `M7Modelado e identificacion/valve_id_matlab/` (con informe, presentación y resumen ejecutivo) y `valve_id_julia/` — quedan como próxima fuente candidata a ingerir. También aparece `choi2/choi3 simulaciones/` con mínimos cuadrados recursivos y estimación AR vía Yule-Walker, que corresponde a contenido de clases 02–04 aún no ingeridas.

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

---
tipo: modulo
tags: [indice]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-12-03
estado: activo
---

# Índice — Segundo cerebro Maestría IEEEC (Cohorte IV)

Catálogo de todo lo que existe en `wiki/`. Ver convenciones en [CLAUDE.md](../CLAUDE.md). Bitácora cronológica en [log.md](log.md).

## Módulos

- [M1 — Sistemas de Investigación](modulos/m1-sistemas-investigacion.md) — metodología científica, redacción, revisión sistemática (proceso estilo Kitchenham; PRISMA 2020 en la tesis). **Completo** (5 clases + evaluaciones + proyecto final).
- [M2 — Procesos Estocásticos](modulos/m2-procesos-estocasticos.md) — probabilidad, estadística, Bayes, proyectos de identificación vocal y spam. **Completo.**
- [M3 — Matemáticas Avanzadas](modulos/m3-matematicas-avanzadas.md) — optimización, PL/simplex, PLEM, no lineal/KKT, metaheurísticas. **Completo.**
- [M4 — Ciencia de Datos](modulos/m4-ciencia-datos.md) — CRISP-DM, preprocesamiento, árboles/KNN/regresión/clustering, evaluación, Altair AI Studio. **Completo** (17 lecturas + procesos/respuestas RapidMiner entregados).
- [M5 — Redes Complejas](modulos/m5-redes-complejas.md) — BFS/DFS, Dijkstra/Floyd-Warshall, flujo máximo, Louvain, K-means, percolación; proyecto SynchroCity (tesis) y red IEEE 24-bus. **Completo.**
- [M6 — Diseño Electrónico y Sistemas Embebidos](modulos/m6-diseno-electronico-sistemas-embebidos.md) — Altium, PCB, esquemáticos jerárquicos, sistemas embebidos ESP32. **Completo** (sílabo, Capítulo 1, serie de 8 ejemplos, práctica 1).
- [M7 — Modelado e Identificación](modulos/m7-modelado-identificacion.md) — sistemas LTI, modelado paramétrico, espacio de estados, filtro de Kalman, observadores, validación de modelos. **Completo: las 7 clases + todos los proyectos aplicados del vault ingeridos.**
- [M8 — Informática Industrial](modulos/m8-informatica-industrial.md) — redes industriales, Industria 4.0, pirámide CIM/Purdue, control vs. datos, laboratorio OT en Docker. **Completo** (Clase 1, Clase 2, registro de instalación OT-Lab, Talleres 1 y 5 Docker); la Sesión 16 (cierre) trae el enunciado del proyecto final integrador (2026-11-28).

## Tesis — SynchroCity (sombra digital de tráfico, Cuenca)

- [Protocolo](tesis/protocolo.md) — título, pregunta de investigación, objetivos OE1-OE5, metodología en 5 fases, recursos, riesgos. **Completo** (fuente: "Denuncia del Tema de Tesis" firmada 13-jul-2026).
- [Estado del arte](tesis/estado-del-arte.md) — 3 ejes de la revisión PRISMA, tabla comparativa vs. 7 trabajos previos, papers del propio grupo (metadatos verificados) y advertencia de integridad bibliográfica. **Completo** (reescrito 2026-09-18).
- [Marco comparativo (Act. 2.1)](tesis/marco-comparativo.md) — decisiones de diseño para OE2-OE5 a partir de los 52 estudios incluidos y lista de 12 antecedentes clave (2026-10-27, borrador)
- [Cronograma](tesis/cronograma.md) — 3 etapas (nov 2026 – dic 2027), ruta crítica, riesgos y mitigaciones. **Completo.**
- [Agenda de la reunión con la DGM y la EMOV-EP](tesis/agenda-reunion-dgm-emov.md) — reunión de 75 min en 6 puntos (proyecto, intersecciones, control semafórico, datos, video y LOPDP, formalización); Anexo A con los 44 conteos de 2023 y su ubicación; guía interna con las preguntas por punto (semana del 7-dic, 2026-12-03)
- [Selección de la zona de estudio](tesis/zona-de-estudio.md) — las intersecciones de referencia no se fijan de antemano: se eligen donde haya conteos, semáforo, vecinas y video, y pueden ser más de dos. Candidatas: el corredor Miguel Vélez (5 seguidas, 3 contadas el mismo día), 12 de Abril y Remigio Crespo con Edwin Sacoto, y España con Benalcázar (2026-12-03)
- [Solicitud de datos a la Alcaldía (oficio N.º 2311)](tesis/solicitud-datos-alcaldia.md) — pedido de video (cámaras propias o municipales), plan semafórico, aforos históricos de 2023 a 2026 e incidentes para dos intersecciones piloto; compromisos de anonimización y confidencialidad; entregado el 23-nov-2026, sin respuesta (tesis, 2026-12-03)
- [Interfaz web: requisitos y maqueta](tesis/interfaz-web.md) — Act. 4.3: 32 requisitos funcionales con MoSCoW, interfaces de datos por MQTT y WebSocket, solo lectura hacia lo físico, y una maqueta HTML de 5 pantallas con datos inventados. Pensada para 5 nodos; falta ajustarla a la red ampliada (tesis, 2026-12-04)
- [Correcciones al protocolo](tesis/correcciones-protocolo.md) — rondas 1-3: 9 comentarios (3-jul), 18 de fondo + 40 de forma (22-jul), y v4 (18-sep) con verificación de la bibliografía, y ronda 4 (19-sep): correcciones aplicadas sobre MCIE (4). **Completo** (2026-09-18)
- [Material de difusión](tesis/material-difusion.md) — póster y presentación PPTX (guion en notas del orador); cifras del dashboard son ilustraciones. **Completo** (2026-09-18)
- [Presentación de sustentación del protocolo (2026-11-06)](tesis/bitacora.md) — PPTX de 23 diapositivas con notas del orador para ~30 min, basada en el protocolo corregido (6 OE, OpenStreetMap, Anexo 1 ejecutado); copia del `.tex` con la oración de Kitchenham y PRISMA 2020. Archivos locales en `sombra digital/Final/MCIE_corregido/` (gitignoreados). **Completo** (2026-11-06)
- [Bitácora de avance](tesis/bitacora.md) — evolución Gemelo Digital → Sombra Digital, reconstruida de metadatos de archivo. **Completo** (reconstruida, no narrada por el usuario aún).

## Conceptos

- [Fundamentos de optimización matemática](conceptos/fundamentos-de-optimizacion.md) — historia, formalización, convexidad (M3)
- [Programación entera y modelado lógico (PLEM)](conceptos/programacion-entera-y-modelado-logico.md) — Big-M, Branch & Bound (M3)
- [Programación lineal: simplex, dualidad](conceptos/programacion-lineal-simplex-dualidad.md) — Wyndor Glass Co., sensibilidad (M3)
- [Optimización no lineal y convexa](conceptos/optimizacion-no-lineal-y-convexa.md) — gradiente, Newton, KKT (M3)
- [Algoritmos metaheurísticos de optimización](conceptos/algoritmos-metaheuristicos-optimizacion.md) — TSP, PSO con ejemplo numérico (M3)
- [Fundamentos de probabilidad](conceptos/fundamentos-de-probabilidad.md) — conjuntos, Bayes, distribuciones básicas (M2)
- [Estadística descriptiva y momentos](conceptos/estadistica-descriptiva-y-momentos.md) — momentos, covarianza, gaussiana multivariada (M2)
- [LaTeX para documentos científicos](conceptos/latex-para-documentos-cientificos.md) — Overleaf, estructura, tablas, referencias (M1)
- [Redacción y comunicación científica](conceptos/redaccion-y-comunicacion-cientifica.md) — cualidades, estructura de artículo, tipos de publicación (M1)
- [Planteamiento del problema e hipótesis](conceptos/planteamiento-del-problema-e-hipotesis.md) — 5 pasos, tipos de hipótesis (M1)
- [Enfoques de investigación y recolección de datos](conceptos/enfoques-de-investigacion-y-recoleccion-de-datos.md) — cuanti/cualitativo, validez/confiabilidad (M1)
- [Muestreo y tamaño de muestra](conceptos/muestreo-y-tamano-de-muestra.md) — probabilístico/no probabilístico, fórmulas (M1)
- [Estadística descriptiva e inferencial](conceptos/estadistica-descriptiva-e-inferencial.md) — medidas, boxplot, estimadores (M1)
- [Método de máxima verosimilitud](conceptos/metodo-de-maxima-verosimilitud.md) — MLE, ejemplo exponencial, Cramér-Rao (M1)
- [Revisión sistemática: Kitchenham y PRISMA 2020](conceptos/revision-sistematica-prisma.md) — proceso en 3 fases (M1), ejemplo MANET y cómo se relacionan Kitchenham y PRISMA con el Anexo 1 de la tesis (M1, 2026-11-06)
- [Flujo de diseño electrónico](conceptos/flujo-de-diseno-electronico.md) — esquemático/hardware/software, PCB THT/SMT, Altium (M6)
- [Sistemas embebidos SoC ESP](conceptos/sistemas-embebidos-soc-esp.md) — ESP32 vs ESP8266 vs AVR/ARM, ESP-IDF, RTOS (M6)
- [Planificación de tiempo real: Liu y Layland y RTA](conceptos/planificacion-tiempo-real-rta.md) — cota de utilización, tiempo de respuesta, trampas en ESP32/FreeRTOS (M6, 2026-11-07)
- [Medición de recursos en FreeRTOS](conceptos/medicion-recursos-freertos.md) — stack, heap, CPU, cola y energía: qué medir, la fórmula del 30 % y las trampas del peor camino (M6, 2026-11-16)
- [Redes industriales: fundamentos](conceptos/redes-industriales-fundamentos.md) — PLC/SCADA/DCS, 4-20mA→buses→Ethernet→IIoT, topologías (M8)
- [Industria 4.0 e IIoT](conceptos/industria-4-0.md) — 4 revoluciones, CPS, edge/nube, arquitectura IIoT (M8)
- [Pirámide CIM y modelo Purdue](conceptos/piramide-cim-y-modelo-purdue.md) — 5 niveles CIM vs. 0-5+IDMZ Purdue, IEC 62443 (M8)
- [Redes de control vs. redes de datos](conceptos/redes-de-control-vs-redes-de-datos.md) — determinismo, modelos de conexión (M8)
- [Contenedores Docker](conceptos/contenedores-docker.md) — VM vs. contenedor, imágenes/capas, volúmenes, redes bridge, Compose (M8, 2026-09-23)
- [Modbus y OPC UA en la práctica](conceptos/protocolos-modbus-opcua-practica.md) — trama Modbus byte a byte, offset 0-based vs. 4xxxx, nodos OPC UA con permisos, cifrado real en captura, frecuencia de sondeo por cliente (M8, 2026-10-02)
- [Seguridad en redes OT](conceptos/seguridad-en-redes-ot.md) — honeypot Conpot, escaneo nmap, firma de un escaneo en logs, correlación forense byte a byte (M8, 2026-09-30)
- [MQTT: publicar/suscribir](conceptos/mqtt-publicar-suscribir.md) — modelo pub/sub vs. cliente-servidor, cadena OPC UA→Node-RED→MQTT verificada con suscriptor externo, `PUBLISH` legible en el 1883 (M8, 2026-10-02)
- [Identificación de sistemas](conceptos/identificacion-de-sistemas.md) — proceso de 4 pasos, formulación regresor/parámetros, caja negra vs. gris (M7)
- [Método de mínimos cuadrados (LS)](conceptos/metodo-minimos-cuadrados.md) — función de costo, ecuaciones normales, ejemplos ARX/calentador, Actividad 2 resuelta (M7)
- [Identificación gráfica (FOPDT)](conceptos/identificacion-grafica.md) — Ziegler-Nichols, Miller, Analítico; ejemplo de válvula de control (M7)
- [Familia de modelos lineales de series temporales](conceptos/modelos-lineales-de-series-temporales.md) — AR, MA, ARMA, ARX, ARMAX, OE, Box-Jenkins (M7, M2)
- [Calidad del modelo y diseño experimental](conceptos/calidad-del-modelo-y-diseno-experimental.md) — sesgo, covarianza, matriz R̄ (M7)
- [Procesos estocásticos y ruido blanco](conceptos/procesos-estocasticos-y-ruido-blanco.md) — operadores B/F/∇, filtro lineal (M7, M2)
- [Sistemas LTI discretos](conceptos/sistemas-lti-discretos.md) — secuencias, convolución, ecuaciones en diferencias (M7)
- [Respuesta en frecuencia y transformada de Fourier](conceptos/respuesta-en-frecuencia-y-transformada-fourier.md) — DTFT, filtros ideales, teoremas (M7)
- [Autocorrelación y espectro de procesos estacionarios](conceptos/autocorrelacion-y-espectro-de-procesos-estacionarios.md) — estacionariedad, ACF, periodograma (M7, M2)
- [Sintonía de controladores PID](conceptos/sintonia-pid.md) — IMC, Ziegler-Nichols, Cohen-Coon, anti-windup (M7)
- [Ecuaciones de Yule-Walker](conceptos/ecuaciones-yule-walker.md) — estimación AR vía autocorrelación (M7)
- [Mínimos cuadrados recursivos (RLS)](conceptos/minimos-cuadrados-recursivos.md) — actualización en línea, factor de olvido, RELS/RAML; plantillas de Simulink del motor y del TCLab con sus errores (M7, 2026-12-03)
- [Señales de excitación para identificación (PRBS)](conceptos/senales-de-excitacion-para-identificacion.md) — excitación persistente, LFSR (M7)
- [Espacio de estados](conceptos/espacio-de-estados.md) — ecuaciones de estado, formas canónicas, no unicidad (M7)
- [Controlabilidad y observabilidad](conceptos/controlabilidad-y-observabilidad.md) — matrices M/N, ejemplos MATLAB (M7)
- [Filtro de Kalman](conceptos/filtro-de-kalman.md) — predicción-actualización, equivalencia con RLS, EKF (M7)
- [Fusión bayesiana de datos](conceptos/fusion-bayesiana-de-datos.md) — inversa de varianza como posterior gaussiana y como paso de Kalman, supuestos (sesgo, independencia, unidades, σ variables), degradación controlada, varianza para STGCN, validación de la incertidumbre; núcleo del OE3 (M2, M5, M7, M8, tesis, 2026-12-03)
- [SUMO y TraCI](conceptos/sumo-traci.md) — lado virtual de la sombra: sincronizar con `moveToXY` frente a controlar semáforos, Fases 4–5 del protocolo (OSM, GEH ≤ 5, MDP, Webster x < 0,85, HBEFA 4.2, 30 réplicas), riesgo de versión y regla de no editar el `.net.xml` (M5, M8, tesis, 2026-12-03)
- [Observadores de estado](conceptos/observadores-de-estado.md) — observador de orden completo, Ackermann, péndulo invertido (M7)
- [Validación de modelos](conceptos/validacion-de-modelos.md) — FIT%, validación cruzada, análisis de residuos (M7)
- [Control por realimentación de estados](conceptos/control-por-realimentacion-de-estados.md) — asignación de polos (Ackermann), Nbar, resistencia virtual, saturación, trayectoria planificada (M7, M6)
- [Detección de fallas basada en modelo](conceptos/deteccion-de-fallas-basada-en-modelo.md) — residuo, umbral y falsas alarmas, estimar el parámetro con LS (M7, M5)
- [Ciencia de datos: CRISP-DM, herramientas y comprensión de datos](conceptos/ciencia-de-datos-crisp-dm.md) — Big Data, KDD/SEMMA/CRISP-DM, Altair AI Studio, caso consumo eléctrico (M4)
- [Preprocesamiento de datos (CRISP-DM, fase 3)](conceptos/preprocesamiento-de-datos-crisp-dm.md) — selección, limpieza, discretización, normalización/estandarización (M4)
- [Modelado: clasificación, regresión y agrupamiento](conceptos/modelos-de-clasificacion-y-regresion.md) — árboles de decisión, KNN, regresión lineal/logística, K-means (M4)
- [Evaluación y métodos de conjunto](conceptos/evaluacion-y-despliegue-modelos.md) — optimización de parámetros, bagging/boosting/AdaBoost/voto (M4)
- [Búsqueda en grafos: BFS y DFS](conceptos/busqueda-en-grafos-bfs-dfs.md) — niveles/cola FIFO vs. profundidad/pila LIFO, ciclos, orden topológico (M5)
- [Caminos mínimos: Dijkstra y Floyd-Warshall](conceptos/caminos-minimos-dijkstra-floyd-warshall.md) — fuente única vs. todos los pares, pesos negativos (M5)
- [Flujo máximo: Ford-Fulkerson y Edmonds-Karp](conceptos/flujo-maximo-ford-fulkerson-edmonds-karp.md) — grafo residual, Max-Flow Min-Cut (M5)
- [Detección de comunidades: Louvain](conceptos/deteccion-comunidades-louvain.md) — modularidad Q, dos fases (M5)
- [K-means para comunidades en redes](conceptos/k-means-para-comunidades-redes.md) — embedding espectral, spectral clustering (M5)
- [Teoría de percolación](conceptos/teoria-de-percolacion.md) — componente gigante, criterio Molloy-Reed, paradoja robusto-frágil (M5)
- [Mecánica cuántica básica](conceptos/mecanica-cuantica-basica.md) — qubit, bra-ket, puertas, entrelazamiento, medición, NISQ; conocimiento general sin fuente cruda (M3, proyecto `cuantica/`, 2026-11-11)
- [Programación cuántica: circuitos y frameworks](conceptos/programacion-cuantica-circuitos.md) — modelo de circuito, Bell en Qiskit/Cirq/PennyLane (código ejecutado), VQE/QAOA, parameter-shift (M3, M4, 2026-11-11)

## Entidades

- [Fuentes sobre NISQ, mitigación de errores y matrices de densidad](entidades/fuentes-nisq-ruido-y-matrices-de-densidad.md) — Preskill 2018, Cai et al. 2023 y el curso de IBM *General formulation* (curso *General formulation* leído completo, 17 de 17 páginas; examen no realizado; relectura directa lección a lección terminada el 2026-11-22, lecciones 1 a 4, scripts 48 a 51); respalda Bloch, ρ, traza parcial, NISQ, mitigación, canales de Kraus, T1/T2 (Krantz 2019, doc de Qiskit Aer) universalidad de {H,T,CNOT} (Boykin 1999, Dawson-Nielsen 2005) y entropía de entrelazamiento (Plenio-Virmani 2007) (M3, 2026-11-11)
- [Curso IBM «Foundations of Quantum Error Correction»](entidades/curso-ibm-foundations-quantum-error-correction.md) — segunda fuente web de `cuantica/`; las 4 lecciones y el examen leídos el 2026-11-11 mediante un resumen de subagente (no directo), con scripts 08 a 10; relectura directa lección a lección terminada: las lecciones 2 a 4 releídas de forma directa y verificadas con los scripts 45 a 47 (M3, 2026-11-22)
- [Curso IBM «Fundamentals of Quantum Algorithms»](entidades/curso-ibm-fundamentals-of-quantum-algorithms.md) — segundo curso de la serie; Lecciones 1 (consulta), 2 (coste, Toffoli, simulación de lo clásico) 3 (QFT, QPE, Shor) y 4 (Grover) leídas y comprobadas en los scripts 17 a 20; página del examen leída (no realizado); relectura directa lección a lección desde 2026-11-22 (lecciones 1 y 2 hechas, scripts 52 y 53) (M3, 2026-11-11)
- [Curso IBM «Quantum Machine Learning»](entidades/curso-ibm-quantum-machine-learning.md) — kernels cuánticos, QNN y re-subida de datos; lecciones 1 (introducción), 2 (repaso de ML clásico) y 3 (codificación de datos) leídas y comprobadas en los scripts 21 y 22; 4 (kernels cuánticos, script 23) y 5 (clasificador variacional y QNN, script 24) leídas; falta el examen (M4, 2026-11-11)
- [Curso IBM «Variational Algorithm Design»](entidades/curso-ibm-variational-algorithm-design.md) — flujo híbrido (coste, ansatz, optimizador) y teorema variacional; las 7 lecciones leídas y comprobadas en los scripts 25 a 31 (la 3 y la 7 contienen errores; falta el examen) (la lección 3 contiene un error de max-cut) (M4, 2026-11-11)
- [Curso IBM «Quantum Diagonalization Algorithms»](entidades/curso-ibm-quantum-diagonalization-algorithms.md) — VQE, métodos de Krylov y diagonalización basada en muestras (SQD, SKQD); 6 lecciones y examen, las 6 lecciones leídas; la 3 contiene errores en su ejemplo de hardware, la 4 una dimensión del N₂ dudosa y la 5 un error sobre el tamaño del subespacio (M4, 2026-11-11)
- [Curso IBM «Tools for Quantum Advantage»](entidades/curso-ibm-tools-for-quantum-advantage.md) — supresión, mitigación, detección y corrección de errores; 7 lecciones, todas leídas; la 2 contiene errores en el canal de desfase y la propagación en ECR, la 3 una explicación inconsistente del twirling en GHZ, la 4 cifras de TREX que no salen de sus datos y la 5 una atribución dudosa de los falsos aceptados del `[[4,2,2]]`, la 6 solo matices menores y la 7 una excepción incorrecta sobre errores no unitarios y el cono de luz (M4, 2026-11-22)
- [Curso IBM «Basics of quantum information»](entidades/curso-ibm-basics-of-quantum-information.md) — fuente web del proyecto `cuantica/`; las cuatro lecciones leídas (M3, 2026-11-11)
- [Proyecto: comparación de 5 metaheurísticas](entidades/proyecto-algoritmos-metaheuristicos.md) — DE/BBO/PBIL/ACO/PSO sobre TSP y optimización continua (M3)
- [Proyecto: identificación de vocales](entidades/proyecto-identificacion-vocal.md) — MFCC+LDA, 90.9% accuracy (M2)
- [Proyecto: clasificador de spam Naive Bayes](entidades/proyecto-clasificador-spam-naive-bayes.md) — 98.89% accuracy (M2)
- [Tarea 1 de Procesos Estocásticos](entidades/tarea-1-procesos-estocasticos.md) — 5 problemas básicos y 2 extra, verificados: error en el problema 4 del informe (0.00126 → 0.0259); P(Sₙ = 4n) exacta, por TLC y por Cramér; dualidad T/N(m) en Bernoulli (M2, 2026-12-03)
- [Santiago González Martínez](entidades/santiago-gonzalez.md) — profesor M1, sílabo de 5 clases
- [Evaluaciones Eval1/Eval2](entidades/evaluaciones-si-eval1-eval2.md) — entregas del usuario sobre IoT/Smart Cities (M1)
- [Proyecto final: IoT para Ciudades Inteligentes en Cuenca](entidades/proyecto-final-iot-ciudades-inteligentes.md) — revisión sistemática de 28 papers + plan de despliegue (M1, conexión fuerte con tesis)
- [Juan Diego Belesaca Mendieta](entidades/juan-diego-belesaca.md) — profesor M6, sílabo completo
- [Proyecto: serie de 8 ejemplos Altium](entidades/proyecto-serie-ejemplos-altium.md) — roadmap didáctico + diseño del capstone STM32 (M6)
- [Práctica 1: fuente dual 7805/7812](entidades/practica-1-fuente-dual-7805-7812.md) — tarea real de clase (M6)
- [Práctica 2: shield Arduino con buck TPS562201](entidades/practica-2-shield-arduino-tps562201.md) — tarea real de clase, en construcción (M6, 2026-09-29)
- [Práctica 3: fuente, amplificador y microcontrolador](entidades/practica-3-fuente-amplificador-microcontrolador.md) — proyecto jerárquico de 5 hojas rehecho en Altium, compilado sin errores (M6, 2026-10-05)
- [Práctica 4: simulación SPICE en Altium](entidades/practica-4-simulacion-spice-altium.md) — rectificador, filtros RC, sumador con opamps; modelos propios y resultados teórico/simulado (M6, 2026-10-19)
- [Ejercicio: integridad de potencia con Power Analyzer](entidades/ejercicio-integridad-potencia-power-analyzer.md) — caída de voltaje, densidad de corriente y temperatura sobre la placa de la Práctica 3 (M6, 2026-10-26)
- [Ejercicio: codiseño Altium–Fusion](entidades/ejercicio-codiseno-altium-fusion.md) — Push/Pull de la placa de la Práctica 2, tres cambios mecánicos, DRC y carcasa sin interferencias (M6, 2026-10-27)
- [Práctica 5: nodo de monitoreo FreeRTOS (Partes 1 a 3)](entidades/practica-5-nodo-monitoreo-freertos.md) — tres partes hechas y verificadas en Wokwi: tareas, cola/mutex/ISR y medición y ajuste de recursos; falta el ZIP y el informe (M6, 2026-11-16)
- [Guía PF de M8 «Del campo al ERP»](entidades/guia-pf-m8-del-campo-al-erp.md) — guía oficial vigente del proyecto final (presencial): Controllino como servidor Modbus TCP, pasarela OPC UA con UaExpert, nodo LoRaWAN (sub-banda 2, ChirpStack), tablero Node-RED y Odoo sin duplicados, pirámide CIM; 7 fases, 27 h, rúbrica de 100. Sustituye a la propuesta del 28-nov (M8, 2026-12-02)
- [Proyecto final M8: producto integrador sobre el banco de control](entidades/proyecto-final-m8-integrador.md) — Sesión 16: piso mínimo Modbus RTU (ESP32 PLC 14 esclavo, Controllino Mega maestro, relé y HMI Stone) y al menos 2 de 5 extensiones. Rúbrica de 30 %, prueba U5–U7 y fechas en el aula virtual; la extensión LoRaWAN ya está casi hecha con el L10 (M8, 2026-11-28)
- [Proyecto final M6: FreeRTOS en ESP32, Tema 6](entidades/proyecto-final-m6-rtos-verificacion-ia.md) — Tema 6, verificación del firmware generado por IA: 7 capas y 2 rondas. Las herramientas no ven los defectos de tiempo real; solo la revisión manual. Informe, diapositivas y ZIP listos para el 30-nov (M6, 2026-11-26)
- [Pablo Andrés Barbecho Bautista](entidades/pablo-barbecho.md) — profesor M8, hoja de ruta de 16 sesiones
- [Banco de control + laboratorio OT en Docker](entidades/banco-de-control-ot-lab.md) — hardware y software del curso M8
- [Registro de instalación Docker+WSL2 (OT-Lab)](entidades/entorno-ot-lab-docker.md) — entorno propio verificado, 9/9 servicios Up tras corregir un incidente real (compose equivocado, 30-sep) (M8)
- [Taller 1 — Contenedores Docker y ot-lab](entidades/taller-1-docker.md) — 3 ejercicios + ot-lab con 9 servicios y 5 comprobaciones; más prácticas de cap. 5 (SCADA, Wireshark, seguridad) (M8, 2026-09-24)
- [Taller 5 — Prácticas guiadas (Modbus, OPC UA, SCADA, tráfico, honeypot, MQTT)](entidades/taller-5-practicas-guiadas-otlab.md) — los 5 bloques + extra FUXA/Node-RED/MQTT + comparativa de sondeo, resueltos paso a paso (M8, 2026-09-30/10-02)
- [Taller 3 — OPC UA, UaExpert e Ignition (Explorador OPC UA)](entidades/taller-3-opcua-ot-lab.md) — 7 tareas: terminal, Explorador, apertura de sesión, suscripción 60/30/10, Ignition 4/4, reto `Presion`; más la actualización de `ot-lab` tras el forced update del profesor (M8, 2026-10-14)
- [Prácticas OPC UA con Prosys y UaExpert (práctica 1 hecha)](entidades/practicas-opcua-prosys-uaexpert.md) — servidor Multi-Tanque de 8 variables, certificado autofirmado, escritura de `Remote` y reto del nivel sobre el SetPoint (M8, 2026-10-29)
- [ejemploMES — MES para el multitanque](entidades/ejemplo-mes-multitanque.md) — API + cola de trabajos + cliente OPC UA; contrato de 8 nodos (servidor Prosys de referencia en `mes.uasim`, con `State` en `ns=3;i=1017`), estados con UNCERTAIN, probado contra el Prosys local con un trabajo de 2 pasos (M8, 2026-10-29)
- [DT_Multitanque — gemelo digital y cliente Shadow](entidades/dt-multitanque-gemelo-digital.md) — twin 3D con servidor OPC UA y versión Tankatwin con modo cliente; análisis estático, alturas 30/13 cm, qué sirve para el sistema real (M8, 2026-10-29)
- [Proyectos TIA del multitanque: S7-1500 como cliente OPC UA](entidades/proyectos-tia-multitanque-opcua.md) — `OPC_Multitank` (1513-1 PN; `OPC_UA_Connect`, `NamespaceGetIndexList`, `ReadList`) y `twoTank` (1512C + TP900: tendencias, flujos, PID, alarmas, recetas, registros), contra el servidor open62541 del gemelo; `OPC UA SMT` (TIA V20, 1511C: el cliente programado paso a paso). Se añade el ejemplo oficial de Siemens 109762770 (cliente y servidor con un modelo SiOME «robot»). De Minchala, 2025 (M8, 2026-12-03)
- [tankatwin_simulator — dos tanques del Simulink al tiempo real duro](entidades/tankatwin-simulator-tiempo-real.md) — Taller RT 2026 (Galo Guzmán): Torricelli + RK4 + todo o nada con histéresis en MATLAB, Python, C, Arduino, Linux RT (`SCHED_FIFO`, `clock_nanosleep`) y PLECS RT Box; jitter medido en Linux normal: 165 µs medios para 100 µs pedidos, pico de 779 µs (M6, M7, M8, 2026-12-03)
- [Péndulo rotatorio Quanser QUBE-Servo: levantamiento y balanceo](entidades/pendulo-qube-servo-swingup.md) — plantilla de Simulink/QUARC (tarjeta `qube_servo3_usb`, 2 ms) con balanceo u = −K(x_ref − x) si |α| ≤ 10°; la captura terminada añade el levantamiento por energía, el cambio a 20° y la referencia de 45°; falta el script de K (M7, M6, 2026-12-03)
- [Taller 6 — Integración de los PLC físicos](entidades/taller-6-plc-fisicos.md) — Controllino + ESP32 PLC 14 con ot-lab: red física, firmware, `mbpoll`, RS485 y pasarela RTU→TCP, MQTT/TLS, ejercicios E8–E14; leído, sin hacer (necesita hardware) (M8, 2026-11-18)
- [Guía oficial L10 — IIoT de largo alcance con LoRaWAN](entidades/guia-l10-lorawan-oficial.md) — enunciado oficial de la práctica (5 partes, reto, rúbrica de 100 + 10, 10 entregables) y qué está hecho frente a él; ítems 2, 4, 6, 7, 8 y §j cerrados en el informe, falta el ítem 5 y el informe conjunto L9–L10 (M8, 2026-11-18)
- [Taller LoRa P2P — un mensaje entre dos nodos](entidades/taller-lora-p2p.md) — guía de la práctica P2P con 2 Heltec V3: tiempo en el aire, RSSI/SNR, Entregables 1–2 y el reto de fragmentar ≈2000 caracteres; leído, entregables sin hacer (M8, 2026-11-18)
- [Guía «Lab LoRaWAN ChirpStack» (cap. 11)](entidades/guia-lab-lorawan-chirpstack.md) — ChirpStack v4 propio en 5 contenedores con pasarela HT-M7603 por grupo, sub-banda 1 (`us915_0`); Parte II desplegada en el PC el 25-nov, falta pasarela y nodos (M8, 2026-11-25)
- [Laboratorio L10 — LoRa / LoRaWAN](entidades/laboratorio-l10-lora.md) — práctica de las págs. 46–47 (site survey P2P y LoRaWAN de punta a punta), nodos ESP32-S3 del usuario con firmware LoRaWAN y copia de seguridad de su flash; banco virtual del docente con ChirpStack, Partes I, III y V resueltas (7/7, datos simulados) (M8, 2026-11-11)
- [Luis Ismael Minchala Ávila](entidades/luis-ismael-minchala.md) — profesor M7, control y energías renovables
- [Galo F. Guzmán Guillén](entidades/galo-guzman.md) — autor del manual de prácticas OPC UA (Informática Industrial, Telecomunicaciones) y coautor de `ITS_v1.pdf` del grupo DEET (M8, tesis, 2026-12-03)
- [Proyecto: identificación de válvula de control](entidades/proyecto-identificacion-valvula-control.md) — ejercicio FOPDT resuelto en MATLAB y Julia, con sintonía PID (M7)
- [Práctica choi2 (DSP de 02_LTI)](entidades/practica-choi2-lti-dsp.md) — convolución, media móvil, periodograma, audio (M7)
- [Práctica RLC — del circuito al control por realimentación de estados](entidades/practica-rlc-espacio-de-estados.md) — 7 lecciones: modelo de estado, `e^(At)`, discretización, Laplace, falla ΔR con residuo, control `u` y llegar a (8, 0.1) (M7, 2026-10-20)
- [Práctica observer_rlc — observador y control del RLC en Simscape Electrical](entidades/practica-observer-rlc-simscape.md) — 2 modelos `.slx`: observador con ADC, ruido y planta imperfecta; lazo cerrado con principio de separación (M7, 2026-10-21)
- [Mauricio Espinoza Mejía](entidades/mauricio-espinoza.md) — profesor M4
- [Prácticas RapidMiner/Altair — consumo eléctrico doméstico](entidades/practicas-rapidminer-consumo-electrico.md) — procesos .rmp y respuestas entregadas, examen integrador de pérdidas por sequía (M4)
- [Fabián Astudillo-Salinas](entidades/fabian-astudillo-salinas.md) — profesor M5, teoría de grafos aplicada
- [Proyecto final: robustez de la red UCuenca](entidades/proyecto-red-ucuenca.md) — 177 nodos/209 aristas, 11 problemas, propuesta de rediseño con 5 intervenciones (M5)
- [Proyecto IEEE 24-bus](entidades/proyecto-ieee-24-bus.md) — expansión de transmisión, MILP, centralidad de Brandes (M5, dominio eléctrico)
- [Proyecto Julia: detección de anomalías/botnets en redes](entidades/proyecto-julia-deteccion-anomalias-redes.md) — centralidad, SIR con cuarentena, Louvain (M5)
- [Práctica de M5: detección de anomalías y botnets en grafos](entidades/practica-deteccion-anomalias-botnets-m5.md) — enunciado de la Unidad 1 (red de 20 nodos, z-score, SIR, resiliencia; dos errores verificados) e informe con IoT-23/Mirai: bot primero con 0.98, AUC 0.93 pero recall ≈ 0 por el etiquetado de víctimas (M5, 2026-12-03)
- [SynchroCity — algoritmos de M5 aplicados a la tesis](entidades/synchrocity-algoritmos-m5.md) — arquitectura completa de la Sombra Digital de tráfico (M5, tesis)
- [Proyecto de computación cuántica](entidades/proyecto-cuantica.md) — proyecto personal en Qiskit, Cirq y PennyLane (`cuantica/`, versionado); objetivo: aprender fundamentos, solo simuladores; ruta de aprendizaje propuesta, aún sin fuentes (2026-11-11)
- [Digital_Shadows: repositorio del grupo y demo en WSL](entidades/digital-shadows-repositorio.md) — sombras de visión y de mensajes V2I de la intersección Rusia en SUMO; entorno WSL2 con SUMO 1.12, los 740 FAIL explicados (`FUERA_DE_RED`) y lanzador con código 0 (M8, tesis, 2026-11-24)
- [Conteos de Movilidad 2023 (Cuenca en Datos)](entidades/conteos-movilidad-2023.md) — 45 `.ods` (44 vehiculares) de aforos de un día por intersección (15 min, livianos/buses/camiones, códigos de acceso y giro); 18 en cruces semaforizados de OSM; sin croquis ni las intersecciones piloto; 7 fechas dudosas (tesis, 2026-12-03)
- [Red vial de Cuenca desde OpenStreetMap](entidades/red-osm-cuenca.md) — extracto Overpass de 22,7 MB, 612 nodos semáforo y 479 restricciones; red SUMO de prueba con 403 cruces semaforizados y programas de 90 s por defecto; Américas y Ordóñez Lasso sin semáforo (M5, tesis, 2026-12-03)
- [Repositorio del OE1: SLR final, artículo y PR al director](entidades/slr-articulo-oe1.md) — **hogar del OE1 final** desde 2026-12-04 (`slr_oe1.tex` con el Anexo 1 íntegro, `datos/`, rama `oe1-final`); revisión PRISMA 2020 de 53 estudios en inglés y español (IEEE), alineada con el Anexo 1; PR#1 en `Pbarbecho/SLR---Efrain` y decisiones abiertas (M1, tesis, 2026-11-24)
- [Repositorio gemelos-digitales](entidades/repositorio-gemelos-digitales.md) — proyecto de código de la etapa «gemelo digital» de la tesis (mayo-oct 2026): visión YOLOv8, fusión Kalman 1D, Webster/Gap-Fuzzy/DQN, SUMO de una intersección, dashboard Flask, auditoría IOTA; datos sintéticos, archivado (M4, M8, tesis, 2026-12-04)
- [Programa Ingeniería de Gemelos Digitales (Escuela Global)](entidades/programa-gemelos-digitales-escuela-global.md) — curso externo (inicio 5-dic): 6 documentos por módulo con teoría y ejemplos SimPy ejecutados (salida real), plan de 16 semanas; anexo de computación cuántica fuera del temario (2026-12-02, 2026-12-04)
- [Programa PLC y SCADA: Siemens & Rockwell (GEM EDUCA)](entidades/programa-plc-scada-siemens-rockwell.md) — curso externo (inicio 7-dic): 6 documentos por módulo con teoría, ejemplos Python ejecutados (`plc.py`: PID, Ladder emulado, alarmas ISA-18.2, Modbus TCP real) y 13 sesiones con proyecto integrador (M7, M8, 2026-12-03)
- [Prácticas de TIA Portal y WinCC sobre S7-1200 (TP1, TP3, TP6; 2025)](entidades/practicas-tia-portal-wincc-s7-1200.md) — TP3: 1214C + TP900 + WinCC RT Advanced, marcha/paro de un motor; observaciones (paro solo en el HMI, NC, ISA-101). TP6: 10 alarmas de bit, estados E/ES/acuse, bits big-endian, SR de Siemens. TP1: el proyecto TIA de base, con recetas `DB_Drinks` y usuarios. Unidad VIII (material del curso, probablemente eLearning Total): VBScript en WinCC y SQL Server por ODBC. Son entregas de Minchala como alumno (M8, 2026-12-03)
- [Mano robótica de 5 dedos (kit 5DOF)](entidades/mano-robotica-5dof.md) — kit de metal con un micro servo de 9 g por dedo y tendón de brida; manual solo de montaje; ideas: control con ESP32 e imitación de gestos con visión (M6, M7, 2026-12-03)
- [Zanella et al. (2014): Internet of Things for Smart Cities](entidades/zanella-2014-iot-smart-cities.md) — *survey* fundacional del IoT urbano: 9 servicios con red, tráfico y retardo tolerable (tráfico: 5 min, el más difícil), arquitectura EXI/CoAP/6LoWPAN con proxy HTTP–CoAP, piloto Padova Smart City y congestión inferida por fusión de sensores (M1, M8, tesis, 2026-12-03)
- [Plan del Máster Universitario en Ciberseguridad](entidades/programa-master-ciberseguridad.md) — máster español (universidad no indicada), 6 bloques: auditoría, gobierno y riesgo, SCADA/IoT/Smart Cities, criptografía y RGPD; conexión con seguridad OT de M8 y con la tesis (M4, M5, M8, 2026-12-03)

## Síntesis

- [OE1: síntesis provisional de los 52 estudios](sintesis/oe1-sintesis-provisional-52-estudios.md) — qué se encontró en la revisión PRISMA (algoritmos, validación, región) y brechas para la tesis (M4, M5, M7, M8, tesis, 2026-10-27)
- [Gemelo digital como complemento de SynchroCity (IoT y cuántica)](sintesis/gemelo-digital-complemento-synchrocity.md) — adelanto: 4 capas (IoT → sombra/tesis → gemelo → actuación protegida), nodos LoRaWAN en los 3 nodos estimados, tópicos MQTT, etapas E0–E3, supervisor QUBO robusto con los σ de la fusión y lectura honesta frente a Singh et al. 2021; 7 tareas adelantables con datos simulados; tareas 1 a 4 hechas (y luego 5 a 16; la 9 calibra la histéresis, la 10 mide en SUMO el costo de cambiar de plan, la 11 pone al supervisor en lazo con SUMO la 12 separa información de modelo con una regla simple la 13 calibra contra SUMO el peso de la coordinación la 14 comprueba que las conclusiones no dependen de la marea de demanda la 15 da desfases de onda verde a la red de SUMO y la 16 los calcula con tiempos de recorrido medidos): contrato MQTT, supervisor QUBO (25 pruebas), QUBO identificado desde SUMO (R² 0,78; +3,2 %, sin ventaja sobre el mejor plan aislado) banco HIL E1 con guardia de borde y Modbus (33 pruebas), nodo LoRaWAN de conteo con puente ChirpStack y MCP de recomendación de solo lectura con explicación por nodo (22 pruebas) y QUBO robusto con σ (tarea 7: el costo esperado mejora ≤ 0,25 %, λ > 0 sube la media, el voto es peor) y puente OPC UA → MQTT con la sombra real de M8 (tarea 8: 16 pruebas; un flujo por intersección no ve desvíos entre ejes) en `fase7_gemelo/` (M5, M6, M7, M8, 2026-12-06)
- [QUBO de coordinación semafórica con QAOA](sintesis/qubo-semaforico-qaoa.md) — formulación general para N intersecciones y Kᵢ planes (sección 8 del Word de gemelos-digitales) constructor general, escalado N=6–20, optimizadores (INTERP) y topología real de Cuenca con 375 semáforos (pasos 54–57: los métodos clásicos bastan; el ILP resuelve la ciudad en 0,4 s) y juguete de 8 intersecciones: QAOA supera al azar pero pierde con recocido simulado y la instancia es min-corte; sin ventaja cuántica (M3, M5, proyecto `cuantica/`, 2026-11-11)
- [M8 aplicada a SynchroCity: capa OPC UA para la sombra digital](sintesis/m8-aplicada-a-synchrocity-opcua.md) — OPC UA, calidad/StatusCode, suscripción, datalogging e histéresis aplicados a la fusión y al CSA; prototipo con datos simulados (M8, tesis, 2026-10-29)
- [MHS (Model Hardware Standard) y MCP frente a IoT/IIoT](sintesis/mhs-mcp-e-iot-iiot.md) — estándar de Anthropic para que agentes operen equipo físico, comparado con OPC UA/MQTT y la pirámide CIM; verificado con el anuncio oficial (M8, M6, 2026-11-02)

## Estudio

- [Pendientes](estudio/pendientes.md) — prácticas, exámenes y entregas con fecha.
- [Repaso](estudio/repaso.md) — conceptos marcados para repasar.
- [Música clásica para estudiar](estudio/musica-para-estudiar.md) — selección por tipo de tarea con enlaces de búsqueda a YouTube y Spotify (2026-11-15)
- [Dónde aprender música clásica](estudio/donde-aprender-musica-clasica.md) — conservatorio y universidad en Cuenca más recursos online para aprender e interpretar (2026-11-15)
- [Partituras de sinfonías y guías de lectura](estudio/partituras-sinfonias-guias.md) — 18 sinfonías (Mozart, Haydn, Beethoven, Schubert) con guía por movimiento (2026-11-16)
- [Guía de repaso de la Práctica 4](estudio/guia-repaso-practica-4.md) — 8 capítulos para principiantes: voltaje, filtros, opamp y los seis análisis SPICE (M6, 2026-10-27)

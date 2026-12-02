import re, sys
sys.stdout.reconfigure(encoding='utf-8')
BS = chr(92)
import os
# Reconstruye ../MCIE_Efrain_Alvarado_Final_4_corregido.tex a partir de:
#   base_ronda1.tex                    (MCIE (4) + ronda 1; fuente LaTeX base)
#   cuerpo_v4_bloques-verificados.tex  (copia de protocolo-v4/cuerpo.tex, de donde se toman bloques verificados)
# Uso:  python aplicar_correcciones.py [carpeta_de_salida]   (por defecto, la carpeta superior)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(HERE)
base = open(os.path.join(HERE, 'base_ronda1.tex'), encoding='utf-8').read().split('\n')
v4 = open(os.path.join(HERE, 'cuerpo_v4_bloques-verificados.tex'), encoding='utf-8').read()

def between(text, start, end=None, include_end=False):
    i = text.index(start)
    if end is None:
        return text[i:]
    j = text.index(end, i + len(start))
    if include_end:
        j += len(end)
    return text[i:j]

PCT = '%' * 76
def v4blk(start, end=None, include_end=False):
    return between(v4, start, end, include_end).rstrip('\n') + '\n'

# ---------------------------------------------------------------- bloques nuevos
R1 = r'''    \item \textbf{Cédula o pasaporte:} \cedulaEstudiante
    \item \textbf{Número de teléfono:} \telefonoEstudiante'''

R2 = r'''    % [AST-13] IF actualizados (JCR 2024) segun el informe de correcciones; verificar antes de someter
    \item \textit{Smart Cities} (MDPI) (IF\,=\,6.8, JCR~2024, Q1)
    \item \textit{IET Intelligent Transport Systems} (IF\,=\,2.7, JCR~2024, Q2)'''

R3 = r'''% [GGG-1] verbos de capacidades del sistema en futuro; [GGG-6] SUMO expandido;
% [AST-1,14] 2 intersecciones instrumentadas; [AST-2] grafo hibrido de 5 nodos;
% [AST-17] OpenStreetMap en lugar de Google Maps/Waze; [AST-18b] formula de CPE;
% [AST-16] anonimizacion LOPDP
Para abordar esta brecha tecnológica, el presente trabajo propone el diseño
e implementación de \textbf{SynchroCity}, una sombra digital de tráfico
urbano para Cuenca que operará mediante tres módulos articulados:
\textbf{(i)~Módulo de visión por computadora:} cámaras IP estándar
instaladas en dos intersecciones críticas instrumentadas alimentarán un
\textit{pipeline} basado en YOLOv8 ejecutado en \textit{hardware} de borde
(NVIDIA~Jetson~Orin~Nano); los vehículos se detectarán fotograma a fotograma
con ByteTrack, se clasificarán y contarán al cruzar líneas virtuales de aforo
por carril y se geoposicionarán mediante proyección homográfica imagen-mundo,
obteniendo flujos vehiculares con error porcentual de conteo
$\mathrm{CPE}=|N_{\text{cont}}-N_{\text{real}}|/N_{\text{real}}\times100\,\%
\leq 5\,\%$, donde $N_{\text{cont}}$ y $N_{\text{real}}$ son los conteos
automático y de referencia (aforo manual), respectivamente.
\textbf{(ii)~Módulo de fusión bayesiana:} los conteos de visión se fusionarán
estadísticamente, ponderados por su incertidumbre, con los registros
históricos de aforo de EMOV-EP; un grafo híbrido de 5~nodos (2~observados
directamente y 3~estimados mediante regresión sobre los históricos) alimentará
un modelo espacio-temporal (STGCN/DCRNN) que extenderá la estimación de flujo
a las intersecciones sin cámara mediante la correlación entre nodos vecinos,
con MAPE~$\leq$\,15\,\%.
\textbf{(iii)~Módulo de co-simulación y evaluación:} la demanda estimada por
la sombra digital alimentará SUMO (\textit{Simulation of Urban
MObility})/TraCI, sobre una red vial obtenida de
OpenStreetMap~\cite{osm2023} (licencia ODbL), donde algoritmos de control
semafórico adaptativo ---Webster~dinámico y aprendizaje por refuerzo
(PPO/DQN)--- se compararán con la temporización fija vigente, con el objetivo
de una reducción del retraso medio $\geq$\,20\,\%, criterio de aceptación que
se verificará con la prueba de Wilcoxon pareada.
La plataforma incluirá una interfaz web interactiva y de código abierto que
visualizará el estado de la red en tiempo real, habilitando ajustes
preventivos y coordinados sin intervenir sobre la infraestructura física. El
video capturado se anonimizará (pixelización de matrículas y rostros) antes
de su almacenamiento, conforme a la LOPDP~\cite{lopdp2021ecuador}.'''

R4 = r'''A pesar de este panorama, de acuerdo con los reportes del GAD Municipal de
Cuenca~\cite{gadcuenca2023semaforos}, la señalización semafórica de la
ciudad opera mayoritariamente con planes de ciclos fijos que no responden a
la variabilidad de la demanda. El sistema SCATS~\cite{sims1980scat},
implementado en algunos corredores de la ciudad, ajusta dinámicamente la
duración del verde y de los ciclos semafóricos; su
efectividad depende de una red de detectores dedicados (cámaras de
videovigilancia) que alimentan al controlador de tráfico con mediciones en
tiempo real. En este contexto, se cuenta con un despliegue
considerable de enlaces de fibra óptica hacia cada intersección monitorizada
con cámaras de videovigilancia en los principales ejes viales; sin embargo,
desplegar nueva infraestructura dedicada, lazos de inducción o
radares representa un costo prohibitivo para
ciudades como Cuenca.'''

R5 = r'''% [GGG-3] Gemelo Digital (GD) definido junto a la replica bidireccional
En este contexto, la literatura de movilidad urbana clasifica las
plataformas de réplica digital en tres niveles de integración con el sistema
físico~\cite{kritzinger2018digital}: el \textit{modelo digital}~(MD), sin
intercambio de datos; la \textit{Sombra Digital}~(SD), con sincronización
unidireccional del mundo físico hacia el virtual; y la réplica
bidireccional completa, conocida como \textit{Gemelo Digital}~(GD), con un
lazo de actuación sobre la infraestructura~\cite{rasheed2020digital}. El
presente trabajo se enmarca explícitamente en el nivel SD: replica el estado
del tráfico de Cuenca en tiempo real a partir de múltiples fuentes
heterogéneas, sin intervenir sobre la señalización física.'''

R6 = r'''% [AST-17] La red vial abierta (OSM) reemplaza a los servicios externos comerciales
% [GGG-4] DGM expandido en su primer uso
\begin{enumerate}
    \item[(i)] \textbf{Red vial abierta (OpenStreetMap):} la topología, la
    geometría y las capacidades de los tramos viales se obtienen de
    OpenStreetMap~\cite{osm2023} (licencia ODbL, compatible con uso
    académico), se importan a SUMO y sirven para georreferenciar los nodos de
    la red. Esta fuente sustituye a los servicios externos comerciales (capa de
    tráfico de Google Maps y Waze), cuyos Términos de Servicio no permiten
    derivar datos de esa capa y cuyo acceso a datos de congestión requiere un
    convenio previo; con ello se elimina el riesgo asociado. Aporta la
    estructura macroscópica de la red.

    \item[(ii)] \textbf{Datos históricos y planes semafóricos:} se procesan
    los registros históricos y los planes semafóricos provistos por la
    Dirección de Gestión de Movilidad~(DGM) y la EMOV-EP, sobre los cuales se
    aplica un filtrado de anomalías y una segmentación espacio-temporal. Esta
    fuente aporta el contexto estacional y los patrones recurrentes de la
    demanda.

    \item[(iii)] \textbf{Detectores (cámaras de videovigilancia):} se
    realiza la inferencia y detección del flujo vehicular sobre el video en
    tiempo real; los conteos resultantes se depuran, se agregan
    temporalmente y se georreferencian. Esta fuente aporta la observación
    microscópica directa en las intersecciones instrumentadas.
\end{enumerate}'''

R8 = r'''%% ----- FILA 1: OpenStreetMap (red vial abierta) [AST-17] -----
\node[src] (gm)  at ( 0.00, 3.5) {OpenStreetMap\\(ODbL)};
\node[prc] (gm1) at ( 2.85, 3.5) {Descarga y\\filtrado de\\la red vial};
\node[prc] (gm2) at ( 5.70, 3.5) {Construcción\\del grafo\\$G=(V,E)$};
\node[prc] (gm3) at ( 8.55, 3.5) {Geometría y\\capacidad de\\tramos};
\node[prc] (gm4) at (11.40, 3.5) {Georref. y\\proyección\\en OSM};
\node[prc] (gm5) at (14.25, 3.5) {Estructura\\a priori\\del grafo};'''

R9 = r'''% [GGG-7] leyenda simplificada: solo el tipo de elemento de cada bloque
\caption{Arquitectura de fusión de datos de la Sombra Digital con el módulo
         de inferencia de flujo vehicular integrado. En naranja se indican
         las fuentes; en verde, el procesamiento; y a la derecha, el modelo
         de fusión bayesiana.}'''

R10 = r'''% [GGG-8,9,10,11,12] redaccion del modo de comunicacion; real-time y hardware on the loop en cursiva
% [AST-12] Ref. Quito et al. 2025 caracterizada como informe tecnico institucional
El trabajo previo del grupo de investigación~\cite{quito2025gemelos}\footnote{Presentación
técnica del grupo DEET, Universidad de Cuenca, con coautoría del director del
presente proyecto, Ph.D.\ P.\ Barbecho-Bautista; documento institucional no
publicado en un \emph{venue} indexado.}
construyó un prototipo de réplica digital bidireccional para una
intersección semaforizada, integrando un controlador comercial semafórico
con comunicación bidireccional en tiempo real (\textit{real-time}) o en tiempo
de simulación (\textit{hardware on the loop}). En el primer caso, el prototipo
incorpora los datos sintéticos de movilidad al módulo de optimización en
tiempo real para actualizar instantáneamente los ciclos semafóricos y
controlar el tráfico de forma proactiva. En el segundo caso, el sistema está
desconectado del mundo real permitiendo experimentar con estrategias de
control sin riesgo y a bajo costo. Aquí, los ingenieros de transporte pueden
configurar ``casos de estudio'' (escenarios como accidentes, construcciones
o eventos especiales) y evaluar el impacto de las estrategias de control sin
afectar la operación actual.'''

R12 = r'''% [AST-14] estratificacion: 2 intersecciones con camara / grafo de 5 nodos / red SUMO
% [GGG-13] STGCN y DCRNN expandidos; [GGG-15] ETL expandido; [AST-17] OSM
\begin{enumerate}
    \item \textbf{Red de múltiples intersecciones:} la arquitectura se
    extiende de una sola intersección a un grafo de \textbf{5~nodos}
    (2~intersecciones críticas de Cuenca con cámara propia y 3~nodos
    estimados), sobre la red de la ciudad reconstruida en SUMO. Un módulo de
    estimación espacio-temporal basado en STGCN (\textit{Spatio-Temporal Graph
    Convolutional Network}) y DCRNN (\textit{Diffusion Convolutional Recurrent
    Neural Network}) explota la correlación entre nodos vecinos para extender
    la estimación a las intersecciones sin cámara.

    \item \textbf{Fuentes de datos heterogéneas:} se integran
    simultáneamente conteos por visión por computadora y registros históricos
    de EMOV-EP / GAD~Cuenca, sobre la red vial abierta de
    OpenStreetMap~\cite{osm2023}, mediante un \textit{pipeline} ETL
    (\textit{Extract, Transform, Load}) que homogeneiza los flujos a
    granularidades de 1~min y 5~min, mejorando la cobertura espacial y
    temporal de la sombra digital en las intersecciones sin cámara.

    \item \textbf{Detectores reales compatibles con cualquier cámara:} se
    sustituyen los \textit{loops} inductivos simulados por un
    \textit{pipeline} de visión por computadora (YOLOv8 + ByteTrack) con
    proyección homográfica imagen--mundo, ejecutado en \textit{hardware} de
    borde (NVIDIA~Jetson~Orin~Nano), compatible con cualquier cámara IP
    estándar y validado con el \textit{dataset} \textit{Cuenca-ITS} construido
    en este proyecto.
\end{enumerate}'''

R13 = r'''En síntesis, las tres limitaciones identificadas en el trabajo previo
---movilidad sintética, visión restringida a una intersección y uso de
detectores inductivos simulados--- son abordadas de manera integral en el
presente proyecto. Esta evolución queda ilustrada en las
Figuras~\ref{fig:arq_base} y~\ref{fig:arq_propuesta}.

La Fig.~\ref{fig:arq_base} muestra el prototipo base: un bucle cerrado entre
el simulador SUMO (tráfico \emph{sintético}), detectores inductivos
\emph{simulados} y un controlador de ciclo fijo para una \emph{única}
intersección, sin retroalimentación desde el mundo físico real. Su principal
limitación es la imposibilidad de validar el control sobre condiciones reales
de demanda o tipologías vehiculares locales.

La Fig.~\ref{fig:arq_propuesta} ilustra la arquitectura propuesta: cámaras IP
reales con \textit{pipeline} YOLOv8+ByteTrack en borde aportan datos
microscópicos reales de 2~intersecciones; la red vial abierta (OpenStreetMap)
y los registros históricos (EMOV-EP) completan la cobertura; los flujos se
integran mediante fusión bayesiana en SynchroCity, que replica la operación de
un grafo de \emph{cinco nodos} (2~observados y 3~estimados) y ofrece un
entorno de evaluación de algoritmos CSA sobre datos reales. A diferencia del
prototipo base, el flujo de datos es estrictamente unidireccional (mundo real
hacia la SD), eliminando el riesgo de intervención sobre la infraestructura
física. El lazo trazado gris hacia el semáforo real señala la evolución futura
hacia un Gemelo Digital (GD) completo con control activo, fuera del alcance
del presente proyecto.'''

R15 = r'''% [GGG-17] leyenda reducida
\caption{Arquitectura propuesta de SynchroCity: detección por visión, fusión
         bayesiana multifuente y evaluación comparativa de algoritmos CSA
         sobre red de 5 nodos.}'''

R16 = r'''\subsection{Vacío de investigación}

% [AST-11] PRISMA simplificado -> PRISMA 2020
La revisión sistemática de literatura (protocolo PRISMA~2020) sobre
IEEE~Xplore, Scopus, ACM~DL y Web~of~Science identifica tres ejes temáticos
relevantes: visión por computadora aplicada al control vehicular, fusión de
datos heterogéneos para estimación de flujo y control semafórico adaptativo
basado en simulación.

% [GGG-37] ITS expandido en el titulo de la subseccion
\subsubsection{Control vehicular y visión por computadora en ITS (Sistemas Inteligentes de Transporte, SIT)}

% [GGG-20,21] YOLO y RF-DETR explicados; [AST-12] citas anacronicas (YOLOv3) reemplazadas
YOLO (\textit{You Only Look Once}) es una familia de detectores de objetos de
una sola etapa que procesan la imagen completa en un único paso de inferencia,
logrando alta velocidad sin sacrificar precisión. Variantes modernas como
YOLO-NAS~\cite{yolonas2023deci} y RF-DETR (\textit{Roboflow Detection
Transformer})~\cite{robinson2025rfdetr} ---este último basado en arquitectura
\textit{transformer}--- alcanzan latencias inferiores a 30~ms en
\textit{hardware} de borde con GPU, lo que los hace viables para aplicaciones
de conteo y clasificación en tiempo real. El rastreador
ByteTrack~\cite{zhang2022bytetrack} ---sucesor de esquemas con métrica de
apariencia como DeepSORT~\cite{wojke2017deepsort}--- mantiene la identidad de
los objetos ante oclusiones parciales mediante un mecanismo de doble
asociación que separa las detecciones de alta y baja confianza. No obstante,
la mayoría de los trabajos reportan resultados sobre \textit{datasets} de
países desarrollados; los conjuntos de datos de ciudades latinoamericanas
---con mezcla de tipologías vehiculares (automóviles, motocicletas,
triciclos, buses)--- son escasos o inexistentes.

\subsubsection{Fusión de datos heterogéneos en redes urbanas}

% [GGG-14] APIs expandido; [GGG-13,19] LSTM, GRU, STGCN y DCRNN expandidos;
% [GGG-22] "de una" eliminado
La fusión de datos de tráfico combina habitualmente fuentes de distinta
granularidad: \textit{APIs} [del inglés \textit{Application Programming
Interface}] comerciales (Google~Traffic, TomTom~Flow) que ofrecen cobertura
amplia a nivel de segmento de calle con resolución temporal de
segundos~\cite{mishra2018google, garciaramirez2020google}, y registros
históricos municipales (hojas de aforo, contadores de bucle) con mayor
precisión pero disponibilidad discontinua. Los modelos espacio-temporales más
representativos ---LSTM (\textit{Long Short-Term Memory}), GRU
(\textit{Gated Recurrent Unit}), STGCN (\textit{Spatio-Temporal Graph
Convolutional Network}) y DCRNN (\textit{Diffusion Convolutional Recurrent
Neural Network})--- han demostrado mejorar la precisión de la predicción de
flujo respecto a modelos puramente temporales~\cite{yu2018stgcn,
li2018dcrnn}. Sin embargo, pocos trabajos integran simultáneamente las tres
fuentes (visión, APIs, histórico) y, entre los trabajos verificados hasta
ahora (Tabla~\ref{tab:comparacion_lit}), ninguno valida el
\textit{pipeline} de fusión sobre una red real en ciudades intermedias
suramericanas; el OE1 confirmará esta brecha con la revisión completa.

'''

R16b = r'''
La pregunta de investigación se sintetiza en:
% [GGG-25] "sustentada en fusion bayesiana de datos heterogeneos" (sin "la")
\textit{¿En qué medida una sombra digital sustentada en fusión bayesiana de
datos heterogéneos puede caracterizar con fidelidad el estado de la red vial
de Cuenca y constituirse en entorno de evaluación de algoritmos de control
semafórico adaptativo, reduciendo el retraso vehicular y la huella de
carbono respecto al control de tiempo fijo?} El presente proyecto aborda esta
pregunta implementando la plataforma SynchroCity sobre un grafo de cinco nodos
de la ciudad de Cuenca (2~intersecciones instrumentadas y 3~nodos estimados),
integrando un módulo de fusión de datos espacio-temporal y evaluando
controladores adaptativos validados por co-simulación.
'''

R18 = r'''\section{Objetivos}

\subsection{Objetivo General}

% [GGG-24] "Desarrollar" en lugar de "Diseñar e implementar"
Desarrollar \textbf{SynchroCity}, una sombra digital de tráfico urbano para
la ciudad de Cuenca, sustentada en fusión bayesiana de datos heterogéneos
(visión por computadora, datos abiertos de red vial y registros históricos
municipales), que caracterice la congestión vehicular en intersecciones
críticas y sirva como entorno de evaluación comparativa de algoritmos de
control semafórico adaptativo.

\subsection{Objetivos Específicos}

\begin{itemize}
    % [AST-11] PRISMA 2020; [GGG-26] OE1 se conserva (ver nota al final de la lista)
    \item \textbf{OE1.} Realizar la revisión sistemática del estado del arte
    sobre sombras digitales aplicadas al tráfico urbano, visión por
    computadora para detección vehicular, fusión de datos heterogéneos en
    ITS y control semafórico adaptativo, aplicando el protocolo
    \textbf{PRISMA~2020} sobre las bases de datos académicas: IEEE~Xplore,
    Scopus, ACM~DL y Web~of~Science.

    % [GGG-27,29] "Desarrollar" (se elimino la frase redundante); [AST-1,14] 2 intersecciones
    \item \textbf{OE2.} Desarrollar un módulo de visión por computadora para
    detección, clasificación y conteo de vehículos en \textbf{2~intersecciones
    críticas de Cuenca instrumentadas con cámara propia}, construyendo el
    \textit{dataset} \textit{Cuenca-ITS} ($\geq$\,3\,000~fotogramas anotados) y
    alcanzando un error de conteo CPE~$\leq$\,5\,\% en hora pico.

    % [GGG-28,30] "Desarrollar"; umbral MAPE fuera del enunciado (queda en los criterios de exito)
    % [AST-2] grafo hibrido de 5 nodos; validacion leave-one-out
    \item \textbf{OE3.} Desarrollar el modelo de fusión bayesiana y estimación
    espacio-temporal sobre un \textbf{grafo híbrido de 5~nodos} (2~nodos
    directamente observados y 3~nodos estimados con regresión sobre los
    históricos de EMOV-EP), validado mediante \textit{leave-one-out} en los
    nodos de observación directa.

    \item \textbf{OE4.} Desarrollar el co-simulador SUMO/TraCI de la red de
    Cuenca a partir de OpenStreetMap~\cite{osm2023}, calibrado con los
    conteos reales de la sombra digital~(SD) e incorporando el proceso de
    decisión de Markov (MDP) del agente de aprendizaje por refuerzo con
    restricciones de seguridad.

    % [AST-15] OE de evaluacion de los algoritmos CSA (restituido)
    \item \textbf{OE5.} Evaluar y comparar el desempeño de tres esquemas de
    control ---tiempo fijo (línea base), Webster~dinámico y agente de
    aprendizaje por refuerzo (PPO/DQN)--- sobre la sombra digital, en métricas
    de retraso medio (s/veh), longitud de cola (m) y emisiones de
    CO$_2$ (g/km), verificando la hipótesis mediante prueba de Wilcoxon
    pareada ($\alpha = 0{,}05$), e incluyendo un estudio de ablación que
    cuantifique la robustez del sistema ante la ausencia de cada fuente de
    datos.

    % [GGG-31] OE6: "Publicar y transferir" (antes "Difundir")
    \item \textbf{OE6.} Publicar y transferir los resultados mediante al menos
    un artículo en revista Q1/Q2 y una ponencia en conferencia internacional
    (VEHITS~2027 / IEEE~ITSC~2027), depositando el código fuente, los modelos
    y el \textit{dataset} \textit{Cuenca-ITS} en un repositorio público
    reproducible, y socializando los hallazgos con EMOV-EP y el GAD~Cuenca.
\end{itemize}

% [GGG-26] nota aclaratoria sobre la conservacion del OE1
\noindent\textit{Nota sobre el OE1.} Aunque en los trabajos de investigación
la revisión de la literatura suele quedar implícita, se conserva como objetivo
específico explícito porque el protocolo PRISMA~2020 produce entregables
tangibles (la matriz de revisión comparativa y el diagrama de flujo) y su
ejecución formal es exigida por el reglamento de la MCIE.
% (confirmar la referencia al reglamento antes de entregar; proviene del informe GGG, punto 26)
'''

R19 = r'''\section{Materiales y Métodos}

La metodología se organiza en seis fases articuladas con los objetivos
específicos.

% [AST-11] PRISMA 2020 con diagrama de flujo de 4 fases
\subsection{Fase 1 — Revisión del estado del arte (OE1)}

Se aplicará el protocolo \textbf{PRISMA~2020}~\cite{page2021prisma} sobre las
bases IEEE~Xplore, Scopus, ACM~DL y Web~of~Science, con cadenas de búsqueda
que combinan los descriptores: \textit{digital shadow}, \textit{digital twin},
\textit{traffic signal control}, \textit{computer vision}, \textit{data
fusion}, \textit{ITS}, \textit{adaptive signal control}, \textit{Bayesian
fusion}, \textit{reinforcement learning}, \textit{SUMO}. El flujo de selección
seguirá las cuatro fases del diagrama PRISMA~2020 (identificación, cribado de
título y resumen, elegibilidad de texto completo e inclusión;
Fig.~\ref{fig:prisma}), documentando la razón de cada artículo descartado en
la fase de texto completo. Los criterios de inclusión considerarán: tipo de
sensor, técnicas de fusión empleadas, métricas reportadas y viabilidad de
replicación. Los productos de esta fase son una matriz de revisión
comparativa, el diagrama de flujo PRISMA~2020 y la sección de antecedentes del
artículo científico.

% [AST-1,14] 2 intersecciones con camara propia
\subsection{Fase 2 — Visión por computadora para conteo vehicular (OE2)}

\subsubsection{Adquisición de datos}

Se trabajará con \textbf{2~intersecciones críticas de Cuenca} instrumentadas
con cámara propia (e.g., Av.~de las Américas + Ordóñez~Lasso, Huayna~Cápac +
Gran~Colombia), seleccionadas en coordinación con EMOV-EP. Adicionalmente, si
EMOV-EP facilita acceso a una cámara municipal existente en un tercer punto,
se instrumentará como tercer nodo de observación directa. La fuente de video
combinará cámaras IP propias (resolución mínima 1080p, 25~fps) y grabaciones
obtenidas vía convenio institucional con las cámaras municipales.

% [GGG-40] MQTT y Kafka descritos
El flujo de datos desde las cámaras hacia el sistema de procesamiento se
gestionará mediante MQTT (\textit{Message Queuing Telemetry Transport},
protocolo de mensajería liviano para IoT) o Apache Kafka (plataforma de
transmisión de datos distribuida de alta capacidad), según el volumen y la
latencia requeridos en cada intersección. Con estas imágenes se construirá el
\textit{dataset} \textit{Cuenca-ITS} mediante anotación semi-automática con
RoboFlow, VGGAnnotator y SAM, etiquetando al menos las clases: automóvil,
camioneta, bus, motocicleta y triciclo.

\subsubsection{Preprocesamiento (procesamiento de señales e imágenes)}

% [GGG-32] cv2.findHomography reemplazado por lenguaje descriptivo
El preprocesamiento incluirá: normalización de iluminación (CLAHE,
corrección gamma), separación espacial y temporal de carriles, reducción de
ruido (filtro Wiener, NLF) y desentrelazado para video entrelazado. Se
calculará la matriz de transformación perspectiva (homografía plana) que mapea
trayectorias en coordenadas imagen a coordenadas métricas reales en el plano
de la calzada, siguiendo la metodología de~\cite{quito2025gemelos}. La matriz
homográfica $\mathbf{H}$ de ocho grados de libertad se estima a partir de
correspondencias punto a punto entre el plano imagen y el plano físico. Se
definirán máscaras de regiones de interés (ROI) y líneas virtuales de conteo
por carril.

@@HOMOG@@
\subsubsection{Detección y seguimiento}

% [GGG-33] OSNet; [GGG-34] TensorRT; [AST-12] citas de detectores/rastreador
Para la detección se compararán tres arquitecturas: YOLOv8x~\cite{ultralytics2023yolov8},
YOLO-NAS~\cite{yolonas2023deci} y RF-DETR~\cite{robinson2025rfdetr}, todas
ajustadas sobre \textit{Cuenca-ITS}. Para el seguimiento persistente se
utilizará ByteTrack~\cite{zhang2022bytetrack} con re-identificación mediante
OSNet (\textit{Omni-Scale Feature Learning for Person Re-Identification}), red
de re-identificación visual usada junto con ByteTrack, cuando el
\textit{hardware} lo permita. La inferencia en borde se ejecutará en
NVIDIA~Jetson~Orin~Nano~(8~GB) con conversión a TensorRT (biblioteca de
optimización de inferencia de NVIDIA para \textit{hardware} de borde) para
maximizar el rendimiento. Las métricas de evaluación serán: mAP50, MOTA, IDF1
y CPE por intersección.

@@ETICA@@
% [AST-2,14] grafo hibrido 2 + 3 nodos; ARIMA como alternativa
\subsection{Fase 3 — Estimación espacio-temporal y fusión de datos heterogéneos (OE3)}

\subsubsection{Fuentes, ETL y arquitectura de fusión bayesiana}

% [GGG-15] ETL expandido
La fusión integra dos flujos de datos de distinta granularidad y procedencia
sobre la red vial abierta de OpenStreetMap~\cite{osm2023}, que aporta la
topología del grafo. Un \textit{pipeline} ETL (\textit{Extract, Transform,
Load}) homogeneiza todas las señales a intervalos de 1~min y 5~min por nodo
antes de ingresarlas al modelo de fusión:

\begin{itemize}
    \item \textit{Visión por computadora, nodos de observación directa (2):}
    los conteos $q_{\text{vis},i}(t)$ y velocidades medias por carril se
    obtienen del \textit{pipeline} YOLOv8+ByteTrack (Fase~2) en las
    2~intersecciones con cámara propia. Su varianza de ruido
    $\sigma^2_{\text{vis}}$ se estima empíricamente sobre el \textit{dataset}
    \textit{Cuenca-ITS}, evaluando el error de conteo CPE en sesiones de
    validación con aforo manual.

    \item \textit{Datos históricos municipales y nodos estimados (3):}
    registros de aforo de la DGM / EMOV-EP, planes semafóricos, incidentes
    viales, eventos del calendario municipal y GPS de buses del SIT (cuando
    estén disponibles) se utilizan para construir la distribución
    \textit{a priori} del estado del tráfico y estimar la varianza de fondo
    $\sigma^2_{\text{hist}}$ por período estacional. Para los 3~nodos sin
    cámara propia, la demanda se estima mediante \textbf{regresión lineal
    múltiple o kriging espacio-temporal} sobre los conteos históricos de
    EMOV-EP, explotando la correlación con los 2~nodos observados; la varianza
    de estimación $\sigma^2_{\text{est}}$ se caracteriza por franja horaria.
    Si el error de estimación supera MAPE~$>$\,15\,\%, se evaluará sustituir
    STGCN/DCRNN por ARIMA multivariado, dada la limitada cantidad de nodos.
\end{itemize}

\noindent\textbf{Nivel~1 — Ponderación bayesiana por incertidumbre.}\enspace
Para cada nodo $i$ y ventana temporal $t$, el flujo fusionado se calcula como
media ponderada por precisión:
\begin{equation}
    \hat{q}_i(t) \;=\;
    \frac{w_{\text{vis}}\,q_{\text{vis},i}(t)
        + w_{\text{hist}}\,q_{\text{hist},i}(t)}
         {w_{\text{vis}} + w_{\text{hist}}},
    \qquad w_k = \frac{1}{\sigma^2_k}
\end{equation}
donde los pesos $w_k$ son inversamente proporcionales a la varianza de cada
fuente caracterizada en el período de calibración. Si una fuente no está
disponible su peso se fija a cero y los restantes se renormalizan
automáticamente, garantizando la \textit{degradación controlada}: la réplica
virtual mantiene una estimación coherente del tráfico aunque alguna fuente
falle.

% [AST-2] justificacion de la validacion leave-one-out y alternativa ARIMA
\noindent\textbf{Nivel~2 — Estimación espacio-temporal.}\enspace
El grafo $G=(V,E)$ con $|V|=5$ nodos (2~observados y 3~estimados) y aristas
definidas por adyacencia vial sobre la red de OpenStreetMap alimentará el
modelo STGCN~\cite{yu2018stgcn} (o DCRNN~\cite{li2018dcrnn}) con los flujos
fusionados disponibles, infiriendo el estado de los nodos no observados
mediante la correlación espacio-temporal entre vecinos; si el tamaño del grafo
resulta insuficiente estadísticamente, se recurrirá a kriging espacio-temporal
o a ARIMA multivariado. La validación se realizará mediante
\textit{leave-one-out} (LOO): se excluye uno de los 2~nodos observados del
entrenamiento y se predice su flujo únicamente a partir del nodo restante y
los históricos; el MAPE resultante debe ser $\leq$\,15\,\% frente al
\textit{ground-truth} de visión.

@@GT@@
\noindent\textbf{Métricas de calidad.}\enspace
MAE, RMSE y MAPE del flujo estimado respecto al \textit{ground-truth} de
visión en los nodos de observación directa; latencia extremo-a-extremo del
\textit{pipeline}; e incremento de varianza estimada al retirar sucesivamente
cada fuente, verificando el comportamiento de degradación controlada.

\subsection{Fase 4 — Co-simulación SUMO/TraCI y calibración (OE4)}

% [AST-17] red vial desde OpenStreetMap (licencia ODbL) importada con netconvert
% [GGG-39] GEH definido con su formula
La red vial de Cuenca se reconstruirá en SUMO a partir de
OpenStreetMap~\cite{osm2023} con \texttt{netconvert -{}-osm-files}, con
refinamiento de geometría y asignación de demanda calibrada con los conteos
reales de la SD. La interfaz Python-SUMO se instrumenta vía TraCI/LibSUMO; la
telemetría de simulación se difunde por WebSocket hacia la capa de
visualización interactiva de SynchroCity. Las series de flujo de la sombra
digital se publican a un bróker MQTT/Kafka que las distribuye simultáneamente
al evaluador de algoritmos y al módulo de visualización en navegador web. La
red se calibrará mediante recocido simulado (\textit{Simulated Annealing}),
ajustando los parámetros de comportamiento del conductor hasta que el GEH
(\textit{Geoffrey E. Havers statistic}, índice de bondad de ajuste para flujos
de tráfico definido como $\text{GEH}=\sqrt{2(M-C)^2/(M+C)}$, con $M$ el flujo
modelado y $C$ el contado)~$\leq$\,5 para al menos el 85\,\% de los aforos de
referencia.

@@MDP@@
@@FASE5@@
@@FASE6@@
'''

R20 = r'''    % [AST-17] Google Maps reemplazado por OpenStreetMap + EMOV-EP
    \item \textbf{Datos y fuentes abiertas:} OpenStreetMap~\cite{osm2023}
    (licencia ODbL) para la topología vial; datos históricos de la DGM /
    EMOV-EP vía convenio institucional, tomando como insumo inicial los
    conteos de movilidad 2023 de la Dirección de Movilidad--EMOV~EP
    publicados como datos abiertos~\cite{conteos2023cuenca}; y cámaras IP
    propias del proyecto para las 2~intersecciones instrumentadas.'''

LIMIT = r'''
% [AST-3,5,7,8,4] Limitaciones declaradas explicitamente
\subsection*{Limitaciones}

\begin{itemize}
    \item \textit{Alcance:} la sombra digital se valida sobre 2~intersecciones
    con cámara propia y un grafo de 5~nodos; los 3~nodos estimados dependen de
    la calidad de los históricos de EMOV-EP y de la regresión utilizada, por lo
    que los resultados no se extrapolan a toda la ciudad.
    \item \textit{Error compuesto del \textit{ground-truth}:} la cadena aforo
    manual $\rightarrow$ visión $\rightarrow$ estimación espacio-temporal
    acumula un error total aproximado de
    $\sqrt{5^2+15^2}\approx 15{,}8\,\%$ en el mejor caso.
    \item \textit{Webster:} la fórmula es válida solo para grado de saturación
    $x<0{,}85$; para $x\geq0{,}85$ se adopta el ciclo máximo con reparto
    proporcional del verde, lo que constituye una limitación del modelo.
    \item \textit{Línea base SCATS:} no se compara directamente con SCATS por
    la indisponibilidad de los datos del sistema propietario; Webster dinámico
    actúa como \emph{proxy} del control clásico.
    \item \textit{Homografía planar:} sobre topografía andina el error de
    posición está acotado por la pendiente de cada intersección; si supera
    0,8~m se adopta calibración PnP.
    \item \textit{Emisiones:} la reducción de CO$_2$ queda condicionada a la
    validación con el modelo HBEFA~4.2 ajustado a la flota y la altitud de
    Cuenca.
\end{itemize}

'''

# ---------------------------------------------------------------- ensamblado
def rep(a, b, new):
    """reemplaza las lineas a..b (1-indexadas, inclusive) de la base"""
    return (a, b, new)

blocks = [
    rep(62, 63, R1), rep(81, 82, R2), rep(127, 150, R3), rep(169, 183, R4), rep(193, 202, R5),
    rep(224, 252, R6), rep(360, 366, R8), rep(408, 414, R9), rep(424, 437, R10), rep(449, 472, R12),
    rep(474, 498, R13), rep(558, 563, R15),
]

# Vacio: 568..616 (hasta el final del bloque CSA) y 618..627 (pregunta)
csa_v4 = v4blk('\\subsubsection{Control semafórico adaptativo basado en simulación}', '% [COR-1.3] Aclaración sobre ausencia de SCATS')
scats_v4 = v4blk('% [COR-1.3] Aclaración sobre ausencia de SCATS', 'La pregunta de investigación se sintetiza en:')
blocks.append(rep(568, 627, R16 + csa_v4 + '\n' + scats_v4 + R16b))

tabla_v4 = between(v4, '% [ACT-2026-09] Tabla comparativa reconstruida', '\\end{table}', include_end=True) + '\n'
blocks.append(rep(630, 672, tabla_v4))
blocks.append(rep(677, 716, R18))

homog = v4blk('% [COR-1.8] Error de homografía', '\\subsubsection{Detección y seguimiento}')
etica = v4blk('% [COR-3.3] Consideraciones éticas', '% [COR-1.2] Fase 3')
gt = v4blk('% [COR-1.7] Jerarquía ground-truth', '% [COR-1.6, 1.3, 1.4, 1.5] Fase 4')
mdp = v4blk('\\subsubsection*{Especificación formal del MDP', '\\subsection{Fase 5')
fase5 = v4blk('\\subsection{Fase 5', '% [COR-2.4] Venues 2027')
fase6 = v4blk('% [COR-2.4] Venues 2027', PCT + '\n% Recursos disponibles')
R19f = (R19.replace('@@HOMOG@@\n', homog + '\n').replace('@@ETICA@@\n', etica + '\n')
        .replace('@@GT@@\n', gt + '\n').replace('@@MDP@@\n', mdp + '\n')
        .replace('@@FASE5@@\n', fase5 + '\n').replace('@@FASE6@@\n', fase6))
blocks.append(rep(722, 892, R19f))
blocks.append(rep(910, 912, R20))

crono = between(v4, '\\begin{longtable}{p{0.4cm} p{0.7cm}', '\\end{longtable}')
i2 = v4.index('\\end{longtable}', v4.index('\\end{longtable}', v4.index('\\begin{longtable}{p{0.4cm} p{0.7cm}')) + 10) + len('\\end{longtable}')
crono = v4[v4.index('\\begin{longtable}{p{0.4cm} p{0.7cm}'):i2] + '\n\n'
crit = v4blk('% [COR-1.9] Renombrado de "Resultados Esperados"', PCT + '\n% Declaración')
blocks.append(rep(929, 1031, crono + crit + LIMIT))

anexo = v4blk('\\paragraph{Protocolo de selección.}')
blocks.append(rep(1136, 1537, '\n' + anexo))

# aplicar de abajo hacia arriba
lines = base[:]
for a, b, new in sorted(blocks, key=lambda x: -x[0]):
    lines[a - 1:b] = new.rstrip('\n').split('\n')
txt = '\n'.join(lines)

# ---------------------------------------------------------------- reemplazos puntuales
def sub(old, new, count=1):
    global txt
    n = txt.count(old)
    assert n == count, f'{n} coincidencias (esperadas {count}) de: {old[:70]!r}'
    txt = txt.replace(old, new)

sub('\\usepackage{comment}\n',
    '\\usepackage{comment}\n\\usepackage{placeins}\n'
    '\\addto\\captionsspanish{\\renewcommand{\\tablename}{Tabla}}\n'
    '% babel-spanish: \\% dentro de modo matematico (evita "Incompatible glue units")\n'
    '\\AtBeginDocument{\\DeclareRobustCommand{\\%}{\\ifmmode\\mathchar"0025\\relax\\else\\char37\\relax\\fi}}\n'
    '% Datos personales: se leen de datos_personales.tex (local, no versionado)\n'
    '\\InputIfFileExists{datos_personales}{}{%\n'
    '  \\providecommand{\\cedulaEstudiante}{[cédula: completar en datos\\_personales.tex]}%\n'
    '  \\providecommand{\\telefonoEstudiante}{[teléfono: completar en datos\\_personales.tex]}}\n')
sub('\\cite{10.1145/3551663.3558686}', '\\cite{barbecho2022privacy}')
sub('\\cite{its_controlsemaforicoadaptativo, app12094147, app15137195}', '\\cite{gartner2001opac, noaeen2022rl}')
sub('~\\cite{Kritzinger2018DS}', '~\\cite{kritzinger2018digital}', 0) if False else None
sub('\\cite{Dembski2020DT, app15137195, Fuller2020DT, masreferenciasDTs}', '\\cite{Dembski2020DT, Fuller2020DT}')
sub('\\cite{BARBECHOBAUTISTA20221, URQUIZAAGUIAR2020102217}', '\\cite{lopez2018sumo, quito2025gemelos}')
# Fig. 1 y Fig. 4
sub('(goog2) {Google Traffic};', '(goog2) {OSM + EMOV-EP};')
sub('(apis)  {Google Maps\\\\/ Waze};', '(apis)  {OpenStreetMap\\\\(red vial)};')
sub('(sumo) {SynchroCity\\\\($\\geq$5 intersec.)};', '(sumo) {SynchroCity\\\\(5 nodos)};')
sub('datos multifuente hacia SynchroCity (monitoreo pasivo).}',
    'datos multifuente hacia SynchroCity (monitoreo pasivo). A diferencia del\n'
    '             Gemelo Digital (GD), no existe lazo de actuación sobre el\n'
    '             semáforo real.}')
# Intro: nucleo de la SD sin Google Maps/Waze; referencia narrativa a la Fig. 2
sub('mientras que las lecturas en tiempo real de Google Maps/Waze y del módulo de\nvideovigilancia actúan como evidencia',
    'mientras que las lecturas en tiempo real del módulo de videovigilancia\nactúan como evidencia')
sub('El núcleo de la SD es el Modelo de Fusión de Datos (ver\nFig.~\\ref{fig:dt_arq_vigi}), que integra las salidas ponderadas de los tres\n\\textit{pipelines}',
    'El núcleo de la SD es el Modelo de Fusión de Datos (ver\nFig.~\\ref{fig:dt_arq_vigi}, cuya fila superior corresponde a OpenStreetMap, la\ncentral a los históricos municipales de la DGM y la inferior a las cámaras),\nque integra las salidas ponderadas de los tres \\textit{pipelines}')
# Trabajos previos: SUMO expandido, zhou
sub('tráfico sintético generado por SUMO (sin', 'tráfico sintético generado por SUMO (\\textit{Simulation of Urban MObility}) (sin')
sub('~\\cite{zhou2025digital}', '', 0) if False else None
# [AST-18c] 'sombra digital (SD)' como termino unico (se elimina 'replica virtual')
sub('la fidelidad de\nla réplica virtual', 'la fidelidad de\nla sombra digital')
sub('La réplica virtual mantiene así', 'La sombra digital mantiene así')
sub('la réplica\nvirtual mantiene', 'la sombra\ndigital mantiene')
# Anexo
sub('\\subsection*{Anexo~1: Revisión Sistemática de Literatura}', '\\subsection*{Anexo~1: Revisión Sistemática de Literatura (PRISMA~2020)}')

# [ronda 1, #3] Fig. 4: la flecha de Históricos ya no se solapa con la caja (traido de Nueva carpeta/sombra_digital.tex)
sub('  \\node[box, fill=yellow!15, below=0.8cm of yolo] (hist)  {Históricos\\\\EMOV-EP};\n'
    '  \\node[box, fill=purple!15, right=1.0cm of yolo] (fusion){Fusión\\\\Bayesiana};\n'
    '  \\node[box, fill=orange!25, right=1.0cm of fusion](sumo) {SynchroCity\\\\(5 nodos)};\n',
    '  \\node[box, fill=purple!15, right=1.0cm of yolo] (fusion){Fusión\\\\Bayesiana};\n'
    '  \\node[box, fill=orange!25, right=1.0cm of fusion](sumo) {SynchroCity\\\\(5 nodos)};\n'
    '  \\node[box, fill=yellow!15, below=0.8cm of sumo] (hist)  {Históricos\\\\EMOV-EP};\n')
sub('\\draw[arr] (hist)   -| ([xshift= 5pt]fusion.south);',
    '\\draw[arr] (hist.south) -- +(0,-0.3) -| ([xshift=5pt]fusion.south);')
# Firma del estudiante en la Declaración (imagenes/firma.png es local y no se versiona; si falta, se omite)
sub('\\vspace{3cm}\n\n\\begin{center}\n    \\underline{\\hspace{7cm}} \\\\[0.3cm]\n    \\textbf{Efrain Adolfo Alvarado Plasencia}',
    '\\vspace{3cm}\n\n\\IfFileExists{imagenes/firma.png}{%\n\\begin{figure}[h]\n    \\centering\n    \\includegraphics[width=0.3\\linewidth]{imagenes/firma.png}\n    \\vspace{-2cm}\n\\end{figure}}{}\n\n\\begin{center}\n    \\underline{\\hspace{7cm}} \\\\[0.3cm]\n    \\textbf{Efrain Adolfo Alvarado Plasencia}')

# cursivas: real-time, hardware, pipeline, offline (fuera de \textit{} y de comentarios/etiquetas)
def italicize(t):
    out = []
    for ln in t.split('\n'):
        if ln.lstrip().startswith('%'):
            out.append(ln); continue
        for w in ['pipelines', 'pipeline', 'hardware', 'real-time']:
            ln = re.sub(r'(?<![\\A-Za-z{-])(?<!textit\{)(?<!emph\{)(?<!texttt\{)\b' + w + r'\b(?![}A-Za-z-])', r'\\textit{' + w + '}', ln)
        out.append(ln)
    return '\n'.join(out)
txt = italicize(txt)

open(OUT + BS + 'MCIE_Efrain_Alvarado_Final_4_corregido.tex', 'w', encoding='utf-8', newline='\n').write(txt)
print('OK: escritas', len(txt.split('\n')), 'lineas')

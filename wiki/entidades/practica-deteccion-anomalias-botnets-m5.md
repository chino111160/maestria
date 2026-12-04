---
tipo: entidad
modulo: [M5]
tags: [redes-complejas, centralidad, deteccion-de-anomalias, botnets, sir, resiliencia, louvain, iot-23, mirai, zeek, ciberseguridad, networkx]
fecha_creacion: 2026-12-03
fecha_actualizacion: 2026-12-04
fuentes: 2
estado: activo
---

# Práctica de M5: detección de anomalías y botnets en grafos

Son dos documentos de la U. Cuenca. El primero es el **enunciado de la práctica** de la Unidad 1. El segundo, un **informe técnico** que lleva la misma idea a tráfico real: un millón de flujos de una botnet IoT. Los dos son PDF escaneados, sin texto extraíble, así que se leyeron como imágenes.

**Fuentes** en `M5_Redes Complejas/`:

| Archivo | Fecha | Páginas | Contenido |
|---|---|---|---|
| `Deteccion de Anomalias/documentos/proyecto-Unidad1.pdf` | 29-abr-2026 | 20 | Enunciado: «Detección de anomalías en redes. Métricas de centralidad en grafos». La copia idéntica (mismo MD5) que había en la raíz de M5 está en `reciclaje/` desde el 2026-12-04 |
| `Detecccion de botnets.pdf` (así, con tres «c») | 11-may-2026 | 16 | Reporte técnico: «Detección de botnets. Centralidad y comunidades en grafos», hecho con Python, NetworkX, Louvain y los registros `conn.log.labeled` de Zeek |

Ninguno de los dos indica autor. Los scripts en Julia de [[proyecto-julia-deteccion-anomalias-redes]] **resuelven este enunciado**: tienen las mismas partes, la misma red corporativa de ejemplo y llegan hasta la pregunta P15.

## 1. El enunciado (`proyecto-Unidad1.pdf`)

**Objetivos de aprendizaje (OA-1 a OA-6):**
- modelar una red como grafo con NetworkX;
- calcular grado, intermediación (*betweenness*), cercanía (*closeness*) y PageRank;
- detectar anomalías con la puntuación z;
- simular la propagación de malware con un modelo SIR;
- encontrar nodos de articulación y puentes;
- proponer medidas de protección (*hardening*) y redundancia.

**Escenario.** Una red corporativa de **20 nodos**: firewall, 4 routers (Core, DMZ, LAN-A y LAN-B), servidores web, de base de datos, de correo y SIEM, PC, impresora y 2 dispositivos IoT. Tiene **23 aristas** con peso en Mbps.

| Parte | Qué se hace | Parámetros |
|---|---|---|
| 1. Grafo | Construirlo y medir la densidad | P1–P2: qué significa la densidad; versión dirigida |
| 2. Centralidad | Grado, intermediación, cercanía y PageRank (α = 0.85); los 5 primeros por intermediación | P3–P5: por qué el Router-Core es el más intermediario sin ser el de mayor grado; clustering |
| 3. Anomalías | *Score* = 0.5·intermediación + 0.3·grado + 0.2·PageRank; anómalo si **z > 1.5** | P6–P7: umbral 2.0; añadir la cercanía |
| 4. SIR | Simulación estocástica sobre el grafo desde IoT-Device1, con β = 0.3, γ = 0.1 (R₀ = 3) y 20 pasos | P8–P10: empezar en el Router-Core; barrer β; cuarentena en el paso 5 |
| 5. Resiliencia | Nodos de articulación, puentes y efecto de quitar el Router-Core | P11–P12: hosts aislados; aristas mínimas para que sea 2-arista-conexo |
| Extra: botnet | 5 bots formando un grafo completo con 2 aristas hacia afuera; Louvain y clustering | P13–P15: qué métrica separa mejor; alerta con clustering > 0.8, intermediación externa < 0.01 y grado externo < 2 |

**Rúbrica:**
- grafo, 15 %;
- centralidad, 20 %;
- anomalías, 20 %;
- SIR, 20 %;
- resiliencia, 15 %;
- respuestas escritas, 10 %.

**Entrega:** `practica_redes_[apellido].py`, un PDF con las respuestas (al menos 3 párrafos por pregunta) y las figuras. Plazo: una semana.

**Datasets recomendados** (ambos de Stratosphere, CTU Praga):
- Opción A: **CTU-13**, escenarios 10 y 11, botnet Rbot que recibe órdenes por IRC; flujos en formato Argus `binetflow`.
- Opción B: **IoT-23**, `capture-1-1`, botnet Mirai; registros `conn.log.labeled` de Zeek.

Además trae una tabla de alternativas:
- listas para armar el grafo: CIC-IDS2017/2018 y Bot-IoT (UNSW);
- PCAP sin procesar: MCFP, N-BaIoT e ISOT Botnet.

**Referencias:** Barabási, *Network Science*; Newman, *Networks*; NetworkX (SciPy 2008); Chakrabarti et al. 2008 (umbral epidémico); Strogatz 2001; Boccaletti 2006; García et al. 2020 (IoT-23).

### Verificación del enunciado (2026-12-03)

Se reprodujo el código con NetworkX.

**Coincide:**
- 20 nodos, 23 aristas y densidad 0.1211;
- los 5 primeros por intermediación, con los mismos valores de grado, intermediación y cercanía;
- media y desviación del *score*: μ = 0.0959 y σ = 0.1459, con umbral 0.3148;
- los tres anómalos: Router-Core (z = 2.71), LAN-B (2.50) y LAN-A (1.71);
- 3 nodos de articulación y 13 puentes.

**Errores en las salidas «esperadas» del enunciado:**
1. **El Router-Core tiene grado 5**, no 4. Sus vecinos son el firewall, DMZ, LAN-A, LAN-B y el SIEM.
2. **Al quitar el Router-Core quedan 4 componentes, con tamaños [8, 6, 4, 1]**, no 3 de [9, 7, 2]. El firewall queda aislado, y la DMZ con el SIEM y los servidores web y de correo forman un bloque de 4. Los tamaños del enunciado suman 18, pero quedan 19 nodos.

**Incoherencias menores:**
- dice «13 preguntas», pero numera de P1 a P15;
- el PageRank de Router-DMZ sale 0.057, no 0.0341 (NetworkX usa el peso por defecto);
- la fórmula del SIR del marco teórico es de campo medio (con kᵢ y R₀ = β/γ), pero el código es una simulación nodo a nodo. En un grafo, el umbral epidémico depende de la estructura, no solo de β/γ: en redes libres de escala tiende a 0, como dice la nota del propio enunciado.

## 2. El informe con tráfico real (`Detecccion de botnets.pdf`)

**Dataset:** IoT-23, captura **CTU-IoT-Malware-Capture-34-1**.
- **Mirai** haciendo escaneo horizontal por Telnet, el 9-may-2018, durante más de 3 h;
- **1 008 757 flujos** (148 MB);
- IP infectada conocida: `192.168.100.103`;
- etiquetas `Malicious`/`Benign` y una subetiqueta en `detailed-label` (por ejemplo `PartOfAHorizontalPortScan`);
- el *parser* tolera que los tres últimos campos vengan separados por espacios en vez de tabuladores.

**Arquitectura.** `main.py`, una interfaz de línea de comandos (por defecto: 100 000 flujos, umbral 0.55 y los 20 primeros), y cuatro módulos:
- `parser.py`: lectura en *streaming* a una *dataclass* `Flow` de 15 campos;
- `graph_builder.py`: un `DiGraph` con peso, bytes, puertos únicos y flujos maliciosos por arista;
- `detector.py`;
- `evaluator.py`: ROC-AUC, PR-AUC y matriz de confusión.

**Método:**
- cada flujo de u a v por el puerto p suma 1 al peso, suma los bytes y añade p a los puertos de la arista;
- el grafo queda en **602 833 nodos y 612 109 aristas**, con densidad 1.68·10⁻⁶;
- la intermediación se **aproxima por muestreo** (`k = 500`, `seed = 42`), porque la exacta es O(|V||E|);
- Louvain (`python-louvain`) se aplica sobre la versión no dirigida, sumando los pesos de ida y vuelta;
- la **puntuación de sospecha** combina cuatro señales normalizadas: `0.45·fan-out + 0.25·asimetría salida/entrada + 0.20·escaneo horizontal + 0.10·PageRank`. El *fan-out*, o grado de salida, es la cantidad de destinos distintos. Los pesos son heurísticos: el *fan-out* pesa más porque es la firma del escáner, y PageRank pesa menos porque se confunde con servicios legítimos como DNS o NTP.

**Resultados:**
- `192.168.100.103` queda **primera con 0.98**, con grado de salida 597 106, PageRank 0.021 y puerto 23. Las siguientes IP tienen 0.2502, con grado de salida 1.
- **ROC-AUC = 0.9313** y **PR-AUC = 0.8346**.
- Pero con umbral 0.55 la matriz de confusión es [[420 288, 0], [182 544, 1]]: **un solo verdadero positivo, recall ≈ 0**.

**La explicación del informe es correcta.** Stratosphere marca como `Malicious` **los dos extremos** de cada flujo de escaneo. Los 182 545 nodos «maliciosos» son el bot y unas 182 544 víctimas que reciben un único flujo y no envían ninguno, así que son estructuralmente iguales a cualquier nodo benigno de la periferia. El detector busca al **actor** y lo encuentra solo. El informe recomienda:
- reportar la **precisión entre los primeros K** (aquí, el primero acierta al 100 %);
- reportar AUC, que no depende del umbral;
- separar actor de víctima con `detailed-label` antes de calcular el recall.

**Louvain devuelve una sola comunidad.** La captura es una **estrella** alrededor del bot, en fase de escaneo, y no aparece el servidor de mando (C&C). La firma «comunidad densa de bots» del desafío extra del enunciado no se ve en datos reales de esta fase.

**Trabajo futuro que propone:**
- un clasificador supervisado (*gradient boosting* o una GNN);
- **grafos por ventanas de tiempo**, para ver las fases reconocimiento → infección → C&C → ataque;
- capturas de IoT-23 con C&C activo;
- nuevas características: entropía de puertos, *beaconing* (conexiones a intervalos regulares) y fallos `S0` (intentos de conexión sin respuesta);
- probarlo con CIC-IDS2017 y UNSW-NB15.

**Detalles por aclarar en el informe:**
- La tabla de los 5 primeros da al bot **597 152 «puertos únicos»**, pero el texto dice `ports_per_dest = 1.00`. Esa columna seguramente cuenta pares (destino, puerto), no puertos.
- La señal de escaneo se escribe como «1 − ports_per_dest», que valdría **0** justo para el bot. Para que valga 1 cuando todo va a un mismo puerto, la variable tiene que estar normalizada o invertida (por ejemplo, 1 − puertos/destinos normalizado).
- Las IP con 0.2502 se explican porque grado de salida 1 sin entradas da una asimetría máxima relativa. Es un artefacto de normalizar con log(1 + x) frente a un máximo enorme.

## Lo que enseñan

1. **Del grafo de juguete a datos reales.** El enunciado usa 20 nodos y supone que la botnet es una comunidad densa. El informe trabaja con 600 000 nodos y encuentra una estrella. La heurística correcta depende de la **fase del ataque**.
2. **La evaluación puede engañar.** Una AUC alta con recall casi nulo no es un fallo del detector, sino de una **verdad etiquetada que no corresponde a lo que el detector busca**. Antes de medir, hay que definir qué cuenta como positivo.
3. **Escalar.** Agregar flujos por par antes de construir el grafo y muestrear la intermediación es lo que lo vuelve tratable.

## Conexión con la tesis y con la maestría

- **SynchroCity.** El patrón «agregar eventos en un grafo, calcular centralidades y puntuar nodos» sirve para detectar **intersecciones o sensores anómalos** en la red vial: cámaras caídas, conteos degradados o picos raros. Ver [[synchrocity-algoritmos-m5]] y [[deteccion-comunidades-louvain]].
- **Validación de la sombra.** La lección de la verdad etiquetada se aplica directamente: comparar los conteos de visión con aforos municipales que miden otra cosa (otro tramo, otra clase de vehículo) daría métricas engañosas. Conviene definir el **positivo** antes de reportar.
- **Seguridad OT (M8) e IoT urbano.** Mirai entra por **Telnet con credenciales por defecto**, el mismo riesgo de cámaras y controladores en el campo. Ver [[programa-master-ciberseguridad]] y [[zanella-2014-iot-smart-cities]].
- **Ventanas de tiempo.** El grafo por ventanas que propone el informe es el mismo enfoque de grafo dinámico que necesita una sombra digital de tráfico.

## Ver también

[[m5-redes-complejas]], [[proyecto-julia-deteccion-anomalias-redes]], [[deteccion-comunidades-louvain]], [[synchrocity-algoritmos-m5]]

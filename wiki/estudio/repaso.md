---
tipo: estudio
tags: [repaso]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-10-23
estado: activo
---

# Repaso

Conceptos marcados durante alguna conversación como "hay que repasar esto". Lista simple, se retira una entrada cuando el usuario confirma que ya lo repasó.

| Fecha marcado | Concepto | Motivo |
| ------------- | ---------------------------------- | ------ |
| 2026-09-17 | [[../conceptos/filtro-de-kalman\|Derivación de la ganancia de Kalman K(k)]] | El material no presenta la derivación completa (deriva la traza de la covarianza e iguala a cero); vale la pena repasarla a mano una vez, en vez de solo memorizar la fórmula |
| 2026-09-17 | [[../conceptos/minimos-cuadrados-recursivos\|RLS como caso particular del filtro de Kalman]] | Conexión conceptual clave entre M7 clase 3 y clase 5 (A=I, Qw=0, C=regresor variable) — fácil de perder de vista si se estudian las dos clases por separado |
| 2026-09-17 | [[../conceptos/observadores-de-estado\|Dualidad control/observación (fórmula de Ackermann transpuesta)]] | El truco `acker(G',C',polos)'` en MATLAB es fácil de aplicar mecánicamente sin entender por qué observar (G,C) equivale a controlar (Gᵀ,Cᵀ) |
| 2026-09-17 | [[../conceptos/validacion-de-modelos\|FIT% en simulación vs. predicción a un paso]] | Son pruebas de exigencia muy distinta (la simulación acumula error, la predicción se "reinicia" con el dato real en cada paso) y es común confundirlas al leer un reporte de `compare()` |
| 2026-09-17 | [[../conceptos/calidad-del-modelo-y-diseno-experimental\|Por qué la varianza del estimador LS decae como 1/N (√N en la desviación estándar)]] | Resultado abstracto (Pₙ≈λR̄⁻¹/N) que conviene reconciliar con la simulación Monte Carlo de la estimación de resistencia (M7 clase 3) para que deje de sentirse "solo álgebra" |
| 2026-09-17 | [[../conceptos/sistemas-lti-discretos\|Por qué la frecuencia discreta se "enrolla" cada 2π]] | Diferencia contraintuitiva entre tiempo continuo y discreto (ω y ω+2π son indistinguibles) que sostiene por qué H(e^jω) siempre es periódica — fácil de aceptar sin entender de verdad |

## Plan de repaso de M8 (ot-lab), iniciado el 2026-10-07

El usuario pidió repasar **desde el principio** todas las prácticas de M8 (Taller 1 y Taller 5 con su bloque extra, el script `modbus_reg.py` y el laboratorio de la tesis): siente que se le han mezclado tras tres semanas de trabajo. Formato acordado: cada bloque tiene (1) la idea en pocas líneas, (2) algo que el usuario ejecuta él mismo en la terminal y (3) tres preguntas de comprobación; se corrige lo que falle antes de pasar al siguiente. Las sesiones pueden retomarse en el bloque que figure «en curso».

| Bloque | Tema | Páginas del wiki | Estado |
|---|---|---|---|
| T | La terminal: PowerShell frente a Ubuntu (WSL), cómo reconocer dónde estás, `pwd`, `ls`, `cd`, rutas con espacios y copiar/pegar | [[../entidades/entorno-ot-lab-docker]] | **hecho** (10-oct): distinguió PowerShell de Ubuntu y las dos carpetas (Windows en `/mnt/c/...` frente a Linux en `~`), `pwd`, `ls`, `cd`, `&&` y comillas en rutas con espacios. |
| 0 | El mapa de ot-lab: los 9 servicios y la cadena campo → control → SCADA → integración → seguridad | [[../entidades/banco-de-control-ot-lab]], [[../entidades/entorno-ot-lab-docker]] | **explicado** (8-oct) con el ejemplo de una planta lechera; ejecutó `ps` (9/9), pero no respondió las preguntas de comprobación. Se retomará con ejemplos tras la terminal |
| 1 | Docker: imagen frente a contenedor, capas, redes `bridge`, DNS interno, Compose | [[../entidades/taller-1-docker]], [[../conceptos/contenedores-docker]] | **hecho** (10-oct), reempezando desde cero con ejemplo de planta lechera: (1) `hello-world`, un contenedor y dos desde la misma imagen; (2) su propio Dockerfile y `build` de `planta-lechera:v1`/`v2`, capas y caché (`CACHED`); (3) `tag`, `push` y `pull` contra una bodega local (`registry:2`), con el digest igual al ID de la imagen; (4) redes y DNS por nombre frente a redes aisladas; (5) Docker Compose con tres servicios. Falta la demostración final con `sombra digital/synchrocity-lab` (7 contenedores desde 3 imágenes). |
| 2 | Modbus TCP: trama byte a byte, funciones, direccionamiento desde 0, sin seguridad, retos de bits y palabras | [[../conceptos/protocolos-modbus-opcua-practica]], [[../entidades/taller-5-practicas-guiadas-otlab]] | **en curso** (11 y 14-oct): el usuario ejecutó los pasos 1 (leer las cuatro tablas) y 2 (armar una petición a mano); dijo que se perdía en los bytes, así que se reencuadró en lenguaje simple (cuatro cajas de casillas, quien pregunta/quien responde, sin contraseña) y se leyó en Wireshark `tableros.pcapng` **sin descifrar bytes**: 18 filas = 9 parejas; pareja de FC 3 (Reference Number 0, Word Count 5, respuesta 260/500/800/40/0) y de FC 6 (casilla 3 ← 75, eco). **No ejecutó** el paso 3 (escribir/errores/FC 17) y no respondió qué ve en `Register Value`; falta cerrar la idea de riesgo y defensa |
| 3 | OPC UA: árbol de nodos, permisos por nodo, cifrado visible en la captura | [[../conceptos/protocolos-modbus-opcua-practica]], [[../entidades/taller-3-opcua-ot-lab]] | **adelantado por la entrega** (14-oct): se explicó con la planta lechera (archivador con carpetas frente al casillero de números) y el usuario hizo la tarea 1 (leer, escribir Válvula, `BadUserAccessDenied` en Nivel). Las tareas 2, 3, 4 y 7 las ejecutó **Claude a petición**, no el usuario: conviene que las repase él mismo (Explorador `localhost:8600`) antes de dar el bloque por hecho |
| 4 | SCADA con Ignition: dispositivo → servidor OPC UA interno → tag → pantalla | [[../entidades/taller-5-practicas-guiadas-otlab]], [[../entidades/taller-3-opcua-ot-lab]] | pendiente como repaso; el 14-oct Claude comprobó las conexiones OPC de Ignition (4/4) y el Quick Client con la sesión que abrió el usuario |
| 5 | Wireshark y `nmap`: leer una captura, el sondeo de cada cliente, el NAT de Docker | [[../conceptos/seguridad-en-redes-ot]], [[../entidades/taller-5-practicas-guiadas-otlab]] | pendiente |
| 6 | Honeypot Conpot: ataque simulado y correlación byte a byte con el registro | [[../conceptos/seguridad-en-redes-ot]] | pendiente |
| 7 | Node-RED, MQTT y FUXA: publicar/suscribir, la cadena OPC UA → MQTT | [[../conceptos/mqtt-publicar-suscribir]] | pendiente |
| 8 | Aportes propios: `modbus_reg.py` y el laboratorio `synchrocity-lab` de la tesis | [[../entidades/taller-5-practicas-guiadas-otlab]], [`sombra digital/synchrocity-lab/README.md`](<../../sombra digital/synchrocity-lab/README.md>) | pendiente |

## Plan de repaso de M7, iniciado el 2026-10-09

El usuario pidió un repaso **desde el principio de las actividades de M7** (Modelado e Identificación), con explicaciones sencillas porque es nuevo en el tema y con ejemplos en MATLAB. M8, M6 y M1–M5 quedan **fuera de este repaso** (M8 conserva su plan propio de arriba). Orden: cada actividad se apoya en la anterior. Cada bloque: idea en lenguaje cotidiano, ver el código o el resultado real, y una pregunta de comprobación.

| Bloque | Actividad | Idea central | Dónde está | Estado |
|---|---|---|---|---|
| A1 | Identificación gráfica de la válvula (Taller 1 de ENOVA) | Un sistema de primer orden con tiempo muerto se describe con K, τ y θ leídos de una curva de escalón | [[../conceptos/identificacion-grafica]], [[../entidades/proyecto-identificacion-valvula-control]] | repasado |
| A2 | Sistemas LTI (Assignment no. 1, Tarea 1 de ENOVA) | Convolución, ecuaciones en diferencias, periodicidad y Fourier | [[../conceptos/sistemas-lti-discretos]] | repasado |
| A3 | Yule-Walker (Activity no. 1) | Un AR(p) se estima con la autocorrelación; el error de síntesis no es ruido blanco | [[../conceptos/ecuaciones-yule-walker]] | repasado |
| A4 | Mínimos cuadrados polinómicos (Activity no. 2) | Un modelo no lineal en la entrada puede ser lineal en los parámetros | [[../conceptos/metodo-minimos-cuadrados]] | repasado |
| A5 | ARX de la válvula (Assignment no. 2, ítem 3) | Armar Φ, estimar, simular y medir con el FIT; mínimos cuadrados recursivos | [[../conceptos/metodo-minimos-cuadrados]], [[../conceptos/minimos-cuadrados-recursivos]] | repasado |
| A6 | Validación (assignment de `07_ModelValidation`) | División 70/30, residuos, Ljung-Box | [[../conceptos/validacion-de-modelos]] | repasado |
| A7 | Class activity de observadores | Asignación de polos, Ackermann, principio de separación | [[../conceptos/observadores-de-estado]] | repasado |
| A8 | Talleres APE 1 y 2 (hechos con el equipo real, informes en borrador) | Medidas reales del EPC (25-sep): planta térmica y motor DC | [[../modulos/m7-modelado-identificacion]] | **en curso** |
| A9 | Mínimos cuadrados recursivos con factor de olvido (artículo de Minchala, 2010) | Un estimador que se actualiza dato a dato puede seguir una planta que cambia; λ reparte entre rapidez y suavidad | [[../conceptos/minimos-cuadrados-recursivos]], `M7_Modelado e identificacion/Repaso/RLS_articulo_Minchala.m` | repasado |

Preferencia del usuario para este repaso (2026-10-09): los ejemplos de código en **MATLAB**; Julia solo si lo pide. Cada bloque se apoya en los scripts reales del vault y, cuando conviene, se vuelve a ejecutar para mostrar la salida.

## Lista de lo que conviene dominar antes de las tareas de ENOVA (2026-10-09)

Ordenada por fecha de cierre. Cada punto es algo que debería poder explicarse con palabras propias; los ejemplos de `M7_Modelado e identificacion/Repaso/` (A1–A8) sirven para practicarlo.

**1. Tarea 1 — Series temporales y sistemas LTI (cierra lunes 12-oct-2026 23:59; paquete listo en `Practicas/Assignment no. 1/Tarea1_entrega/`)** — bloques A2 y A3
- Autocorrelación `r_k` y su banda de confianza (P1, P2): qué mide y por qué con N=70 sale más ruidosa que con N=300.
- Propiedades de un sistema (P3): lineal, invariante, causal, sin memoria, estable; cómo se prueba cada una.
- Convolución y respuesta al escalón (P4); ecuación en diferencias, recursión frente a fórmula cerrada (P5).
- Periodicidad de exponenciales complejas (P6): periódica si `ω₀/2π` es racional (a: N=12, b: N=8).
- Respuesta en frecuencia (P7): entra una sinusoide, sale otra de la misma frecuencia, escalada por `|H|` y desfasada.
- Transformada de Fourier de las ventanas rectangular y de coseno realzado (P8, P9).

**2. Tarea 2 — LS/RLS sobre valve.txt (el texto dice lunes 19-oct, pero ENOVA mostraba el 23-oct-2026 como cierre, 23:59; paquete listo en `Practicas/Assignment no. 2/Tarea2_entrega/`, hay que confirmar en ENOVA que está subido)** — bloques A3, A4, A5, A6
- Yule-Walker: cómo se elige `p` con la PACF, φ₁=0.898 y φ₂=−0.614, la estabilidad por las raíces (|raíz|=1.276), y por qué el error de síntesis no es ruido blanco.
- Mínimos cuadrados: modelo lineal en los parámetros aunque no lo sea en la entrada; `Φ`, `θ = Φ\Y`; el ECM baja casi geométricamente con el grado porque `tan` es suave y no hay ruido.
- ARX de la válvula: armar `Φ`, elegir el retardo por el mínimo de `J`, modelo A frente a B (la constante `c`), FIT en simulación libre frente a predicción a un paso, y por qué la senoidal de 7.5 V es extrapolación (datos de 2 a 6 V).
- Opcional si el profesor lo espera (el título dice LS/RLS): RLS actualiza dato a dato y con λ=1 converge a lo mismo que LS por lotes.

**3. Taller 1 — Identificación gráfica de la válvula (fecha de cierre no vista; ya resuelto)** — bloque A1
- K, θ y τ; los tres métodos (Miller, analítico, Ziegler-Nichols) y por qué Miller ajusta mejor (FIT 56.6 % en flujo y 72.2 % en posición).
- Punto débil: el informe muestra la construcción gráfica solo para el flujo; la de la posición se debería poder explicar y, mejor, añadir.

**4. Si preguntan por lo demás (no hay tarea de ENOVA vista)** — bloques A6, A7
- Validación: división 70/30, residuos, Ljung-Box (Q=308 falla y 28.8 pasa frente a 31.41), y que la mejora de segundo orden viene de la velocidad.
- Observador: ubicar polos con Ackermann, principio de separación, y que el sobreimpulso del 17.5 % viene del error inicial del observador.

**5. Para los talleres APE de noviembre** — bloque A8
- Detrend antes de medir ruido, el alias de 60 Hz a 40 Hz, calibrar el encoder contra un cronómetro, elegir el orden por AIC.

Sugerencia de orden: Tarea 1 primero (3 días), luego Tarea 2 (10 días). Para cada punto: explicarlo en voz alta en una frase, correr el `A#_ejemplo_simple.m` correspondiente y cambiar un parámetro.

Estado al 2026-10-20: del repaso de la Tarea 1 de ENOVA se vieron los Problemas 1 y 2 (`Repaso/Tarea1_P1_P2.m`, 9-oct) y los **Problemas 3 y 4** (propiedades de sistemas, `Repaso/Tarea1_P3.m`; respuesta al escalón por convolución, `Repaso/Tarea1_P4.m`; 20-oct, tras retomarlo el usuario con la captura de los 9 enunciados). Quedan los Problemas 5 al 9 (ecuación en diferencias, periodicidad, respuesta en frecuencia y ventanas de Fourier), uno por mensaje cuando el usuario diga «sigamos».

## Repaso detallado de M7 desde cero, iniciado el 2026-10-13

A pedido del usuario (nuevo en el tema): repaso desde el principio, con teoría y ejemplos, paso a paso y muy detallado, una lección por vez, solo M7 y con ejemplos en MATLAB (`M7_Modelado e identificacion/Repaso/L#_*.m`). Sigue el orden del curso; los bloques A1–A9 de arriba quedan como resumen rápido.

| Lección | Tema | Estado |
|---|---|---|
| L1 | ¿Qué es identificar un sistema? Los 4 pasos, caja negra y caja gris, un ejemplo completo | **dada** (`L1_que_es_identificar.m`) |
| L2 | Señales y tiempo discreto: muestreo, secuencias, notación, ruido, media y varianza | **dada** (`L2_senales_tiempo_discreto.m`) |
| L3 | Sistemas LTI: lineal, invariante, causal, estable | **dada** (`L3_sistemas_LTI.m`) |
| L4 | Respuesta al impulso y convolución | **dada** (`L4_impulso_convolucion.m`) |
| L5 | Ecuaciones en diferencias | **dada** (`L5_ecuaciones_diferencias.m`) |
| L6 | Frecuencia: sinusoides y transformada de Fourier | **dada** (`L6_frecuencia_fourier.m`) |
| L7 | Procesos estocásticos, ruido blanco y autocorrelación | **dada** (`L7_ruido_autocorrelacion.m`) |
| L8 | Modelos AR, MA, ARMA y Yule-Walker | **dada** (`L8_modelos_AR_MA_ARMA.m`) |
| L9 | Identificación gráfica (FOPDT) | **dada** (`L9_identificacion_grafica.m`) |
| L10 | Mínimos cuadrados desde cero | pendiente |
| L11 | ARX, regresores, simulación y predicción | pendiente |
| L12 | Recursivo, factor de olvido y señales de excitación (PRBS) | pendiente |
| L13 | Validación: FIT, residuos, Ljung-Box | pendiente |
| L14 | Espacio de estados, controlabilidad y observabilidad | pendiente |
| L15 | Observadores, control por polos y filtro de Kalman | pendiente |

## Repaso conceptual guiado del Taller 3 (OPC UA), 2026-10-15

A pedido del usuario («volver a comenzar desde el inicio, más a fondo los conceptos»), tras terminar las tareas 1–7, se hizo un repaso en ocho capítulos, con la planta lechera como hilo, esquemas y simuladores en el chat: (1) el problema de los protocolos industriales y la diferencia dato/significado; (2) Modbus: las cuatro cajas de casillas; (3) OPC UA: nodos, NodeId, namespaces, atributos, tipos y propiedades; (4) servicios (`Browse`, `Read`, `Write`, `Call`), `StatusCode` y las tres capas de una conversación (transporte, canal seguro, sesión); (5) suscripción: muestreo, deadband, intervalo de publicación y el truco de los `PublishRequest` pendientes (60/30/10 avisos frente a 600 lecturas de Modbus); (6) seguridad: modos `None`/`Sign`/`SignAndEncrypt`, políticas, endpoints, certificados, identidad de aplicación y de usuario, permisos por dato; (7) Docker y la red: imagen, contenedor, Compose, red `ot-lab`, puertos publicados, `localhost`, volúmenes y montajes; (8) el recorrido del laboratorio tarea por tarea con sus conceptos.

Estado: **explicado** los ocho capítulos. El usuario **no respondió por escrito las preguntas de comprobación** de ninguno (se dieron las respuestas para autocorrección), así que no hay evidencia de que los conceptos estén firmes. El usuario eligió la **guía de estudio de una página**: `M8_Informatica Industrial/Taller_3_entrega/guia_estudio/Guia_estudio_OPCUA.pdf` (fuente `.tex`; 10 secciones, con tablas Modbus/OPC UA, la conversación de 8 mensajes, suscripción 60/30/10, seguridad, Docker y red, y un autoexamen de 5 preguntas). Siguen pendientes, a elección: un mini-examen final de unas 10 preguntas y la redacción del informe de la práctica 2. Relacionado: [[../entidades/taller-3-opcua-ot-lab]].

## Mini-curso del RLC, 2026-10-20

A pedido del usuario («volvamos con el RLC desde el principio») se rehízo la práctica del RLC en 7 lecciones, una por mensaje, con un script de MATLAB cada una (`Practicas/RLC/RLC_L1…L7`): (1) del circuito al modelo de estado, (2) simulación con `ode45`, polos y plano de fase, (3) `e^(At)` y cambio de base, (4) tiempo discreto, (5) Laplace y función de transferencia, (6) falla de resistencia y residuo, (7) control `u` y llegar a (8, 0.1). Estado: **explicadas las 7**; el usuario no respondió por escrito preguntas de comprobación. Para repasar con una frase cada una: por qué hay dos estados, qué fija la parte real y la imaginaria de los polos, por qué `G = e^(AT)` es exacta con ZOH y Euler no, qué es la resistencia virtual `k₂`, y por qué una falla en R no se ve con `i = 0`. Página de la práctica: [[../entidades/practica-rlc-espacio-de-estados]].

## Práctica observer_rlc (observador y control del RLC en Simscape), 2026-10-21

A pedido del usuario se explicó paso a paso con la teoría (muestreo y ZOH, observabilidad con el «análisis inverso» de sus apuntes, dinámica del error, Ackermann, error con modelo imperfecto y ruido, principio de separación). Estado: **explicada**; el usuario pidió una versión más a fondo y sencilla, que se dio con un modelo de capas. Para repasar con una frase cada una: por qué se puede estimar `i` si solo se mide `vc`, por qué el error no depende de `u`, por qué un observador rápido amplifica el ruido, y por qué el observador debe ser más rápido que el controlador. Página: [[../entidades/practica-observer-rlc-simscape]].

## Repaso a fondo del protocolo `MCIE_Efrain_Alvarado_Final_4_corregido`, iniciado el 2026-10-22

A pedido del usuario («repasar paso a paso, a detalle y con mucha teoría»). Fuente: `sombra digital/Final/corregido_4_vigente/MCIE_Efrain_Alvarado_Final_4_corregido.tex/.pdf` (31 págs.; contexto en [[../tesis/protocolo]] y [[../tesis/correcciones-protocolo]]). Formato: un bloque por mensaje, con teoría, lectura guiada del texto y tres preguntas de comprobación; se retoma en el bloque «en curso».

| Bloque | Tema (secciones del documento) | Estado |
|---|---|---|
| 1 | El problema y el marco: control semafórico, SCATS, congestión y emisiones; modelo digital / sombra digital / gemelo digital (Resumen, Introducción) | explicado; respuestas de las 3 preguntas dadas por Claude el 2026-10-22 (el usuario no respondió por escrito) |
| 2 | La arquitectura de la sombra digital: tres *pipelines*, fusión y degradación controlada (Figs. 1-2) | explicado; respuestas dadas por Claude el 2026-10-22 (el usuario no respondió por escrito) |
| 3 | Trabajos previos y vacío de investigación: YOLO, seguimiento, fusión, CSA, Tabla 1, pregunta de investigación (secs. 2 y 2.1) | explicado; respuestas dadas por Claude el 2026-10-22 (el usuario no respondió por escrito) |
| 4 | Objetivos OG, OE1-OE6 y su lógica; por qué «Desarrollar» y la nota del OE1 (sec. 3) | explicado; respuestas dadas por Claude el 2026-10-22 (el usuario no respondió por escrito) |
| 5 | Fase 1: revisión sistemática PRISMA 2020 y el anexo ([[../conceptos/revision-sistematica-prisma]]) | explicado; respuestas dadas por Claude el 2026-10-23 (el usuario no respondió por escrito) |
| 6 | Fase 2: visión por computadora (YOLO, ByteTrack, homografía, mAP/MOTA/IDF1/CPE, LOPDP) | explicado; respuestas dadas por Claude (el usuario no respondió por escrito) |
| 7 | Fase 3: fusión bayesiana por inversa de varianza, STGCN/DCRNN, *leave-one-out*, jerarquía del *ground-truth* | explicado; respuestas dadas por Claude (el usuario no respondió por escrito) |
| 8 | Fase 4: SUMO/TraCI, calibración GEH y el MDP del agente RL (PPO/DQN) | explicado; respuestas dadas por Claude (el usuario no respondió por escrito) |
| 9 | Fase 5: Webster, HBEFA 4.2, ablación, Wilcoxon, réplicas e IC 95 % | explicado; respuestas dadas por Claude (el usuario no respondió por escrito) |
| 10 | Cronograma, riesgos, criterios de éxito, limitaciones y simulacro de preguntas del comité | explicado, con banco de 10 preguntas de defensa; **plan completado el 2026-10-23** — pendiente: respuestas escritas del usuario a las preguntas de los 10 bloques |

## Práctica 4 (SPICE en Altium), marcado el 2026-10-27

Tras el repaso guiado ([[guia-repaso-practica-4]]) quedan por reforzar, con un ejemplo sobre una gráfica real:

| Fecha marcado | Concepto | Motivo |
| ------------- | -------- | ------ |
| 2026-10-26 | Decibelios (dB) y diagrama de Bode | Dijo que el capítulo de los seis análisis no le quedó claro |
| 2026-10-26 | FFT del sumador | Por qué los picos miden menos de 1 V (ventana de 128 puntos) |
| 2026-10-26 | Monte Carlo | Cómo leer el «abanico» de curvas y qué dice del diseño |

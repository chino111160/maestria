---
tipo: tesis
tags: [tesis, bitacora, synchrocity]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-12-04
estado: activo
---

# Bitácora de avance de tesis

Registro narrado del avance real de la tesis (distinto de [log.md](../log.md), que registra actividad del wiki). Formato libre, orden cronológico descendente (lo más reciente arriba).

**Nota**: las entradas hasta ahora son **reconstruidas** a partir de fechas de modificación de archivos y contenido de `tesis/` — no son un relato en primera persona del usuario. Reemplazar/ampliar con las entradas reales conforme el usuario las dicte.

---

## [2026-12-04] El repositorio SLR pasa a ser el hogar del OE1 final

Decisión del usuario: la revisión sistemática **final** del OE1 se desarrolla en el repositorio SLR, el submódulo `sombra digital/Desarrollo y produccion/SLR/`. Ese repo debe tener **todos los elementos del Anexo 1** del protocolo como punto de partida, y crecer de forma incremental con lo que se encuentre durante la tesis. Se acordó lo siguiente:
- un **documento maestro** aparte, `slr_oe1.tex`, con el Anexo 1 íntegro, que se va ampliando; el artículo corto IEEE se alimenta de él cuando toque publicar;
- los **insumos** de la revisión se trasladan a `datos/`;
- se trabaja en una **rama nueva**, `oe1-final`, para no mezclar con la PR #1 que el director tiene abierta.

Antes, el repo solo tenía el artículo de 5 páginas. Le faltaban la línea de investigación, la tabla de palabras clave, la de estudios semilla, la de los 53 incluidos y la de literatura complementaria, además de 31 de las 75 referencias que cita el Anexo. Detalle en [[../entidades/slr-articulo-oe1]].

## [2026-12-03] Datos abiertos y zona de estudio abierta

- Se descargaron los [[conteos-movilidad-2023]] y la [[red-osm-cuenca]].
- **Decisión:** las dos intersecciones piloto del oficio dejan de ser fijas. Las de referencia se eligen donde estén los datos, y pueden ser más de dos ([[zona-de-estudio]]).
- El candidato más fuerte es el corredor de la Av. Miguel Vélez: 5 intersecciones seguidas con conteo, de las cuales 3 se contaron el mismo día. Es el núcleo más denso.
- **Decisión, segunda parte:** el grafo de fusión no se limita a 5 nodos. Se integran **todas las intersecciones con datos útiles**: hoy son 32 con conteo, 18 de ellas con semáforo, más lo que entregue la EMOV-EP. Con más nodos, STGCN y DCRNN dejan de ser extensión futura. Hay que cambiar en el protocolo el «grafo híbrido de 5 nodos» y acordarlo con el director.
- **Principio de trabajo:** no ceñirse al protocolo en el número de nodos. El conjunto crece de forma incremental cada vez que aparece una intersección con información relevante.
- Se ubicaron a mano 10 de los 12 conteos que faltaban; ahora hay 41 en la red, 19 de ellos con semáforo. Apareció el nudo más cargado del dataset, el Puente Fabián Alarcón (Panamericana Norte y Av. de las Américas), con 5 138 veh/h en la hora pico.
- **El usuario decidió esperar** a los datos históricos y a los videos de la DGM y la EMOV-EP para elegir los nodos del análisis. Hasta entonces, las candidatas son solo la propuesta de partida.
- La elección final depende de dónde haya video y planes semafóricos, que se verá en la reunión con la Alcaldía de la semana del 7-dic.

## [2026-11-24] SLR del OE1 redactado y enviado al director; demo de Digital_Shadows corriendo en WSL

**SLR.** La plantilla IEEE vacía del repositorio del director (`sombra digital/Desarrollo y produccion/SLR/`) quedó convertida en un artículo de 5 páginas, en inglés y en español, con las cifras del Anexo 1 (53 estudios incluidos de 1 489 registros) y las 44 referencias verificadas del protocolo. Se contrastó con el Anexo 1 sin hallar contradicciones. El 24-nov se abrió el PR [Pbarbecho/SLR---Efrain#1](https://github.com/Pbarbecho/SLR---Efrain/pull/1) desde un fork propio. Detalle y decisiones abiertas (coautoría, destino, segundo revisor) en [Artículo del SLR](../entidades/slr-articulo-oe1.md).

**Digital_Shadows.** Se preparó en WSL2 (Ubuntu sin sudo, SUMO 1.12.0) el repositorio de la sombra digital del grupo y se ejecutaron sus dos demos con éxito: visión (sonda causal PASS, 70 vehículos) y mensajes V2I (guardia PASS, 0 violaciones en 26 426 accesos). Los 740 FAIL de la validación resultaron ser ticks más allá del final de tres aristas de salida sin continuación en la red; se reclasificaron como `FUERA_DE_RED` y el error de posición pasó de 28,47 m a 0,081 m. Cambios subidos a la copia del usuario. Detalle en [Digital_Shadows](../entidades/digital-shadows-repositorio.md).

**SUMO y límites (misma jornada).** Se intentó actualizar SUMO a la última (1.28.0): la sombra de visión hace caer el proceso desde la 1.18.0 (la 1.17.0 corre, pero altera `exit_frames` de 8 vehículos), así que se queda 1.12.0; la bisección y una reproducción determinista quedaron en `docs/sumo_crash_1_18/` del repo. `--strict-net` verificado en ejecución (21 238 / 22 / 740 otra vez); el margen de congelamiento en las aristas sin salida es ≤ 1,035 m, con 1,5 m de tolerancia. Cotejado con el artículo (8 págs.): no menciona tramos fuera de red, y las métricas de visión de su Tabla II no se pudieron reproducir con el evaluador del repo (67–68 de 73 emparejados en el tramo, frente a ≈ 71 que implica el artículo). Detalle en [Digital_Shadows](../entidades/digital-shadows-repositorio.md#actualizar-sumo-por-que-no-se-subio-de-version).

Para la tesis: el hueco que marca el SLR (fusión bayesiana + sombra unidireccional) es el que SynchroCity pretende cubrir, y la demo del grupo da una referencia concreta de cómo se implementa la sincronización causal físico → virtual en SUMO.

## [2026-11-23] Oficio a la Alcaldía para pedir video y datos históricos

Se entregó en la Alcaldía de Cuenca el oficio N.º 2311, firmado por el estudiante y el director, con copia a la DGM y a la EMOV-EP. El sello de recepción es del 23-nov a las 12h49.

Pide:
- una reunión técnica;
- dos intersecciones piloto: Américas y Ordóñez Lasso, y Huayna Cápac y Gran Colombia;
- acceso a video, con cámaras IP propias o con las municipales;
- el plan semafórico vigente;
- aforos históricos de 2023 a 2026 cada 15 min o menos;
- incidentes;
- un contacto técnico.

A cambio se compromete a uso académico, anonimización según la LOPDP, confidencialidad y devolución de resultados. Es la primera acción sobre el riesgo de acceso a cámaras de la Tabla 3. El detalle está en [solicitud-datos-alcaldia](solicitud-datos-alcaldia.md). Se registró en el wiki el 3-dic, a partir de la foto del oficio.

## [2026-11-06] Cronograma en tres etapas (nov 2026 – dic 2027) y ajuste de los documentos de `MCIE_corregido/`

Por indicación del usuario, el periodo del cronograma pasa a ser de **noviembre de 2026 a diciembre de 2027 (14 meses)**, repartido en tres etapas: E1 (nov 2026 – feb 2027), E2 (mar – jul 2027) y E3 (ago – dic 2027). Cada actividad de la Tabla 2 pasó de su semestre anterior a la etapa equivalente (S1→E1, S2→E2, S3→E3). Se usa «etapa» para no confundirla con las 6 fases de la metodología. La Act 1.1 (búsqueda del 27-oct-2026) queda antes de abrirse el periodo y se documenta y cierra en E1; el sometimiento a conferencia (tercer trimestre de 2027) cae casi todo en E3.

Se actualizaron la copia del `.tex` con su PDF (45 págs.; commit `94b21e9`), la presentación de sustentación (diapositiva 17 y notas) y la guía de repaso v6 (Bloque 10, tabla de actividades y ejemplos; ahora 67 fórmulas). Además se retiró de esos tres documentos la mención a la concordancia entre revisores: el cribado se describe solo como hecho por un solo revisor, limitación declarada. Se corrigieron [cronograma](cronograma.md), [protocolo](protocolo.md), el concepto de revisión sistemática y los pendientes. Las entradas históricas de esta bitácora y del log no se reescriben.

## [2026-11-06] Presentación de sustentación del protocolo corregido y copia del .tex con Kitchenham

Se aplicó la oración propuesta (proceso de revisión según Kitchenham y Charters; reporte según PRISMA 2020 con diagrama de tres bloques) en una **copia** del `.tex` del protocolo corregido, junto con las dos entradas `.bib` (`kitchenham2007guidelines`, `page2021statement`) y el cambio de «cuatro fases/estadios» por «las etapas» en la sección 4.1 y el apartado 2 del Anexo 1. Se recompiló sin errores: 45 páginas (una más que el original, por las dos referencias nuevas). Los originales de `corregido_4_vigente/` no se tocaron. Quedó en `sombra digital/Final/MCIE_corregido/protocolo_kitchenham/`.

A partir de esa versión se preparó la presentación de sustentación, `SynchroCity_sustentacion_protocolo.pptx`, en `MCIE_corregido/` (23 diapositivas, notas del orador en todas). Dura unos 30,5 min con marcas de tiempo en las notas: marco y problema (3-6), propuesta con seis objetivos y arquitectura (7-9), metodología en seis fases con la revisión sistemática de 53 estudios, la fusión bayesiana y el cronograma (10-17), y cierre con criterios de éxito, riesgos y aportes (18-20); más preguntas (21) y dos de respaldo (preguntas probables del jurado y referencias clave). Reemplaza en contenido a la presentación de 17 diapositivas de la versión obs-director v3, que seguía con cuatro objetivos y la capa de tráfico de Google y Waze.

Advertencias: el ejemplo numérico de fusión (cámara 42 con σ = 2, histórico 50 con σ = 6) es ilustrativo y está rotulado así; las notas suman unas 4 800 palabras (guion y apartes «si preguntan», para ensayar y recortar); la afirmación de que el borrador del protocolo se redactó el mismo día de la búsqueda (27-oct-2026) y no se registró proviene del PDF, no de una confirmación del usuario; los números de ítem de PRISMA y el detalle del diagrama de tres bloques se citaron de memoria y deben verificarse en Page et al. (2021).

## [2026-11-06] Guía de repaso v6 (versión corregida con fórmulas) y revisión Kitchenham frente a PRISMA 2020

Se revisó si la revisión sistemática del Anexo 1 del PDF corregido coincide con el curso de M1 y con las guías de Kitchenham. Resultado: las diapositivas de M1 no nombran ni PRISMA ni a Kitchenham, pero su estructura coincide con la de Kitchenham y Charters (2007); el PDF cita solo PRISMA 2020 (ref. [28], el artículo de explicación y elaboración) y usa elementos de Kitchenham sin nombrarlos. Detalle y puntos a cuidar (diagrama de tres bloques y no «cuatro fases», borrador de protocolo del mismo día de la búsqueda, segundo revisor, bola de nieve) en [revision-sistematica-prisma](../conceptos/revision-sistematica-prisma.md).

En `sombra digital/Final/MCIE_corregido/` (gitignoreado, solo local) quedaron: `Repaso_protocolo_SynchroCity_corregido_10_bloques_v6.docx` (149 págs.: la guía del PDF corregido de 44 págs. con las 68 fórmulas «paso a paso», un índice de fórmulas y la profundización sobre Kitchenham y PRISMA en el Bloque 5) y `Propuesta_Kitchenham_PRISMA.docx` (oración para la sección 4.1, frases a corregir y entradas `.bib`). El `.tex` del protocolo no se tocó. Los números de ítem de PRISMA y el detalle del diagrama se citaron de memoria: verificar en Page et al. (2021).

## [2026-11-05] Material de defensa: guía de repaso ampliada (v3) y presentación

Sobre el PDF de 30 páginas de la versión con las observaciones del director (`sombra digital/Final/MCIE___Efrain_Alvarado_Final_obs-director_v3.zip`) se prepararon tres materiales de estudio y defensa, todos en `sombra digital/` (Word y PowerPoint están gitignoreados, no van al historial):

- `Repaso_protocolo_SynchroCity_10_bloques_v2.docx` — guía de 10 bloques actualizada para coincidir con ese PDF (34 págs.).
- `SynchroCity_presentacion.pptx` — 17 diapositivas con notas del orador para 25–30 min (problema, sombra frente a gemelo, vacío, pregunta y objetivos, arquitectura, fusión bayesiana, las cuatro fases, cronograma, resultados esperados, riesgos y cierre).
- `Repaso_protocolo_SynchroCity_10_bloques_v3.docx` — la misma guía ampliada para quien parte de cero (59 págs.): Bloque 0 de matemática y estadística mínimas, una «Ampliación teórica» por bloque con ejemplos numéricos resueltos (fusión ponderada = Kalman, homografía, IoU/MOTA, kappa de Cohen, recocido simulado, Q-learning/PPO, Webster, Wilcoxon con Bonferroni) y glosario de unos 60 términos.

Los ejemplos numéricos se recalcularon con Python. Los umbrales de GEH, la escala de kappa y la zona UTM 17 Sur son referencias generales, no del protocolo: verificarlas con los apuntes de M7 y M8 antes de citarlas. Dos puntos débiles del protocolo se mantienen señalados en los materiales: el objetivo de evaluación de la Fase 4 y el Anexo 1 (cadenas de búsqueda), que no se pudo contrastar.

## [2026-10-28] Verificación de los 40 estudios restantes (108 evaluados, 53 incluidos)

Se comprobaron los 40 estudios no clave contra su texto completo con revisiones automáticas (simulador, línea base, algoritmo, cifras, país, código y limitaciones) y lectura de cada marca. **R0629 se excluyó por EC3:** el 40 % de tiempo perdido y el 25 % de recorrido eran de un piloto ajeno citado en la introducción y el estudio no reporta resultados cuantitativos propios; con ello **la validación en campo baja a 1 estudio (R0604)**. Otras correcciones: R0165 usa un módulo Predict-LSTM; R0912 usa datos reales de campo en simulación; R0653 no usa VISSIM (prototipo propio); R0679 usa SUMO solo para el mapa y simulación propia; R0627 es de autores de Pakistán y EAU; y 5 puntajes de calidad bajaron (R0604 y R0848 en Q8; R0238, R0399 y R0800 en Q7). Acumulado: **108 evaluados, 53 incluidos, 55 excluidos (EC2: 26, EC3: 29)**; calidad media 4,94 de 8; 29 estudios con porcentaje de mejora (de 15,5 a 77 %, mediana de 30 %). Se actualizaron la hoja, el Anexo 1 (44 págs.) y las páginas de síntesis y marco. Los 40 estudios quedan verificados en los puntos revisados; no se releyó cada uno íntegramente.

## [2026-10-28] Verificación de los antecedentes clave del marco comparativo

Se contrastaron los 14 estudios de las 12 filas contra su texto completo. 9 coinciden y 5 tenían imprecisiones (R0042: el DQN era la línea base y no el método; R0857: usa SUMO y no CityFlow y no se ve código; R0003: el Wilcoxon es solo de estabilidad y los datos son de Kaggle; R0121 y R0113: la «red real» es el corredor MLK de Chattanooga modelado en simulación). Además, se completó el porcentaje de mejora que faltaba en 13 estudios, de modo que **30 de 54 reportan un porcentaje, de 15,5 a 77 %, con mediana de 32 %** (antes se decía 17, de 15,5 a 43,9 %); se corrigió también en el Anexo 1 del protocolo (observación iii) y en la síntesis. R0164 resultó ser de Popayán, una ciudad intermedia, con cola −29 % y espera −50 % frente a tiempo fijo.

## [2026-10-28] Tres informes más (108 evaluados, 54 incluidos) y PDF con texto

El usuario copió a `Descargas/Nueva carpeta` las versiones con texto de los PDF que estaban como impresiones, más tres informes nuevos y la tesis de origen del caso de Perú. (1) **Reemplazo:** 26 PDF en imagen de `Referencias_PDF/texto_completo/` se sustituyeron por su versión con texto; las cifras clave leídas por OCR (R0254, R0404, R0560, R0650, R0389, R0225, R0553, R0249) coinciden con el texto. (2) **Evaluados:** R0673 (primer experimento real con FCD y 100 % de vehículos conectados; simulación y campo, mixta) y R0433 (YOLOv8 más ByteTrack para predecir el tiempo de verde; con reservas) pasan a incluidos; R0692 (VITAL con SUMO, resultados del control remitidos a otros trabajos) se excluye por EC3. Acumulado: **108 de 733 evaluados, 54 incluidos, 54 excluidos (EC2: 26, EC3: 28)**; quedan 625 sin evaluar. Se actualizaron la hoja de Excel, la figura y la tabla del Anexo 1 (43 págs.), los números del texto y las páginas de síntesis y marco comparativo. (3) **Perú:** la tesis (UTP, mayo de 2025) solo se leyó en su resumen de 3 páginas: DQN en SUMO, caso Lima y Callao, con reducciones de espera de 97,5 a 98,4 %, magnitud que exige verificar la línea base; sigue como literatura complementaria (Tabla 8), no entra en los 54.

## [2026-10-28] Literatura complementaria integrada al protocolo y a la wiki

La búsqueda dirigida (OpenAlex, 14 cadenas) halló 9 trabajos relevantes que las cadenas del OE1 no recuperaron. Por método **no se mezclan con los 52 de PRISMA**: no pasaron por el mismo cribado y varios no cumplirían los criterios (EC1 a EC3). Se integraron como fuente complementaria: Anexo 1 del protocolo (frase en el apartado 4 y nuevo apartado 6 con la Tabla 8, 9 entradas en referencias.bib con claves `comp_<id>`; PDF de 43 págs.), [estado del arte](estado-del-arte.md) y [marco comparativo](marco-comparativo.md). El caso de Perú queda por leer y, si cumple los criterios, podría añadirse como inclusión por otras fuentes.

## [2026-10-28] OE1 Act. 1.1: cierre con un solo revisor

Decisión del usuario: OE1 se cierra tal como está. El segundo revisor y el kappa **no** vienen del protocolo firmado sino de un plan de trabajo mío (`Protocolo_revision_sistematica_OE1.docx`, buena práctica); PRISMA 2020 solo pide reportar cuántos revisores cribaron y si fueron independientes. Por eso el protocolo (Anexo 1, figura, apartado 4 y observaciones) declara cribado por un solo revisor sin kappa como limitación, y se corrigieron las instrucciones del revisor que decían que PRISMA lo «exige». Los materiales del segundo revisor (`Muestra_segundo_revisor_50.xlsx`, instrucciones y mensaje) quedan por si se consigue más adelante. La pasada simulada por Claude que se había cargado en la columna L de Cribado se **borró** (28-oct) junto con el aviso de Resumen_PRISMA!A41, para que no se cite un kappa no válido; las decisiones de práctica siguen en `Busquedas/Muestra_segundo_revisor/PRACTICA_*`.

## [2026-10-27] OE1 Act. 1.1: Web of Science como desvío declarado y OpenAlex citado

PRISMA 2020 no exige una base concreta: pide declarar fuentes, fecha y estrategia, y reportar desvíos del protocolo. Se dejó Web of Science como **desvío declarado** (se previó, no se pudo consultar por falta de acceso a la Core Collection) en el cuerpo (Fase 1) y en el Anexo 1, sin quitarla de los objetivos. También se citó OpenAlex (Priem et al., 2022) en el Anexo 1 por tres usos: metadatos de ACM DL por DOI, prueba de las cadenas de búsqueda y versiones de acceso abierto. En Trabajos Previos, «el OE1 confirmará esta brecha» pasó a respaldarse con los 52 incluidos. PDF de 42 págs. sin errores.

## [2026-10-27] OE1 Act. 1.1: diagrama PRISMA y tabla de los 52 en el Anexo 1 del protocolo

En `sombra digital/Final/corregido_4_vigente/MCIE_Efrain_Alvarado_Final_4_corregido.tex` se sustituyó la plantilla del Anexo 1: diagrama PRISMA con las cifras reales (Fig. 5), conteo por base (Tabla 5), párrafo de estado con las limitaciones (WoS sin acceso, 105 de 733 evaluados, un solo revisor, kappa pendiente), la tabla de los 52 incluidos con método, línea base, validación, mejora y calidad Q (Tabla 7, apartado 5) y las observaciones de la revisión. Los 52 se añadieron a `referencias.bib` (claves `oe1_R<ID>`). El PDF compila sin errores ni referencias sin resolver y pasa de 31 a 42 págs. No se ejecutó de nuevo `aplicar_correcciones.py` (borraría el anexo; aviso en el LEEME de `Final/`). El kappa provisional (revisor simulado) **no** se incluyó en el protocolo.

## [2026-10-27] OE1 Act. 1.1: cierre de la lectura de texto completo

Decisión del usuario: la lectura de texto completo se cierra con los informes obtenidos (**105 de 733 evaluados, 52 incluidos**). Los 628 restantes se declaran en el diagrama PRISMA como «informes no evaluados (texto completo no obtenido)» y como limitación: no son una muestra aleatoria (predominan los de acceso abierto). Esto cumple lo exigido por el protocolo para la Act. 1.1, que no fija un mínimo de estudios. Con los 52 se redactó una [síntesis provisional](../sintesis/oe1-sintesis-provisional-52-estudios.md): ningún estudio usa fusión bayesiana, solo 2 validan en campo y solo 2 son de América Latina. Se puntuó la calidad Q1–Q8 de los 52 (propuesta de Claude, a revisar): media 4,97 de 8, lo más débil es Q8 (código o datos, 0,24). Pendientes de OE1: kappa del segundo revisor y pasar el diagrama y las tablas al anexo del protocolo.

## [2026-10-27] OE1 Act. 1.1: 58 textos completos más (OCR de impresiones a PDF)

El usuario descargó otros 58 PDF (carpeta `Descargas/Nueva carpeta`), que se reubicaron en `Referencias_PDF/texto_completo/` con el nombre `<ID>.pdf`. 27 eran «Imprimir a PDF» de Microsoft, sin texto; se leyeron con el OCR de Windows. Evaluados con IC4, IC5 y EC1–EC5: **25 incluidos** y 33 excluidos (EC2: 14, EC3: 19). Acumulado: **105 de 733 evaluados, 52 incluidos, 53 excluidos (EC2: 26, EC3: 27)**. Las revisiones y encuestas pasan a EC3 (contexto, no estudios primarios). Las 25 filas nuevas están en Extracción (filas 44 a 68) sin puntuar Q1–Q8. Casos a verificar: R0569 (seguridad de un control semafórico, excluido por EC2); R0226, R0337, R0348, R0553 y R0789 (incluidos con reservas por validación débil); R0663 (experimento real con 100 % de vehículos conectados, excluido por EC3 al no tener resultados cuantitativos). Quedan 628 informes por conseguir o evaluar.

## [2026-10-27] OE1 Act. 1.1: primeros 40 textos completos

Se descargaron 40 de los 122 PDF de acceso abierto (los de MDPI y otros editores bloquean la descarga automática; lista en `Busquedas/Descarga_oa_pendientes.md`) y se evaluaron en texto completo con IC4, IC5 y EC1–EC5: **22 incluidos** y 18 excluidos (EC2: 11, EC3: 7). Los 22 se pre-llenaron en la hoja Extracción (sin puntuar la calidad Q1–Q8). Es una lectura asistida (resumen, métodos, resultados y líneas base), no una lectura íntegra: conviene verificarla. Quedan 693 informes por evaluar. Se reparó además un problema de codificación que había dejado mal acentuadas (mojibake) unas 590 notas de la columna I de Cribado.

## [2026-10-27] OE1 Act. 1.1: búsqueda PRISMA ejecutada y primera pasada del cribado

Se ejecutaron las cadenas v2 (Q1–Q4) en **Scopus** (877 resultados), **IEEE Xplore** (576; exportación con cuenta personal) y **ACM DL** (36; sin exportación Premium, metadatos vía OpenAlex); **Web of Science** no fue posible (la cuenta personal de Clarivate no da acceso a la Core Collection) y queda como limitación. Unión y deduplicación: 1 489 leídos, 369 duplicados, **1 120** únicos, cargados en `sombra digital/Hoja_extraccion_revision_OE1.xlsx` (hoja Cribado). Prueba de sensibilidad con semillas: Scopus 5/7 (71 %); IEEE y ACM recuperan S01, S02 y S04. Primera pasada del cribado de título y resumen (Claude propone, el usuario revisa; 30 de calibración con reglas acordadas: revisiones → Duda, control adaptativo solo con RL → Incluir): **480 Incluir, 253 Duda, 387 Excluir** (EC2: 317, EC1: 70); pasan a texto completo 733 (`Busquedas/Texto_completo_lista.csv`). Muestra del 20 % para el segundo revisor: 224 registros (archivos en `Busquedas/Muestra_segundo_revisor/`); sin segundo revisor no hay kappa. Después se redujo la petición a **50 registros** (los 50 primeros, 30 de calibración y 20 más; `Muestra_segundo_revisor_50.xlsx`, entrega hasta el 6-nov) para facilitar que un revisor acepte; el kappa saldrá menos preciso y se declara como limitación. Una segunda pasada hecha por Claude (kappa 0,93 en los 224; 0,85 en los 50) es solo una prueba de consistencia interna y no sustituye al revisor humano. A pedido del usuario, esa pasada de 50 se cargó en la columna L de Cribado como **provisional** (Resumen_PRISMA!A41 lo avisa en rojo) para seguir avanzando: a=35, b=1, c=2, d=12, concordancia 0,94 y kappa 0,85. Las 3 discrepancias son casos fronterizos (R0622 y R0576, sin control semafórico claro; R0587, detección de luces de semáforo). Al llegar el revisor humano se sobrescribe la columna L y se borra el aviso. Se limpió `sombra digital/` (versiones anteriores del protocolo y auxiliares LaTeX a `reciclaje/`; vigente: `Final/`). Guía de trabajo: `sombra digital/Guia_cribado_OE1.docx`.

## [2026-09-22] `formato-corregido.pdf` recompilado — se instaló MiKTeX

El usuario pidió cerrar y recompilar `protocolo-v4/formato-corregido.pdf` (pendiente desde el 19-sep). La máquina no tenía ninguna distribución LaTeX instalada; se instaló MiKTeX vía `winget` y se recompiló con `pdflatex` → `bibtex` → `pdflatex` ×2: 26 págs., bibtex sin advertencias (34 entradas), sin referencias sin resolver ni avisos de "rerun" pendiente. El archivo ya incluye la nota GGG-26 sobre el OE1 que se había añadido a `cuerpo.tex` el 19-sep. `formato-corregido.pdf` y `formato-MCIE.pdf` quedan ahora sincronizados con el mismo `cuerpo.tex`. Detalle en [[correcciones-protocolo]] (seguimiento 22-sep); cerrado en [[../estudio/pendientes]].

## [2026-09-19] Póster y presentación alineados con v4

Se crearon `poster_sombra_digital_v4` y `SynchroCity_Digital_Shadow_v4.pptx` (los originales quedan intactos). Se descubrió que el tablero de validación del póster original mostraba cifras inventadas como resultados; en v4 son criterios de aceptación. Detalle en [[material-difusion]].

## [2026-09-19] Correcciones de la ronda 2 aplicadas sobre MCIE (4) y `reciclaje/` conciliado

Se verificó `protocolo-v4/formato-corregido.pdf` contra los informes de la ronda 2 (todo aplicado salvo la nota del OE1, GGG 26) y se comprobó que v4 no desciende directamente de `MCIE___Efrain_Alvarado_Final (4)`. Se produjo `sombra digital/Final/corregido_4_vigente/MCIE_Efrain_Alvarado_Final_4_corregido.tex/.pdf` (31 págs.): MCIE (4) + ronda 1 como base y las 58 correcciones punto por punto, con bibliografía verificada y anexo PRISMA como plantilla; incluye `_reconstruccion/` con la base y el script que regenera el `.tex`. Detalle en [[correcciones-protocolo]] (Ronda 4). El usuario restauró desde `reciclaje/` 34 de los 65 elementos retirados el 18-sep; el manifiesto, el LEEME y los enlaces del wiki se actualizaron.

## [2026-09-18] Depuración del vault: material retirado a `reciclaje/`

A pedido del usuario se retiraron 65 elementos (954 MB) desactualizados o duplicados a `reciclaje/`, conservando rutas y sin borrar nada (guía: `reciclaje/LEEME.md`; manifiesto `reciclaje/_manifiesto.tsv`; script `reciclaje/restaurar.py`). En la tesis: las líneas anteriores del protocolo (`corregido`, `actualizado_v2/v3`, `MCIE_Efrain_v7_logo/`, `sd_tmp.*`, `sombra_digital.*`), el PPTX original, tres zips de instantáneas antiguas, `tesis_protocolo*` (borradores de mayo) y dos duplicados voluminosos (`federated learning frameworks.pdf`, `carga vehiculos electricos.pdf`). Fuera de la tesis: `M2/respaldo/`, el `Presentacion.mp4` duplicado de M5 y 6 zips cuyo contenido existe idéntico fuera, y basura temporal (`~$*`, `~WRL*.tmp`, `.DS_Store`, `__MACOSX`). Las rutas citadas en el wiki se actualizaron; las entradas históricas de esta bitácora y de `log.md` conservan las rutas de entonces.

## [2026-09-18] Versión v4 del protocolo en dos formatos y verificación bibliográfica

El usuario pidió llevar **ambas** líneas del protocolo (`corregido` y `actualizado_v3`) a un estado completo, con todas las correcciones y actualizaciones. Se creó `sombra digital/protocolo-v4/` (contenido común + formato corregido + formato MCIE v7, 26 págs. cada uno). Al verificar la bibliografía contra Crossref se descubrió que ~21 referencias del protocolo no existen o apuntan a otros artículos (incluidas las de la Tabla 1 y del anexo PRISMA); se retiraron y se sustituyeron por trabajos verificados. El anexo PRISMA pasó a plantilla (la búsqueda real de OE1 sigue pendiente). Se incorporaron datos reales (GAD Cuenca, red SUMO de Cuenca del grupo, conteos de movilidad 2023). El borrador Word se rehízo como `SynchroCity_Tesis_Borrador_2026-09-18.docx` alineado con v4 (el de 09-17 quedó en `correcciones/_obsoletos/`). Detalle en [[correcciones-protocolo]] (Ronda 3).

## [2026-09-18] Reorganización de la carpeta de correcciones

El usuario renombró `tesis/Nueva carpeta` a "correcciones" (quedó como `Correciones`, con una "c" menos) y la movió dentro de `sombra digital/`, indicando que **desde ahí continuará la tesis**. Se revisó y reorganizó: carpeta renombrada a `correcciones`; `ronda-1_2026-07-03/` (versión revisada, `correcciones.docx` con 9 comentarios, snapshot LaTeX que compila y produce el `sd_tmp.pdf` de 28 pp.); `ronda-2_2026-07-22/` (informe Astudillo-Salinas y correcciones GGG, movidos desde `sombra digital/`); `_duplicados-verificados/` (2 copias idénticas por MD5); y un `LEEME.md` con la línea de tiempo de versiones, el estado de cada observación y las decisiones pendientes. Nada se borró; ver `_manifiesto-reorganizacion.txt`.

Hallazgos: (1) la ronda 1 se aplicó completa (2 comentarios no verificables por texto); (2) la versión `v3` (23-jul) casi no contiene las correcciones de fondo de la ronda 2 (verificado por texto), mientras `sombra_digital_corregido` (22-jul) las incorpora completas; la última versión con las correcciones aplicadas es esa; (3) la ronda 1 borró el OE de evaluación de CSA y la ronda 2 pidió añadir uno: contradicción a confirmar con el director. Detalle en [[correcciones-protocolo]].

## [2026-09-18] Ingesta de correcciones, material de difusión y papers de referencia

Se ingirieron los tres bloques que estaban "pendientes de ingesta". Páginas nuevas: [[correcciones-protocolo]] y [[material-difusion]]; reescrita la sección de papers de [[estado-del-arte]]. Hallazgos que cambian cosas:

1. **Dos líneas divergentes del protocolo.** Las correcciones de los revisores (Astudillo-Salinas: 18 de fondo; "GGG": 40 de forma) están aplicadas por completo en `sombra_digital_corregido.tex` (22-jul) pero **casi ausentes** en `actualizado_v3.pdf` (23-jul), cuya fuente es `MCIE_Efrain_v7_logo/main.tex` (≥3 intersecciones, OE1–OE5, HBEFA 3.1; matiz añadido tras la reorganización de `correcciones/`). Decisión pendiente: cuál es la vigente. Ver [[../estudio/pendientes]].
2. **Bibliografía con problemas de integridad.** Varias entradas de `references.bib` contradicen los PDF reales del vault, y otras están marcadas "pendiente de verificación". Detalle en [[estado-del-arte]].
3. **Los "9 papers"** son la lista de trabajos relacionados de la presentación `ITS_v1.pdf` del DEET; se leyeron los que hay en el vault y se corrigieron 6 suposiciones previas del wiki (autoría, venue, duplicados, dos PDF que no eran papers).
4. **Póster y PPTX**: derivan de la línea v3; sus "resultados" (dashboard) son ilustraciones generadas, no mediciones; el PPTX es de imágenes con el guion en las notas del orador.
5. Hallazgos útiles para el trabajo: red SUMO de Cuenca de 114 km² con 361 semáforos y ciclo fijo real de 90 s (42/6/42) ya construida por el grupo (Gap-Fuzzy); prototipo *hardware-in-the-loop* con regulador real vía UNE 135401-4 (`ITS_v1`).

## [2026-09-18] Corrección de mención: "Procesamiento Digital de Señales y Comunicaciones" → "Electrónica y Control"

El usuario aclaró que ya no cursa la mención "Procesamiento Digital de Señales y Comunicaciones" sino **"Electrónica y Control"** (la mención que este wiki ya asumía correctamente desde su creación, según `CLAUDE.md`). El encabezado de la mención antigua seguía impreso en los documentos LaTeX fuente de "sombra digital", que no habían sido corregidos:

- `sombra digital/sombra_digital.tex`, `sombra_digital_corregido.tex`, `sd_tmp.tex`
- `sombra digital/MCIE_Efrain_v7_logo/main.tex` (identificado como la fuente real de `actualizado_v3.pdf`, por coincidencia exacta de tamaño de archivo)
- `tesis/Nueva carpeta/sombra_digital.tex` (esa carpeta hoy es `sombra digital/correcciones/ronda-1_2026-07-03/fuente-latex/`)
- `sombra digital/poster/poster_sombra_digital.tex`

Se corrigió el encabezado en los 6 archivos y se recompiló `MCIE_Efrain_v7_logo/main.tex` (pdflatex + bibtex + 2 pasadas, sin citas indefinidas). El PDF resultante es `sombra digital/actualizado_v3_mencion-EyC.pdf` — **el mismo contenido de v3**, solo con la mención corregida (primero se llamó `actualizado_v4.pdf`, pero se renombró porque no es una versión nueva de contenido; ver la entrada de ingesta más abajo). `actualizado_v3.pdf` se conserva sin tocar. También se recompiló `sombra_digital_corregido.tex` in situ (sobrescribe su propio `.pdf`).

**Segunda pasada (misma fecha)**: una revisión inicial de los `.docx` había pasado por alto la mención antigua (la búsqueda fallaba por el acento). Se corrigieron además: `SynchroCity_DenunciaTesis.docx`, `FORD-FULKERSON Y EDMONDS-KARP actualizado.docx`, `ford_fulkerson_edmonds_karp_synchrocity.docx`, `tesis corregida.pptx`, y los informes de M5 `K means sombra digital/k means sombra digital.docx` y `louvain sombras digitales/louvain sombras digitales.docx`; el PDF del póster se recompiló con XeLaTeX; y del PPTX `SynchroCity_Digital_Shadow.pptx` (mención incrustada en la imagen de la portada y en las notas) se generó una copia nueva `SynchroCity_Digital_Shadow_EyC.pptx`. No se tocaron entregas de otros módulos ni el borrador de junio (`tesis-gemelos-digitales-cuenca-master`), que conservan la mención con la que se escribieron.

**No se tocó** `Gemelo Digital/gemelos-digitales-tesis/tesis-gemelos-digitales-cuenca-master/main.tex` por ser el borrador de junio 2026 ya superado y conservado deliberadamente como antecedente histórico del framing de "Gemelo Digital".

## [2026-09-17] Borrador de tesis completo en Word para sustentación

A pedido del usuario ("necesito de tu ayuda, desarróllame el tema como si ya fuera a presentar la tesis definitiva"), se generó `sombra digital/SynchroCity_Tesis_Borrador_2026-09-17.docx` (**reemplazado el 2026-09-18 por `SynchroCity_Tesis_Borrador_2026-09-18.docx`**; el original está en `correcciones/_obsoletos/`): un borrador con la estructura completa de una tesis (portada, resumen/abstract, 6 capítulos, referencias, anexos), construido enteramente sobre el contenido ya ingerido en [[protocolo]], [[estado-del-arte]], [[cronograma]] y [[../entidades/synchrocity-algoritmos-m5]].

El documento distingue explícitamente entre lo ya ejecutado (los 6 estudios de factibilidad algorítmica de M5, presentados como resultados preliminares en el Cap. 4) y las metas comprometidas aún pendientes de ejecución empírica (OE2-OE4, correspondientes a S2-S3 del cronograma) — no se inventaron resultados de CPE/MAPE/reducción de retraso que todavía no existen. Es un documento de trabajo, no la versión final: antes de sustentar, debe completarse la sección 4.3 con resultados reales conforme avancen las fases 2-4, y verificarse la bibliografía (año/volumen/DOI) contra las fuentes originales en `tesis/`.

## [2026-07] Formalización del protocolo — pivote de "Gemelo Digital" a "Sombra Digital"

El repositorio `tesis-gemelos-digitales-cuenca-master/` (borrador del 10 de junio de 2026) enmarcaba el proyecto como un **Gemelo Digital bidireccional** ("Gemelos digitales para movilidad urbana sostenible — Control semafórico adaptativo mediante visión por computadora y fusión de datos heterogéneos").

A partir del 3 de julio de 2026 (`sombra_digital.tex`), el proyecto se reformula explícitamente como **Sombra Digital (SD)** — sincronización estrictamente **unidireccional** (físico→virtual), distinción tomada de la taxonomía de Kritzinger et al. (2018): modelo digital (sin intercambio) / sombra digital (unidireccional) / gemelo digital (bidireccional con lazo de actuación). El nombre del sistema se fija como **SynchroCity**.

Entre el 20 y el 23 de julio de 2026 el documento pasa por varias rondas de corrección (`sombra_digital_corregido.tex` → `actualizado_corregido.pdf` → `actualizado_v2.pdf` → `actualizado_v3.pdf`, la versión más reciente), incorporando limitaciones declaradas explícitas (homografía plana en terreno con pendiente, dependencia de Google Maps sujeta a ToS, HBEFA 3.1 calibrado para flota europea) y una jerarquía de validación explícita entre fuentes de datos.

**El documento formal ("Denuncia del Tema de Tesis") queda firmado por estudiante y director el 13 de julio de 2026.** Ver contenido completo en [[protocolo]].

## [2026-07] Aplicación de los algoritmos de M5 como estudios de factibilidad

En paralelo a la formalización del protocolo, cada assignment del curso M5 (Redes Complejas) se reutiliza como pieza de avance real de la tesis: Dijkstra, Floyd-Warshall, Ford-Fulkerson/Edmonds-Karp, K-means, Louvain y Percolación se aplican directamente a componentes de la arquitectura SynchroCity (enrutamiento, clasificación de congestión, degradación controlada). Ver detalle completo en [[../entidades/synchrocity-algoritmos-m5]].

## [2026-06] Borrador inicial como Gemelo Digital

Primer borrador completo de tesis (`tesis-gemelos-digitales-cuenca-master/main.tex`, compilado 10 de junio de 2026) bajo el marco de Gemelo Digital, con estructura clásica de 5 capítulos (introducción, marco teórico, metodología, resultados, conclusiones). Superado por el pivote a Sombra Digital de julio 2026, pero conservado en el vault como antecedente directo del framing actual.

## Pendiente de ingesta

- ~~informe_correcciones / correcciones_ggg~~, ~~póster y PPTX~~, ~~papers de referencia~~: ingeridos el 2026-09-18 (ver arriba).
- `poster/SynchroCity_Urban_Digital_Shadow.pptx` (10-jun, versión previa del PPTX) y `sombra digital/readme.docx` (4 MB): no examinados.
- Dos PDF citados por el grupo que **no están en el vault**: Barbecho et al. 2021 (*Computer Communications*) y Bazán-Guillén et al. 2025 (*IEEE OJ-COMS*).
- Lectura completa de `carga vehiculos electricos.pdf` (protocolo de J. Quito, 43 pp.) — solo se identificó su portada.

## 2026-12-04 — La interfaz web, registrada

El usuario no encontraba la maqueta de la interfaz del 19-nov. Estaba en `sombra digital/Final/MCIE_corregido/`, junto a los archivos del protocolo, y se movió con su lista de requisitos a `sombra digital/Desarrollo y produccion/Interfaz_web/`. Queda documentada en [[interfaz-web]]. Pendiente: adaptar la maqueta y los requisitos de 5 nodos a la red ampliada ([[zona-de-estudio]]).

# Segundo cerebro — Maestría en Ciencias de la Ingeniería Eléctrica, mención Electrónica y Control (Cohorte IV, U. Cuenca)

Este archivo es el **esquema** (schema) del patrón LLM Wiki de Karpathy aplicado a este vault. Define cómo Claude debe leer, mantener y ampliar el wiki que vive en [`wiki/`](wiki/index.md). Léelo completo antes de tocar `wiki/`.

## Quién es el usuario

Efraín Alvarado. Ingeniero Eléctrico (Sistemas de Potencia) de profesión, con una Maestría en Sistemas de Información Gerencial (ESPOL) ya terminada. Cursa esta segunda maestría (Cohorte IV, en Electrónica y control) en Ciencias de la Ingeniería Eléctrica, enfocado en **llevar automatización de sistemas eléctricos, electrónicos, control, informáticos y robóticos hacia la IA** — no busca ser investigador de IA pura, busca aplicarla a control, instrumentación, sistemas embebidos y procesos industriales. Su proyecto de tesis, **SynchroCity**, es el caso de uso central donde convergen varios módulos: una **sombra digital** (SD, sincronización unidireccional físico→virtual, no un gemelo digital bidireccional) de tráfico urbano en Cuenca para evaluar algoritmos de Control Semafórico Adaptativo, con fusión bayesiana de datos heterogéneos (visión por computadora, APIs externas, históricos municipales). **Convención de términos (acordada 2026-12-02):** «sombra digital» se usa **exclusivamente para la tesis** (carpeta `sombra digital/`, wiki `wiki/tesis/`); «gemelo digital» queda como término **general, para cualquier otra aplicación**. **Carpetas (acordado 2026-12-05):** los gemelos digitales en general viven en `Gemelo Digital/` (el curso de Escuela Global `curso.pdf`/`curso0.pdf` y su programa de estudio `programa/`); el gemelo digital **de la etapa anterior de la tesis** vive en `Gemelo Digital/gemelos-digitales-tesis/`, que es el repositorio propio `chino111160/gemelos-digitales-tesis` (privado, creado el 2026-12-05; ignorado por este repo) y guarda además los protocolos de referencia de formato, `cronograma presentacion.pdf`, el prototipo de dashboard de mayo 2026 (`prototipo_dashboard_2026-05/`), el borrador inicial de junio 2026 (`tesis-gemelos-digitales-cuenca-master/`) y el inventario `gemelos-digitales_contenido.docx`. El framing de "gemelo digital" fue la formulación inicial de la tesis; el protocolo formal (julio 2026) la redefine explícitamente como sombra digital — ver [`wiki/tesis/protocolo.md`](wiki/tesis/protocolo.md) y [`wiki/tesis/bitacora.md`](wiki/tesis/bitacora.md) para la evolución.

Al sintetizar contenido, prioriza siempre la pregunta: **¿cómo conecta esto con automatización + IA?** — un concepto de M4 (Ciencia de Datos) es más valioso en este wiki si se enlaza con dónde se puede aplicar en M6/M7/M8 (electrónica, modelado, informática industrial) o en la tesis, y no solo como teoría aislada.

## Las tres capas

1. **Fuentes crudas (inmutables)** — todo lo que ya existe en `M1_Sistemas de Investigacion/` … `M8_Informatica Industrial/` (las carpetas de módulo llevan guion bajo tras el número; el resto del nombre conserva los espacios), `sombra digital/` (material de la tesis), `Gemelo Digital/` (curso, papers y borrador inicial), `Automatizacion/` (laboratorio de automatización, el curso externo de PLC y SCADA y material afín) y `Varios/`: diapositivas, PDFs, enunciados, entregas, datasets, proyectos de código. Nunca se editan ni se mueven al ingerir — se leen y se citan. Están gitignoreados en su mayoría (PDF/PPTX/DOC/zip/datasets pesados, ver `.gitignore`), así que **solo el wiki queda versionado en git**; trátalas igual de en serio aunque no vayan al historial.
2. **El wiki** (`wiki/`) — páginas markdown generadas y mantenidas por Claude. Esta es la capa que se lee, se enlaza en el graph view de Obsidian, y la que evoluciona con cada ingesta.
3. **Este esquema** (`CLAUDE.md`) — se co-evoluciona con el usuario. Si en una sesión se acuerda una convención nueva (una carpeta nueva, un formato de frontmatter distinto, un flujo de ingesta diferente), esa convención se documenta aquí antes de terminar la sesión.

> Nota: este vault también tiene `graphify-out/` (salida del skill `/graphify`, un grafo de código/entidades auto-generado y no versionado). Es una herramienta distinta con otro propósito — no confundir con `wiki/`. `wiki/` es curado conversacionalmente página por página; `graphify-out/` es un grafo estructural regenerable. No hace falta mantenerlos sincronizados.

## Estructura de `wiki/`

```
wiki/
  index.md              — catálogo de TODO el wiki, organizado por categoría
  log.md                 — bitácora cronológica append-only de ingestas/queries/lints
  modulos/                — una página por módulo (M1..M8): overview, temario, estado de avance, enlaces a conceptos y fuentes
  conceptos/              — páginas transversales de conceptos técnicos (p.ej. "filtro-de-kalman.md", "clustering.md") que pueden originarse en un módulo pero aplicar a varios
  entidades/               — profesores, herramientas/software, datasets, proyectos de curso, papers clave citados más de una vez
  sintesis/                — páginas de síntesis propia: comparaciones, conexiones entre módulos, ideas para la tesis o para proyectos de automatización+IA que nacen de una pregunta del usuario
  tesis/                    — hub reforzado del proyecto de tesis (SynchroCity — sombra digital de tráfico para control semafórico adaptativo, Cuenca): protocolo, estado del arte, cronograma, gaps, bitácora de avance
  estudio/                  — acompañante de estudio activo: pendientes.md (prácticas/exámenes por venir) y repaso.md (conceptos marcados para repasar)
```

Nombres de archivo: `kebab-case`, sin tildes, español. Ej. `wiki/conceptos/filtro-de-kalman.md`, `wiki/modulos/m7-modelado-identificacion.md`.

### Convención de módulos

Cada carpeta `M<N> ...` del vault tiene su página espejo en `wiki/modulos/m<n>-slug.md`:

- m1-sistemas-investigacion.md
- m2-procesos-estocasticos.md
- m3-matematicas-avanzadas.md
- m4-ciencia-datos.md
- m5-redes-complejas.md
- m6-diseno-electronico-sistemas-embebidos.md
- m7-modelado-identificacion.md
- m8-informatica-industrial.md

Cada página de módulo enlaza a la carpeta cruda correspondiente (ruta relativa, p.ej. `../../M7_Modelado e identificacion/`), lista sus fuentes ya ingeridas vs. pendientes, y enlaza a los conceptos/entidades que ha generado.

### Frontmatter de páginas

Toda página nueva en `wiki/` lleva YAML frontmatter (para Dataview y para que Claude filtre rápido):

```yaml
---
tipo: concepto | entidad | modulo | sintesis | tesis | estudio
modulo: [M4, M7]        # módulos relacionados, si aplica
tags: [ia, control, embebidos, ...]
fecha_creacion: YYYY-MM-DD
fecha_actualizacion: YYYY-MM-DD
fuentes: 3                # cuántas fuentes crudas alimentan esta página
estado: activo | pendiente | archivado
---
```

## Operaciones

### Ingest (por defecto: una fuente a la vez, con discusión)

El usuario prefiere ingerir **una fuente a la vez y conversar sobre ella** antes de escribir páginas — no hacer ingesta masiva sin supervisión salvo que él lo pida explícitamente para una sesión puntual. Flujo por fuente:

1. Leer la fuente cruda (PDF/PPTX/DOCX/código/dataset).
2. Comentar con el usuario los puntos clave y cómo se conectan con lo que ya hay en el wiki (especialmente con `sintesis/` y `tesis/` si aplica).
3. Escribir/actualizar la página de módulo correspondiente en `modulos/`.
4. Crear o actualizar páginas de `conceptos/` y `entidades/` que la fuente toque — una fuente puede tocar varias páginas a la vez.
5. Actualizar `index.md`.
6. Añadir entrada a `log.md`.
7. Si la fuente es una práctica/examen con fecha, o revela un tema para repasar, actualizar `estudio/pendientes.md` o `estudio/repaso.md`.

**PDFs de diapositivas (Beamer/overlays):** buena parte del material de clase son PDFs exportados de LaTeX Beamer con overlays — cada "slide" real aparece repetido varias veces en el PDF (una vez por cada viñeta que se revela). Leer esto con la herramienta `Read` (que rasteriza página por página) es carísimo en tokens y mayormente redundante. En vez de eso: extraer texto con `pdftotext -layout archivo.pdf -`, dividir por form-feed (`\f`), y deduplicar quedándose con la última ocurrencia de cada número de slide (se identifica con el pie de página tipo `N / TOTAL`). Guardar el resultado deduplicado en el scratchpad y leerlo desde ahí. Solo recurrir a `Read` con imágenes para las páginas con contenido gráfico/diagramas que el texto no capture.

**Evita recorrer/globbear árboles de dependencias vendorizadas** dentro de subcarpetas de proyecto (`.venv`, `node_modules`, `__pycache__`, `.git` — aparecen dentro de `M2_Procesos Estocasticos/e-mails/Jupiter_proyectos`, `M3_Matematicas Avanzadas/algoritmos trabajo final/work`, `M5_Redes Complejas/Deteccion de Anomalias`, entre otros). Lee el archivo específico que necesitas en vez de listar/globbear toda la carpeta del módulo.

### Query

Al responder una pregunta: primero leer `wiki/index.md` para ubicar páginas relevantes, luego abrir esas páginas concretas (no releer fuentes crudas salvo que la página del wiki no alcance el detalle necesario). Si la respuesta genera una síntesis nueva de valor (comparación, conexión entre módulos, argumento para la tesis), ofrecer guardarla como página nueva en `sintesis/` en vez de dejarla solo en el chat.

### Lint (a pedido, o al cerrar una sesión de ingesta larga)

Revisar: páginas huérfanas sin enlaces entrantes, contradicciones entre páginas, conceptos mencionados 2+ veces sin página propia todavía, referencias cruzadas faltantes entre módulos afines (p.ej. M4↔M7, M5↔M8), y vencimientos en `estudio/pendientes.md` que ya pasaron y deben archivarse.

## `index.md` y `log.md`

- `index.md`: catálogo por categoría (Módulos, Conceptos, Entidades, Síntesis, Tesis, Estudio), cada entrada como `- [Título](ruta.md) — resumen de una línea (módulo, fecha)`.
- `log.md`: append-only, cada entrada empieza con el prefijo `## [YYYY-MM-DD] tipo | Título` donde `tipo` ∈ `ingest | query | lint | sintesis`. Esto la hace grepeable (`grep "^## \[" wiki/log.md`).

## Función de estudio activo (`estudio/`)

Además de wiki de referencia, este segundo cerebro también funciona como acompañante de estudio:

- `estudio/pendientes.md`: prácticas, exámenes, entregas y protocolos de tesis con fecha límite conocida, con estado (pendiente/entregado).
- `estudio/repaso.md`: conceptos que el usuario marcó como "para repasar" durante una conversación — lista simple con enlace a la página de concepto y motivo.

No es un gestor de tareas completo (no reemplaza un TODO app) — es memoria de contexto académico para que Claude recuerde qué está en juego sin que el usuario lo repita cada sesión.

## Hub reforzado de tesis (`wiki/tesis/`)

El proyecto de tesis — **SynchroCity**, sombra digital de tráfico urbano en Cuenca para evaluación de Control Semafórico Adaptativo (director: Ph.D. Pablo Andrés Barbecho Bautista, mismo profesor de M8) — recibe tratamiento de proyecto de investigación activo, no solo de "módulo más":

- `protocolo.md` — protocolo formal de tesis ("Denuncia del Tema de Tesis", firmada 13-jul-2026): pregunta de investigación, objetivos OE1-OE5, metodología en 5 fases, recursos, cronograma, riesgos. Fuente vigente: `sombra digital/Final/corregido_4_vigente/MCIE_Efrain_Alvarado_Final_4_corregido.pdf` (31 págs., con las correcciones de la ronda 2; la versión de julio `actualizado_v3.pdf` y `protocolo-v4/` se retiraron a `reciclaje/` el 2026-10-27; también `Gemelo Digital/gemelos-digitales-tesis/Protocolo___CohIV.pdf` y `Gemelo Digital/gemelos-digitales-tesis/MCIE___Protocolo_Jose_Quito.pdf` como referencia de formato).
- `estado-del-arte.md` — síntesis de los papers del grupo, cuyos PDF están en `sombra digital/Referencias_PDF/` (R01–R34; desde el 2026-12-03 las copias duplicadas de `Gemelo Digital/` están en `reciclaje/`) (varios del propio grupo de investigación del director) organizados en los 3 ejes de la revisión PRISMA: visión por computadora vehicular, fusión de datos heterogéneos en ITS, control semafórico adaptativo — con tabla comparativa y gaps identificados.
- `cronograma.md` — hitos por semestre y riesgos/mitigaciones (basado en la Tabla 2/3 del protocolo y `Gemelo Digital/gemelos-digitales-tesis/cronograma presentacion.pdf`).
- `bitacora.md` — avance narrado sesión a sesión, incluida la evolución del framing de "Gemelo Digital" (borrador de junio 2026, ver `Gemelo Digital/gemelos-digitales-tesis/tesis-gemelos-digitales-cuenca-master/`) a "Sombra Digital" / SynchroCity (protocolo formal de julio 2026).
- **El OE1 final (revisión sistemática) se desarrolla en el submódulo `sombra digital/Desarrollo y produccion/SLR/`** (origin `Pbarbecho/SLR---Efrain`, fork `chino111160/SLR---Efrain`, rama de trabajo `oe1-final`). Allí están el documento maestro `slr_oe1.tex`, que parte del Anexo 1 íntegro y crece de forma incremental; `CAMBIOS.md`, que registra cada ampliación; y `datos/`, con el protocolo de la revisión, la hoja de extracción y `Busquedas/`. Todo hallazgo nuevo del estado del arte se incorpora ahí y se anota en `wiki/entidades/slr-articulo-oe1.md`. Los commits del submódulo se hacen con `-c user.name=chino111160 -c user.email=chino111160@gmail.com` y se suben solo al remoto `fork`, nunca a `Pbarbecho/*`.
- Los 6 informes de M5 que aplican cada algoritmo del curso (Dijkstra, Floyd-Warshall, Ford-Fulkerson/Edmonds-Karp, K-means, Louvain, Percolación) directamente a un componente de SynchroCity están documentados en `wiki/entidades/synchrocity-algoritmos-m5.md` — es el puente más directo entre coursework y tesis de todo el vault.

Todas estas páginas deben enlazar hacia atrás a los conceptos técnicos relevantes en `conceptos/` (control, aprendizaje por refuerzo, teoría de grafos, series de tiempo, etc.) que vienen de los módulos de coursework — ese es el puente que conecta la maestría con la tesis.

## Convenciones de git

Solo `wiki/*.md`, `CLAUDE.md` y `.obsidian/app.json` se versionan de forma rutinaria (las fuentes crudas ya están gitignoreadas por tipo — ver `.gitignore`). Crear commits automáticamente al terminar cada tarea que modifique esos archivos, con un mensaje descriptivo y sin esperar a que el usuario lo pida. No hacer push salvo que el usuario lo pida explícitamente.

Además se versionan, con commits por grupo y a petición, las carpetas de entrega y los proyectos propios de cada módulo (p. ej. `Taller1_entrega/`, `Taller_2_entrega/`, las fuentes LaTeX de la tesis). Quedan siempre fuera, y por eso están en `.gitignore`: los artefactos de compilación de LaTeX (`.aux`, `.log`, `.out`, `.bbl`, `.blg`, `.synctex.gz`), las imágenes de firma y datos personales, y las páginas web guardadas desde el navegador. Al commitear, usar siempre rutas explícitas (`git commit -- <rutas>`), porque este repo suele tener cambios de otras sesiones en el índice.

Los datos crudos descargados para la tesis (datos abiertos, extractos de OSM y sus tablas derivadas) viven en `sombra digital/Desarrollo y produccion/Datos/`, con sus scripts de conversión en `sombra digital/Desarrollo y produccion/Datos/_scripts/`. Los datos están en `.gitignore` desde 2026-12-03 (`sombra digital/Desarrollo y produccion/Datos/*`) y se documentan en `wiki/entidades/`. La excepción es `_scripts/`, que **sí se versiona** para poder regenerarlos: su orden de ejecución está en `_scripts/LEEME.md`. Las fotos o escaneos de oficios firmados viven en `sombra digital/Desarrollo y produccion/Oficios/`, también ignorada porque llevan firmas.

Tampoco se versionan los instaladores y binarios de terceros (`*.iso`, `*.exe`, `*.dll`, `*.rar`, `*.7z`), ignorados en `.gitignore` desde 2026-11-05: GitHub rechaza archivos de más de 100 MB y `Automatizacion/laboratorio/` (antes `laboratorio/` en la raíz, movida ahí por el usuario en dic-2026) por sí sola tenía unos 17 GB de instaladores; quedan unos 10 GB (TIA Portal, PLCSIM, Anaconda…), porque el 2026-12-03 los de LabVIEW, NI-DAQmx, UaExpert y Radmin, ya instalados en el PC, pasaron a `reciclaje/`. Se quedan solo locales; los proyectos y materiales de `Automatizacion/laboratorio/` y `M8_.../OPC UA/` sí se versionan. Antes de hacer `git add` sobre una carpeta nueva, comprobar tamaños con `git status --short -uall` para no intentar subir binarios grandes.

Ubicación del vault: `C:\Users\chino\Documents\maestria` (movido desde `Documents\Documents\maestria`; en Obsidian se abre esa carpeta como bóveda). Dentro hay repositorios anidados con su propio remoto que este repo ignora o no versiona: `Varios/msig` (`chino111160/edcee`, rama `master`), `Varios/Pagina web` (`chino111160/Pagina-web`; ambos salieron del índice de este repo el 2026-12-03) y los proyectos listados en `.gitignore` como «con su propio repo». `cuantica/` (proyecto personal de computación cuántica en Qiskit, Cirq y PennyLane, creado el 2026-10-29) **sí se versiona** en este repo (no está en `.gitignore`; los artefactos de entorno como `.venv/` y `__pycache__/` sí se ignoran); su página en el wiki es [`wiki/entidades/proyecto-cuantica.md`](wiki/entidades/proyecto-cuantica.md) y se amplía al ingerir sus fuentes, una a la vez, como el resto del vault.

## Carpeta `reciclaje/`

`reciclaje/` (raíz del vault) guarda el material retirado por estar desactualizado o duplicado, **con la misma ruta relativa que tenía** (con los nombres actuales de carpeta, p. ej. `M5_Redes Complejas/...`) y un manifiesto (`_manifiesto.tsv`, `LEEME.md`, `restaurar.py`). No es fuente ni se ingiere en el wiki; el usuario la revisa y decide qué recuperar o borrar. Al retirar material nuevo: mover (nunca borrar), añadir a ese manifiesto y actualizar las rutas citadas en el wiki.

# Protocolo de tesis SynchroCity — versión v4 (2026-09-18)

Las dos líneas del protocolo (`sombra_digital_corregido` y `actualizado_v3`/formato MCIE v7) quedan actualizadas con **el mismo contenido**, todas las correcciones de ambos revisores y una bibliografía verificada. Lo único que las distingue es el formato de página.

| Archivo | Formato | Págs. |
|---|---|---|
| `formato-corregido.pdf` (`.tex`) | El de `sombra_digital_corregido` (logo `logo_ucuenca`, márgenes 3/4/2,5 cm) | 26 |
| `formato-MCIE.pdf` (`.tex`) | El de `MCIE_Efrain_v7_logo` (logo `logo.png` en el encabezado, márgenes 2/2,5/2,5 cm) | 26 |

Estructura: `portada.tex` + `cuerpo.tex` (contenido común, **edita solo estos dos**) + un envoltorio por formato + `referencias.bib`. Para recompilar: `pdflatex` → `bibtex` → `pdflatex` ×2 sobre cada `formato-*.tex`. Los archivos originales (`sombra_digital_corregido.*`, `MCIE_Efrain_v7_logo/`, `actualizado_v3.pdf`) **no se modificaron**; se retiraron a `reciclaje/` el 18-sep y se restauraron el 19-sep a `tesis/sombra digital/` (ver `reciclaje/LEEME.md`).

## Qué se hizo

1. **Base de contenido: `sombra_digital_corregido.tex`**, que ya tenía las 18 observaciones de Astudillo-Salinas y las de GGG (2 intersecciones y grafo de 5 nodos, OE1–OE6, HBEFA 4.2, Webster con x<0,85, MDP formal, Wilcoxon, OpenStreetMap, LOPDP, PRISMA 2020, "Desarrollar"). El formato MCIE recibe ese mismo cuerpo: así `actualizado_v3` también queda con todas las correcciones.
2. **Bibliografía verificada contra Crossref** (DOI por DOI). Ver la tabla siguiente.
3. **Tabla comparativa reconstruida** (Tabla 1) solo con 7 trabajos verificados.
4. **Anexo PRISMA rehecho** (ver "Lo que falta").
5. **Correcciones de fondo en el texto**: `ByteTrack` se citaba con el artículo de DeepSORT (ahora Zhang et al. 2022); `YOLOv8x` se citaba con el de YOLO-NAS (ahora Ultralytics); la cifra "MAE −10 a −20 %" atribuida a un survey inexistente se cambió por STGCN/DCRNN sin cifra; el umbral de 0,8 m atribuido a "He et al." pasa a ser "umbral de diseño"; "SCATS mejora al tiempo fijo" (sin sustento) se reformuló; "costo prohibitivo" (citaba un plan inexistente) → "costo elevado" con alternativas verificadas; la tabla decía "Cuadro" y el texto "Tabla" → ahora "Tabla" en ambos.
6. **Actualizaciones con datos reales**: sistemas semafóricos de Cuenca (240 aislados + 100 centralizados, 84 del tranvía; GAD Cuenca, 11-jul-2023); ciclo fijo de referencia de 90 s (42/6/42) y red SUMO de Cuenca de 114 km² con 361 semáforos (Pérez Vargas et al. 2025) como punto de partida de OE4; los **"Conteos de Movilidad 2023"** de la Dirección de Movilidad–EMOV EP, datos abiertos con 49 archivos de intersecciones, como insumo inicial de los históricos (OE3); resultados reales del grupo en Trabajos Previos.
7. Mención "Electrónica y Control" en ambos encabezados; Declaración menciona a ambos revisores.

## Referencias eliminadas o sustituidas (por qué)

Verificación con `api.crossref.org` el 2026-09-18. **DOI inexistente (404)**: Kim 2023, García 2023 (SUMO/TraCI), Lv 2023 (TomTom), Zheng 2024 (survey STGNN), Zhou 2025 (survey de gemelos digitales), Delgado 2024, He 2024, Pereira 2025, "Vargas 2026 *IEEE Access*", Basile-Guillén 2024 y 2026. **El DOI existe pero es de otro artículo**: García 2023 (era un artículo de flujo de pasajeros de metro), Lv 2023 (elección de modo en buses), Li 2023 (cámaras de campo de luz), Wang 2022 (capacidad aeroportuaria), Silva 2025 (inundaciones urbanas), y otros cinco del archivo `.bib` de la versión MCIE (Bachir, García-Nieto, Lim, y dos de Barbecho/Urquiza). Además, el archivo `.bib` del `corregido` daba autores distintos a los del de `v3` para las mismas claves, y la clave `10.1145/3551663.3558686` (que es *Privacy-Aware…* de Barbecho) figuraba con el título de otro artículo. Además busqué cada título en Crossref: ninguno de estos trabajos aparece con ese título, esos autores y ese DOI, por lo que **se retiraron del documento**, junto con las cifras que se les atribuían (−27 % de retraso, MAPE 12,3 %, 23 fps, etc.). Para algunos hay artículos reales de título parecido pero distinto, que podrían ser lo que se quiso citar y conviene leer antes de usarlos: Zheng → *A Survey on Spatio-Temporal Graph Neural Networks for Traffic Forecasting* (ICDMW 2023, DOI 10.1109/ICDMW60847.2023.00180); Zhou → *Toward Low-Cost Digital Twins for Urban Transportation Systems* (IEEE Access 2025, DOI 10.1109/ACCESS.2025.3585362); Silva → *Sustainable Intelligent Transportation Systems via Digital Twins: A Contextualized Survey…* (preprint TechRxiv 2024, DOI 10.36227/techrxiv.171392862.22027305/v1); Li → *Real-Time Vehicle Detection and Counting Using YOLOv8: Techniques, Challenges, and…* (DELCON 2025). No los incorporé porque no los he leído.

Sustituidos por trabajos reales: los del propio grupo (Pérez Peralta, Pérez Vargas, Bazán Guillén, Barbecho 2021/2022, Urquiza 2019, Vela Romo, Tripp-Barba), más Yu 2018 (STGCN), Li 2018 (DCRNN), Zhang 2022 (ByteTrack), Lopez 2018 (SUMO), Mishra 2018 y García-Ramírez 2020 (datos de Google), Pradhananga 2025 (gemelo digital con video), Noaeen 2022, Araghi 2015, Gartner 2001, Sims 1980, Liang 2019.

## Lo que falta (y por qué no lo hice)

- **La revisión sistemática PRISMA no se puede completar sin ejecutarla.** El Anexo 1 de la versión anterior traía cifras (100 registros → 15 estudios), 15 estudios extraídos y una muestra de excluidos que **no correspondían a una búsqueda real** (dependían de las referencias inexistentes). Ahora el diagrama es una **plantilla con campos a completar** (`n = …`), la tabla de artículos por base de datos también, y la extracción es una tabla de **12 estudios semilla verificados**. La búsqueda real en IEEE Xplore, Scopus, ACM DL y Web of Science es OE1 (S1); hay que hacerla y registrar los conteos.
- **Verificar con EMOV-EP** que SCATS opera en Cuenca: en fuentes públicas no encontré la mención (solo los dos sistemas aislado/centralizado). El texto conserva SCATS, que es lo que dicen tus documentos.
- **HBEFA 4.2 en SUMO**: confirmar que la versión de SUMO a usar soporta esa versión del manual.
- **`quito2025gemelos`**: hay tres listas de autores distintas en tus archivos (el `.bib`, las notas del PPTX y la presentación `ITS_v1`); usé la de `ITS_v1`. Confirmar título y autores con el grupo.
- Las **firmas y fechas** de la Declaración (julio de 2026) no se modificaron.
- Los **Factores de impacto** (6,8 y 2,7) vienen del informe de Astudillo; no los verifiqué.

## Datos personales (cédula y teléfono)

La cédula y el teléfono **no están en el repositorio**. `portada.tex` los lee de `datos_personales.tex`, un archivo local que git ignora; si no existe, la portada imprime marcadores. Para usar tus datos en otro equipo, copia `datos_personales.ejemplo.tex` como `datos_personales.tex` y escribe tus valores. Los PDF que compilas contienen tus datos reales, pero tampoco se suben (los PDF están ignorados).

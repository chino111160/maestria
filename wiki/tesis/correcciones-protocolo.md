---
tipo: tesis
modulo: [M5]
tags: [tesis, protocolo, correcciones, revision, synchrocity]
fecha_creacion: 2026-09-18
fecha_actualizacion: 2026-09-22
fuentes: 3
estado: activo
---

# Correcciones al protocolo de tesis (revisiones de julio 2026)

Material reorganizado el 2026-09-18 en [`tesis/sombra digital/correcciones/`](<../../tesis/sombra digital/correcciones/LEEME.md>) (antes `Nueva carpeta`, luego `Correciones`); su `LEEME.md` es la guía operativa y contiene la comparación versión por versión. Estructura: `ronda-1_2026-07-03/` (versión revisada, `correcciones.docx` con 9 comentarios y el snapshot LaTeX que los aplica) y `ronda-2_2026-07-22/` ([`informe_correcciones.pdf`/`.tex`](<../../tesis/sombra digital/correcciones/ronda-2_2026-07-22/informe_correcciones.tex>) del revisor **Ph.D. Fabián Astudillo-Salinas** —18 observaciones de fondo, ver [[../entidades/fabian-astudillo-salinas]]— y [`correcciones_ggg.pdf`](<../../tesis/sombra digital/correcciones/ronda-2_2026-07-22/correcciones_ggg.pdf>) del revisor "GGG" —40 de forma—). Contexto general en [[protocolo]] y [[bitacora]].

## Ronda 1 (3-jul-2026): 9 comentarios sobre la versión `MCIE___Efrain_Alvarado_Final (4).pdf`

Transcritos por el estudiante en `correcciones.docx` (revisor no identificado). Aplicados en el snapshot `ronda-1/fuente-latex/` (`sd_tmp.pdf`, 28 pp.; verificado que compila solo): (1) resumen reescrito con los "tres módulos articulados"; (2) Figs. 3 y 4 explicadas y comparadas; (3) flecha de la Fig. 4 — no verificable por texto; (4) tabla comparativa literatura vs. propuesta; (5) objetivo general resumido; (6) "bases de datos académicas: IEEE Xplore, Scopus, ACM DL y Web of Science"; (7) **borrar OE4** (el objetivo que evaluaba los algoritmos CSA); (8) "cómo se va a hacer" (p. 10) — ambiguo, por revisar; (9) fusionar 4.3.1 y 4.3.2. Resultado: de 5 OE a 4 (OE1–OE3 + difusión).

**Contradicción entre rondas**: la ronda 1 eliminó el OE de evaluación de CSA; la obs. 15 de la ronda 2 exige uno nuevo. Ya restituido en las versiones posteriores (ver abajo); confirmar con el director que es el criterio final.

## Ronda 2 (22-jul-2026): informe del revisor Astudillo-Salinas (18 observaciones de fondo)

| # | Observación (severidad) | Corrección incorporada |
|---|---|---|
| 1 | Sobre-alcance para una maestría (**crítica**) | Núcleo mínimo viable: visión YOLOv8+ByteTrack en **2 intersecciones**, co-simulación SUMO/TraCI con agente PPO/DQN, evaluación frente a tiempo fijo. STGCN/DCRNN "declarado como extensión futura"; alcance reducido a **18 meses** |
| 2 | Pocos nodos para STGCN/DCRNN | Grafo **híbrido de 5 nodos**: 2 con cámara + 3 estimados por regresión lineal sobre históricos EMOV-EP; validación leave-one-out; ARIMA multivariado como alternativa |
| 3 | Falta SCATS en la línea base | Webster dinámico como línea base *proxy* del control clásico; párrafo sobre la no disponibilidad de SCATS |
| 4 | Modelo de emisiones inconsistente con la flota local | **HBEFA 3.1 → 4.2** con factores por altitud (2 560 m s.n.m.), flota pre-Euro 3 y combustible (gasolina 500 ppm S); la meta CO₂ ≥10 % queda condicionada a validar con el modelo ajustado |
| 5 | Validez de Webster en régimen saturado | Restricción explícita **x < 0,85** (antes se decía x<1); para x ≥ 0,85, ciclo máximo con reparto proporcional |
| 6 | Agente RL insuficientemente especificado | MDP formal: estados (conteos por carril, fase, tiempo), acciones (extender/reducir en Δt), recompensa (−retraso acumulado), seguridad g_min=5 s, g_max=90 s, all-red 3 s; centralizado vs. CTDE |
| 7 | Cadena de ground-truth compuesta | Jerarquía aforo manual (ε≈0) → visión CPE≤5 % → STGCN MAPE≤15 %; error compuesto ≈15,8–20 % declarado como limitación |
| 8 | Homografía plana en topografía andina | Medición de pendiente por intersección, error máximo de posición (umbral He et al. <0,8 m); `cv2.solvePnP` sobre OSM como alternativa |
| 9 | Metas presentadas como resultados | "Resultados esperados" → **"Criterios de éxito verificables"**: ≥20 % retraso y ≥10 % CO₂ como umbrales *a priori*, con **prueba de Wilcoxon pareada (α=0,05)** |
| 10 | Trabajos citados en tablas sin entrada bibliográfica (**crítica**) | Auditoría de Cuadros 1 y 7; entradas "verificadas con DOI": Kim 2023, García 2023, Lv 2023, Li 2023, Wang 2022, He 2024, Silva 2025. Delgado et al. 2024 = posible trabajo propio del grupo. **Ver advertencia de integridad bibliográfica abajo** |
| 11 | "PRISMA simplificado" sin diagrama de flujo | **PRISMA 2020** con diagrama de 4 fases: 100 → −43 → 45 → **15 estudios incluidos** |
| 12 | Citas anacrónicas | Ref. [17] (YOLOv3) → Aharon 2023 (YOLO-NAS) y Roboflow 2024 (RF-DETR); Ref. [15] (Quito et al. 2025) caracterizada como *tech report* institucional con coautoría del director |
| 13 | Factores de impacto y venues | IF JCR 2024: *Smart Cities* 6,8; *IET ITS* 2,7. Conferencias 2026 → **VEHITS 2027 / IEEE ITSC 2027** |
| 14 | Número de intersecciones inconsistente | Estratificación en 3 capas: (a) 2 con cámara propia (Cuenca-ITS), (b) 5 nodos en la red STGCN, (c) red SUMO |
| 15 | Falta un OE para evaluar CSA | Nuevo **OE5**: comparar Webster fijo, Webster dinámico y RL (PPO/DQN) con Wilcoxon pareada; la difusión pasa a **OE6** |
| 16 | Ética y protección de datos ausentes | Subsección LOPDP 2021: pixelización de matrículas (detector LPD) y rostros; el video *raw* no se guarda |
| 17 | Dependencia de fuente con ToS restrictivo | Red vial de Google Maps → **OpenStreetMap** (ODbL) vía `netconvert --osm-files`; estudio de ablación con/sin capa C1-OSM. "El riesgo de ToS fue eliminado" |
| 18 | Detalles de forma | Fórmula de CPE explícita, "sombra digital (SD)" como término único (se elimina "réplica virtual"), referencias con `\ref{}` |

**Delimitación del alcance (versión corregida)**: SD de la red de intersecciones instrumentadas con **2 cámaras** sobre Jetson Orin Nano 8 GB; tres esquemas de control (Webster estático, Webster dinámico, agente PPO/DQN); métricas de retraso medio, longitud de cola y CO₂; criterios CPE≤5 %, MAPE≤15 %, retraso ≥20 %, emisiones ≥10 %, con Wilcoxon pareada y ≥30 réplicas. **Fuera de alcance**: redes de más de 8 intersecciones, validación con flota conectada real, control multiagente completamente distribuido (CTDE), integración con SCATS propietario.

## Correcciones del revisor "GGG" (40 observaciones, sobre todo de forma)

Agrupadas según el propio resumen del documento: tiempo verbal del Resumen en futuro (1), eliminación de texto tachado (2, 10, 11, 22, 25, 29), **15 siglas/términos definidos en su primera aparición** (SUMO, STGCN, DCRNN, LSTM, GRU, API, ETL, YOLO, RF-DETR, OSNet, TensorRT, ITS/SIT, HBEFA, GEH, MQTT/Kafka), cursiva para anglicismos, y **cambios de fondo menores**: verbo "Diseñar e implementar" → **"Desarrollar"** en Objetivo General, OE2 y OE3 (#24, 27, 28); OE1 (revisión sistemática) **se conserva como objetivo explícito** porque el reglamento de la MCIE lo exige (#26); el umbral MAPE 15 % **sale del enunciado de OE3** y queda en los criterios de éxito (#30); OE6 reformulado como "Publicar y transferir…" (#31); referencia a `cv2.findHomography` reemplazada por lenguaje descriptivo (#32); "gemelo digital (GD)" recibe su acrónimo (#3, #16). Nota: el PDF `correcciones_ggg.pdf` conserva en su encabezado la mención antigua "Procesamiento Digital de Señales y Comunicaciones"; es un artefacto histórico y no se modificó.

## Tres versiones del protocolo (comparación de texto, 2026-09-18)

> Los archivos `corregido` y `v3` de esta tabla se habían movido el 18-sep a `reciclaje/`; el 19-sep se restauraron a `tesis/sombra digital/` (29 archivos, MD5 idénticos al manifiesto), así que `reciclaje/LEEME.md` y su manifiesto quedaron desactualizados en esa parte.

| Versión | Fuente | Págs. | Alcance | OE | HBEFA | Wilcoxon / "Desarrollar" |
|---|---|---|---|---|---|---|
| Base 3-jul | `ronda-1/MCIE___…Final (4).pdf` | 27 | ≥3 intersecciones | 5 (OE4 = evaluación) | 3.1 | no / no |
| Post-ronda 1, 3-jul | `ronda-1/fuente-latex/` (`sd_tmp.pdf`) | 28 | ≥3 | 4 (sin evaluación) | 3.1 | no / no |
| **`corregido`, 22-jul** | `sombra_digital_corregido.tex` | 27 | **2 instrumentadas, grafo de 5 nodos** | **6** (OE5 evaluación, OE6 difusión) | **4.2** | **sí / sí** |
| **`v3`, 23-jul** | `MCIE_Efrain_v7_logo/main.tex` → `actualizado_v3.pdf` | 27 | ≥3 | 5 (OE4 evaluación restituido, OE5 difusión) | 3.1 | no / no |

`v3` es **posterior** por fecha a `corregido` pero **no parte de su fuente**: en `actualizado_corregido`, `_v2` y `_v3` (23-jul) no aparecen OE6, Wilcoxon, HBEFA 4.2, "2 intersecciones", el diagrama PRISMA ni ODbL de OpenStreetMap (marcadores de las correcciones de fondo), aunque sí menciones sueltas de temas menores (jerarquía de ground-truth, homografía/pendiente, LOPDP, VEHITS/ITSC 2027, *proxy* SCATS). La última versión con **ambas** rondas aplicadas es `sombra_digital_corregido.tex` (22-jul 11:18) → `sombra_digital_corregido.pdf`; `sombra_digital_corregido_v2.pdf` (10:04) tiene lo de Astudillo pero no el "Desarrollar" de GGG. Verificado por búsqueda de texto el 2026-09-18. No se puede saber desde el vault si `v3` es una decisión deliberada (p. ej. el director no aceptó reducir el alcance) o un arrastre de la rama "v7" del 20-jul. **Decisión pendiente del usuario** — ver [[../estudio/pendientes]].

Consecuencia: lo que [[protocolo]] y el resto del wiki dicen sobre "≥3 intersecciones", OE1–OE5, HBEFA 3.1 y Webster x<1 corresponde a `v3`, no a la versión más corregida.

## Tensiones internas a resolver

- **STGCN/DCRNN**: la obs. 1 lo declara "extensión futura", pero las obs. 2, 14 y la delimitación lo mantienen operando sobre el grafo de 5 nodos. Definir si es núcleo o extensión.
- **HBEFA 4.2 vs. 3.1**: el revisor pide 4.2 (altitud, flota local), pero los papers del propio grupo (p. ej. Gap-Fuzzy, MSWiM 2025) usan HBEFA 3.1 con categoría PC_G_EU4 — comparabilidad con la literatura del grupo vs. rigor local.
- **Google Maps → OSM (obs. 17)**: si la capa de tráfico ya no es Google Maps, los informes de M5 que aplican colorimetría de capturas de Google Maps al Pipeline I ([[../entidades/synchrocity-algoritmos-m5]]) necesitarían reencuadrarse.
- **Factores de impacto**: *Smart Cities* 6,8 (informe) vs. 7,6 (póster y PPTX); *IET ITS* 2,7 (informe) vs. 2,3 (PPTX y protocolo de J. Quito).

## Advertencia de integridad bibliográfica

`references.bib` (protocolo) marca como "Pendiente de verificación bibliográfica" a Kim 2023, García 2023, Lv 2023, Delgado 2024, Silva 2025, Li 2023 y Wang 2022 — casi los mismos que la obs. 10 dice haber "verificado con DOI" (Kim, García, Lv, Li, Wang, He, Silva) — y varias entradas del grupo **contradicen los PDF reales del vault** (autores, venue y DOI distintos; DOIs de apariencia secuencial). Detalle en [[estado-del-arte]], sección "Integridad bibliográfica". La Tabla 1 del protocolo (comparación con Kim, Lv, García, etc.) y sus cifras (p. ej. −27 % de retraso, MAPE 12,3 %) descansan sobre esas entradas.

## Ronda 3 (2026-09-18): versión v4 y verificación bibliográfica

A pedido del usuario ("hazlo en ambos con todas las actualizaciones y correcciones del caso") se llevaron las dos líneas —`corregido` y `actualizado_v3`/MCIE v7— a **un mismo contenido** en [`protocolo-v4/`](<../../reciclaje/tesis/sombra digital/protocolo-v4/LEEME.md>) (retirada a `reciclaje/` el 2026-10-27): cuerpo común (base: `sombra_digital_corregido.tex`) más dos envoltorios de formato, 26 págs. cada uno, compilados sin referencias sin resolver. Los originales no se tocaron.

**Hallazgo principal: bibliografía con referencias inexistentes.** Verificación DOI por DOI con la API de Crossref: 11 DOI **no existen** (404) —Kim 2023, García 2023, Lv 2023, Zheng 2024, Zhou 2025, Delgado 2024, He 2024, Pereira 2025, "Vargas 2026 IEEE Access", Basile-Guillén 2024 y 2026— y ~10 DOI **existen pero son de otro artículo** (García, Lv, Li, Wang, Silva y cinco más del `.bib` de MCIE). Búsqueda por título en Crossref: ninguno aparece con ese título/autores/DOI (para algunos hay artículos de título parecido pero distinto: Zheng→ICDMW 2023, Zhou→IEEE Access 2025, Silva→preprint TechRxiv 2024, Li→DELCON 2025; no incorporados). Además el `.bib` de `corregido` daba autores distintos a los de `v3` para las mismas claves, y `ByteTrack` se citaba con DeepSORT y `YOLOv8` con YOLO-NAS. La obs. 10 de Astudillo ("entradas verificadas con DOI") **no se sostiene**. Se retiraron esas referencias y las cifras que sostenían (Tabla 1; anexo PRISMA con 15 estudios y contadores 100→15). Sustitutos: trabajos del grupo verificados (Pérez Peralta, Pérez Vargas, Bazán Guillén, Barbecho 2021/2022, Urquiza 2019, Vela Romo, Tripp-Barba) y externos verificados (Yu 2018, Li 2018, Zhang 2022, Lopez 2018, Mishra 2018, García-Ramírez 2020, Pradhananga 2025, Noaeen 2022, Araghi 2015, Gartner 2001, Sims 1980, Liang 2019).

**El anexo PRISMA quedó como plantilla**: diagrama y tabla por base de datos con campos `n = …` y una tabla de 12 **estudios semilla verificados**; la búsqueda real (OE1) sigue pendiente.

**Datos reales incorporados**: GAD Cuenca (11-jul-2023): 240 semáforos aislados + 100 centralizados (84 del tranvía) — no menciona SCATS; ciclo fijo de referencia de 90 s (42/6/42) y red SUMO de Cuenca de 114 km²/361 semáforos (Pérez Vargas 2025); **"Conteos de Movilidad 2023"** (Dirección de Movilidad–EMOV EP, datos abiertos de Cuenca en Datos, 49 archivos de intersecciones, ene–nov 2023) como insumo de OE3.

**Pendientes derivados**: verificar con EMOV-EP que SCATS opera en Cuenca; confirmar soporte de HBEFA 4.2 en la versión de SUMO; título/autores de `quito2025gemelos` (tres listas distintas); FI 6,8/2,7 sin verificar; firmas/fechas de la Declaración sin tocar.

## Ronda 4 (2026-09-19): las dos rondas de correcciones aplicadas sobre MCIE (4)

El usuario preguntó si `protocolo-v4/formato-corregido.pdf` era el resultado de `MCIE___Efrain_Alvarado_Final (4)` con las correcciones de `correcciones_ggg.pdf` e `informe_correcciones.pdf`. **No lo es:** con secuencias literales de 8 palabras, MCIE (4) conserva 87 % en `sd_tmp` (ronda 1) pero solo 15 % en v4; la línea `corregido` (22-jul) comparte apenas ~19 % con la línea de la ronda 1 (fue una reescritura, aunque con la misma estructura de secciones), y v4 desciende de ella (54 % de `corregido_v2`). `correcciones_ggg.pdf` es el registro de cambios de esa línea, no un documento de comentarios sobre MCIE (4).

Verificación de v4 contra los 58 puntos: sin puntos sin aplicar salvo una **laguna real**: GGG 26 pide una nota aclaratoria en el cuerpo sobre la conservación del OE1, y v4 no la tiene (solo mantiene el OE1). Salvedades ya conocidas: diagrama PRISMA como plantilla, bibliografía reconstruida, STGCN/DCRNN sigue como estimador principal (no como "extensión futura").

Como MCIE (4) no tiene fuente LaTeX, se tomó `ronda-1/fuente-latex/sombra_digital.tex` (misma plantilla; 87 % del texto de MCIE (4) + ronda 1) y se aplicaron las 58 correcciones punto por punto en [`Final/`](<../../tesis/sombra digital/Final/LEEME.md>) (`MCIE_Efrain_Alvarado_Final_4_corregido.tex/.pdf`, 31 págs.; los archivos de reconstrucción, incluido el script que regenera el `.tex`, están en `Final/_reconstruccion/`; 39 % del texto de MCIE (4) sigue literal; cada cambio etiquetado `[AST-n]`/`[GGG-n]`). Se **desviaron** deliberadamente del informe: no se reintrodujeron las 7 referencias "verificadas" que no existen, ni las cifras 100→43→45→15 del diagrama PRISMA (plantilla `n = …`, la búsqueda del OE1 no se ha hecho). Pendiente de confirmar: la frase "exigido por el reglamento de la MCIE" (GGG 26) y los FI 6,8/2,7.

**Seguimiento (2026-09-19).** La laguna de v4 (GGG 26) se cerró en `protocolo-v4/cuerpo.tex` con la misma nota que lleva `Final/`; `formato-MCIE.pdf` se recompiló (26 págs., sin errores) pero `formato-corregido.pdf` **no se pudo sobrescribir** porque otro programa lo tenía abierto: el `.tex` ya está corregido y basta recompilarlo con el PDF cerrado. HBEFA 4.2 en SUMO: la documentación oficial lista clases `HBEFA4/…`, pero no dice desde qué versión ni si incluye corrección por altitud (sigue siendo corrección propia del proyecto). Los archivos de `sombra digital/` que estaban en `reciclaje/` se restauraron; el manifiesto de `reciclaje/` ahora lleva una columna `estado`.

**Seguimiento (2026-09-22).** La máquina no tenía ninguna distribución LaTeX instalada (ni siquiera para recompilar bloqueando el archivo); se instaló MiKTeX (`winget install MiKTeX.MiKTeX`) y se recompiló `formato-corregido.pdf` (`pdflatex` → `bibtex` → `pdflatex` ×2), ya no estaba bloqueado. 26 págs., 0 referencias sin resolver, sin avisos de "rerun" pendiente — el PDF ya incluye la nota GGG-26 sobre el OE1. Con esto, `formato-corregido.pdf` y `formato-MCIE.pdf` (recompilado el 19-sep) quedan **al día con el mismo `cuerpo.tex`**.


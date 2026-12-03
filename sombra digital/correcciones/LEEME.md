# Correcciones del protocolo de tesis "SynchroCity" — guía de esta carpeta

> **Nota (2026-10-27):** los archivos de `../` que se citan aquí (`sombra_digital*.tex/pdf`, `actualizado_*.pdf`, `MCIE_Efrain_v7_logo/`, `sd_tmp.*`) y `protocolo-v4/` se retiraron a `reciclaje/tesis/sombra digital/` (misma ruta relativa). La versión vigente es `../Final/`.

Reorganizado el 2026-09-18 (antes: `Nueva carpeta` → `Correciones` → `correcciones`). Nada se borró; cada movimiento está en [`_manifiesto-reorganizacion.txt`](_manifiesto-reorganizacion.txt) con su hash MD5, por si quieres deshacer algo.

## Qué hay aquí

```
correcciones/
├── LEEME.md                              ← este archivo
├── _manifiesto-reorganizacion.txt        ← origen → destino de cada archivo movido
├── ronda-1_2026-07-03/                   ← 1.ª revisión (9 comentarios)
│   ├── MCIE___Efrain_Alvarado_Final (4).pdf   versión que se revisó (3-jul, 08:48, 27 pp.)
│   ├── correcciones.docx                      los 9 comentarios, transcritos por ti
│   └── fuente-latex/                          snapshot LaTeX que APLICA los 9 comentarios
│       ├── sombra_digital.tex, referencias.bib, imagenes/logo.png   (compila solo: 28 pp.)
│       └── sd_tmp.pdf = sombra_digital.pdf    resultado (3-jul, 18:32), + archivos auxiliares
├── ronda-2_2026-07-22/                   ← 2.ª revisión (58 observaciones, 2 revisores)
│   ├── informe_correcciones.pdf/.tex          revisor Ph.D. Fabián Astudillo-Salinas (18, de fondo)
│   ├── correcciones_ggg.pdf                   revisor "GGG" (40, sobre todo de forma)
│   └── logo_ucuenca.pdf                       copia para poder recompilar el .tex
└── _duplicados-verificados/              ← copias idénticas (MD5) que estaban sueltas en ../ — **retirada a reciclaje/ el 2026-12-03**
    _obsoletos/                           ← borrador Word del 2026-09-17, reemplazado por el del 2026-09-18 (../) — **retirada a reciclaje/ el 2026-12-03**
```

Lo que **no** se movió, porque es material vivo del protocolo y otros archivos apuntan a él (en `../`): `sombra_digital_corregido.tex/.pdf`, `sombra_digital_corregido_v2.pdf`, `sombra_digital.tex`, `sd_tmp.tex`, `referencias.bib`, `logo_ucuenca.pdf`, `imagenes/`, `MCIE_Efrain_v7_logo/` (+ `.zip`), `actualizado_corregido.pdf`, `actualizado_v2.pdf`, `actualizado_v3.pdf`, `actualizado_v3_mencion-EyC.pdf`.

## Línea de tiempo de versiones

| Fecha | Archivo | Págs. | Qué es |
|---|---|---|---|
| 3-jul 08:48 | `ronda-1/MCIE___Efrain_Alvarado_Final (4).pdf` | 27 | Versión base revisada. 5 OE (OE4 = evaluar CSA, OE5 = difusión). "PRISMA simplificado" |
| 3-jul 18:32 | `ronda-1/fuente-latex/sd_tmp.pdf` | 28 | **Ronda 1 aplicada.** 4 OE (se borró la evaluación de CSA) |
| 13-jul | — | — | Protocolo firmado por estudiante y director |
| 20-jul | `../sombra_digital.pdf` (26 pp., recompilación de `../sombra_digital.tex`) y `../MCIE_Efrain_v7_logo.zip` | 26 | Post-ronda 1; y se crea el zip "v7" (plantilla MCIE con logo), de donde sale luego `MCIE_Efrain_v7_logo/main.tex` |
| 22-jul | `ronda-2/*` + `../sombra_digital_corregido.tex` (11:18) → `../sombra_digital_corregido.pdf` (27 pp.); intermedio `../sombra_digital_corregido_v2.pdf` (10:04) | 27 | **Última versión con las correcciones aplicadas** (ambos revisores): 2 intersecciones, OE1–OE6, HBEFA 4.2, Wilcoxon, OSM, "Desarrollar". `_v2` tiene lo de Astudillo pero aún no el "Desarrollar" de GGG |
| 23-jul | `../actualizado_corregido.pdf`, `_v2.pdf`, `_v3.pdf` (fuente: `../MCIE_Efrain_v7_logo/main.tex`) | 28/28/27 | Más recientes por fecha, pero **casi sin las correcciones de fondo** (ver abajo). No parten de la fuente corregida |

## Ronda 1 (3-jul) — 9 comentarios, 7 confirmados y 2 por revisar a ojo en `sd_tmp.pdf`

Comprobado comparando el texto de la versión base con `sd_tmp.pdf`. El revisor no aparece identificado en el archivo.

| # | Comentario (pág. de la versión base) | Estado |
|---|---|---|
| 1 | p. 2: detallar cómo se hará (párrafo de la interfaz open-source y ajustes preventivos) | ✔ el resumen se reescribió: ahora describe los "tres módulos articulados" |
| 2 | p. 6: explicar Figs. 3 y 4 comparándolas | ✔ "Esta evolución queda ilustrada en las Figuras 3 y 4. La Fig. 3 muestra el prototipo base…" |
| 3 | p. 7, Fig. 4: la flecha de Google Maps/Waze se solapa con Históricos | ❓ es un cambio gráfico; revisar la figura a ojo |
| 4 | p. 8: tabla comparativa literatura vs. propuesta (históricos, servicios externos, visión), clasificando y justificando | ✔ Cuadro 1 con comparación |
| 5 | p. 8: resumir objetivo general y específicos | ✔ objetivo general reescrito y más corto |
| 6 | p. 8: "bases de datos académicas: IEEE Xplore, Scopus, ACM DL y Web of Science" | ✔ |
| 7 | p. 8: borrar OE4 (el que evaluaba los algoritmos CSA) | ✔ (pero ver la contradicción abajo) |
| 8 | p. 10: "hay que decir cómo se va a hacer ¿?" | ❓ comentario ambiguo; revisar la sección a ojo |
| 9 | p. 10: fusionar 4.3.1 y 4.3.2 | ✔ ahora "4.3.1 Fuentes, ETL y arquitectura de fusión bayesiana"; ya no existe 4.3.2 |


## Ronda 2 (22-jul) — qué tiene cada versión

"Detectado" = el texto de esa versión contiene la corrección (búsqueda automática; verificar a ojo lo importante).

| # | Observación (Astudillo-Salinas) | `corregido` (22-jul) | `actualizado_v3` (23-jul) |
|---|---|---|---|
| 1 | Sobre-alcance → 2 intersecciones, 18 meses | ✔ | ✘ (sigue ≥3) |
| 2 | Grafo híbrido de 5 nodos | ✔ | ✘ (1 mención suelta) |
| 3 | Webster dinámico como *proxy* de SCATS | ✔ | menciones sueltas |
| 4 | HBEFA 4.2 + altitud/flota | ✔ | ✘ (HBEFA 3.1) |
| 5 | Webster solo con x < 0,85 | ✔ | ✘ |
| 6 | MDP formal (g_min/g_max, all-red, CTDE) | ✔ | ✘ |
| 7 | Jerarquía de ground-truth | ✔ | menciones sueltas |
| 8 | Homografía / pendiente | ✔ | menciones sueltas |
| 9 | "Criterios de éxito verificables" + Wilcoxon | ✔ | ✘ |
| 10 | Auditar bibliografía de los Cuadros 1 y 7 | declarado hecho | ✘ **ver advertencia** |
| 11 | PRISMA 2020 con diagrama de flujo | ✔ (15 estudios) | ✘ (solo cambia el nombre; sin diagrama) |
| 12 | Citas YOLOv3 → YOLO-NAS/RF-DETR | ✔ | ya estaba desde la ronda 1 |
| 13 | IF y VEHITS/ITSC 2027 | ✔ | menciones sueltas |
| 14 | Nº de intersecciones coherente | ✔ (2 / 5 / red SUMO) | ✘ |
| 15 | OE para evaluar CSA | ✔ (OE5; difusión → OE6) | OE de evaluación presente (ya estaba en la versión base) |
| 16 | Ética / LOPDP | ✔ | menciones sueltas |
| 17 | Google Maps → OSM + ablación | ✔ | ✘ (Google Maps sigue) |
| 18 | Detalles de forma | ✔ | fórmula CPE ya estaba desde la ronda 1 |
| GGG | "Desarrollar" en vez de "Diseñar e implementar" (OG, OE2, OE3) | ✔ | ✘ |

Resumen: en `actualizado_v3` (y en `actualizado_corregido`/`_v2`) **no aparecen** OE6, Wilcoxon, HBEFA 4.2, "2 intersecciones", el diagrama PRISMA ni la licencia ODbL de OpenStreetMap: son las señales de las correcciones de fondo, y sí están en `corregido`. "Menciones sueltas" = el texto aparece, pero no se puede asegurar que sea por la corrección.

Detalle de las 18 observaciones y de las 40 de GGG: [wiki/tesis/correcciones-protocolo.md](../../../wiki/tesis/correcciones-protocolo.md).

## Lo que hay que decidir antes de seguir con la tesis

1. **¿Qué línea es la vigente: `corregido` (2 intersecciones, OE1–OE6) o `actualizado_v3` (≥3 intersecciones, OE1–OE5)?** La última con las correcciones aplicadas es `corregido` (22-jul); `actualizado_v3` es posterior por fecha pero no parte de esa fuente. Puede ser una decisión deliberada (p. ej. el director no aceptó reducir el alcance) o un arrastre de la rama "v7" del 20-jul; el archivo no lo dice.
2. **Contradicción entre rondas sobre la evaluación de CSA.** La ronda 1 pidió *borrar* el OE que evaluaba los algoritmos de control (OE4 de la versión base); la ronda 2 (obs. 15) pidió *añadir* un OE precisamente para eso. Hoy `corregido` y `actualizado_v3` ya lo tienen restituido; conviene confirmar con el director que ese es el criterio final.
3. **Alcance y STGCN/DCRNN.** La obs. 1 lo declara "extensión futura" pero las obs. 2 y 14 lo mantienen sobre un grafo de 5 nodos. Definir si es núcleo o extensión.
4. **HBEFA 4.2 (revisor) vs. 3.1 (papers del propio grupo y `v3`).**
5. **Advertencia bibliográfica.** `MCIE_Efrain_v7_logo/references.bib` y `../referencias.bib` contienen entradas del grupo que no coinciden con los PDF reales de `tesis/` y varias marcadas "pendiente de verificación" (Kim, García, Lv, Delgado, Silva, Li, Wang). La obs. 10 dice haberlas verificado con DOI, pero el archivo lo desmiente. Detalle en [wiki/tesis/estado-del-arte.md](../../../wiki/tesis/estado-del-arte.md). Además `referencias.bib` de `ronda-1/fuente-latex/` (10-jun, 9,9 KB) es una versión antigua; la actual es `../referencias.bib` (21-jul, 15,3 KB) — no las mezcles.

Una vez decidido el punto 1, lo siguiente es: (a) elegir la fuente única (`.tex`) sobre la que trabajar, (b) aplicar lo que falte de la ronda 2, (c) limpiar la bibliografía, y (d) alinear póster, PPTX y el borrador Word (`../SynchroCity_Tesis_Borrador_2026-09-18.docx`).

## Actualización 2026-09-18 (tarde): versión v4 con todas las correcciones

Ya está hecha en [`../protocolo-v4/`](../protocolo-v4/LEEME.md): las dos líneas (`corregido` y `actualizado_v3`/MCIE) se llevaron al mismo contenido, con **todas** las observaciones de la ronda 2 y una bibliografía verificada contra Crossref (se retiraron ~20 referencias inexistentes o que apuntaban a otros artículos, entre ellas las que sostenían la Tabla 1 y el anexo PRISMA). La decisión pendiente de "qué línea es la vigente" queda resuelta: las dos, con contenido idéntico. Lee `protocolo-v4/LEEME.md` antes de seguir; en particular, el anexo PRISMA ahora es una plantilla porque la búsqueda real (OE1) aún no se ha ejecutado.

## Actualización 2026-09-18 (noche): depuración

Las versiones anteriores del protocolo citadas arriba con rutas `../` (`sombra_digital_corregido.*`, `sombra_digital_corregido_v2.pdf`, `actualizado_*.pdf`, `MCIE_Efrain_v7_logo/`, `sd_tmp.*`, `sombra_digital.*`, `referencias.bib`, `imagenes/`, `logo_ucuenca.pdf`), así como `_duplicados-verificados/` y `_obsoletos/`, se movieron el 18-sep a `../../../reciclaje/` y se restauraron el 19-sep a `../` (`_duplicados-verificados/` y `_obsoletos/`, a esta carpeta); siguen siendo versiones anteriores. Aquí están además la ronda 1 (con su fuente LaTeX), la ronda 2 y este `LEEME.md`. Lo vigente está en [`../protocolo-v4/`](../protocolo-v4/LEEME.md).

## Resultado de aplicar las dos rondas sobre MCIE (4)

Ver [`../Final/`](../Final/LEEME.md) (2026-09-19): `MCIE_Efrain_Alvarado_Final_4_corregido.tex/.pdf`, construido a partir de `ronda-1/fuente-latex/` con las 58 correcciones de `ronda-2/`.

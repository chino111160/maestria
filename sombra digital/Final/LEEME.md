# MCIE (4) con las correcciones de la ronda 2 — guía

> **Nota (2026-12-03):** el entregable vigente, con su `referencias.bib`, `imagenes/` y `datos_personales.tex`, está en **`corregido_4_vigente/`**; las rutas «de esta carpeta» de abajo se refieren a ella. En la depuración de `sombra digital/` se retiraron a `reciclaje/sombra digital/Final/` (con `python reciclaje/restaurar.py "<texto>"` se recuperan) los zips de versiones anteriores (`MCIE___Efrain_Alvarado_Final.zip`, `_obs-director.zip`, `_obs-director_v2.zip`, `MCIE_Final_4_corregido.zip` del 19-sep), los zips idénticos a su carpeta (`_obs-director_v3.zip`, `MCIE_corregido/protocolo_kitchenham.zip`) y las copias sueltas `imagenes/` y `datos_personales.tex` de esta raíz.

> **Nota (2026-10-27):** `protocolo-v4/` (de donde se tomó `cuerpo.tex`) y las versiones anteriores del protocolo ya no están en `tesis/sombra digital/`: se retiraron a `reciclaje/tesis/sombra digital/`. Lo necesario para regenerar este `.tex` está en `_reconstruccion/`.

> **Nota (2026-10-27):** el Anexo 1 se actualizó a mano con los resultados reales de la revisión del OE1: diagrama PRISMA con cifras (Fig. 5), tabla de registros por base (Tabla 5), estado de la ejecución, tabla de los 52 estudios incluidos (Tabla 7, apartado 5) y observaciones; sus 52 entradas están al final de `referencias.bib` (claves `oe1_R<ID>`). El PDF pasó a 42 págs. **No volver a ejecutar `_reconstruccion/aplicar_correcciones.py`**: regenera el `.tex` desde la base y borraría ese anexo. Fuente de los datos: `../Hoja_extraccion_revision_OE1.xlsx`.

Generado el 2026-09-19. Entregables: **`MCIE_Efrain_Alvarado_Final_4_corregido.tex`** y **`.pdf`** (31 págs., compila sin errores ni referencias sin resolver).

## De dónde sale

- **Base:** `MCIE___Efrain_Alvarado_Final (4).pdf` no tiene fuente LaTeX propia. La fuente editable más cercana es `../correcciones/ronda-1_2026-07-03/fuente-latex/sombra_digital.tex` (misma plantilla; conserva el 87 % del texto de MCIE (4) e incluye los 9 comentarios de la ronda 1). Se copió en `_reconstruccion/base_ronda1.tex` sin cambios.
- **Correcciones aplicadas:** las 18 de `../correcciones/ronda-2_2026-07-22/informe_correcciones.pdf` (revisor Astudillo-Salinas) y las 40 de `correcciones_ggg.pdf` (revisor GGG), en esa misma carpeta. Cada cambio en el `.tex` lleva un comentario `% [AST-n]` o `% [GGG-n]` con el número del informe.
- **Texto:** se conservó el de MCIE (4) donde las correcciones no lo tocan (Resumen y Trabajos Previos salvo lo indicado, Introducción, Declaración, la mayor parte de Materiales y Métodos). Un 39 % del texto de MCIE (4) sigue literal en este documento (en `protocolo-v4/formato-corregido.pdf` era 15 %); el resto son los párrafos que las correcciones obligaban a reescribir y el Anexo 1.
- Los párrafos nuevos de fondo (MDP, Webster con x < 0,85, HBEFA 4.2, ética/LOPDP, ablación, jerarquía del *ground-truth*, homografía sobre pendiente) se tomaron de `protocolo-v4/cuerpo.tex`, que ya estaba verificado.

## Archivos de esta carpeta

| Archivo | Para qué sirve |
|---|---|
| `MCIE_Efrain_Alvarado_Final_4_corregido.tex` / `.pdf` | **El entregable.** |
| `LEEME.md` | Esta guía. |
| `referencias.bib`, `imagenes/logo.png` | Necesarios para compilar el `.tex`. |
| `datos_personales.tex` (local) y `datos_personales.ejemplo.tex` | Cédula y teléfono de la portada; el primero está en `.gitignore`. |
| `_reconstruccion/base_ronda1.tex` | Fuente LaTeX de partida (MCIE (4) + ronda 1), sin cambios. |
| `_reconstruccion/base_referencias.bib` | Bibliografía de esa base, con las entradas que no se pudieron verificar. Solo para consulta. |
| `_reconstruccion/cuerpo_v4_bloques-verificados.tex` | Copia de `protocolo-v4/cuerpo.tex`, de donde se tomaron los párrafos ya verificados (MDP, HBEFA, ética, ablación, tabla comparativa, anexo PRISMA). |
| `_reconstruccion/aplicar_correcciones.py` | Script que aplica las 58 correcciones a la base y escribe el `.tex`. |

## Regenerar el `.tex`

```
python _reconstruccion/aplicar_correcciones.py
```

Escribe `MCIE_Efrain_Alvarado_Final_4_corregido.tex` en esta carpeta (por defecto sobrescribe el existente; se puede pasar otra carpeta de salida como argumento). Comprobado el 2026-09-19: el resultado es idéntico byte a byte al `.tex` entregado.

## Compilar

```
pdflatex MCIE_Efrain_Alvarado_Final_4_corregido
bibtex   MCIE_Efrain_Alvarado_Final_4_corregido
pdflatex MCIE_Efrain_Alvarado_Final_4_corregido   (dos veces)
```

La cédula y el teléfono se leen de `datos_personales.tex` (local, en `.gitignore`; plantilla en `datos_personales.ejemplo.tex`). Si falta, el PDF muestra un marcador. El PDF con tus datos no se sube al repositorio.

## Dónde quedó cada corrección

| Informe | Puntos | Dónde / qué se hizo |
|---|---|---|
| GGG 1 | Resumen en futuro | Resumen: alimentarán, detectarán, clasificarán, contarán, fusionarán, alimentará, compararán, anonimizará |
| GGG 2 | «la ciudad de Cuenca» (SCATS) | Introducción: queda «ciudades como Cuenca» |
| GGG 3, 16 | Gemelo Digital (GD) | Introducción (definición) + leyenda de la Fig. 1 + nodo «futuro GD» de la Fig. 4 |
| GGG 4 | DGM | «Dirección de Gestión de Movilidad (DGM)» en su primer uso (Intro, i–iii) |
| GGG 5 | SCATS | Nota «Línea base SCATS»: datos no públicos; Webster dinámico como *proxy* |
| GGG 6 | SUMO | Expandido en Resumen y en Trabajos Previos |
| GGG 7, 17 | Leyendas de Figs. 2 y 4 | Fig. 2: solo tipo de bloque; Fig. 4: leyenda reducida |
| GGG 8–12 | *real-time*, *hardware on the loop* | «en tiempo real (*real-time*) o en tiempo de simulación (*hardware on the loop*)»; se quitó «o real-time», «u offline», «lazo cerrado/abierto» |
| GGG 13, 14, 15, 19, 20, 21, 33, 34, 37, 38, 39, 40 | Siglas sin definir | STGCN, DCRNN, LSTM, GRU, APIs, ETL, YOLO, RF-DETR, OSNet, TensorRT, ITS/SIT, HBEFA, GEH (con fórmula), MQTT/Kafka |
| GGG 18, 35, 36 | Cursivas | *hardware* y *pipeline* en cursiva en todo el documento (incluido el Anexo) |
| GGG 22 | «de una» | «sobre una red real en ciudades intermedias suramericanas» |
| GGG 23 | Cuadro 1 desborda | `\resizebox{\textwidth}{!}` |
| GGG 24, 27, 28 (29) | «Desarrollar» | Objetivo General, OE2, OE3 (y OE4, por coherencia); se eliminó la frase redundante |
| GGG 25 | «en la fusión» | «sustentada en fusión bayesiana de datos heterogéneos» |
| GGG 26 | OE1 | Se conserva + nota aclaratoria tras la lista de objetivos |
| GGG 30 | Umbral MAPE en OE3 | «validado mediante *leave-one-out* en los nodos de observación directa»; el 15 % queda en los criterios de éxito |
| GGG 31 | OE6 | «Publicar y transferir…» |
| GGG 32 | `cv2.findHomography` | «matriz de transformación perspectiva (homografía plana)» |
| AST 1, 14 | Alcance | 2 intersecciones con cámara / grafo de 5 nodos / red SUMO, en Resumen, OE2, Fase 2, cronograma |
| AST 2 | Nodos escasos | Grafo híbrido 2 + 3, validación LOO, ARIMA multivariado como alternativa |
| AST 3, 5 | SCATS y Webster | *Proxy* + restricción x < 0,85 (y ciclo máximo si x ≥ 0,85) |
| AST 4 | Emisiones | HBEFA 4.2 con altitud (2 560 m), flota pre-Euro 3 y gasolina 500 ppm S |
| AST 6 | Agente RL | MDP formal (estados, acciones, recompensa, g_min/g_max, all-red, CTDE) |
| AST 7, 8, 9 | *Ground-truth*, homografía, resultados | Error compuesto ≈ 15,8 %; pendiente/PnP; «Criterios de éxito verificables» con Wilcoxon; sección **Limitaciones** nueva |
| AST 10 | Referencias de las tablas | Ver «Desviaciones» |
| AST 11 | PRISMA | PRISMA 2020 en OE1, Fase 1, Vacío y Anexo, con diagrama de flujo de 4 fases |
| AST 12 | Citas anacrónicas | YOLOv3 → YOLO-NAS y RF-DETR; Quito et al. 2025 como informe técnico (nota al pie) |
| AST 13 | IF y *venues* | IF 6,8 y 2,7; VEHITS 2027 / ITSC 2027 |
| AST 15 | OE de evaluación CSA | OE5 (evaluar y comparar); difusión pasa a OE6 |
| AST 16 | Ética | Subsección LOPDP (pixelización, sin video *raw*, IDs seudónimos) |
| AST 17 | Google Maps | OpenStreetMap (ODbL) en Resumen, Introducción, Figs. 1, 2 y 4, Fase 3–4, recursos, cronograma y riesgos; estudio de ablación en la Fase 5 |
| AST 18 | Forma | Fórmula de CPE en el Resumen; «sombra digital» como término único (se quitó «réplica virtual»); referencias con `\ref` |

## Desviaciones deliberadas respecto de lo que dicen los informes

1. **Bibliografía (AST 10):** el informe dice haber añadido siete referencias «verificadas con DOI» (Kim 2023, García 2023, Lv 2023, Li 2023, Wang 2022, He 2024, Silva 2025). Al comprobarlas en Crossref, varias no existen o el DOI corresponde a otro artículo. También fallan las de MCIE (4) `10.1145/3551663.3558686` (título distinto), `app12094147`, `app15137195`, `BARBECHOBAUTISTA20221`, `URQUIZAAGUIAR2020102217` y `masreferenciasDTs` (404). Este documento usa **solo** referencias comprobadas: `referencias.bib` (34 de v4 + Dembski 2020 y Fuller 2020, con título verificado por DOI). La Tabla 1 comparativa y el Anexo se rehicieron con esas obras.
2. **Diagrama PRISMA (AST 11):** el informe da las cifras 100 → 43 → 45 → 15. La búsqueda formal aún no se ha ejecutado (OE1, primer semestre), así que el diagrama y la tabla de resultados por base quedan como **plantilla con `n = …`**. Las tablas de 100 artículos, 18 exclusiones y 15 estudios extraídos de MCIE (4) se sustituyeron por 12 «estudios semilla» verificados.
3. **GGG 26:** la frase «exigido por el reglamento de la MCIE» proviene del informe GGG; no pude comprobar el reglamento. Confirmar antes de entregar (hay un comentario en el `.tex`).
4. **AST 13:** los IF 6,8 y 2,7 vienen del informe; no los verifiqué en JCR.
5. **Añadido sin que lo pidieran:** OE4 con «Desarrollar»; sección «Limitaciones» (reúne lo que AST 3, 5, 7, 8 pedían declarar); `\tablename` = «Tabla» (MCIE (4) mezclaba «Cuadro» en los pies y «Tabla» en el texto); arreglo de `\%` para babel-spanish.
6. **No se tocó:** fechas y firmas de la Declaración («30 de Mayo de 2026»), título preliminar, datos de la portada salvo los IF.

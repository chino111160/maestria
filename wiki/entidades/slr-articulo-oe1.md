---
tipo: entidad
modulo: [M1]
tags: [tesis, oe1, prisma, kitchenham, slr, latex, pr]
fecha_creacion: 2026-11-24
fecha_actualizacion: 2026-12-04
fuentes: 4
estado: activo
---

# Repositorio del OE1: revisión sistemática final, artículo IEEE y PR al director

> **Decisión del 2026-12-04:** este repositorio es **donde se desarrolla el OE1 final** de la tesis, es decir, la revisión sistemática definitiva. Parte del **Anexo 1 completo** del protocolo y se amplía de forma **incremental** con todo lo que aparezca durante la tesis.
> - **Rama de trabajo:** `oe1-final` del fork `chino111160/SLR---Efrain`, creada desde `slr-oe1-prisma`. La PR #1 (el artículo) no se toca.
> - **Documento maestro:** `slr_oe1.tex`. Reproduce íntegro el Anexo 1: 6 secciones, palabras clave, PRISMA, registros por base, estudios semilla, los 53 incluidos, calidad, observaciones y literatura complementaria, con 75 citas. Ocupa 21 páginas.
> - **Registro de ampliaciones:** `CAMBIOS.md`.
> - **Insumos en `datos/`:** el protocolo de la revisión, la hoja de extracción, la guía de cribado, el material del segundo revisor y `Busquedas/` con sus scripts. Se trasladaron desde `sombra digital/` el mismo día; los CSV derivados no se versionan y se regeneran con los scripts.
> - **Commits del submódulo:** `d4821a2` (maestro y `datos/`) y `145b0f9` (`.gitignore` de los derivados).

Redacción como artículo de la revisión sistemática del OE1 ([protocolo, Anexo 1](../tesis/protocolo.md)). Está en el repositorio del director `Pbarbecho/SLR---Efrain`, incrustado como submódulo en `sombra digital/Desarrollo y produccion/SLR/`, que antes era una plantilla IEEE sin editar («Author Guidelines for IEEE Conference Proceedings Manuscripts»).

Las cifras vienen del Anexo 1 del protocolo (`MCIE_Efrain_Alvarado_Final_4_corregido_kitchenham.pdf`, págs. 30-45), de `datos/Protocolo_revision_sistematica_OE1.docx` (criterios IC1-IC5, EC1-EC5, calidad Q1-Q8) y de `datos/Hoja_extraccion_revision_OE1.xlsx` (hojas de registro de búsquedas, resumen PRISMA y extracción). Complementa a la [síntesis provisional](../sintesis/oe1-sintesis-provisional-52-estudios.md) y al [concepto de revisión sistemática](../conceptos/revision-sistematica-prisma.md).

## Archivos (submódulo SLR)

| Archivo | Contenido |
|---|---|
| `ieeeconf.tex` / `.pdf` | artículo en **inglés**, 5 págs., clase `ieeeconf` a 9 pt, figura PRISMA en TikZ, gráfico por año, Tablas 1-3, 44 citas |
| `ieeeconf_es.tex` / `.pdf` | **versión en español**, mismo contenido y mismas claves (`babel` con `es-tabla` y `es-noshorthands`, decimales con coma) |
| `slr_oe1.tex` / `.pdf` | **documento maestro del OE1** (desde 2026-12-04): el Anexo 1 íntegro, con portada, índice y bibliografía; 21 págs. |
| `CAMBIOS.md` | registro de cada ampliación respecto al Anexo 1 |
| `datos/` | insumos de la revisión (ver `datos/LEEME.md`) |
| `refs.bib` | desde 2026-12-04, **100 entradas**: todo `referencias.bib` del protocolo, más `kitchenham2007guidelines`. Las 44 que usa el artículo no cambiaron |

Compilación: `pdflatex` → `bibtex` → `pdflatex` ×2 (MiKTeX; `latexmk` falla por falta de perl).

## Qué dice

- **Método:** PRISMA 2020 con proceso al modo de Kitchenham y Charters. Búsqueda del 27-oct-2026 en Scopus, IEEE Xplore y ACM DL (2018-2026); Web of Science queda declarada como limitación (sin acceso a la Core Collection). Los metadatos de ACM DL se obtuvieron por DOI desde OpenAlex.
- **Flujo:** 1 489 registros → 369 duplicados → 1 120 cribados → 387 excluidos (317 + 70) → 733 buscados (480 incluir, 253 duda) → 625 no evaluados → 108 evaluados → 55 excluidos (EC2 = 26, EC3 = 29) → **53 incluidos**.
- **Resultados:** calidad media 4,94/8 (mediana 5,0; rango 2,5-7,0). 29 estudios reportan mejoras de 15,5-77 % (mediana 30,2 %), 19 de ellos contra tiempo fijo. Enfoques: aprendizaje por refuerzo 16, visión por computadora 15, gemelo digital 7. 35 de 53 son de 2023 en adelante; en Latinoamérica solo Quito y Popayán.
- **Hueco:** ninguno de los 53 combina fusión bayesiana con una sombra digital de sincronización unidireccional. Los dos estudios semilla de Cuenca del grupo (RL y control difuso) usan solo simulación, sin visión ni fusión.
- Incluye la búsqueda dirigida del 28-oct en OpenAlex como literatura complementaria, fuera del flujo PRISMA.

## Alineación con el Anexo 1 (comprobada el 2026-11-24)

Cifras, flujo, calidad, observaciones y limitaciones coinciden. Diferencias menores, sin contradicción:

- El Anexo dice «mediana de 30 %»; el artículo da 30,2 %, valor sin redondear de la hoja de extracción.
- El Anexo lista los 53 estudios (Tabla 7), las semillas (Tabla 6) y la literatura complementaria (Tabla 8); el artículo, más corto, solo tabula los 7 de gemelo digital y cita las semillas en el texto.
- El artículo define EC3 como «sin resultados cuantitativos» (el `.docx` del protocolo); la Tabla 8 del Anexo rotula con EC3 a unas revisiones.
- El protocolo fija las metas de publicación: artículo Q1/Q2 (Smart Cities o IET ITS) y ponencia (VEHITS 2027 / IEEE ITSC 2027, envío en Q3 2027), y trata la SLR como Anexo 1 y como sección de antecedentes. Este artículo independiente de la SLR es una decisión nueva, no algo que el protocolo pida.

## Pull request al director

[Pbarbecho/SLR---Efrain#1](https://github.com/Pbarbecho/SLR---Efrain/pull/1), abierto el 2026-11-24 (rama `slr-oe1-prisma`, desde el fork privado `chino111160/SLR---Efrain`; 2 commits, 5 archivos; «Able to merge»). Commits en el submódulo: `56328b9` (versión en español y `refs.bib`) y `35b90bd` (versión en inglés y su PDF). En el repo principal, `8059b79` sube el puntero del submódulo a `35b90bd`.

**Mientras el director no lo acepte**, ese puntero apunta a un commit que su `main` no tiene: quien clone `maestria` con submódulos recibirá un error de referencia faltante. Si el director fusiona con un método que cambie el hash, el puntero tendrá que actualizarse.

## Decisiones y verificaciones pendientes

1. **Coautoría:** solo figura Efraín Alvarado; la línea `\addauthor` del director está comentada en `ieeeconf.tex`.
2. **Extracción y calidad** con lectura asistida, **sin segundo revisor**; el artículo lo declara como limitación (también el cribado por un solo revisor y la lectura de solo 108 de 733 informes).
3. **Destino y límite de páginas** propios del artículo (no fijados).
4. **Web of Science:** repetir la búsqueda si hay acceso institucional.
5. Si el director no quiere binarios, quitar los PDF del PR.

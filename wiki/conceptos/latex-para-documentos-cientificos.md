---
tipo: concepto
modulo: [M1]
tags: [latex, overleaf, redaccion-cientifica]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# LaTeX para documentos científicos (Overleaf)

Guía práctica de M1 (profesor [[santiago-gonzalez]]) sobre edición de documentos científicos en LaTeX vía Overleaf — herramienta usada en todos los informes de laboratorio de la maestría (recordar: M8 exige informes IEEE en LaTeX doble columna).

## Por qué LaTeX

Separa **contenido de estilo** — el documento se puede re-estilar sin tocar el contenido; permite plantillas (*templates*) reutilizables (comunes en congresos/revistas) y maneja bien expresiones matemáticas, tablas, referencias y figuras. Entornos: TeXmaker, TeXStudio, Overleaf (colaborativo, online, con registro gratuito para estudiantes).

## Estructura básica

```latex
\documentclass[12pt, letterpaper]{article}   % article, book, report, ...
\usepackage[utf8]{inputenc}                   % codificación
\usepackage[spanish]{babel}                   % idioma (tildes, fechas, etc)
\title{...} \author{...} \date{...}
\begin{document}
\maketitle
...contenido...
\end{document}
```

- Estilos: `\textbf{negrita}`, `\textit{cursiva}`, `\underline{subrayado}`.
- Comentarios con `%`.
- `article` = sin capítulos (secciones/subsecciones); `report`/`book` = con `\chapter{}`.
- `\begin{abstract}...\end{abstract}` para el resumen (requiere `babel` para el idioma correcto).

## Elementos clave

- **Imágenes**: `\usepackage{graphicx}` + `\includegraphics[width=...]{archivo}` dentro de `figure`, con `\caption{}` y `\label{fig:...}` + `\ref{fig:...}` para referenciarla en el texto.
- **Listas**: `itemize` (no ordenada) / `enumerate` (ordenada), con `\item`.
- **Matemáticas**: modo *inline* (`$...$`) vs. modo *display* numerado (`\begin{equation}...\end{equation}`, requiere `amsmath`).
- **Tablas**: entorno `tabular{c c c}` (columnas centradas/izq/der), `&` separa celdas, `\\` cambia de fila, `\hline` para líneas; `\begin{table}...\caption{}...\label{table:...}\end{table}` para tablas numeradas y referenciables.
- **Tabla de contenidos**: `\tableofcontents` (autogenerada a partir de `\section`/`\subsection`).
- **Referencias bibliográficas**: `biblatex` + `\addbibresource{archivo.bib}` (metadatos por referencia) + `\cite{clave}` + `\printbibliography` (se puede filtrar por tipo: `\printbibliography[type=article,...]`).
- **Plantillas**: la galería de Overleaf (`overleaf.com/latex/templates`) permite partir de un documento ya formateado (CV, artículo IEEE, tesis, etc.) con "Open as Template".

## Fuentes

- [`M1 Sistemas de Investigacion/C2_Edición de Documentos Científicos.pdf`](<../../M1 Sistemas de Investigacion/C2_Edición de Documentos Científicos.pdf>)

## Ver también

[[redaccion-y-comunicacion-cientifica]], [[santiago-gonzalez]]

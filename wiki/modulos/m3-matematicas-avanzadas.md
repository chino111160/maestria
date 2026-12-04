---
tipo: modulo
modulo: [M3]
tags: [optimizacion, programacion-lineal, metaheuristicas]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-12-04
fuentes: 8
estado: activo
---

# M3 — Matemáticas Avanzadas (Optimización Matemática)

Fuente cruda: [`../../M3_Matematicas Avanzadas/`](<../../M3_Matematicas Avanzadas/>)

Curso completo de optimización matemática (profesor Santiago Torres, PhD): fundamentos → programación lineal (simplex, dualidad) → programación entera y modelado lógico → programación no lineal/convexa (KKT) → metaheurísticas. Cierra con un proyecto comparativo de 5 algoritmos evolutivos.

## Fuentes ingeridas

- [x] `Matemáticas Avanzadas_Cap1.pptx` + `Cap2.pptx` (2026-09-16) — motivación/historia y formalización rigurosa de problemas de optimización (existencia/unicidad, convexidad, sensibilidad). Ver [[fundamentos-de-optimizacion]].
- [x] `Cuaderno de Estudio · Cap. 5 — Programación Entera y Modelado Lógico (PLEM).html` (2026-09-16) — cuaderno interactivo ya elaborado, con Branch & Bound completo. Ver [[programacion-entera-y-modelado-logico]].
- [x] `Matemáticas Avanzadas_Cap4.pptx` (2026-09-16) — PL: forma estándar, Wyndor Glass Co., simplex geométrico/algebraico, dualidad, descomposición, sensibilidad, programación cuadrática. Ver [[programacion-lineal-simplex-dualidad]].
- [x] `Matemáticas Avanzadas_Cap6.pptx` + `Cap7.pptx` (2026-09-16) — gradiente, Newton, KKT, programación cuadrática, optimización convexa. Ver [[optimizacion-no-lineal-y-convexa]].
- [x] `Matemáticas Avanzadas_Cap8_v2.pptx` (2026-09-16) — TSP, heurísticas, metaheurísticas, PSO con ejemplo numérico completo. Ver [[algoritmos-metaheuristicos-optimizacion]].
- [x] `algoritmos trabajo final/` + `trabajos/Trabajo Final/` (2026-09-16) — proyecto comparativo de 5 metaheurísticas (DE, BBO, PBIL, ACO, PSO) sobre TSP de 7 ciudades y optimización continua, con 100% de éxito en 30 corridas para los 4 algoritmos grupales. Ver [[proyecto-algoritmos-metaheuristicos]].

## Fuentes de referencia (no ingeridas en detalle)

- `Ross Baldick - Applied optimization...` — libro de referencia base de Cap. 1-2 (mismo estilo formal de definiciones/teoremas).
- `Evolutionary_Optimization_Algorithms.pdf` (Dan Simon) e `Introduccion a la investigacion de operaciones.pdf` — bibliografía del curso, ya citada en las páginas de concepto.
- `lenear algebra.pdf`, `linear-algebra-author-gilbert-strang.pdf` — referencia complementaria de álgebra lineal.
- `trabajos/Trabajo 1/` (problemas 12.2-12.6 de Hillier & Lieberman, KKT, PEB) y `trabajos/Trabajo 2/` (más ejercicios, programación cuadrática) — tareas individuales resueltas por el usuario, ejercicios de aplicación directa de la teoría ya cubierta en las páginas de concepto; no se desglosaron problema por problema.
- `algoritmos trabajo final/work/` — carpeta de trabajo de los 4 informes de grupo (DE, PBIL, ACO, PSO): `algos.py` y `gen_julia.py` generan el código Julia, `gen_docs.js` arma los Word, y están las figuras y los JSON de resultados. Sus `node_modules/` (dependencias de npm, no paquetes de Julia) se retiraron a `reciclaje/` el 2026-12-04; se reinstalan con `npm install`.
- `capítulo 61.docx` (raíz), `capítulo 61 - copia.docx` y `trabajos/Trabajo 1/capítulo 61.docx` son **tres versiones con texto distinto**, no copias. Lo mismo `Copia de ejercicios g2 solver.xlsx`, que tiene 6 hojas más que `ejercicios g2 solver.xlsx`.

> **Depuración (2026-12-04):** no había duplicados exactos. Se retiraron a `reciclaje/` 5 elementos (38 MB):
> - `trabajos.zip` y `Trabajo Final.zip`, instantáneas del 19 al 23 de julio cuyas 4 diferencias son `.docx` más nuevos en disco;
> - `work/node_modules/` y `trabajos/Trabajo 2/prototipo/.venv/`;
> - un candado `.~lock…#` de LibreOffice.
- `CUESTIonario~1.docx`, `RESUMEn~1.docx`, `capítulo 61.docx`/`capítulo 61 - copia.docx` — notas/resúmenes propios, redundantes con el contenido ya sintetizado.

## Conceptos generados

[[fundamentos-de-optimizacion]], [[programacion-entera-y-modelado-logico]], [[programacion-lineal-simplex-dualidad]], [[optimizacion-no-lineal-y-convexa]], [[algoritmos-metaheuristicos-optimizacion]]

## Entidades relacionadas

[[proyecto-algoritmos-metaheuristicos]]

## Conexión con tesis / enfoque IA+automatización

Optimización (PL/algoritmos evolutivos) es la base matemática de esquemas de control de semáforos adaptativos — cruce directo con [tesis/estado-del-arte.md](../tesis/estado-del-arte.md). Las metaheurísticas poblacionales (PSO, DE, BBO, ACO) son herramientas directamente aplicables para ajustar parámetros de controladores o resolver problemas de ruteo en SynchroCity, la sombra digital de tráfico de la tesis. KKT y programación cuadrática conectan con el diseño de controladores óptimos (LQR) que podrían complementar el [[sintonia-pid|PID]] de M7.

**Conexión con M5**: [[../entidades/proyecto-ieee-24-bus]] de [[../modulos/m5-redes-complejas|M5]] combina teoría de grafos (centralidad de Brandes) con optimización MILP — resuelto explícitamente con [[programacion-entera-y-modelado-logico|PLEM]] de este módulo. Es el puente más concreto del vault entre "optimizar sobre un grafo" (M5) y "formular ese problema como programa entero" (M3).

**Conexión con M7**: mínimos cuadrados ([[../modulos/m7-modelado-identificacion|M7]]) es, formalmente, un problema de optimización convexa cuadrática sin restricciones — exactamente el terreno de [[optimizacion-no-lineal-y-convexa]] (KKT, gradiente, Newton) de este módulo. Los mínimos cuadrados recursivos (RLS) de M7 son la versión "online"/secuencial del mismo problema de optimización que aquí se resuelve en forma cerrada/batch.

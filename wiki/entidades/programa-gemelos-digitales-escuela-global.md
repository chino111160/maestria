---
tipo: entidad
modulo: [M2, M7, M8]
tags: [gemelo-digital, simulacion, simpy, dashboard, curso-externo, tesis, qubo, qaoa]
fecha_creacion: 2026-12-02
fecha_actualizacion: 2026-12-04
fuentes: 2
estado: activo
---

# Programa «Ingeniería de Gemelos Digitales» (Escuela Global)

Curso externo (no es parte de la maestría) al que el usuario se plantea asistir: 4 meses, 450 h, sáb y dom 19:00–21:00, **inicio 5-dic-2026**, clases en vivo, 6 módulos con 7 certificaciones. Docentes: Miguel Yepez (ciencia de datos) y Diego Florian (mantenimiento industrial). Herramientas: Excel, Python, Pandas, SimPy, SciPy, Plotly, Streamlit, Colab.

Fuentes: `Gemelo Digital/curso.pdf` (folleto de 15 págs.) y `curso0.pdf` (captura de WhatsApp con el temario).

## Temario en una línea por módulo
1. Modelamiento de procesos y datos industriales (capacidad, CSV).
2. Simulación con Python y SimPy.
3. Gemelo de una línea de producción (flow shop / job shop).
4. Colas, recursos compartidos, fallas MTBF/MTTR, OEE.
5. Validación y escenarios (takt time, réplicas).
6. Demanda, costos y optimización con SciPy + dashboard.

## Programa de estudio propio
Construido **solo a partir de los dos PDF** (sin contexto de tesis), módulo por módulo, en `Gemelo Digital/programa/`: seis documentos (`Modulo_1…6_*.md`) con teoría por tema, código y **salida real** pegada por `build.py` desde 57 scripts ejecutados (`modulo1/…modulo6/`), más `gd.py` (biblioteca del gemelo de la línea), `datos/` (CSV sintéticos con semilla fija), `figs/` y el dashboard `modulo6/app_streamlit.py`. Calendario de 16 semanas en el `README.md`. Caso guía: línea de embotellado de 5 estaciones y 3 productos.

Resultados clave verificados: cuello de botella Etiquetado (≈22.4 u/h efectivas); M/G/1 en Llenado Wq teoría 4.70 vs simulado 4.65±0.25 min; OEE de Etiquetado 0.777→0.934 tras mejora; LP óptimo A=99.5/B=70/C=50 con margen 1487 USD; «Llenado −15 %» es la alternativa más rentable (payback ≈0.8 años) y una 2.ª etiquetadora pierde dinero con la mezcla real. Regenerar: `python build.py [n…]` desde `programa/` con `PYTHONPATH=.`.

## Anexo de computación cuántica (fuera del temario, 4-dic-2026)
`Anexo_Computacion_cuantica.md` se agregó al final del programa y del Word `Programa_Gemelos_Digitales.docx` (150 págs.; anexo en las págs. 145–150). **No forma parte del temario de Escuela Global**: sale de [[proyecto-cuantica]] y de los pasos 54 a 57 de [[../sintesis/qubo-semaforico-qaoa]]. Tiene 5 secciones:
- A.1 criptografía poscuántica frente a computación cuántica;
- A.2 qué temas cuánticos sirven a un gemelo digital;
- A.3 el QUBO para N intersecciones, con un ejemplo ejecutado de verdad (malla 2 × 4, 8 qubits: óptimo 35; corte mínimo y programación entera lo hallan; recocido acierta en el 44 %; QAOA p = 3 en el 12,7 % de los disparos);
- A.4 resultados de los pasos 55 a 57;
- A.5 conclusiones: no hay ventaja cuántica, los métodos clásicos sobre el mismo QUBO bastan.

Lo enlaza con el módulo VI (`scipy.milp` como continuación de `linprog`) y cierra con 3 ejercicios propuestos. El Word se genera concatenando README, los seis módulos y el anexo en ese orden en un solo markdown antes de pandoc: si se le pasa la lista de archivos a pypandoc, los desordena.

## Nota sobre el método
Su «gemelo digital» es un modelo de simulación alimentado con datos, más cercano a **sombra digital** (sin control bidireccional) — cuidar el término si se cita en la tesis. El programa no se ata a SynchroCity; ver [[dt-multitanque-gemelo-digital]] y [[digital-shadows-repositorio]] si se quiere el puente.

## Nota de entorno
En este equipo, Control de aplicaciones de Windows bloquea Pandas 3.x y SciPy ≥1.15; el entorno `.venv` (ignorado en git) usa `pandas==2.2.3` y `scipy==1.13.1`.

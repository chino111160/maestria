---
tipo: entidad
modulo: [M2, M7, M8]
tags: [gemelo-digital, simulacion, simpy, dashboard, curso-externo, tesis]
fecha_creacion: 2026-12-02
fecha_actualizacion: 2026-12-02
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
Se preparó un plan de 16 semanas con ejemplos **ejecutables y probados** en `Gemelo Digital/programa/` (README + `ejemplos/m1…m6`, `app_streamlit.py`, CSV de la línea de embotellado). Resultados clave verificados: cuello Etiquetado 22.4 u/h; M/M/1 simulado ≈4.7 min vs teoría 5.13; OEE ≈0.75; con demanda alta la producción no sube pero el ciclo se duplica; LP: margen $1127/día.

## Conexión con la maestría y la tesis
- Es **manufactura**, no tráfico: el valor para [[../tesis/protocolo|SynchroCity]] está en el método (DES con SimPy, escenarios con réplicas, dashboard), mapeable a intersección = estación, semáforo = recurso, cola vehicular = cola entre estaciones.
- Su «gemelo digital» es en realidad un modelo de simulación alimentado con datos, más cercano a **sombra digital** (sin control bidireccional) — cuidar el término en los textos de tesis.
- Tocan M2 (colas M/M/1, Poisson), M7 (estimar parámetros), M5 (grafos/flujo) y M8 (dashboards, datos industriales). Ver también [[dt-multitanque-gemelo-digital]] y [[digital-shadows-repositorio]].

## Nota de entorno
En este equipo, Control de aplicaciones de Windows bloquea Pandas 3.x y SciPy ≥1.15; el entorno `.venv` usa `pandas==2.2.3` y `scipy==1.13.1`.

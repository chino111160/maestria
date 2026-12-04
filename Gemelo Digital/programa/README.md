# Programa de estudio — Ingeniería de Gemelos Digitales

Programa de estudio y desarrollo construido **exclusivamente a partir de los dos PDF** de la carpeta `Gemelo Digital/`:

- `curso.pdf` — folleto del programa de Escuela Global (15 págs.: descripción, temario de los 6 módulos, plana docente, certificación).
- `curso0.pdf` — imagen del temario de los 6 módulos.

**Datos del programa según el folleto:** inicio sábado 5 de diciembre, clases en vivo sábados y domingos de 19:00 a 21:00 (hora de Perú/Ecuador/Colombia), 4 meses, 450 horas académicas, herramientas gratuitas: Excel, Python, Pandas, SimPy, SciPy, Plotly, Streamlit y Google Colab. El folleto no detalla cómo se reparten las 450 horas entre clases en vivo y trabajo propio; este plan reparte los 6 módulos en **16 semanas**.

## Cómo está construido

Cada módulo es un documento con **teoría por tema** (en el orden del temario) y **ejemplos ejecutados**: el código de cada ejemplo y su **salida real** se insertan automáticamente al generar el documento (`build.py`), así que lo que lees es lo que el código produce.

| Módulo | Documento | Temas | Ejemplos ejecutados |
|---|---|---|---|
| I — Modelamiento básico de procesos y datos industriales | [Modulo_1_Procesos_y_datos.md](Modulo_1_Procesos_y_datos.md) | 7 | 7 |
| II — Programación de modelos de simulación con Python y SimPy | [Modulo_2_Python_y_SimPy.md](Modulo_2_Python_y_SimPy.md) | 8 | 8 |
| III — Desarrollo del gemelo digital de una línea de producción | [Modulo_3_Gemelo_de_una_linea.md](Modulo_3_Gemelo_de_una_linea.md) | 10 | 10 |
| IV — Modelamiento avanzado y análisis operativo | [Modulo_4_Analisis_operativo.md](Modulo_4_Analisis_operativo.md) | 9 | 10 |
| V — Validación y simulación de escenarios | [Modulo_5_Validacion_y_escenarios.md](Modulo_5_Validacion_y_escenarios.md) | 11 | 11 |
| VI — Integración de demanda, costos y optimización | [Modulo_6_Demanda_costos_optimizacion.md](Modulo_6_Demanda_costos_optimizacion.md) | 11 + dashboard | 12 |
| Anexo — Computación cuántica aplicada a la optimización (fuera del temario) | [Anexo_Computacion_cuantica.md](Anexo_Computacion_cuantica.md) | 5 | 1 |

**Caso guía:** una línea de embotellado de 5 estaciones (Lavado, Llenado, Tapado, Etiquetado, Empaque) con 3 productos (job shop). Todos los datos (`datos/`) son **sintéticos** con semilla fija (`datos/generar_datos.py`); el folleto no incluye datos de planta. Los costos, márgenes e inversiones son supuestos ilustrativos.

## Calendario sugerido (16 semanas desde el 5-dic-2026)

| Semana | Módulo | Temas | Entregable |
|---|---|---|---|
| 1–2 | I | 1–7 | CSV limpio y tabla de parámetros estocásticos |
| 3–5 | II | 1–8 | Estación simulada y validada contra M/G/1 |
| 6–8 | III | 1–10 | Prototipo verificado, escenario base |
| 9–10 | IV | 1–9 | Informe de cuello de botella y OEE |
| 11–13 | V | 1–11 | Tabla comparativa de escenarios con IC95 |
| 14–16 | VI | 1–11 + dashboard | **Proyecto integrador:** gemelo + plan óptimo + dashboard |

Cada semana: 2 clases en vivo (sáb/dom, 2 h) + estudio propio: leer el tema, **ejecutar y modificar** el ejemplo, resolver los ejercicios propuestos al final de cada documento y marcar la lista de comprobación del módulo.

## Estructura de archivos

```
programa/
  README.md                  este índice
  Modulo_1…6_*.md            documentos generados (teoría + código + salida real)
  Anexo_Computacion_cuantica.md  anexo fuera del temario (QUBO y QAOA; usa cuantica/ del vault)
  _plantillas/modulo1…6.md   fuentes de los documentos (teoría con marcadores {{run:…}})
  build.py                   ejecuta los ejemplos y genera los documentos
  gd.py                      biblioteca del gemelo digital (módulos III–VI)
  modulo1/ … modulo6/        scripts de los ejemplos (uno por tema)
  datos/                     CSV de entrada y generador de datos sintéticos
  figs/                      figuras generadas por los ejemplos
```

## Cómo ejecutar

Desde la carpeta `programa/` (PowerShell):

```powershell
..\.venv\Scripts\python -m pip install -r requirements.txt     # primera vez
$env:PYTHONPATH = "."
..\.venv\Scripts\python modulo4\m4_6_cuellos_botella.py        # un ejemplo
..\.venv\Scripts\python build.py 4                             # regenera solo el documento del módulo 4
..\.venv\Scripts\python build.py                               # regenera los 6 documentos
..\.venv\Scripts\streamlit run modulo6\app_streamlit.py        # dashboard
```

**En Google Colab:** `!pip install simpy`, sube `gd.py` y la carpeta `datos/` al entorno, y pega el script del ejemplo en una celda (los scripts usan rutas relativas `datos/…` y `figs/…`; crea la carpeta `figs`).

**Nota de entorno (este equipo):** Windows bloquea con “Control de aplicaciones” algunas versiones recientes de Pandas (3.x) y SciPy (1.15+); `requirements.txt` fija `pandas==2.2.3` y `scipy==1.13.1`. En Colab no hay ese problema.

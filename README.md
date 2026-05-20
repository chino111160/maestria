# Detección de Anomalías en Redes

> **Curso M5RRCC — Maestría** | Análisis de redes complejas para la identificación de comportamientos anómalos en tráfico de red.

---

## Descripción

Este repositorio reúne los proyectos desarrollados para el módulo de **Detección de Anomalías en Redes** del programa de maestría. El objetivo es modelar el tráfico de red como un grafo y aplicar métricas de centralidad, algoritmos de clasificación y simulaciones de propagación para identificar nodos con comportamiento inusual (actividad maliciosa, cuellos de botella o fallos).

Se trabaja con dos enfoques complementarios:
- **Julia** (`Deteccion-de-Anomalias/`) — Análisis de centralidad y simulación SIR sobre grafos dirigidos.
- **Python** (`redes_complejas/`) — Random Forest para clasificación de anomalías y visualizaciones interactivas con Plotly.

---

## Estructura del Repositorio

```
Deteccion-Anomalias/
│
├── README.md
│
├── dataset/                          # Logs de tráfico de red (formato Zeek/Bro)
│   ├── conn_00.log.txt               # Log base
│   └── conn_01.log.txt ... conn_22.log.txt
│
├── Deteccion-de-Anomalias/           # Proyecto Julia — análisis de centralidad
│   ├── proyecto_redes.jl             # Script base
│   ├── proyecto_redes5.jl            # Versión 5
│   ├── ...
│   ├── proyecto_redes15.jl           # Versión más reciente
│   ├── histograma_scores.png
│   ├── sir_simulation.png
│   ├── resultados_centralidad.csv
│   └── resultados_centralidad_completo.csv
│
├── redes_complejas/                  # Proyecto Python — ML y visualización
│   ├── Construccion_Completo2_RF.ipynb
│   ├── resultados_centralidad_mejorada_v1.csv
│   ├── resultados_centralidad_mejorada_v2.csv
│   ├── resultados_centralidad.csv
│   └── Proyecto1_Parte1_5_HenryM/    # Presentación interactiva (Plotly)
│       ├── presentacion.html
│       └── resultados/               # Gráficos HTML interactivos
│
└── documentos/                       # Informes y documentación del proyecto
    ├── Deteccion_Anomalias_informe_final.docx
    ├── Deteccion_Anomalias_v1.docx
    ├── Deteccion_Anomalias_v2.docx
    ├── borrador.docx
    ├── BFS_vs_DFS.docx
    └── proyecto-Unidad1.pdf
```

---

## Dataset

Los archivos `conn_00.log.txt` a `conn_22.log.txt` son logs de conexión generados por **Zeek (Bro)**, un analizador de tráfico de red. Cada archivo contiene registros de conexiones TCP/UDP con campos como IP origen, IP destino, puerto, duración, bytes transferidos y estado de la conexión.

---

## Proyecto Julia — Deteccion-de-Anomalias/

Implementa detección de anomalías mediante métricas de centralidad sobre grafos dirigidos construidos a partir del tráfico de red.

### Métricas calculadas
- Degree Centrality (grado)
- Betweenness Centrality (intermediación)
- Closeness Centrality (cercanía)
- Eigenvector Centrality (vector propio)
- Score de anomalía compuesto ponderado

### Requisitos
- [Julia](https://julialang.org/) >= 1.6
- Paquetes: `LightGraphs`, `GraphPlot`, `Plots`, `DataFrames`, `CSV`, `Statistics`, `LinearAlgebra`

### Uso
```bash
julia Deteccion-de-Anomalias/proyecto_redes15.jl
```

Editar la variable `dataset_path` en el script para apuntar a la carpeta `dataset/`.

---

## Proyecto Python — redes_complejas/

Notebook Jupyter con un pipeline completo de **Random Forest** para clasificación de nodos anómalos, más un análisis de centralidad con visualizaciones interactivas en Plotly.

### Requisitos
```bash
pip install pandas numpy scikit-learn networkx plotly jupyter
```

### Uso
```bash
jupyter notebook redes_complejas/Construccion_Completo2_RF.ipynb
```

---

## Metodología General

1. **Carga de datos** — Lectura de logs Zeek y extracción de pares IP origen → destino.
2. **Construcción del grafo** — Las IPs son nodos; las conexiones, aristas del grafo dirigido.
3. **Cálculo de centralidad** — Métricas por nodo para detectar comportamiento atípico.
4. **Score de anomalía** — Puntuación ponderada que combina múltiples métricas.
5. **Clasificación ML** — Random Forest entrenado sobre las métricas de centralidad.
6. **Simulación SIR** — Propagación de anomalías/infecciones en la red.
7. **Exportación** — Resultados en CSV y visualizaciones HTML/PNG.

---

## Autores

- **chino111160** — Estudiante de maestría
- **marjosavi481** — Colaborador

## Licencia

Uso académico — Programa de Maestría, Módulo M5RRCC.

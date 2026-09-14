# Detección de Anomalías en Redes

> **Proyecto Unidad 2** — Análisis de redes mediante métricas de centralidad en grafos para la identificación de comportamientos anómalos.

## Descripción

Este proyecto implementa técnicas de **detección de anomalías en redes de comunicación** utilizando el lenguaje de programación Julia. El enfoque principal consiste en modelar el tráfico de red como un grafo dirigido y aplicar métricas de centralidad para identificar nodos con comportamiento inusual, que pueden corresponder a actividad maliciosa, cuellos de botella o fallos en la red.

El proyecto forma parte de la Unidad 2 del curso de Análisis de Redes Complejas / Ciberseguridad de maestría.

## Características

- Carga y procesamiento de datasets de tráfico de red (formatos: `.log`, `.csv`, `.binetflow`, `.txt`, `.tar.gz`, `.zip`)
- Construcción de grafos a partir de conexiones IP de origen y destino
- Cálculo de métricas de centralidad:
  - **Grado** (Degree Centrality)
  - **Intermediación** (Betweenness Centrality)
  - **Cercanía** (Closeness Centrality)
  - **Vector propio** (Eigenvector Centrality)
- Puntuación de anomalía compuesta por nodo
- Visualización de grafos y distribución de scores
- Simulación de propagación SIR (Susceptible-Infected-Recovered)
- Exportación de resultados a archivos CSV

## Estructura del Proyecto

```
Deteccion-de-Anomalias/
├── proyecto_redes.jl        # Script principal (versión base)
├── proyecto_redes5.jl       # Versión 5
├── proyecto_redes6.jl       # Versión 6
├── proyecto_redes7.jl       # Versión 7
├── proyecto_redes8.jl       # Versión 8
├── proyecto_redes9.jl       # Versión 9
├── proyecto_redes10.jl      # Versión 10
├── proyecto_redes11.jl      # Versión 11
├── proyecto_redes12.jl      # Versión 12
├── proyecto_redes13a.jl     # Versión 13a
├── proyecto_redes13b.jl     # Versión 13b
├── proyecto_redes14.jl      # Versión 14
├── proyecto_redes15.jl      # Versión 15 (más reciente)
├── histograma_scores.png    # Visualización de distribución de anomalías
├── sir_simulation.png       # Gráfica de simulación SIR
├── resultados_centralidad.csv           # Resultados de métricas por nodo
└── resultados_centralidad_completo.csv  # Resultados completos de centralidad
```

## Requisitos

- [Julia](https://julialang.org/) >= 1.6
- Paquetes de Julia (se instalan automáticamente al ejecutar el script):
  - `LightGraphs`
  - `GraphPlot`
  - `Plots`
  - `DataFrames`
  - `CSV`
  - `Random`
  - `Statistics`
  - `LinearAlgebra`

## Instalación y Uso

### 1. Clonar el repositorio

```bash
git clone https://github.com/chino111160/Deteccion-de-Anomalias.git
cd Deteccion-de-Anomalias
```

### 2. Configurar la ruta del dataset

Edita la variable `dataset_path` en el script que vayas a utilizar para apuntar a la carpeta donde se encuentran tus archivos de tráfico de red:

```julia
dataset_path = "ruta/a/tu/dataset"
```

### 3. Ejecutar el script

```bash
julia proyecto_redes15.jl
```

> Si es la primera ejecución, el script instalará automáticamente las dependencias necesarias.

### 4. Resultados

Los resultados se generan en:
- **`resultados_centralidad.csv`** — Tabla con métricas de centralidad y score de anomalía por nodo IP.
- **`resultados_centralidad_completo.csv`** — Dataset completo con todas las métricas calculadas.
- **`histograma_scores.png`** — Histograma de distribución de scores de anomalía.
- **`sir_simulation.png`** — Simulación de propagación de infección en la red.

## Metodología

1. **Carga de datos** — Se leen los archivos de tráfico de red y se extraen pares de IPs (origen → destino).
2. **Construcción del grafo** — Las IPs son nodos y las conexiones entre ellas son aristas del grafo dirigido.
3. **Cálculo de centralidad** — Se computan múltiples métricas de centralidad para cada nodo.
4. **Score de anomalía** — Se combina una puntuación ponderada de las métricas para identificar nodos atípicos.
5. **Análisis SIR** — Se simula la propagación de una anomalía/infección en la red para evaluar su impacto potencial.
6. **Exportación** — Los resultados se guardan en archivos CSV y se generan visualizaciones.

## Visualizaciones

| Imagen | Descripción |
|--------|-------------|
| `histograma_scores.png` | Distribución de scores de anomalía en todos los nodos de la red |
| `sir_simulation.png` | Evolución temporal de la simulación SIR en la red |

## Autores

- **chino111160** — Estudiante de maestría
- **marjosavi481** — Colaborador

## Licencia

Este proyecto es de uso académico como parte del programa de maestría — Unidad 2.

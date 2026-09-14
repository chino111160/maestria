# IEEE 24-Bus RTS — Planeamiento de Expansión de Transmisión

Proyecto completo de análisis, optimización y caracterización de redes eléctricas de transmisión sobre el sistema de prueba **IEEE 24-bus Reliability Test System (RTS)**. Implementado íntegramente en Python sin dependencias propietarias.

---

## Descripción del sistema

El IEEE 24-bus RTS es un sistema de referencia internacional para investigación en planificación de redes eléctricas:

| Parámetro | Valor |
|-----------|-------|
| Buses totales | 24 (1 slack · 10 PV · 13 PQ) |
| Líneas existentes | 38 |
| Líneas candidatas | 41 |
| Generadores | 10 unidades |
| Capacidad instalada | 10,215 MW |
| Demanda nominal | 8,550 MW (factor de carga ≈ 80 %) |
| Base del sistema | 100 MVA |
| Fuente de datos | `case24IEEE_P_Glo_r.m` (formato MATPOWER) |

**Contingencias N-1 declaradas:** línea 5 (bus 2–6), línea 10 (bus 6–10), línea 22 (bus 13–23).

---

## Estructura del proyecto

```
IEEE 24-bus/
├── bfs_contingencias.py          # Conectividad BFS para las 3 contingencias críticas
├── bfs_contingencias_completo.py # BFS N-1 completo (38 líneas)
├── dc_power_flow_n1.py           # Flujo DC + barrido N-1 con sobrecargas
├── analisis_n2.py                # Análisis N-2: 703 pares de fallas simultáneas
├── analisis_centralidad.py       # Conectividad, closeness y betweenness (Brandes)
├── expansion_greedy.py           # Expansión heurística greedy
├── expansion_milp.py             # Expansión óptima exacta (MILP con CBC/PuLP)
├── expansion_estocastica.py      # Expansión estocástica MILP (3 escenarios × N-1)
├── ac_power_flow.py              # Flujo AC Newton-Raphson (perfil de voltajes)
├── compensacion_reactiva.py      # Compensación reactiva post-expansión
├── diagrama_red.py               # Diagrama de la red base
├── diagrama_expansion.py         # Comparación red original vs. expandida
├── diagrama_final.py             # Diagrama de la red final con expansión
├── IEEE 24-bus RTS.docx          # Documentación técnica del caso
├── requirements.txt
└── .gitignore
```

---

## Metodología y flujo de análisis

```
ETAPA 1 — Diagnóstico de la red actual
    bfs_contingencias.py          →  ¿La red queda conexa al perder líneas críticas?
    bfs_contingencias_completo.py →  Barrido N-1 topológico completo
    dc_power_flow_n1.py           →  ¿Qué líneas se sobrecargan en cada contingencia?
    analisis_n2.py                →  Análisis de robustez ante 2 fallas simultáneas

ETAPA 2 — Optimización de la expansión
    expansion_greedy.py           →  Plan heurístico (rápido, resultado razonable)
    expansion_milp.py             →  Plan óptimo exacto (garantiza costo mínimo)
    expansion_estocastica.py      →  Plan robusto ante incertidumbre de demanda

ETAPA 3 — Verificación del plan
    ac_power_flow.py              →  Perfil real de voltajes (Newton-Raphson)
    compensacion_reactiva.py      →  Corrección de voltajes con capacitores/reactores

ETAPA 4 — Caracterización como red compleja
    analisis_centralidad.py       →  GCC, closeness centrality, betweenness (Brandes)
```

---

## Scripts — descripción detallada

### Diagnóstico

| Script | Método | Qué calcula |
|--------|--------|-------------|
| `bfs_contingencias.py` | BFS | Alcanzabilidad desde el slack tras perder cada contingencia crítica |
| `bfs_contingencias_completo.py` | BFS exhaustivo | Qué líneas, al caer, dejan buses aislados |
| `dc_power_flow_n1.py` | Flujo DC lineal `B·θ = P` | Sobrecargas en cada uno de los 38 escenarios N-1 |
| `analisis_n2.py` | BFS + Flujo DC | Estadísticas de OK / sobrecarga / isla para los 703 pares N-2 |

### Optimización

| Script | Método | Resultado |
|--------|--------|-----------|
| `expansion_greedy.py` | Heurística hill-climbing | 8 líneas seleccionadas por mejor ratio (MW-reducido / costo) |
| `expansion_milp.py` | MILP con Big-M (solver CBC) | Plan óptimo con costo mínimo garantizado (base + 3 contingencias) |
| `expansion_estocastica.py` | MILP multi-escenario | Plan robusto: 3 niveles de demanda (80 % · 100 % · 120 %) × 4 contingencias = 12 escenarios |

### Verificación eléctrica

| Script | Método | Qué verifica |
|--------|--------|-------------|
| `ac_power_flow.py` | Newton-Raphson (AC) | Voltajes en todos los buses, pérdidas reales del sistema |
| `compensacion_reactiva.py` | AC-PF + greedy reactivo | Ubica capacitores/reactores para llevar voltajes al rango [0.95, 1.05] pu |

### Análisis como red compleja

| Script | Método | Métricas |
|--------|--------|---------|
| `analisis_centralidad.py` | BFS + Algoritmo de Brandes | GCC, componentes conexas, closeness centrality, betweenness centrality |

---

## Resultados obtenidos

### Plan de expansión (Greedy vs. MILP)

El sistema **ya tiene 4 sobrecargas en el caso base** sin construir nada. Ambos métodos llegan a un plan funcional:

| Método | Líneas construidas | Costo total |
|--------|--------------------|-------------|
| Greedy | 8 | ~275 unidades |
| MILP (óptimo) | variable | mínimo garantizado |
| MILP estocástico | variable | mayor (prima de robustez) |

**Líneas seleccionadas por el greedy** (en orden de construcción):

| # | Línea | Costo | Reducción sobrecarga |
|---|-------|-------|----------------------|
| 1 | 7–8 | 16 | mayor reducción/costo |
| 2 | 6–10 | 16 | segunda mejor ratio |
| 3 | 14–16 | 54 | — |
| 4 | 16–17 | 36 | — |
| 5 | 6–7 | 50 | anti-isla bus 7 |
| 6 | 2–6 | 50 | — |
| 7 | 5–10 | 23 | — |
| 8 | 20–23 | 30 | — |

### Análisis N-1

- **Línea 5 (2–6):** genera sobrecargas → crítica por carga
- **Línea 10 (6–10):** genera sobrecargas → crítica por carga
- **Línea 22 (13–23):** genera sobrecargas → crítica por carga

### Análisis N-2

De los 703 pares posibles:
- **329 pares** causan isla (desconexión topológica)
- El resto puede generar sobrecargas en líneas adyacentes

### Perfil de voltajes (AC)

| Red | Buses fuera de [0.95, 1.05] pu |
|-----|-------------------------------|
| Original | varios buses con V < 0.95 |
| Expandida (greedy) | 7 buses con V < 0.95 |
| Expandida + compensación reactiva | 0 (todos en rango) |

La compensación reactiva añade un costo de `MVAR_totales × 0.01` unidades sobre el plan de líneas.

### Centralidad de la red (red compleja)

Resultados del script `analisis_centralidad.py` sobre el grafo topológico no ponderado:

#### Conectividad

Ambas redes (original y expandida) son **totalmente conexas** (GCC = 24 buses). Las líneas del plan greedy son paralelas a rutas existentes: reducen congestión pero no cambian la conectividad topológica.

#### Top 5 — Closeness Centrality

| Rank | Bus | Closeness | Interpretación |
|------|-----|-----------|----------------|
| 1 | **11** | 0.4107 | Bus de transmisión central (zona media) |
| 2 | **9** | 0.3966 | Nodo de interconexión norte–sur |
| 3 | **3** | 0.3770 | Punto de entrada de generación norte |
| 4 | **10** | 0.3710 | Paralelo del bus 9 |
| 5 | **14** | 0.3710 | Hub de la zona sur |

> El ranking de closeness **no cambia** entre red original y expandida: las líneas greedy son paralelas y no crean atajos topológicos.

#### Top 5 — Betweenness Centrality (Algoritmo de Brandes)

| Rank | Bus | Bet. original | Bet. expandida | Cambio |
|------|-----|---------------|----------------|--------|
| 1 | **16** | 0.2544 | 0.2727 | +7 % |
| 2 | **9** | 0.2462 | 0.2116 | −14 % |
| 3 | **11** | 0.2163 | 0.2362 | +9 % |
| 4 | **3** | 0.1989 | 0.1727 | −13 % |
| 5 | **10** | 0.1903 | 0.2115 | +11 % |

#### Buses con mayor cambio de betweenness tras la expansión

| Bus | Bet. orig | Bet. exp | Cambio % | Causa |
|-----|-----------|----------|----------|-------|
| **6** | 0.0252 | 0.0653 | **+160 %** | Líneas 6–7 y 2–6 lo convierten en hub de paso |
| **4** | 0.0252 | 0.0121 | **−52 %** | Nueva ruta alternativa reduce caminos que lo cruzaban |
| **8** | 0.0932 | 0.0614 | **−34 %** | Líneas 7–8 y 8–10 duplicadas lo descargan como cuello de botella |
| **21** | 0.0711 | 0.0554 | **−22 %** | Mayor conectividad en la zona sur reduce su intermediación |

> **Bus 16** sigue siendo el más crítico tras la expansión. Ninguna de las 8 líneas construidas lo descarga — es el principal candidato a reforzar en una segunda etapa de expansión.

---

## Instalación

```bash
pip install -r requirements.txt
```

## Ejecución recomendada

```bash
# Diagnóstico
python bfs_contingencias.py
python dc_power_flow_n1.py
python analisis_n2.py

# Optimización
python expansion_greedy.py
python expansion_milp.py
python expansion_estocastica.py   # requiere PuLP, tarda 10-60 s

# Verificación eléctrica
python ac_power_flow.py
python compensacion_reactiva.py

# Análisis de red compleja
python analisis_centralidad.py

# Visualización
python diagrama_red.py
python diagrama_expansion.py
```

## Dependencias

| Librería | Uso |
|----------|-----|
| `numpy` | Álgebra lineal: matrices B y Jacobiana (AC) |
| `pulp` | Interfaz MILP con solver CBC (gratuito, incluido) |
| `matplotlib` | Visualización de la red |

`analisis_centralidad.py` usa únicamente la biblioteca estándar de Python (`collections.deque`).

---

## Nota metodológica

El análisis de centralidad trabaja sobre el **grafo topológico no ponderado** (cada línea = 1 salto). Las líneas paralelas (p. ej., el doble circuito 15–21) no reducen la distancia topológica pero sí aumentan la capacidad de flujo. Para métricas ponderadas por impedancia o capacidad se reemplazaría BFS por Dijkstra.

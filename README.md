# IEEE 24-Bus RTS — Planeamiento de Expansión de Transmisión

Proyecto de análisis y expansión óptima de redes eléctricas de transmisión sobre el sistema de prueba IEEE 24-bus (Reliability Test System).

## Descripción

El sistema IEEE 24-bus tiene 24 nodos, 38 líneas existentes, 10 generadores (10,215 MW instalados) y una demanda nominal de 8,550 MW. El objetivo es determinar qué líneas candidatas construir para que el sistema soporte la demanda actual y además sea robusto ante contingencias N-1.

## Scripts

| Script | Descripción |
|--------|-------------|
| `bfs_contingencias.py` | Verificación de conectividad (BFS) para las 3 contingencias críticas |
| `bfs_contingencias_completo.py` | Análisis BFS completo de las 38 líneas (N-1 topológico) |
| `dc_power_flow_n1.py` | Flujo de potencia DC + análisis N-1 completo (sobrecarga por contingencia) |
| `analisis_n2.py` | Análisis N-2: prueba los C(38,2)=703 pares de líneas simultáneas |
| `expansion_greedy.py` | Expansión heurística greedy: elige candidatos por mejor ratio MW-reducido/costo |
| `expansion_milp.py` | Expansión óptima exacta mediante MILP (solver CBC vía PuLP) |
| `expansion_estocastica.py` | Expansión estocástica MILP con 3 escenarios de demanda (±20%) × N-1 |
| `ac_power_flow.py` | Flujo de potencia AC (Newton-Raphson): verifica voltajes en la red original y expandida |
| `compensacion_reactiva.py` | Heurística de post-procesamiento: coloca capacitores/reactores para corregir voltajes fuera de rango |
| `diagrama_red.py` | Visualización de la red base con color por utilización de líneas |
| `diagrama_expansion.py` | Comparación visual de la red original vs. expandida |

## Metodología

```
BFS (conectividad)
    └─► Flujo DC + N-1  ──► Detección de sobrecargas
            └─► MILP exacto  ──► Plan óptimo de líneas
            └─► Greedy       ──► Plan heurístico (referencia rápida)
                    └─► Flujo AC (Newton-Raphson) ──► Perfil de voltajes
                            └─► Compensación reactiva ──► Plan completo
    └─► Expansión estocástica (MILP multi-escenario)
```

## Datos del sistema

- **Base**: 100 MVA
- **Buses**: 24 (1 slack, 10 PV, 13 PQ)
- **Líneas existentes**: 38
- **Líneas candidatas**: 41
- **Demanda nominal**: 8,550 MW
- **Contingencias N-1 declaradas**: líneas 5 (2-6), 10 (6-10), 22 (13-23)
- **Fuente**: `case24IEEE_P_Glo_r.m` (MATPOWER format)

## Instalación

```bash
pip install -r requirements.txt
```

## Ejecución recomendada (orden)

```bash
python dc_power_flow_n1.py        # diagnóstico N-1 base
python expansion_greedy.py        # plan heurístico rápido
python expansion_milp.py          # plan óptimo (requiere PuLP)
python ac_power_flow.py           # verificación de voltajes
python compensacion_reactiva.py   # corrección de reactiva
python expansion_estocastica.py   # plan robusto multi-escenario
```

## Dependencias

- `numpy` — álgebra lineal (matrices B, Jacobiana)
- `pulp` — interfaz MILP con solver CBC (gratuito, incluido)
- `matplotlib` — visualización de la red

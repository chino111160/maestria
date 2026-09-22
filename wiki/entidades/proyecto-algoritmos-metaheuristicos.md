---
tipo: entidad
modulo: [M3]
tags: [metaheuristicas, tsp, julia, algoritmos-evolutivos]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 2
estado: activo
---

# Proyecto: comparación de 5 metaheurísticas sobre TSP y optimización continua

Trabajo Final del capítulo de metaheurísticas de M3 (ver [[algoritmos-metaheuristicos-optimizacion]]): la clase se dividió en 5 grupos, cada uno implementando en **Julia** un algoritmo distinto sobre los **mismos dos problemas benchmark**, permitiendo comparación directa.

## Los 5 algoritmos y grupos

| Grupo | Algoritmo | Carpeta |
|---|---|---|
| 1 | Differential Evolution (DE) | `algoritmos trabajo final/` |
| 2 | **Biogeography-Based Optimization (BBO)** | `trabajos/Trabajo Final/` — trabajo **individual** del usuario |
| 3 | Population-Based Incremental Learning (PBIL) | `algoritmos trabajo final/` |
| 4 | Ant Colony Optimization (ACO) | `algoritmos trabajo final/` |
| 5 | Particle Swarm Optimization (PSO) | `algoritmos trabajo final/` |

Bibliografía común: Dan Simon, *Evolutionary Optimization Algorithms* (Wiley, 2013) — fuente de los 5 algoritmos y de sus implementaciones de referencia en MATLAB.

## Problema 1: TSP de 7 ciudades (Hillier & Lieberman, cap. 18, Fig. 13.4)

Mismo grafo de distancias para los 5 grupos, verificado exhaustivamente contra las 720 permutaciones posibles (con 7 ciudades y punto de partida fijo, `6!=720` rutas). **Óptimo global: costo 63**.

**Resultado: los 4 algoritmos del grupo (DE, PBIL, ACO, PSO) encontraron el óptimo exacto (63) en el 100% de 30 corridas independientes** — resultado notablemente consistente entre metaheurísticas muy distintas, sugiriendo que para una instancia tan pequeña (7 ciudades) el problema es "fácil" para cualquier metaheurística razonable con suficientes generaciones.

## Problema 2: optimización continua (función polinomial)

Maximizar una función polinómica de grado 5 en un intervalo acotado. **Óptimo global: `x*=20.0000`** (raíz relevante de `f'(x)=0`, entre las candidatas `x∈{5,10,20,30}`).

**Resultado: los 4 algoritmos del grupo también lograron 100% de aciertos en 30 corridas independientes**, convergiendo de forma "rápida y robusta" al máximo global.

## Trabajo individual del usuario: BBO con operador de cruce (Order Crossover)

A diferencia de los 4 reportes grupales (con resultados casi idénticos entre sí), el trabajo de BBO del usuario está desarrollado con **más detalle metodológico paso a paso**: población inicial → evaluación de fitness (longitud de ruta) → ordenamiento por aptitud → tasas de migración (el mecanismo distintivo de BBO, inspirado en biogeografía de especies) → selección de padres → **Order Crossover (OX)** explícito con ejemplos numéricos de cruces concretos (ej. rutas C×B con puntos de corte en posiciones 3 y 5) → nueva generación → verificación contra el óptimo exhaustivo.

Implementación en Julia (`bbo_trabajo_final.jl`) con verificación exhaustiva automática: genera las 720 permutaciones válidas, calcula el óptimo real, y compara contra el resultado de BBO (`"¿BBO encontró el óptimo global? SÍ/NO"`). Para el problema continuo, valida analíticamente contra `f'(x)=60(x-5)(x-10)(x-20)(x-30)=0` y reporta el % de desempeño de BBO respecto al óptimo exacto.

## Por qué importa para el enfoque de automatización+IA

Cinco implementaciones completas y comparables de metaheurísticas poblacionales (DE, BBO, PBIL, ACO, PSO) sobre el mismo par de problemas — banco de pruebas reutilizable para cualquier problema de optimización combinatoria o continua no convexa que aparezca en proyectos de automatización (ej. ruteo, planificación, ajuste de parámetros de un controlador).

## Fuentes

- [`M3_Matematicas Avanzadas/algoritmos trabajo final/`](<../../M3_Matematicas Avanzadas/algoritmos trabajo final/>) (4 reportes grupales: DE, PBIL, ACO, PSO)
- [`M3_Matematicas Avanzadas/trabajos/Trabajo Final/Trabajo Final.docx`](<../../M3_Matematicas Avanzadas/trabajos/Trabajo Final/Trabajo Final.docx>) (trabajo individual del usuario: BBO)

## Ver también

[[algoritmos-metaheuristicos-optimizacion]], [[fundamentos-de-optimizacion]]

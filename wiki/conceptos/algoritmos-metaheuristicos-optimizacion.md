---
tipo: concepto
modulo: [M3]
tags: [metaheuristicas, pso, algoritmos-evolutivos, tsp]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Algoritmos metaheurísticos de optimización

Capítulo 8 de M3 (última unidad): cuando la programación matemática clásica (PL, PEB, PNL) no encuentra el óptimo en tiempo polinomial, se recurre a heurísticas — encontrar una solución factible **buena**, no necesariamente óptima.

## Motivación: el problema del agente viajero (TSP)

Con `n` ciudades: `(n-1)!/2` rutas posibles (10 ciudades → 200,000; 20 ciudades → 10¹⁶; 50 ciudades → 10⁶²) — imposible por fuerza bruta más allá de instancias triviales. Caso de uso clásico que motiva las heurísticas.

## Heurísticas simples

- **Constructivas**: construyen la solución desde cero, agregando un componente a la vez (base de los algoritmos *greedy*).
- **Búsqueda local**: parten de una solución completa, generan una nueva solución "vecina" y la aceptan si mejora. Si se usan varias funciones de vecindad a la vez: *Variable Neighborhood Descent* (VND).

## Metaheurísticas

Nacen en los 70s (IA + Investigación de Operaciones), combinan heurísticas constructivas/locales con mecanismos para **escapar de óptimos locales**. No tienen garantía matemática formal de converger al óptimo global, pero son útiles para problemas combinatoriales, multimodales, multiobjetivo, no convexos/no lineales donde la programación matemática clásica falla. Ejemplos: GRASP, Greedy Iterativo, algoritmos genéticos, PSO, templado simulado, evolución diferencial, colonia de hormigas.

**Algoritmos basados en población**: parten de una población inicial de soluciones candidatas que evolucionan/mejoran iteración a iteración, inspirados en procesos de la naturaleza.

## Caso de estudio: Particle Swarm Optimization (PSO)

Inspirado en poblaciones socialmente organizadas (enjambres). Cada partícula se acelera hacia su mejor posición histórica personal (`pbest`) y hacia la mejor posición global del enjambre (`gbest`), con peso aleatorio en cada iteración:

```
v(t+1) = χ·[v(t) + c1·R1·(pbest-x(t)) + c2·R2·(gbest-x(t))]
x(t+1) = x(t) + v(t+1)
```

`χ` = factor de constricción, `c1,c2` = coeficientes de aceleración (cognitivo/social), `R1,R2` = valores aleatorios ∈[0,1] por partícula/iteración.

### Ejemplo numérico completo (minimizar `f(x)=x²`, 1 variable)

Parámetros: 3 iteraciones, 5 partículas, `c1=c2=2.05`, `χ=0.729`, `x∈[-1,1]`, `Vmax=1`.

- **Iteración 0**: `x_inicial=[0.3,-0.7,0.8,-0.15,0.5]`, `F(x)=[0.09,0.49,0.64,0.0225,0.25]` → `gbest=x(4)=-0.15` (mínimo de `F`).
- **Iteración 1**: nuevas velocidades vía la fórmula (ej. `vel(x1)=0.729·[-0.76+2.05·0.89·(0.3-0.3)+2.05·0.34·(-0.15-0.3)]≈-0.7282`), truncadas a `±Vmax`, posiciones actualizadas `x=x+vel` → `X=[-0.4282,-0.164,-0.2,0.5031,-0.5]`, reevaluando `F(x)=[0.1833,0.0269,0.04,0.2531,0.25]` — el nuevo mejor global sigue siendo `x(4)` original (`-0.15`, `F=0.0225`, aún no superado).
- Se repite hasta agotar las 3 iteraciones o cumplir el criterio de parada.

Este ejemplo es exactamente el tipo de cálculo que reproducen los [[proyecto-algoritmos-metaheuristicos|4 proyectos grupales de algoritmos evolutivos]] del módulo, pero sobre funciones de prueba más exigentes.

## Fuentes

- [`M3_Matematicas Avanzadas/Matemáticas Avanzadas_Cap8_v2.pptx`](<../../M3_Matematicas Avanzadas/Matemáticas Avanzadas_Cap8_v2.pptx>) (31 slides)

## Ver también

[[fundamentos-de-optimizacion]], [[programacion-entera-y-modelado-logico]], [[proyecto-algoritmos-metaheuristicos]]

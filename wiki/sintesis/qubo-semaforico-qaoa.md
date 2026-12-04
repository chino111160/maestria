---
tipo: sintesis
modulo: [M3, M5]
tags: [cuantica, qaoa, qubo, synchrocity, control-semaforico, optimizacion]
fecha_creacion: 2026-11-11
fecha_actualizacion: 2026-12-03
fuentes: 1
estado: activo
---

# QUBO de coordinación semafórica con QAOA (juguete exploratorio)

Puente entre el proyecto personal [[entidades/proyecto-cuantica]] y la tesis [[entidades/synchrocity-algoritmos-m5|SynchroCity]]. Fuente: `cuantica/elementos/07_qubo_semaforico.py` (ejecutado el 2026-11-11, PennyLane). **Es un juguete sintético**: 8 intersecciones en malla 2×4 con demandas aleatorias fijas. No usa la topología ni los datos reales de Cuenca, ni el Control Semafórico Adaptativo de la tesis (que evalúa agentes DQN/PPO en SUMO). Sirve para recorrer la tubería completa y medir qué aporta.

## Formulación

Variable `xᵢ ∈ {0,1}` = plan de la intersección `i` (0 = prioridad N-S, 1 = prioridad E-O).

- Costo local: `d_i0 (1−xᵢ) + d_i1 xᵢ` (retraso según demanda).
- Arista «corredor» (eje largo): `w (xᵢ ⊕ xⱼ)`, penaliza romper la onda verde.
- Arista «conflicto» (cruces): `w xᵢ xⱼ`, penaliza que ambas den prioridad E-O y saturen el enlace.

Todo es cuadrático en binarias, es decir un **QUBO**: `C(x) = c₀ + Σ hᵢxᵢ + Σ Qᵢⱼ xᵢxⱼ`. Con `x = (1−z)/2` pasa a un **Hamiltoniano de Ising** en `Z`, y QAOA lo minimiza alternando `exp(−iγ C)` y un mezclador `RX(2β)`. Se verificó que QUBO e Ising coinciden (media sobre los 256 estados: 64,75 en ambos).

## Resultados

| Método | Resultado |
|---|---|
| Exacto (256 casos) | mínimo 42, promedio 64,8, peor 86; dos óptimos (que difieren en un bit) |
| QAOA p=1 / 2 / 3 | ⟨C⟩ = 53,75 / 53,62 / 53,47; P(óptimo) = 0,085 / 0,073 / 0,086 (azar: 0,008); el mejor de 100 muestras es 42 en los tres |
| Búsqueda local 1-flip | halla el óptimo en 55 % de 200 intentos; costo medio 46,3 |
| Recocido simulado | halla el óptimo en 99 % de 200 intentos; costo medio 42,0 |

## Lectura honesta

- QAOA mejora claramente sobre el azar (⟨C⟩ baja de 64,8 a ~53,5 y la probabilidad del óptimo sube unas diez veces), y muestreando se encuentra el óptimo. Pero **no mejora al subir p** (53,75 → 53,47): probablemente el optimizador se queda en una región plana (Adam, 250 pasos, paso 0,03, arranques pequeños) o el ansatz es limitado; no lo investigué.
- **El recocido simulado clásico gana de lejos** (99 % de aciertos con 300 pasos). QAOA en simulador, además, usa el vector de estado completo y se calcula con `2ⁿ` amplitudes: aquí no aporta ventaja alguna.
- **La instancia ni siquiera es difícil.** Tras invertir las variables de la fila 1, todos los `Qᵢⱼ ≤ 0` (verificado en el script): el problema es submodular y se reduce a un **min-corte**, resoluble en tiempo polinomial con [[conceptos/flujo-maximo-ford-fulkerson-edmonds-karp|flujo máximo]] (M5). Mi primera nota en el script decía lo contrario («tiene aristas frustradas»): estaba equivocada y la corregí al comprobarlo.
- Para que haya dificultad real haría falta **frustración** (por ejemplo un ciclo impar de aristas de conflicto) y un tamaño grande, donde ya no se podría simular.

## Qué se concluye para la tesis

- La coordinación de planes entre intersecciones **se puede escribir como QUBO** de forma natural; eso es cierto y reutilizable, también para métodos clásicos (recocido, ILP; ver [[conceptos/programacion-entera-y-modelado-logico]], [[conceptos/algoritmos-metaheuristicos-optimizacion]]).
- **No hay evidencia de ventaja cuántica** y no debería afirmarse en la tesis. El hardware actual (ruido, ver paso 6 en [[entidades/proyecto-cuantica]]) y los tamaños de red de Cuenca (5 intersecciones en el grafo de la tesis) están muy lejos de requerirlo: con 5 variables la fuerza bruta basta.
- Lo defendible es mencionarlo, como mucho, como línea futura: «formulación QUBO del problema de coordinación», con la salvedad explícita anterior.

## Pendiente

- Instancia con frustración y medir si QAOA o el recocido escalan distinto (en simulador, hasta ~20 qubits).
- Revisar el optimizador de QAOA (inicialización, paso, más iteraciones) para ver si p>1 mejora.
- Datos reales: la topología de 5 intersecciones de la tesis y demandas medidas, si se quiere ir más allá del juguete.

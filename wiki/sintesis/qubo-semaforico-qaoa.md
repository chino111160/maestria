---
tipo: sintesis
modulo: [M3, M5]
tags: [cuantica, qaoa, qubo, synchrocity, control-semaforico, optimizacion]
fecha_creacion: 2026-11-11
fecha_actualizacion: 2026-12-04
fuentes: 2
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

## Formulación general: red de N intersecciones y Kᵢ planes

Generalización del juguete, redactada el 2026-12-04 como sección 8 del documento `Gemelo Digital/gemelos-digitales_contenido.docx` (descripción del repositorio `gemelos-digitales`). **Es solo una formulación propuesta:** no está implementada en ese repositorio y el código de `cuantica/` no se trasladó.

- **Red:** grafo `G = (V, E)` con `N = |V|` intersecciones. Las aristas son de tipo **corredor** (mantener la onda verde) o **conflicto** (enlace compartido que se satura).
- **Variables:** `xᵢₖ = 1` si la intersección `i` usa el plan `k ∈ {1…Kᵢ}`. Son `n = Σ Kᵢ` binarias, es decir, `n` qubits.
- **Costo:**
  `C(x) = Σᵢ Σₖ dᵢₖ xᵢₖ + Σ₍ᵢ,ⱼ₎∈E Σₖ Σₗ Mₖₗ⁽ⁱʲ⁾ xᵢₖ xⱼₗ + A Σᵢ (1 − Σₖ xᵢₖ)²`
  - `dᵢₖ`: retraso local del plan `k`, calculado con los flujos fusionados (por ejemplo, con Webster). Si la fusión da σ, puede usarse un costo robusto `μ + c·σ`.
  - `Mₖₗ⁽ⁱʲ⁾`: penaliza los planes descoordinados en un corredor y las combinaciones que saturan un conflicto.
  - `A`: penalización *one-hot* (un solo plan por intersección); tiene que superar lo que se ahorraría violándola.
- **Caso binario** (`Kᵢ = 2`): una variable por intersección; se recupera exactamente el juguete de arriba.
- **Ising:** con `x = (1 − z)/2` se obtiene `Jᵢⱼ = Qᵢⱼ/4` y `hᶻᵢ = −hᵢ/2 − Σⱼ Qᵢⱼ/4`. QAOA alterna `e^(−iγH_C)` y `e^(−iβΣXᵢ)` y ajusta `2p` ángulos con un optimizador clásico.
- **Encaje en el gemelo:** un nivel supervisor con horizonte deslizante. Cada `T` minutos fija el plan de cada intersección; dentro del plan, Webster, Gap-Fuzzy o DQN siguen calculando los verdes en tiempo real.
- **Tamaño:**
  - el número de qubits es `n = Σ Kᵢ` (por ejemplo, `4N` con cuatro planes *one-hot*);
  - un vector de estado en PC llega a unos 30 qubits;
  - Cuenca tiene 340 semáforos según el GAD (612 nodos semáforo en OSM, ver [[entidades/red-osm-cuenca]]), es decir, cientos o miles de qubits: no se puede simular y en el hardware actual domina el ruido.
- **Dificultad:**
  - si se pueden invertir variables para que todos los `Qᵢⱼ ≤ 0` (sin ciclos impares de conflicto), el problema se resuelve con corte mínimo en tiempo polinomial;
  - con frustración contiene a Max-Cut y es NP-difícil, y entonces se comparan recocido, tabú, ILP y QAOA con la **misma** función de costo.

El documento también clasifica los 53 scripts de [[entidades/proyecto-cuantica]] por utilidad para el control semafórico:
- **Aplicable hoy:** solo la vía variacional (QAOA).
- **No aplicable por ahora:** Grover, porque solo gana raíz cuadrada y necesita hardware tolerante a fallos.
- **Explican los límites:** ruido, mitigación y corrección de errores.
- **Sin ventaja demostrada:** el aprendizaje automático cuántico.

Además separa la **criptografía poscuántica** (ML-DSA-65, que ya usa `gemelos-digitales` para firmar los conteos de auditoría, sin qubits) de la **computación cuántica**.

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

---
tipo: sintesis
modulo: [M3, M5]
tags: [cuantica, qaoa, qubo, synchrocity, control-semaforico, optimizacion]
fecha_creacion: 2026-11-11
fecha_actualizacion: 2026-12-05
fuentes: 6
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

Generalización del juguete, redactada el 2026-12-04 como sección 8 del documento `Gemelo Digital/gemelos-digitales-tesis/gemelos-digitales_contenido.docx` (descripción del repositorio, ver [[entidades/repositorio-gemelos-digitales]]). No está implementada en ese repositorio y el código de `cuantica/` no se trasladó; se implementó en `cuantica/` (pasos 54 a 57, abajo). La sección 8 del Word se actualizó el mismo día con esos resultados.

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

## Constructor general y experimento de frustración y escalado (pasos 54 y 55, 2026-12-04)

**Paso 54, `cuantica/elementos/54_qubo_red_general.py`.** Verifica la biblioteca `cuantica/elementos/qubo_red.py`, que construye el QUBO de una red cualquiera: N intersecciones, Kᵢ planes y aristas de corredor y de conflicto, con codificación binaria si todas tienen 2 planes y one-hot en general. La misma función de costo se resuelve con fuerza bruta, corte mínimo, ILP (`scipy.milp`), búsqueda local, recocido y QAOA. Todas las comprobaciones pasan:
- Reproduce el juguete del paso 7: mínimo 42, promedio 64,75, peor 86 y dos óptimos.
- El QUBO coincide con el modelo y el Ising con el QUBO, con error 0.
- El QAOA en vector de estado propio coincide con el de PennyLane hasta 7·10⁻¹⁷.
- En 40 mallas de 3×4, el corte mínimo es exacto en las 20 sin frustración y se niega en las 20 frustradas.
- Con Kᵢ = 2, 3 y 4 mezclados (14 qubits), el mínimo es siempre una asignación válida (A = 22) y coincide con el ILP. Solo el 0,88 % del espacio de QAOA son asignaciones válidas: es el costo de la codificación one-hot.
- **El ILP resuelve exactamente una malla frustrada de 20×20 (400 intersecciones) en 0,9 s.**

**Paso 55, `cuantica/elementos/55_qubo_frustracion_escalado.py`.** Dos familias, 4 instancias por tamaño, N = 6…20 (QAOA hasta 16 qubits, p = 1–3, simulador ideal), 16 minutos de cómputo:
- **Sin frustración:** malla de corredores y conflictos. El corte mínimo fue exacto en las 32 instancias.
- **Frustrada:** la misma malla con corredores diagonales que forman triángulos frustrados. El corte mínimo no aplica.

| Familia | N | P(óptimo) azar | QAOA p=3 | Recocido (10N pasos) | Disparos QAOA al 99 % | Pasos de recocido al 99 % |
|---|---|---|---|---|---|---|
| sin frustración | 6 | 0,023 | 0,488 | 0,843 | 7 | 149 |
| sin frustración | 16 | 1,9·10⁻⁵ | 0,034 | 0,292 | 133 | 2129 |
| sin frustración | 20 | 1,9·10⁻⁶ | — | 0,235 | — | 3438 |
| frustrada | 6 | 0,031 | 0,442 | 0,835 | 8 | 153 |
| frustrada | 16 | 1,9·10⁻⁵ | 0,096 | 0,546 | 46 | 932 |
| frustrada | 20 | 1,2·10⁻⁶ | — | 0,360 | — | 2064 |

Por cada intersección extra, P(óptimo) se multiplica por los factores siguientes (ajuste log-lineal):

| Método | Sin frustración | Frustrada |
|---|---|---|
| Azar | 0,50 | 0,50 |
| QAOA p = 3 | 0,75 | 0,87 |
| Recocido | 0,90 | 0,95 |

**Lectura:**
- QAOA aprende de verdad: llega a ser hasta unas 5000 veces mejor que el azar con N = 16 y mejora al subir p. Su energía residual baja de unos 0,5 con p = 1 a unos 0,2 con p = 3, al contrario que en el paso 7, porque ahora el optimizador es mejor (L-BFGS-B con varios arranques y la última capa repetida como semilla).
- **Aun así pierde contra el recocido en casi todas las instancias, y su probabilidad de acierto cae más rápido con N** (0,75–0,87 por intersección frente a 0,90–0,95). Al extrapolar, la brecha crece.
- En número de muestras, QAOA necesita menos disparos que pasos de recocido (unas 10 a 20 veces menos con N = 16). La comparación lo favorece por tres razones:
  - el simulador es ideal, sin ruido;
  - no se cuenta el costo de optimizar los ángulos, que fueron miles de evaluaciones de un vector de 2ⁿ amplitudes;
  - cada paso de recocido es una diferencia local de microsegundos.
- **La frustración no volvió difíciles estas redes:** el recocido incluso acertó más en las frustradas y el ILP las resuelve exactas a escala de ciudad.
- **Conclusión:** para el tamaño y la estructura de una red semafórica, basta con los métodos clásicos sobre el mismo QUBO (corte mínimo cuando no hay frustración, ILP o recocido en general). QAOA queda como ejercicio de formulación, sin evidencia de que aporte.

## Optimizadores de QAOA (paso 56, 2026-12-04)

`cuantica/elementos/56_qaoa_optimizadores.py` compara cuatro esquemas, hasta p = 6, en el juguete del paso 7 y en 4 mallas de 12 intersecciones (dos de cada familia del paso 55):
- el Adam del paso 7;
- L-BFGS-B con 6 arranques aleatorios para cada p;
- **INTERP** (Zhou et al., 2020): los ángulos óptimos de p se interpolan a p + 1 y se refinan desde ese único arranque;
- COBYLA con 6 arranques.

**Diagnóstico del paso 7:**
- Con el mismo Adam, pero sobre el **costo normalizado** (media 0, desviación 1), ⟨C⟩ baja de 53,75 a 49,52 y a 46,58. En el paso 7 se quedaba en 53,75 / 53,62 / 53,47; con p = 1 el valor coincide exactamente.
- **La causa era la escala:** con el costo sin normalizar (desviación de unos 8), los arranques de γ en [0; 0,5] ya caían en una zona muy oscilante del paisaje, y un Adam con paso de 0,03 no salía de ella. No era una limitación de QAOA.

Promedio sobre las 5 instancias (r = 0 es el óptimo y r = 1 el azar):

| Método | p = 3: r / P(óptimo) | p = 6: r / P(óptimo) | Evaluaciones a p = 6 |
|---|---|---|---|
| Adam del paso 7 (normalizado) | 0,229 / 0,211 | — | (8755 a p = 3) |
| Aleatorio con L-BFGS-B | 0,272 / 0,152 | 0,120 / 0,470 | 8671 |
| **INTERP** | **0,229 / 0,211** | **0,073 / 0,591** | **491** |
| COBYLA | 0,245 / 0,195 | 0,149 / 0,376 | 11 775 |

- **INTERP es el mejor:** mejora de forma monótona hasta p = 6 con unas 20 veces menos evaluaciones.
- Los arranques aleatorios y COBYLA se estancan o retroceden a p alto, porque el paisaje se llena de mínimos locales.
- Aun con p = 6, la probabilidad de acertar en estas instancias de 8 a 12 intersecciones (0,4–0,7) queda en el rango del recocido con apenas 10N pasos (paso 55).
- Un circuito más profundo acumula más ruido en hardware real.
- **No cambia la conclusión.** Para cualquier QAOA futuro hay que usar INTERP con el costo normalizado.

## Topología real de Cuenca con costos provisionales (paso 57, 2026-12-04)

`cuantica/elementos/57_qubo_cuenca_osm.py` lee la red SUMO de OSM de la tesis ([[entidades/red-osm-cuenca]]: 375 programas semafóricos) y arma el QUBO con `qubo_red.py`.
- **La topología es real; los costos son provisionales:**
  - flujo = carriles × flujo típico por carril según la jerarquía de OSM;
  - ciclo de 90 s (el que pone netconvert);
  - retraso de Webster;
  - 10 s de parada extra si se rompe una onda verde.
- **Planes:** 2 por semáforo: priorizar el eje del acceso de mayor flujo o el otro, con un reparto del verde de 60/40.
- **Corredores:** semáforos unidos por una calle de 500 m o menos (777 pares). Cada extremo tiene su propio eje, así que la arista es una matriz 2×2 propia (tipo `matriz` en la biblioteca).

| Red | Frustración | Sin coordinar | Óptimo (ILP) | Mejora | Recocido (10N pasos) | QAOA p = 3 |
|---|---|---|---|---|---|---|
| Cuenca completa: 375 semáforos, 777 corredores | **sí** | 3008,7 veh·h/h | 2851,8 en **0,4 s** | 5,2 % (105 semáforos cambian de plan) | nunca llega al óptimo en 100 corridas (mejor 2872,8) | — |
| Centro Histórico: 16 semáforos alrededor de Miguel Vélez (conteos 81, 82 y 86) | **sí** | 67,0 | 58,7 (igual que la fuerza bruta) | 12,4 % | P = 0,26 | P = 0,018 por disparo, r = 0,246 |

- **Corrección (2026-12-05): la fila de la ciudad completa no era determinista.** El script recorre `set` de Python, cuyo orden cambia con `PYTHONHASHSEED`, y los empates de flujo entre salidas se resolvían distinto en cada corrida. Con tres semillas dio óptimos de 2834 a 2857 y mejoras del 5,0 al 5,4 %: la de la tabla es una de esas corridas. Con orden fijo (`fase7_gemelo/topologia.py` de [[entidades/repositorio-gemelos-digitales]]) da **3007,9 → 2858,2 (−5,0 %), 105 cambios**. La subred de 16 no cambia (67,0 → 58,7) y la conclusión tampoco. El script 57 en sí sigue sin corregir.
- **La frustración aparece sola con la geometría real:** alrededor de ciertos ciclos de calles los ejes no encajan. Por eso el corte mínimo no sirve y hay que usar ILP o recocido.
- **El ILP resuelve la ciudad entera de forma exacta en menos de medio segundo.** El recocido con un presupuesto mínimo queda a menos del 1 % del óptimo.
- Se supone que coordinar rinde: entre 5 % y 12 % menos costo que dejar que cada semáforo elija por su cuenta. **Es una cifra ilustrativa:** los costos son provisionales y no se validó en SUMO. **Actualización (2026-12-05, tarea 3 del gemelo):** con el QUBO identificado desde SUMO en la misma subred, sin calibrar y con 600 veh/h, los costos de Webster provisionales no correlacionan con SUMO (ρ = −0,03). El QUBO identificado mejora un 3,2 %, pero no le gana al mejor plan aislado. Ver [[sintesis/gemelo-digital-complemento-synchrocity]].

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

Orden acordado el 2026-12-04. Es el siguiente paso **después** de cerrar la sombra digital; lo marcado «ya» no depende de la tesis.

1. **Hecho (2026-12-04, paso 54).** Constructor de QUBO general en `cuantica/`: grafo cualquiera (N, Kᵢ, aristas de corredor y de conflicto) → Q. Se resuelve con fuerza bruta, búsqueda local, recocido, corte mínimo, ILP y QAOA, todos con la misma función de costo.
2. **Hecho (2026-12-04, paso 55).** Instancias con frustración y escalado de 8 a 20 qubits: QAOA frente a recocido, para saber si la vía cuántica aporta o basta con los métodos clásicos sobre el mismo QUBO.
3. **Hecho (2026-12-04, paso 56).** Optimizador de QAOA: probar inicialización por interpolación de p a p+1, más iteraciones y otro optimizador, para ver si p > 1 mejora.
4. **Hecho (2026-12-04, paso 57).** Topología real de Cuenca con costos provisionales: corredores y conflictos desde [[entidades/red-osm-cuenca]] y desde el grafo de 5 intersecciones de la tesis, con las demandas por defecto de SUMO.
5. **Hecho (2026-12-04).** Página [[entidades/repositorio-gemelos-digitales]] en el wiki.
6. **(tras la tesis) Costos dᵢₖ reales** a partir de los flujos fusionados de OE3.
7. **Hecho (2026-12-05, tarea 3 del gemelo).** QUBO identificado desde SUMO en la subred de Miguel Vélez. El método queda listo para repetirse con la red calibrada de OE4 (`fase7_gemelo/sumo_costos/` de [[entidades/repositorio-gemelos-digitales]]).
7. **(tras la tesis) Nivel supervisor en SUMO**, comparado contra Webster, Gap-Fuzzy y DQN con datos de Cuenca. Solo entonces podría afirmarse algún beneficio.

## Robustez con σ (tarea 7, 6-dic-2026)

El E[C] + λ·Var[C] exacto es cúbico y no es un QUBO; se usa E[t] + λ·DE[t] por término, que sí lo es y se resuelve exacto por programación entera. El costo esperado mejora hasta 0,25 % en la ciudad; λ > 0 baja la cola y sube la media; el voto por escenarios es peor. Ver [[gemelo-digital-complemento-synchrocity]].

# Anexo — Computación cuántica aplicada a la optimización de un gemelo digital

> **Fuente:** este anexo **no forma parte del temario** de Escuela Global (`curso.pdf`, `curso0.pdf`), que no incluye computación cuántica. Lo agregó el autor a partir de su proyecto personal `cuantica/` (53 scripts verificados y 8 cursos de IBM Quantum, solo en simuladores locales con Qiskit, Cirq y PennyLane) y de los pasos 54 a 57 de ese proyecto (4-dic-2026). Los scripts y la biblioteca `qubo_red.py` están en `cuantica/elementos/` del vault, no en esta carpeta.

**Relación con el programa:** el módulo VI resuelve con SciPy (`linprog`) **qué conviene** producir. Este anexo plantea un problema de decisión más difícil, con variables **binarias** que interactúan entre sí. Para eso usa la forma estándar que entienden los computadores cuánticos: el **QUBO**. Después compara la vía cuántica (QAOA) con las clásicas, incluida la programación entera de SciPy (`milp`), que es la continuación natural del módulo VI.

El caso de aplicación es la **coordinación de semáforos en una red urbana**, el problema del gemelo digital de tráfico del autor. La misma formulación sirve para una planta: por ejemplo, decidir qué máquinas trabajan en qué modo cuando las decisiones de unas afectan a otras.

## A.1 Dos usos distintos de «cuántico»

| | Criptografía poscuántica | Computación cuántica |
|---|---|---|
| Qué es | Firmas digitales **clásicas** (por ejemplo ML-DSA-65, NIST FIPS 204) que resisten ataques de un computador cuántico | Algoritmos que se ejecutan sobre **qubits**: QAOA, VQE, Grover, Shor… |
| Para qué sirve en un gemelo | Proteger la integridad de los datos que llegan de planta (registro de auditoría) | Optimizar decisiones discretas (QUBO) |
| ¿Usa qubits? | No | Sí; en un PC se simulan hasta unos 30 |
| Relación | Existe porque el algoritmo de Shor rompería RSA y las curvas elípticas | Shor es uno de sus algoritmos |

## A.2 Qué temas cuánticos sirven para un gemelo digital

| Tema | Idea clave | Utilidad práctica hoy |
|---|---|---|
| Fundamentos | Qubit, esfera de Bloch, entrelazamiento, universalidad de {H, T, CNOT} | Base para entender cualquier algoritmo |
| Algoritmos de consulta y de fase | Grover (búsqueda en √N consultas), QFT, estimación de fase, Shor | Grover solo gana una raíz cuadrada y necesita hardware tolerante a fallos |
| **Algoritmos variacionales** | Ansatz con parámetros, función de costo y optimizador clásico: VQE y **QAOA** | **La única vía aplicable hoy a la optimización** |
| Ruido y hardware real | Canales de Kraus, T1 y T2, mitigación de errores | Explican por qué hoy el ruido domina en problemas grandes |
| Corrección de errores | Códigos de repetición, Shor, CSS, tórico, qLDPC | Condición para que algoritmos grandes sean fiables en el futuro |
| Aprendizaje automático cuántico | Kernels cuánticos y clasificadores variacionales | Sin evidencia de ventaja sobre los métodos clásicos |

## A.3 El problema como QUBO: una red de N intersecciones

**Teoría.** La red es un grafo G = (V, E) con N intersecciones. Cada intersección i elige uno de sus Kᵢ planes semafóricos; por ejemplo, priorizar el eje norte-sur o el este-oeste. Las aristas son de dos tipos:
- **Corredor:** conviene que las dos intersecciones coordinen sus planes para mantener la onda verde.
- **Conflicto:** las dos comparten un enlace, que se satura con ciertas combinaciones de planes.

Con xᵢₖ = 1 si la intersección i usa el plan k, el costo total es:

```text
C(x) =  Σᵢ Σₖ dᵢₖ · xᵢₖ                       (1) retraso local de cada plan
      + Σ₍ᵢ,ⱼ₎∈E Σₖ Σₗ Mₖₗ⁽ⁱʲ⁾ · xᵢₖ · xⱼₗ         (2) costo por la combinación de planes vecinos
      + A · Σᵢ (1 − Σₖ xᵢₖ)²                   (3) penalización: un solo plan por intersección
```

- **Por qué es un QUBO.** C(x) es cuadrático en variables binarias: *Quadratic Unconstrained Binary Optimization*. La restricción «un plan por intersección» no se impone aparte: entra como penalización (3), con A mayor que lo que se ahorraría violándola.
- **Caso binario.** Con 2 planes basta una variable por intersección, así que hay n = N variables.
- **Paso a Ising.** Con x = (1 − z)/2, donde z ∈ {−1, +1}, el QUBO pasa a un Hamiltoniano de Ising H = Σ hᵢZᵢ + Σ JᵢⱼZᵢZⱼ, que es lo que se ejecuta en qubits.
- **QAOA.** Se parte de la superposición uniforme y se aplican p capas que alternan e^(−iγH) (el costo) y e^(−iβΣXᵢ) (el mezclador). Un optimizador clásico ajusta los 2p ángulos para minimizar el costo esperado. Es el mismo bucle híbrido de los algoritmos variacionales.

**Cuándo es fácil y cuándo es difícil:**
- **Fácil:** si existe un cambio de variables que deja todas las interacciones Qᵢⱼ ≤ 0 (no hay **frustración**), el problema se resuelve de forma exacta y en tiempo polinomial con un **corte mínimo**, es decir, con flujo máximo.
- **Difícil:** si hay frustración (por ejemplo, un ciclo con un número impar de conflictos), contiene a Max-Cut y es NP-difícil. Entonces se usa programación entera o heurísticas como el recocido simulado, con QAOA como alternativa experimental.

**Ejemplo ejecutado.** Una malla de 2 × 4 intersecciones con 2 planes cada una (8 qubits), resuelta con los seis métodos de `qubo_red.py` sobre la misma función de costo. Se ejecuta desde `cuantica/elementos/` con el entorno de ese proyecto:

```python
import sys; sys.path.insert(0, ".")
import numpy as np
import qubo_red as qr

# Red de 8 intersecciones (malla 2x4) con 2 planes cada una: 8 qubits
red = qr.red_malla(2, 4, np.random.default_rng(3))
q = qr.a_qubo(red)
print(f"intersecciones: {red.N}, aristas: {len(red.aristas)}, variables (qubits): {q.n}")

opt, optimos, E = qr.exacto(q)                       # fuerza bruta sobre 2^8 = 256 casos
print(f"fuerza bruta: optimo {opt:.0f}, promedio {E.mean():.2f}, peor {E.max():.0f}")

print("frustracion:", qr.frustracion(q))             # None = se resuelve con corte minimo
costo_cm, x_cm = qr.corte_minimo(q)
print(f"corte minimo (flujo maximo): {costo_cm:.0f}, planes {[int(v) for v in x_cm]}")

costo_ilp, planes, ok = qr.ilp(red)                  # programacion entera (scipy.milp)
print(f"programacion entera: {costo_ilp:.0f}, planes {planes}")

aciertos = [qr.recocido(red, np.random.default_rng(s), pasos=80)[0] == opt for s in range(100)]
print(f"recocido simulado (80 pasos): acierta el optimo en {np.mean(aciertos):.0%} de 100 corridas")

for p in (1, 2, 3):                                  # QAOA en simulador ideal
    c, p_opt, _, _ = qr.qaoa(E, q.n, p, arranques=4, rng=np.random.default_rng(p))
    print(f"QAOA p={p}: costo esperado {c:.2f}, probabilidad del optimo por disparo {p_opt:.3f}")
```

**Salida real:**

```text
intersecciones: 8, aristas: 10, variables (qubits): 8
fuerza bruta: optimo 35, promedio 54.00, peor 74
frustracion: None
corte minimo (flujo maximo): 35, planes [1, 1, 1, 1, 0, 0, 0, 0]
programacion entera: 35, planes [1, 1, 1, 1, 0, 0, 0, 0]
recocido simulado (80 pasos): acierta el optimo en 44% de 100 corridas
QAOA p=1: costo esperado 43.84, probabilidad del optimo por disparo 0.058
QAOA p=2: costo esperado 41.01, probabilidad del optimo por disparo 0.071
QAOA p=3: costo esperado 40.72, probabilidad del optimo por disparo 0.127
```

**Cómo leer la salida:**
- **Métodos exactos:** la red no tiene frustración, así que el corte mínimo y la programación entera dan el óptimo exacto (35), igual que la fuerza bruta.
- **Plan óptimo:** la fila de arriba prioriza un eje y la de abajo el otro.
- **QAOA:** baja el costo esperado desde el promedio al azar (54) hasta 40,7 con p = 3. La probabilidad de acertar el óptimo en un disparo es 0,127, unas 30 veces más que al azar (1/256).
- **Recocido:** con apenas 80 pasos acierta en el 44 % de las corridas.

## A.4 Qué dicen los experimentos (pasos 54 a 57)

Todos usan la misma función de costo para todos los métodos y un simulador ideal, sin ruido.

**Frustración y escalado (paso 55).** Hay 4 redes por tamaño, de 6 a 20 intersecciones; QAOA llega hasta 16 qubits. La tabla da la probabilidad de hallar el óptimo:

| Familia | N | Al azar | QAOA, p = 3 (por disparo) | Recocido, 10·N pasos (por corrida) |
|---|---|---|---|---|
| Sin frustración | 6 | 0,023 | 0,488 | 0,843 |
| Sin frustración | 16 | 0,00002 | 0,034 | 0,292 |
| Frustrada | 6 | 0,031 | 0,442 | 0,835 |
| Frustrada | 16 | 0,00002 | 0,096 | 0,546 |

Por cada intersección extra, la probabilidad de acierto se multiplica por 0,50 al azar, por 0,75–0,87 con QAOA y por 0,90–0,95 con el recocido. QAOA supera al azar en varios órdenes de magnitud, pero **pierde contra el recocido y empeora más rápido con el tamaño**.

**Optimizadores de QAOA (paso 56).**
- **Hay que normalizar el costo** (media 0, desviación 1). Sin eso, QAOA parecía no mejorar al subir p.
- **INTERP es el mejor método** (Zhou et al., 2020): pasa los ángulos óptimos de p capas a p + 1 por interpolación. Llega a una probabilidad del óptimo de 0,59 con p = 6, usando unas 20 veces menos evaluaciones que los arranques aleatorios o COBYLA.

**Red real de Cuenca (paso 57).** QUBO sobre la red generada desde OpenStreetMap. La topología es real, pero los costos son provisionales: Webster con flujos típicos según la jerarquía vial.

| Red | Sin coordinar | Óptimo (programación entera) | Otros métodos |
|---|---|---|---|
| Cuenca completa: 375 semáforos, 777 corredores; frustrada | 3008,7 veh·h/h | 2851,8 en **0,4 s** (5,2 % menos) | El recocido queda a menos del 1 % del óptimo |
| Centro Histórico: 16 semáforos; frustrada | 67,0 veh·h/h | 58,7 (12,4 % menos) | Recocido: acierta en el 26 % de las corridas. QAOA, p = 3: en el 1,8 % de los disparos |

Las mejoras del 5 % al 12 % son ilustrativas: dependen de costos provisionales y no se validaron en un simulador de tráfico.

## A.5 Conclusiones

- La coordinación de decisiones binarias que interactúan se escribe de forma natural como **QUBO**, para cualquier tamaño, y esa formulación sirve igual para los métodos clásicos.
- **No hay ventaja cuántica:**
  - en todos los experimentos el recocido clásico rinde más;
  - QAOA empeora más rápido al crecer el problema;
  - la red real de una ciudad, con 375 semáforos, la resuelve de forma exacta la programación entera en menos de medio segundo.
- **Recomendación práctica para un gemelo digital:** formular el problema como QUBO y resolverlo con programación entera (`scipy.optimize.milp`, como en el módulo VI), con corte mínimo cuando no hay frustración o con recocido simulado. QAOA queda como línea de estudio, a la espera de hardware con menos ruido y de problemas donde se demuestre ventaja.

## Ejercicios propuestos

1. Cambia la semilla de `red_malla` y agrega corredores diagonales (`diagonales=0.6`). Comprueba con `qr.frustracion` si la red queda frustrada y si el corte mínimo sigue aplicando.
2. Pasa a 3 planes por intersección: construye una `qr.Red` con listas de 3 retrasos y mira cuántos qubits necesita la codificación one-hot y qué fracción de estados es válida.
3. Repite el ejemplo con p = 4, 5 y 6 normalizando el costo e inicializando con INTERP, y compara con el recocido usando el mismo número de evaluaciones de la función de costo.

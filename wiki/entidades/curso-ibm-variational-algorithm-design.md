---
tipo: entidad
modulo: [M4, M3]
tags: [cuantica, curso, ibm-quantum-learning, algoritmos-variacionales, optimizacion, fuente-web]
fecha_creacion: 2026-11-11
fecha_actualizacion: 2026-12-03
fuentes: 1
estado: activo
---

# Curso «Variational Algorithm Design» (IBM Quantum Learning)

Curso de nivel avanzado (según el catálogo de IBM Training) sobre cómo escribir algoritmos variacionales (VQE, QAOA y similares) con primitivas de IBM Quantum. Es la base de lo que hacen los scripts de QAOA y QUBO de [[entidades/proyecto-cuantica]] y complementa [[entidades/curso-ibm-quantum-machine-learning]] (que usa el mismo patrón de circuito parametrizado más optimizador clásico, ver [[conceptos/fundamentos-de-optimizacion]]).

- Base: <https://quantum.cloud.ibm.com/learning/courses/variational-algorithm-design>
- Público declarado: gente con algo de experiencia en computación cuántica; instructor y versión de Qiskit no aparecen en la portada.
- Notas por lección: `cuantica/curso-ibm-vad/`.
- Examen en IBM Training con insignia por Credly (se comparten nombre, correo e insignia); no realizado. Según su página: 20 preguntas, mínimo 16 correctas (80 %, más exigente que el 70 % del curso de QML), dos intentos y después se bloquea temporalmente; hay una encuesta posterior al curso. No hay contenido de preguntas en la página (el examen está en IBM Training, con inicio de sesión).

## Estado de ingestión

| Lección | Estado |
|---|---|
| 1. Variational algorithms | **leída 2026-11-11** |
| 2. Reference states | **leída 2026-11-11** |
| 3. Ansätze and variational forms | **leída 2026-11-11** |
| 4. Cost functions | **leída 2026-11-11** |
| 5. Optimization loops | **leída 2026-11-11** |
| 6. Instances and extensions | **leída 2026-11-11** |
| 7. Examples and applications | **leída 2026-11-11** |
| Examen | página leída 2026-11-11; no realizado |

Lectura con el navegador integrado (texto completo de la página; las fórmulas salen rotas y se reconstruyen).

## Lección 1 — qué dice (paráfrasis)

El flujo híbrido tiene tres módulos intercambiables: **función de coste** (combinación lineal de Paulis, evaluada en el ordenador cuántico), **ansatz** (estado de referencia U_R|0⟩ más una forma variacional V(θ)) y **optimizador clásico** que elige los siguientes parámetros; se repite hasta el criterio de parada, con un punto inicial opcional de una solución previa. El **teorema variacional** sostiene todo: la energía esperada de cualquier estado normalizado es una media ponderada de los autovalores y por tanto **≥ λ₀**, así que minimizar ⟨H⟩ sobre estados parametrizados aproxima el fundamental, con igualdad solo si el ansatz contiene a |φ₀⟩. Se generaliza a otros observables y a maximizar si hay cota superior. La página llama a estos algoritmos «candidatos ideales» a la ventaja cuántica, sin respaldarlo. Sin código. Notas en `cuantica/curso-ibm-vad/leccion-1-variational-algorithms.md`.

## Lección 2 — qué dice (paráfrasis)

El **estado de referencia** |ρ⟩ = U_R|0⟩ es el punto de partida fijo (U_R no parametrizado); la página dice que probablemente converge más rápido si se parte de una conjetura o de un dato de una solución óptima, pero no lo mide. Cuatro tipos: **por defecto** (|0⟩^{⊗n}, U_R = I), **clásico** (|001⟩ con una X en el qubit 0), **cuántico** ((|100⟩ + |111⟩)/√2 con H, CNOT y X) y **específico de la aplicación** (el `zz_feature_map` con datos ligados en un clasificador); también una plantilla `TwoLocal` con parámetros ligados. Sin comparaciones numéricas, versiones ni preguntas. Notas en `cuantica/curso-ibm-vad/leccion-2-reference-states.md`.

## Lección 3 — qué dice (paráfrasis)

Ansatz U_A(θ) := U_V(θ) U_R (referencia fija más forma variacional parametrizada). Explorar todo el espacio exigiría D = 2^{2n} parámetros, de ahí la «maldición de la dimensionalidad» y la necesidad de restringir el ansatz con un compromiso entre **velocidad, precisión y ruido**. Ansätze heurísticos: los **N-locales** (`NLocal`, `TwoLocal`, rotaciones y entrelazamiento alternados) y `efficient_su2`; específicos: **QAOA** para max-cut (`QAOAAnsatz`) y un VQC (`zz_feature_map` más `TwoLocal`). **La página afirma que la partición máxima del ejemplo es el nodo 0 frente al resto; no lo es (ver abajo).** Sin versiones ni preguntas. Notas en `cuantica/curso-ibm-vad/leccion-3-ansaetze-and-variational-forms.md`.

## Lección 4 — qué dice (paráfrasis)

La función de coste traduce el problema a optimización y se evalúa con las primitivas **Sampler** (probabilidades de cadenas, eficiente con distribuciones dispersas) y **Estimator** (⟨H⟩ = Σ w_k ⟨P_k⟩ con circuitos auxiliares por Pauli; eficiente solo con poly(n) términos). Ejemplos: |+⟩ con H = 2X − Z, coste de VQE con TwoLocal y XX − 3YY, y max-cut con `QAOAAnsatz`. Cierra con la estrategia de medición: **supresión de errores** (`optimization_level`) y **mitigación** (`resilience_level`: T-REx y ZNE, con sobrecoste de muestreo). Versiones de la página: Qiskit 1.1.0 y runtime 0.23.0. Notas en `cuantica/curso-ibm-vad/leccion-4-cost-functions.md`.

## Lección 5 — qué dice (paráfrasis)

El optimizador usa el coste para elegir parámetros hasta converger. **Locales** (rápidos, dependen del punto inicial, vulnerables a mínimos locales: SLSQP) frente a **globales** (menos dependientes de la inicialización, mucho más lentos); **bootstrapping** (punto inicial de una optimización previa, global grueso y refinado local); **con gradiente** (BFGS, θ ← θ − η∇C) frente a **sin gradiente** (COBYLA, más robusto con ruido). **Barren plateaus:** la probabilidad de gradiente no nulo cae exponencialmente con los qubits; recomienda bootstrapping, EfficientSU2, mitigación y COBYLA. Ejemplos con XX − 3YY, los tres alcanzan −4. Notas en `cuantica/curso-ibm-vad/leccion-5-optimization-loops.md`.

## Lección 6 — qué dice (paráfrasis)

Cuatro instancias: **VQE** (plantilla; ejemplo con 2II − 2XX + 3YY − 3ZZ), **SSVQE** (k estados de referencia ortogonales, coste ponderado con w₀ > w₁ > …, ortogonalidad conservada por la unitaria), **VQD** (excitados por penalización β|⟨ψ|ψ_j⟩|² con β > λ₁ − λ₀) y **QSR** (el coste como serie de Fourier; T = Π(2S_i+1) muestras; sobre y submuestreo; una sola llamada al ordenador cuántico). Notas en `cuantica/curso-ibm-vad/leccion-6-instances-and-extensions.md`.

## Lección 7 — qué dice (paráfrasis)

VQE a mano (con referencia, punto inicial y optimizador distintos), VQD sobre dos observables (efecto de las betas, hardware con excitado por debajo del fundamental), H₂ de 2 qubits (VQE y VQD, y por qué un fundamental impreciso contamina los excitados) y max-cut con QAOA. Cierra enviando al examen. Notas en `cuantica/curso-ibm-vad/leccion-7-examples-and-applications.md`.

## Verificación por simulación

`cuantica/elementos/31_ejemplos_y_aplicaciones.py` (lección 7): **cuatro errores de la página**. (1) Con la referencia H + CX «todos los parámetros a 0» da energía +2, no −6, porque la capa de CX no tiene parámetros. (2) Lo que llama «eigenvalues» del VQD son valores del coste con penalización; con 4 092 disparos en el solapamiento las energías reales del 3.º y 4.º estado son 5,07 y 5,28 (no 5 y 7); con solapamiento exacto sí salen −7, 3,001, 5,038 y 6,971. (3) En H₂, el primer excitado exacto es −1,2446, y el −1,0323 que muestra la página (simulador) está 0,21 por encima. (4) En max-cut escribe el hamiltoniano con coeficientes 1 y suma el desplazamiento −2,5, con lo que «Max-Cut Objective» = −5,09 no es un corte (debería ser −4 con coeficientes 0,5); la partición sí sale bien (los bitstrings de corte 4 suman 0,863 de probabilidad). Reproducido: 127 evaluaciones con referencia H + CX y 117 con BFGS; betas = 1 repite el fundamental. **No reproducido:** que un fundamental impreciso deje el excitado cerca del fundamental (aparece por encima del exacto).

`cuantica/elementos/30_vqe_ssvqe_vqd_qsr.py` (lección 6): VQE da −5,999999986 con 92 evaluaciones (la página 136); SSVQE propio (pesos 4, 2, 1) obtiene −6, 4, 4; **el VQD de la página da 4,02 y 5,61, pero 5,61 no es un autovalor** (los exactos son −6, 4, 4, 6; yo obtengo −6, 4, 4 con 200 evaluaciones tope); β < λ₁ − λ₀ falla (β = 1 repite el fundamental, β = 5 no llega al 4 en el tercero), β ≥ 10,5 funciona; el coste es un polinomio trigonométrico de grado 1 por parámetro (ajuste exacto en malla de 3⁴ puntos, error 4e-15), con ruido el sobremuestreo mejora (0,13 con 2× y 0,035 con 10×) y con T = nº de incógnitas y puntos al azar es inestable. No hardware.

`cuantica/elementos/29_bucles_de_optimizacion.py` (lección 5): los ejemplos de SLSQP (−3,9999999965, 112 evaluaciones) y BFGS (144) **se reproducen al dígito**; COBYLA da 114 evaluaciones frente a 137. **No se ve ningún mínimo local**: 60 inicios al azar de los tres optimizadores llegan a −4 el 100 % de las veces, así que la advertencia sobre mínimos locales no se ilustra en este problema de 2 qubits. El global (`differential_evolution`) cuesta ≈21 000 evaluaciones frente a ≈100 del local. La varianza del gradiente cae con el número de qubits (más rápido con coste global que local), consistente con las mesetas; **«COBYLA menos afectado» no se respalda en el caso exacto** (en una meseta de 8 qubits BFGS bajó a ≈−0,9 y COBYLA a ≈−0,47); no se probó con ruido ni disparos finitos.

`cuantica/elementos/28_funciones_de_coste.py` (lección 4): **sin errores de la página**. Estimator y Sampler concuerdan (2 frente a 2 ± 1/√N; error medio 0,0075 con 10⁴ disparos), los circuitos V_k diagonalizan X, Y y Z, Σ p λ = ⟨P⟩, y la descomposición en Paulis tiene 4ⁿ términos para una matriz al azar frente a 2n − 1 en una cadena de Ising. El mínimo de XX − 3YY es −4 y COBYLA lo alcanza. El mapeo de max-cut cuadra con coeficientes 0,5 y desplazamiento −2,5 (corte 4); **no pude confirmar los coeficientes del código de la página**. No se reprodujeron T-REx ni ZNE ni nada en hardware.

`cuantica/elementos/27_ansatz_y_formas_variacionales.py` (lección 3): **un error de la página** — el grafo del ejemplo de max-cut tiene corte máximo 4 con la partición {0, 2} frente a {1, 3}, y la partición {0} frente al resto que la página llama «clara» corta solo 3; el hamiltoniano sí codifica el corte 4 (mín ⟨H⟩ = −3 = 5 − 2·4). **`NLocal`, `TwoLocal` y `BlueprintCircuit` están en desuso desde Qiskit 2.1** (se eliminarán en Qiskit 3.0) y la página los usa sin avisar. Conteos de parámetros comprobados (`TwoLocal` 30, `efficient_su2` 8, VQC 12); 2^{2n} ≈ parámetros de SU(2ⁿ) (4ⁿ − 1), no de los estados puros (2^{n+1} − 2); un ansatz que no contiene al fundamental no lo alcanza con más capas (solo RY: brecha 0,24 con cualquier número de capas; con RY y RZ la brecha baja de 8,5e-2 a 2,4e-14 al pasar de 0 a 1 repetición); QAOA con `reps=2` llega a un cociente de 0,862 con 200 iteraciones.

`cuantica/elementos/26_estados_de_referencia.py` (lección 2): los estados de los ejemplos y las plantillas coinciden exactamente con los del curso; **sobre «converge más rápido»**, partir de la base de menor energía (|10⟩) usó 108 evaluaciones de COBYLA frente a 137 desde la de mayor energía (|00⟩), y las cuatro referencias alcanzaron el fundamental en el 100 % de 20 inicios: señal débil, un problema de 2 qubits. Los avisos de deprecación de `TwoLocal` se suprimieron sin mirarlos.

`cuantica/elementos/25_teorema_variacional.py` (lección 1, hamiltoniano de 2 qubits con 5 términos de Pauli): la descomposición E = Σ pₖ λₖ y la cota λ_min ≤ E ≤ λ_max en 2000 estados; con 100 000 estados nunca baja del fundamental; un ansatz producto sin CX se queda a 0,251 del fundamental, y los de RY, CX, RY con 4 y con 8 parámetros lo alcanzan (brechas ≤ 2e-10); **un punto inicial cercano al óptimo no redujo las evaluaciones de COBYLA** (141 frente a 136), así que lo que dice la página («podría ayudar») no se reproduce en este caso. No se verificó nada con primitivas de IBM ni ventaja.

## Qué NO cubre lo leído

Examen; cómo escoger referencia, ansatz, coste y optimizador; mitigación de errores; evidencia de ventaja.

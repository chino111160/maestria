---
tipo: concepto
modulo: [M3]
tags: [cuantica, computacion-cuantica, algebra-lineal, qubit, fundamentos]
fecha_creacion: 2026-11-11
fecha_actualizacion: 2026-12-03
fuentes: 10
estado: activo
---

# Mecánica cuántica básica (lo mínimo para computación cuántica)

Página de fundamentos para el proyecto personal [[entidades/proyecto-cuantica|`cuantica/`]]. Escrita al abrir el proyecto con conocimiento general de referencia; el 2026-11-11 se contrastó con los cursos de IBM ([[entidades/curso-ibm-basics-of-quantum-information|Basics]], [[entidades/curso-ibm-foundations-quantum-error-correction|corrección de errores]]) y con las fuentes de [[entidades/fuentes-nisq-ruido-y-matrices-de-densidad]]; el repaso final de esta página está en «Repaso final» al final. Las lecturas son en su mayoría parciales o de segunda mano (subagentes). Nielsen & Chuang no está en el vault. La idea central: la computación cuántica es **álgebra lineal sobre números complejos** más una regla probabilística de medición — por eso el puente natural es con M3 (ver `lenear algebra.pdf` y Strang en [[modulos/m3-matematicas-avanzadas]]).

## 1. Los postulados, en lenguaje de ingeniería

| Postulado | Qué dice | Análogo en ingeniería |
|---|---|---|
| **Estado** | Un sistema aislado se describe por un vector unitario en un espacio de Hilbert (espacio vectorial complejo con producto interno). | El vector de estado `x` de [[conceptos/espacio-de-estados]], pero complejo y de norma 1. |
| **Evolución** | El estado cambia por una transformación **unitaria** `U` (`U†U = I`), reversible. | Sistema lineal sin pérdidas; `U` conserva la norma como una rotación. |
| **Medición** | Medir una observable da un resultado aleatorio; la probabilidad es `\|amplitud\|²` y el estado **colapsa** al resultado. | Una salida ruidosa, pero la medición destruye la información no medida. |
| **Composición** | Sistemas compuestos viven en el **producto tensorial** de sus espacios. | La dimensión crece como `2ⁿ`, no `2·n`. |

## 2. El qubit

Un bit clásico es 0 o 1. Un **qubit** es un vector unitario en `ℂ²`:

```
|ψ⟩ = α|0⟩ + β|1⟩,     |α|² + |β|² = 1,     α, β ∈ ℂ
```

- `|0⟩ = [1, 0]ᵀ` y `|1⟩ = [0, 1]ᵀ` son la base computacional. `α` y `β` son **amplitudes** (complejas), no probabilidades.
- **Superposición**: no es "0 y 1 a la vez" en sentido práctico, sino una combinación lineal con amplitudes definidas. Al medir en la base computacional: `P(0) = |α|²`, `P(1) = |β|²`.
- **Fase**: las amplitudes son complejas, así que `α` y `β` llevan fase. La **fase global** es inobservable; la **fase relativa** sí importa y es la que produce la interferencia.
- **Esfera de Bloch**: `|ψ⟩ = cos(θ/2)|0⟩ + e^{iφ} sin(θ/2)|1⟩`. Cada estado puro de un qubit es un punto de la esfera (θ polar, φ azimutal). Las puertas de un qubit son rotaciones de la esfera (esto último es matemática estándar, no lo leí en una fuente). La parametrización y la bola de Bloch están respaldadas por el curso *General formulation* de IBM.

## 3. Notación de Dirac (bra-ket)

- `|ψ⟩` (ket) = vector columna. `⟨ψ|` (bra) = su transpuesta conjugada (`ψ†`).
- `⟨φ|ψ⟩` = producto interno; `|⟨φ|ψ⟩|²` = probabilidad de hallar `|ψ⟩` en `|φ⟩`.
- `|φ⟩⟨ψ|` = producto externo (matriz). Un proyector sobre `|ψ⟩` es `|ψ⟩⟨ψ|`.
- Base de Hadamard: `|+⟩ = (|0⟩+|1⟩)/√2`, `|−⟩ = (|0⟩−|1⟩)/√2`. Misma probabilidad 50/50 al medir en Z, pero **distinguibles** por su fase relativa.

## 4. Puertas de un qubit (matrices unitarias 2×2)

| Puerta | Matriz | Efecto |
|---|---|---|
| **X** (NOT) | `[[0,1],[1,0]]` | `\|0⟩↔\|1⟩`; rotación π sobre X |
| **Z** | `[[1,0],[0,−1]]` | invierte el signo de `\|1⟩` (cambia fase) |
| **Y** | `[[0,−i],[i,0]]` | rotación π sobre Y |
| **H** (Hadamard) | `(1/√2)[[1,1],[1,−1]]` | `\|0⟩→\|+⟩`, `\|1⟩→\|−⟩`; crea superposición |
| **S**, **T** | `diag(1,i)`, `diag(1,e^{iπ/4})` | fases de π/2 y π/4 |
| **Rx, Ry, Rz(θ)** | `exp(−iθσ/2)` | rotación arbitraria; base de los circuitos **parametrizados** |

Las puertas de Pauli (`X, Y, Z`) y la identidad forman una base de las matrices 2×2. Además de unitarias, las Pauli son **hermíticas** (`A = A†`): las observables son matrices hermíticas y sus autovalores reales (±1 en las Pauli) son los resultados posibles de la medición.

## 5. Varios qubits y entrelazamiento

- Dos qubits viven en `ℂ⁴` (`|00⟩, |01⟩, |10⟩, |11⟩`); `n` qubits en `ℂ^{2ⁿ}`. Este crecimiento exponencial es a la vez el atractivo y la razón por la que simularlos clásicamente es costoso (30 qubits en doble precisión son 2³⁰ × 16 B ≈ 17 GB, calculado).
- **Estado producto**: `|ψ⟩⊗|φ⟩`, se puede factorizar. **Entrelazado**: no se puede.
- **CNOT** (puerta de 2 qubits): invierte el objetivo si el control es `|1⟩`. Con H + CNOT se obtiene un **estado de Bell**:

```
|0⟩|0⟩ --H(q0)--> (|00⟩+|10⟩)/√2 --CNOT(q0→q1)--> (|00⟩+|11⟩)/√2 = |Φ⁺⟩
```

Medir un qubit del par fija el resultado del otro (correlación perfecta), sin que eso permita comunicar información más rápido que la luz. Es el recurso de la teleportación cuántica y de la codificación superdensa (ambas en la Lección 4 del curso de IBM); que lo usen «la mayoría de algoritmos» es una generalización mía sin fuente. El curso ilustra la correlación perfecta con GHZ, no con el par de Bell, y la no-señalización sale de la Lección 2.
- Un conjunto universal habitual: `{H, T, CNOT}`, en sentido **aproximado**: toda unitaria se aproxima con error ε con una secuencia de longitud O(log^c(1/ε)), c ≈ 3,97 (Boykin et al. 1999; Dawson y Nielsen 2005; comprobado en el script 13). Los Clifford ({H, S, CNOT}) no bastan: generan un grupo finito (24 elementos de un qubit).

## 6. Medición, ruido y decoherencia

- La medición proyecta el estado; que sea **irreversible** lo infiero yo (el curso no lo dice). Por eso se repite el circuito miles de veces (**shots**) para estimar probabilidades. El error estadístico escala como `1/√shots` (estadística estándar; lo comprobé con una binomial: desviación 0,0504 con 100 disparos y 0,0050 con 10 000 para p = 0,5, frente a 0,05 y 0,005 teóricos).
- **Teorema de no-clonación**: no existe una unitaria que copie un estado cuántico arbitrario (el curso de IBM lo demuestra por linealidad solo para clonación *perfecta* con un auxiliar en estado fijo; la clonación aproximada queda abierta, y los estados de la base estándar sí se copian con CNOT). Distinto de lo clásico, donde copiar un bit es trivial.
- **Decoherencia**: la interacción con el entorno degrada la superposición y la fase. Se caracteriza con tiempos `T1` (relajación de energía: la población del excitado decae como e^(−t/T1)) y `T2` (pérdida de coherencia, con `1/T2 = 1/(2T1) + 1/Tφ`, donde `Tφ` es el desfase puro; siempre `T2 ≤ 2T1`; Krantz et al. 2019). Hoy los dispositivos son **NISQ** (*Noisy Intermediate-Scale Quantum*): unos 50 a unos pocos cientos de qubits ruidosos (Preskill 2018), sin corrección de errores completa.
- Estados mixtos: cuando hay ruido o ignorancia se usa la **matriz de densidad** `ρ` (semidefinida positiva, hermítica, traza 1; ver [[entidades/fuentes-nisq-ruido-y-matrices-de-densidad]]) en vez de un ket. Algunos simuladores con ruido trabajan con `ρ` (afirmación general mía).

## 7. Qué resultados "se ganan" y cuáles no

- Hay ventajas probadas o fuertemente sospechadas en: factorización (Shor), búsqueda no estructurada (Grover, ganancia cuadrática `√N`), simulación de sistemas cuánticos, ciertos problemas de álgebra lineal. **Shor y la estimación de fase** están respaldados desde el 2026-11-11 por la Lección 3 del curso de IBM *Fundamentals of quantum algorithms* (reducción a búsqueda de orden, QPE, fracciones continuas, coste O(n³); comprobado en el script 19) y el modelo de consultas por la Lección 1 (script 17); **Grover** (ganancia cuadrática √N, óptimo asintóticamente en el modelo de consultas, pero con advertencia del curso de que difícilmente será práctico pronto) lo respalda la Lección 4 (script 20); **el álgebra lineal cuántica** sigue sin fuente leída. Los scripts del proyecto comprueban que los algoritmos funcionan, no que haya ventaja práctica. Preskill 2018 sí nombra la simulación de sistemas cuánticos de muchos cuerpos como el objetivo más natural de ventaja.
- **No** es un acelerador general. Preskill 2018 deja abierto si QAOA y VQE superan a los métodos clásicos («nadie lo sabe»); que control, procesamiento de señales o aprendizaje automático no tengan ventaja demostrada es una generalización mía coherente con eso. En el estado NISQ actual, esto es sobre todo investigación y aprendizaje.

## Conexiones con la maestría

- **M3 (álgebra lineal, optimización):** todo lo anterior es álgebra lineal compleja; la teoría de autovalores y [[conceptos/fundamentos-de-optimizacion|optimización]] reaparecen en VQE y QAOA.
- **M7 / [[conceptos/espacio-de-estados]]:** evolución unitaria = sistema lineal conservativo. Los observables hermíticos recuerdan a la salida `y = Cx`, pero con medición probabilística y colapso. Hay un puente de control: el **control cuántico** (pulsos que llevan un qubit a un estado deseado) es un problema de control óptimo.
- **M4 (ciencia de datos):** el **aprendizaje automático cuántico** usa circuitos parametrizados entrenados por gradiente; es el terreno de PennyLane.
- **Tesis / SynchroCity:** la optimización del control semafórico se puede escribir como problema combinatorio (QUBO / Ising) y atacarlo con QAOA o annealing cuántico — hipótesis de exploración, sin ventaja demostrada hoy. Ver [[conceptos/programacion-entera-y-modelado-logico]] y [[conceptos/algoritmos-metaheuristicos-optimizacion]] como baselines clásicos.

## Próximos pasos del proyecto

1. ~~Página de programación cuántica~~ → hecha: [[conceptos/programacion-cuantica-circuitos]].
2. Fijar el objetivo del proyecto con el usuario (ver "Pendiente de definir" en [[entidades/proyecto-cuantica]]).
3. ~~Elegir una primera fuente~~ → hecha: los dos cursos de IBM (8 lecciones) y las fuentes de la ficha [[entidades/fuentes-nisq-ruido-y-matrices-de-densidad]]. Pendiente: leer completo lo que se leyó en parte (ver «Repaso final») y las páginas sin leer del curso *General formulation* (mediciones, purificaciones, fidelidad).

## Fuentes y verificación

> Los bloques que siguen son un **registro cronológico**: algunos listan como «sin respaldo» puntos que una fuente posterior cubrió. El estado vigente está en «Estado consolidado» y «Repaso final», al final.

Fuente: [[entidades/curso-ibm-basics-of-quantum-information]], Lección 1 «Single systems» (leída 2026-11-11 por un subagente que devolvió un resumen; no vi las páginas yo mismo).

**Respaldado por la fuente:** qubit como vector unitario complejo; superposición como combinación lineal; notación bra-ket; regla de Born |⟨a|ψ⟩|²; unitariedad como conservación de la norma; matrices de X, Y, Z, H, S, T y la fase P_θ; |+⟩ y |−⟩ se distinguen con H; estado posterior a la medición = vector de la base hasta una fase global.

**Matiz que corrige mi redacción:** el curso presenta la medición clásica como actualización de conocimiento y no usa la expresión «0 y 1 a la vez». Mi texto ya evitaba esa fórmula; lo mantengo.

**Sin respaldo todavía (viene de mi conocimiento general; ver abajo lo que añadió la Lección 2 para la sección 5):** esfera de Bloch y su parametrización, hermiticidad de las Pauli (cierta matemáticamente, el curso no la menciona), irreversibilidad de la medición, no-clonación, la sección 6 entera (ruido y decoherencia), decoherencia/T1/T2, NISQ, matriz de densidad, y la tabla de ventajas de la sección 7. Pendientes de las lecciones 2 a 4 u otra fuente. El orden de bits de Qiskit lo observé en mis propios scripts (`cuantica/elementos/02_bell_entrelazamiento.py`); la Lección 2 lo confirma (ver abajo).

### Lección 2 «Multiple systems» (leída 2026-11-11)

Leída por un subagente; la página «Quantum information» llegó **truncada** (el último ~17 %, con SWAP, controladas, Fredkin y Toffoli, solo se conoce por un resumen de segunda mano y no se usa aquí).

**Respaldado:** el espacio de estados de un sistema compuesto está indexado por el producto cartesiano de los estados clásicos (2ⁿ para n qubits; el curso no escribe «ℂ^(2ⁿ)»); estado producto = producto tensorial de vectores unitarios; **estado entrelazado = el que no es producto**, con el argumento del coeficiente cero de |01⟩ aplicado a (|00⟩+|11⟩)/√2, y vale también para (3/5)|00⟩+(4/5)|11⟩; los cuatro estados de Bell (Φ±, Ψ±) son entrelazados y forman una base; también GHZ y W. CNOT: invierte el objetivo si el control vale 1 (matriz 4×4 dada). Medición parcial: probabilidad = suma de |amplitudes|² del resultado, y el estado posterior es |a⟩⊗(parte normalizada): colapsa **solo lo necesario**. La probabilidad marginal no puede depender de que se mida el otro sistema, porque permitiría señalizar más rápido que la luz. Orden de Qiskit: los qubits se numeran desde 0 **de derecha a izquierda**; `measure([0])` mide el qubit de más a la derecha. `CX` con `|+⟩⊗|0⟩` da Φ⁺.

**Matices que mi texto debe respetar:**
- «Producto tensorial» describe solo los estados producto; un estado entrelazado vive en el espacio tensorial pero no es un tensor de estados locales.
- Para vectores de estado **puros**, el curso equipara entrelazamiento con no ser producto; para estados mixtos dice que es más complicado (matrices de densidad, otro curso).
- No existe una «marginal» como vector de estado; la reducción requiere matrices de densidad. El curso **no define la traza parcial**: la entropía de entrelazamiento que calculé en `02_bell_entrelazamiento.py` no tiene respaldo en estas lecciones.
- La correlación perfecta de un par de Bell no se ilustra con el par mismo; el curso lo muestra con GHZ.
- Solo se trata medición en la base estándar.

**Sin respaldo en las cuatro páginas:** H seguida de CNOT con estos rótulos (el curso aplica CX a |+⟩⊗|0⟩, que es equivalente), y que {H, T, CNOT} sea un conjunto universal (el curso no menciona universalidad ni la puerta T en esta lección). La frase de la sección 5 sobre el conjunto universal sigue viniendo de mi conocimiento general.

### Lección 3 «Quantum circuits» (leída 2026-11-11)

Las cuatro páginas se leyeron completas (sin truncamiento); ninguna tiene código de Qiskit.

**Respaldado:** modelo de circuito (izquierda a derecha, medición con cable clásico doble); **convención de Qiskit completa**: el qubit de arriba es el 0 y va en la posición más a la derecha de la cadena (el curso no usa la palabra «little-endian» y la llama «una inversión de una convención más común»); fase global = mismo estado, imposible de distinguir por ninguna operación, mientras |+⟩ y |−⟩ (fase relativa) se distinguen con H; **no-clonación** (prueba por linealidad, ver arriba); estados no ortogonales no se distinguen con certeza, los ortogonales sí; proyecciones y mediciones proyectivas (Π = Π† y Π² = Π, probabilidad ‖Π_kψ‖², estado posterior Π_kψ/‖Π_kψ‖); las proyecciones son hermíticas.

**Matices:**
- La fase relativa se ilustra solo con |+⟩ frente a |−⟩, no se enuncia como teorema general. «Observable» no es palabra del curso en este sentido.
- «Medición irreversible» no aparece; que la actualización Π_kψ/‖Π_kψ‖ no sea invertible es inferencia mía.
- Solo se tratan mediciones proyectivas; las generales (POVM) quedan fuera. *(Actualizado 2026-11-11: las cubre la lección «General measurements» del curso *General formulation*; ver [[entidades/fuentes-nisq-ruido-y-matrices-de-densidad]], adenda 8.)*

**Sin respaldo en las lecciones 1 a 3:** esfera de Bloch y su parametrización; que las **matrices de Pauli** sean hermíticas y que las observables lo sean (el curso solo dice que las proyecciones son hermíticas); **universalidad de {H, T, CNOT}** (el curso usa H, S, T y CNOT, pero no menciona universalidad, Clifford+T ni Solovay–Kitaev); decoherencia, T1/T2, NISQ, matriz de densidad. La sección 6 y la tabla de la sección 7 siguen siendo de mi conocimiento general.

### Lección 4 «Entanglement in action» (leída 2026-11-11)

Cinco páginas completas (más la del examen). Los diagramas no los vio el subagente.

**Respaldado:** protocolo de **teleportación** (e-bit Φ⁺, CNOT y H de Alice, dos bits clásicos, correcciones X^a y Z^b de Bob con a controlando X y b controlando Z; cada resultado tiene probabilidad 1/4 y B queda siempre en α|0⟩+β|1⟩; recursos: un e-bit y dos bits clásicos; Q queda en |b⟩, no se clona y el e-bit se «quema»); **codificación superdensa** (Z si d, X si c; Bob usa CNOT y H); **juego CHSH** (óptimo clásico 3/4; estrategia cuántica 0,854 = cos²(π/8); el curso nombra la cota de Tsirelson sin demostrarla); el circuito de teleportación de mi script `03_algoritmos_pequenos.py` es compatible: con q0 = Q, q1 = A, q2 = B, mis CX(q1→q2) y CZ(q0→q2) son las correcciones del curso, que el curso hace con control clásico (`if_test`) y yo con medición diferida (equivalencia que el curso no discute).

**Matices:**
- «Fidelidad 0,5 sin corrección» es un **promedio sobre los cuatro resultados** (el curso no habla de fidelidad); para una entrada concreta, algún resultado puede salir bien sin corregir. Mi script traza sobre q0 y q1 y por eso obtiene ese promedio.
- «Destruido»: el curso dice que Q «cambia» a |b⟩ por la medición, y que no se clona; no usa la palabra.
- **No-señalización:** la Lección 4 no la enuncia. Sí la respalda la Lección 2 (las marginales no pueden depender de medir el otro sistema). El juego CHSH prohíbe la comunicación por regla del juego (velocidad de la luz), no como teorema.
- Las correlaciones ZZ = +1, XX = +1, YY = −1 de Φ⁺ **no aparecen** en el curso; son ciertas (comprobadas con mi `02_bell_entrelazamiento.py`: ZZ=+1, XX=+1, YY=−1).

### Corrección de errores, Lección 1 (leída 2026-11-11)

Fuente: [[entidades/curso-ibm-foundations-quantum-error-correction]], Lección 1 «Correcting quantum errors» (cuatro páginas completas, sin código de Qiskit, circuitos como imágenes no vistas).

**Respaldado:** la fragilidad de la información cuántica y la necesidad de corregir errores para computadores grandes; **discretización de errores** (corregir X, Z e Y basta para cualquier error de un qubit; un canal general tiene operadores de Kraus combinación de I, X, Y, Z); código de repetición y de Shor con síndromes que no colapsan el estado; la cifra ≈ 0,0323 del punto de equilibrio de Shor la **comprobé numéricamente** (1 − (1−p)⁹ − 9p(1−p)⁸ = p en p ≈ 0,0323).

**Parcial:** matrices de densidad y canales de Kraus se usan, pero el curso no define la matriz de densidad ni enuncia hermiticidad ni traza 1; las matrices X y Z mostradas son visiblemente hermíticas, pero no dice «hermítica».

**Sigue sin respaldo en este curso (lección 1):** T1 y T2, el término NISQ y el rango «decenas a cientos de qubits», que la mitigación de errores (ZNE, corrección de lectura) sea distinta de la corrección de errores, y la parametrización de la esfera de Bloch. Lo de mi sección 6 sobre decoherencia y NISQ sigue siendo conocimiento general; las lecciones 2 a 4 de este curso no lo cubrirán probablemente (tratan estabilizadores, códigos y tolerancia a fallos).

### Corrección de errores, Lección 2 «The stabilizer formalism» (leída 2026-11-11)

Fuente: [[entidades/curso-ibm-foundations-quantum-error-correction]] (cuatro páginas completas, sin código de Qiskit).

**Ahora respaldado:** las cuatro matrices I, X, Y, Z son **unitarias y hermíticas** (y anticonmutan entre sí); las observables son matrices hermíticas y una observable de Pauli da resultados ±1 (rango 2^(n−1) por autoespacio), con medición no destructiva mediante un qubit de control; para un error de Pauli sobre un estado del código, los autovalores de los estabilizadores son ±1 deterministas por conmutación o anticonmutación; los ocho generadores del código de Shor (seis ZZ, dos X) son los que usa mi script 08; n = 9 y r = 8 dan k = 1 (el curso no escribe d = 3 para Shor, que comprobé por fuerza bruta: `[[9,1,3]]`). Los **Clifford** (H, S, CNOT) **no son universales** y T no es Clifford; se enuncia Gottesman–Knill.

**Matiz:** los elementos del grupo con fase ±i no son hermíticos; el curso no usa la palabra «degenerado» (mi lenguaje para errores con igual síndrome y efecto equivalente, que el curso formula como «el producto es proporcional a un elemento del estabilizador»).

**Sigue sin respaldo:** universalidad de {H, T, CNOT} (el curso solo dice que los Clifford no lo son y que T no es Clifford), esfera de Bloch, T1/T2, NISQ, mitigación de errores y la traza parcial.

### Corrección de errores, Lección 3 «Quantum code constructions» (leída 2026-11-11)

Fuente: [[entidades/curso-ibm-foundations-quantum-error-correction]] (cuatro páginas completas, sin código de Qiskit). Esta lección **no cubre** ninguno de los puntos aún sin respaldo de esta página (Bloch, T1/T2, NISQ, mitigación, universalidad, traza parcial); sirve a la sección 7 solo de contexto.

**Respaldado:** Shor y Steane son códigos CSS (generadores solo-X y solo-Z), corregidos por separado en X y Z; el toroidal `[[2L², 2, L]]` con generadores de peso 4; el código de 5 qubits y el resto aparecen como ejemplos, pero el curso **no dice** que el de 5 qubits no sea CSS (lo comprobé por fuerza bruta: no lo es).

**Matiz:** la fórmula «corrige errores de peso hasta (d−1)/2» la enuncia la Lección 2 (no la 3). Que un error Y se trate como X y Z no se escribe explícitamente (Y = iXZ), pero es coherente con la discretización de la Lección 1.

### Corrección de errores, Lección 4 «Fault-tolerant quantum computing» (leída 2026-11-11)

Fuente: [[entidades/curso-ibm-foundations-quantum-error-correction]] (cuatro páginas y examen completos; los diagramas no se vieron; sin código de Qiskit).

**Respaldado y comprobado (script 10):** un CNOT propaga X del control al objetivo y Z del objetivo al control; las puertas H y CNOT transversales del código de Steane son lógicas, S lógica = S† transversal, y T^⊗7 no es una T lógica; la T se implementa por teleportación de puerta con un estado mágico T|+>; el **teorema de Eastin–Knill** (transversales no universales, para d ≥ 2) y el **teorema del umbral** (por debajo de un umbral fijo, tamaño O(N log^c N); error lógico ≤ C p²) los enuncia el curso sin demostrar. El umbral de superficie se estima en torno al 0,1 % a 1 %.

**Matiz importante para mi sección 7:** el curso dice que, por debajo del umbral, la computación a gran escala es posible en teoría, y que «no ocurrirá de la noche a la mañana». No habla de NISQ.

**Sigue sin respaldo en ninguna de las 8 lecciones leídas de los dos cursos de IBM:** la universalidad de {H, T, CNOT} (Solovay–Kitaev, aproximación arbitraria) —lo más cercano es que los Clifford + T generan lo universal por teleportación de T, pero no lo dicen—, la esfera de Bloch, T1/T2, el término NISQ y el rango de qubits, la mitigación de errores (ZNE, corrección de lectura) y la traza parcial. Hay que buscar otra fuente para esos puntos.

**Inconsistencia de versiones en el propio curso:** la Lección 1 muestra Qiskit 2.2.3 y las Lecciones 2 y 4 muestran 2.1.1 (las salidas se grabaron en momentos distintos).

### Estado consolidado (2026-11-11, tras buscar fuentes de NISQ, mitigación y matrices de densidad)

Los bloques anteriores son cronológicos y algunos listan como «sin respaldo» puntos que una fuente posterior cubrió. Fuente de lo nuevo: [[entidades/fuentes-nisq-ruido-y-matrices-de-densidad]] (tres fuentes, todas leídas solo en parte).

**Respaldado ahora:** la parametrización de la esfera de Bloch y la bola de Bloch (IBM, *General formulation*); la matriz de densidad (traza 1, semidefinida positiva) y la traza parcial con el reducido de un par de Bell = I/2 (IBM); NISQ como 50 a unos pocos cientos de qubits, sin corrección de errores, con ~1000 puertas de dos qubits como regla ingenua, y la ventaja de QAOA y VQE como pregunta abierta (Preskill 2018); la mitigación de errores como reducción de sesgo de valores esperados, distinta de la corrección, con el coste de varianza, la extrapolación a ruido cero y la corrección de lectura por inversión de matriz que no escala (Cai et al. 2023); hermiticidad de las Pauli, no-clonación, entrelazamiento, Bell, CNOT, Clifford no universales, estabilizadores y tolerancia a fallos (los dos cursos de IBM).

**Respaldado desde 2026-11-11 (segunda tanda):** T1 (decaimiento 1/e de la población excitada), T2 (1/T2 = 1/(2T1) + 1/Tφ), el límite T2 ≤ 2T1 y la caída gaussiana con ruido 1/f (Krantz et al. 2019, lectura parcial), y los Kraus del amortiguamiento de amplitud y de fase y la restricción de `thermal_relaxation_error` (doc de Qiskit Aer 0.18.2); comprobado en el script 12. La relación a = 1 − e^(−t/T1) es mi derivación, no está en ninguna fuente. Detalle en [[entidades/fuentes-nisq-ruido-y-matrices-de-densidad]], adenda 5.

**Respaldada desde 2026-11-11 (tercera tanda):** la universalidad **aproximada** de {H, T, CNOT} (Boykin et al. 1999) y la longitud O(log^c(1/ε)) de la aproximación, c ≈ 3,97 (Dawson y Nielsen 2005); ambas se leyeron en parte y se comprobó la tendencia con el script 13. Detalle en [[entidades/fuentes-nisq-ruido-y-matrices-de-densidad]], adenda 6.

**Respaldada desde 2026-11-11 (cuarta tanda):** la entropía de entrelazamiento E = S(ρ_A) = S(ρ_B) de un estado puro bipartito, con log d para el maximalmente entrelazado y 0 para separables (Plenio y Virmani 2007, lectura parcial; script 14). Solo vale así para puros: con una mezcla clásica S(ρ_A) = 1 bit aun siendo separable. Ver [[entidades/fuentes-nisq-ruido-y-matrices-de-densidad]], adenda 7.

**Sigue sin respaldo:** el amortiguamiento de amplitud y el bit-flip (el curso de canales de IBM no los trata). **Respaldado desde 2026-11-11** (IBM, *Quantum channels*, comprobado en el script 11): canal = mapa lineal que conserva la traza y es completamente positivo; Kraus con Σ A†A = I; Stinespring y Choi; canales de reset, dephasing y despolarizante con sus Kraus. La afirmación del paso 6 de que el ajuste exponencial es exacto y el lineal subestima con ruido despolarizante puro es consecuencia de mi modelo simulado, no de un artículo.

### Repaso final (2026-11-11)

Repaso línea por línea de las secciones 1 a 7 contra las fuentes. Cambios hechos en el cuerpo: la cita de Bloch, el tamaño del vector de estado (≈ 17 GB, calculado), el alcance de «teleportación y superdensa» (la generalización a «la mayoría de algoritmos» se marcó como mía), la universalidad aproximada de {H, T, CNOT}, la irreversibilidad de la medición (inferencia mía), la verificación de 1/√shots (binomial), la definición correcta de T1/T2 (T2 es pérdida de coherencia, no solo de fase), y la sección 7.

**Lo que sigue siendo conocimiento general mío, sin fuente leída:**
- Shor, Grover (ganancia √N) y el álgebra lineal cuántica como ventajas (sección 7); que control, señales o ML «no tienen ventaja» más allá de lo que dice Preskill de QAOA y VQE.
- Las puertas de un qubit como rotaciones de la esfera de Bloch; que la medición es irreversible; que los simuladores con ruido usan ρ.
- Las conexiones con M3, M4, M7 y la tesis (hipótesis de exploración); el control cuántico como problema de control óptimo.
- Derivaciones propias: el plegado CX → CX CX CX y el ajuste exponencial «exacto» (paso 6); a = 1 − e^(−t/T1).

**Lo que está respaldado solo por lecturas parciales o de segunda mano:** Preskill (≈ mitad literal), Cai et al. (≈ 27 %), Krantz (hasta III.3 literal), Boykin (sin apéndices), Dawson-Nielsen (hasta 5.1), Plenio-Virmani (≈ 41 %), el curso *General formulation* (16 de 17 páginas al final, las de canales por un extractor de modelo pequeño). La documentación de Qiskit sobre `entropy` no se pudo leer (404). Todas las lecturas las hicieron subagentes.

**Mediciones generales (añadido 2026-11-11, tras el repaso final).** Respaldado por el curso *General formulation* de IBM (lección «General measurements», comprobado en el script 15): una medición general es una POVM {P_a} (semidefinidas positivas, ΣP_a = I) con p(a) = Tr(P_a ρ); toda POVM se implementa con un auxiliar en |0⟩, una unitaria y una medición proyectiva del auxiliar (Naimark); el acierto óptimo al distinguir dos estados es 1/2 + (1/2)‖pρ₀ − (1−p)ρ₁‖₁; y la tomografía de un qubit se reconstruye con tres Paulis o con la medición tetraédrica, con un estimador que puede no ser semidefinido positivo. Lo que el cuerpo de esta página llama «medición» en la sección 1 es el caso proyectivo.

**Purificación y fidelidad (añadido 2026-11-11).** Respaldado por el curso *General formulation* de IBM (lección «Purifications and fidelity», comprobado en el script 16): todo estado ρ tiene una purificación |ψ⟩ = Σ √pₐ |φₐ⟩|a⟩ (basta un auxiliar de dimensión rango(ρ)), todas se relacionan por una unitaria sobre el auxiliar, y la fidelidad F(ρ,σ) = Tr√(√ρ σ √ρ) (sin cuadrado; otros autores usan el cuadrado) es el máximo solape entre purificaciones (Uhlmann). Es la medida de cercanía de estados que me faltaba para comparar un estado ideal con uno ruidoso; ya se usa informalmente (fidelidad con un objetivo) en los scripts 08, 10 y 11.

---
tipo: entidad
modulo: [M3]
tags: [cuantica, nisq, ruido, mitigacion-de-errores, matrices-de-densidad, fuentes-web]
fecha_creacion: 2026-11-11
fecha_actualizacion: 2026-11-11
fuentes: 3
estado: activo
---

# Fuentes sobre NISQ, mitigación de errores y matrices de densidad

Tres fuentes web buscadas el 2026-11-11 para respaldar los puntos que los dos cursos de IBM sobre información cuántica y corrección de errores dejaron sin fuente en [[conceptos/mecanica-cuantica-basica]] y en el paso 6 del proyecto [[entidades/proyecto-cuantica]]. Las leyeron subagentes (resúmenes parafraseados); **todas se leyeron solo en parte**, y la cobertura está anotada abajo.

## 1. Preskill (2018), «Quantum Computing in the NISQ era and beyond»

- John Preskill, *Quantum* 2, 79 (2018), DOI 10.22331/q-2018-08-06-79, arXiv:1801.00862 (v3, 31-jul-2018; basado en una charla del 5-dic-2017; licencia CC BY 4.0).
- **Cobertura:** del texto HTML se leyeron literalmente la introducción, las secciones 2 a 6.4 y el inicio de la 6.5 (≈ mitad). Las secciones 6.5 (resto) a 8 solo por un resumen de segunda mano. El PDF no se pudo leer.
- **Dice:** NISQ = *Noisy Intermediate-Scale Quantum*, término que el propio autor acuñó. «Escala intermedia» = **unos 50 a unos pocos cientos de qubits** en los próximos años. Son dispositivos con puertas ruidosas **sin protección de corrección de errores cuánticos**. El ruido limita el tamaño del circuito: una regla ingenua es no pasar de **~1000 puertas de dos qubits** (él mismo la llama ingenua); en 6.2 habla de profundidades «menores de 100, quizá mucho menos». Error por puerta de dos qubits **por encima de ≈ 0,1 %** y a menudo mucho peor; error de medición ≈ 1 % en superconductores. La tolerancia a fallos es «un sueño bastante lejano» y los efectos transformadores «pueden estar a décadas». **Sobre ventaja cuántica es cauto:** si QAOA o VQE en NISQ superan a los métodos clásicos es una pregunta abierta («nadie lo sabe»), y el dispositivo de ~100 qubits «no cambiará el mundo de inmediato». La simulación de sistemas cuánticos muchos-cuerpos se nombra como el objetivo más natural de ventaja.
- **Mitigación:** la palabra aparece (Sec. 6.4) en el sentido de diseñar circuitos resistentes al ruido, no como técnicas de extrapolación; **no se vio extrapolación a ruido cero ni corrección de lectura**.
- **No se vio:** T1/T2, esfera de Bloch, matrices de densidad (6.8, de segunda mano, menciona un «operador de densidad» como salida de programación semidefinida).

## 2. Cai et al. (2023), «Quantum error mitigation»

- Zhenyu Cai, Ryan Babbush, Simon C. Benjamin, Suguru Endo, William J. Huggins, Ying Li, Jarrod R. McClean, Thomas E. O'Brien. arXiv:2210.00921 (v1 3-oct-2022; v3 28-dic-2023); publicado en *Rev. Mod. Phys.* 95, 045005 (2023), DOI según la página de arXiv.
- **Cobertura:** versión HTML de ar5iv, ≈ 27 % leído literalmente (carácter 0 a ≈ 79 900 de 298 366): resumen, introducción, sección II (II.1 a II.4), III.1 (extrapolación a ruido cero), el inicio de III.2 y III.3 (mitigación de errores de medición) completa, y la apertura de III.4. **No se leyeron** III.4 (resto) a III.8, ni las secciones IV a VII ni el apéndice. El PDF no se pudo leer.
- **Definición:** la mitigación de errores cuánticos son esquemas algorítmicos que reducen el **sesgo** de un **valor esperado** mediante posprocesado de las salidas de un conjunto de circuitos, usando circuitos con el mismo nivel de ruido o mayor; **cada ejecución individual no es menos ruidosa**. La corrección de errores, en cambio, actúa en cada ejecución. La mitigación no tiene umbral de error (deja de ser práctica pasado un tamaño máximo de circuito) y necesita muchos menos componentes y qubits.
- **Coste:** el sesgo se paga con varianza. El **sobrecoste de muestreo** es el factor de disparos extra; para posselección ideal es e^λ (λ = tasa de fallos del circuito: ≈ 150 con λ = 5 y ≈ 10⁴ con λ = 9, estimaciones y no cotas). Para ruido de Pauli, el valor esperado decae exponencialmente con λ y el sobrecoste escala como O(e^{βλ}). Es improbable que sea eficiente para tasas de fallo de orden uno o mayores. En el contexto NISQ, está pensada para circuitos poco profundos (variacionales); a largo plazo «ayudará junto a la corrección de errores».
- **Extrapolación a ruido cero (III.1):** se mide el valor esperado con ruido amplificado λₘ, se ajusta un modelo y se evalúa en λ = 0. Amplificación por **estiramiento de pulsos** o por **inserción de identidades** (secuencias que son la identidad sin ruido; más fácil de calibrar, funciona sobre todo con ruido despolarizante de puertas). Un aumento M veces del ruido puede costar hasta M veces más tiempo. Modelos: **polinomial** (lineal es el caso M = 2; Richardson ajusta M puntos con sesgo O(λ^M)) y **exponencial** (en algunas simulaciones y experimentos da menor sesgo, sobre todo con ruido de Pauli, porque el valor real decae mientras los polinomios divergen). Supuestos y fallos: Richardson solo es estrictamente válido para λ pequeño; hay que conocer el factor de amplificación y que el modelo de error no cambie; con M puntos equiespaciados el sobrecoste crece ≈ (2^M − 1)². **El «plegado» de puertas por nombre (CX → CX CX CX) no se menciona.**
- **Corrección de errores de lectura (III.3):** matriz de asignación A (probabilidad de leer x cuando el estado real es y); si A es invertible, p₀ = A⁻¹ p_ruidosa; supone preparación casi perfecta. Estimar A por tomografía completa **no escala** (A crece exponencialmente con el número de qubits). Alternativas: modelo de producto tensorial (errores no correlados; el artículo señala que se observan correlaciones), modelos de generador markoviano, *twirling* de Pauli, inversión en subespacio disperso, y estimaciones restringidas (máxima verosimilitud) que mantienen válida la distribución. La inversión sin restricciones puede dar entradas negativas, pero los valores esperados siguen sin sesgo.

## 3. IBM Quantum Learning, «General formulation of quantum information» (parcial)

- Tercer curso de la serie «Understanding quantum information and computation». Portada: <https://quantum.cloud.ibm.com/learning/en/courses/general-formulation-of-quantum-information>. Lecciones: matrices de densidad (5 páginas), canales cuánticos (4), mediciones generales (4: formulaciones, teorema de Naimark, discriminación de estados y tomografía), purificaciones y fidelidad (3), más el examen.
- **Cobertura:** de las 20 páginas se leyeron 4 completas de «Density matrices» (más las 4 de «Quantum channels», ver adenda) (`density-matrix-basics`, `bloch-sphere`, `multiple-systems`, `convex-combinations`). **No se leyeron** la introducción de matrices de densidad, los 4 de canales (no se puede confirmar Kraus ni los canales despolarizante, de desfase y de amortiguamiento de amplitud), los de mediciones generales (POVM), las purificaciones, la fidelidad ni el examen. Ninguna de las leídas tiene código de Qiskit.
- **Dice:** una matriz de densidad ρ tiene **traza 1 y es semidefinida positiva** (equivale a ser hermítica con autovalores no negativos); la diagonal da las probabilidades en la base estándar y los términos fuera de la diagonal, la superposición y la fase relativa. Los estados puros son ρ = |ψ⟩⟨ψ| (proyector de rango 1); |ψ⟩ y e^{iθ}|ψ⟩ dan la misma ρ (se elimina la fase global). **Esfera de Bloch:** |ψ⟩ = cos(θ/2)|0⟩ + e^{iφ} sin(θ/2)|1⟩ con θ ∈ [0, π], φ ∈ [0, 2π); ρ = (I + sin θ cos φ X + sin θ sin φ Y + cos θ Z)/2; |0⟩ y |1⟩ en los polos, |±⟩ en el eje x, |±i⟩ en el eje y; las combinaciones convexas llenan la **bola de Bloch** y el estado completamente mezclado I/2 está en el centro. **Traza parcial:** ρ_A = Tr_B(ρ) = Σ_b (I⊗⟨b|) ρ (I⊗|b⟩); para cada estado de Bell, cada qubit queda en I/2. Un estado es entrelazado si no es mezcla convexa de productos; el curso dice que el entrelazamiento es «mucho más complicado» para estados no puros y **no menciona la entropía de entrelazamiento**. Toda ρ es combinación convexa de estados puros ortogonales (teorema espectral).

## 4. Adenda — IBM, lección «Quantum channels» (leída 2026-11-11)

Las cuatro páginas (`introduction`, `quantum-channel-basics`, `representations-of-channels`, `representation-equivalence`) se leyeron completas, pero por un extractor de modelo pequeño: **las fórmulas son su transcripción**, y los circuitos no se vieron. Notas en `cuantica/curso-ibm-general/leccion-2-quantum-channels.md`; comprobado numéricamente con `cuantica/11_canales_kraus.py`. Respalda canal CPTP (la transposición no es CP), Kraus/Stinespring/Choi y su equivalencia, y los canales reset, dephasing y despolarizante (completos y parciales). **No aparecen** amortiguamiento de amplitud, bit-flip, T1/T2 ni «relajación»; con esto la cobertura del curso pasa a 8 de 20 páginas.

## 5. Adenda — T1/T2 y amortiguamiento de amplitud (2026-11-11)

**Krantz et al. (2019), «A Quantum Engineer's Guide to Superconducting Qubits»**, *Appl. Phys. Rev.* 6, 021318, arXiv:1904.06560. Se leyó la versión HTML de ar5iv (no la publicada; el PDF no se pudo leer), en parte: literal la introducción, II.1 a II.3, III.1, III.2.1 a III.2.4 y III.5, y IV hasta IV.5; **III.3.2 en adelante, III.4 y el resto solo por resumen de un modelo**. Respalda: T1 es el tiempo de decaimiento 1/e de la energía (población del excitado ∝ e^(−Γ₁t)), con Γ₁ = Γ↓ + Γ↑; **Γ₂ = 1/T2 = Γ₁/2 + Γφ** (ec. 42; la forma 1/T2 = 1/(2T1) + 1/Tφ es equivalente, con el paso Γφ = 1/Tφ implícito); T2 nunca supera 2T1 (se alcanza sin desfase puro); T2* es el de Ramsey (sensible al ruido cuasi estático), T2E el del eco de Hahn; con ruido 1/f la pérdida de fase es gaussiana y formalmente no se puede escribir e^(−t/T2). Ejemplo de un transmon (Fig. 5): T1 = 85 µs, T2* = 95 o 98 µs (el pie y el texto discrepan), T2E = 120 µs; los tiempos intrínsecos «superan los 100 µs». **No aparecen** el término «amortiguamiento de amplitud», los operadores de Kraus ni la ecuación de Lindblad en lo leído literalmente.

**Documentación de Qiskit Aer 0.18.2** (`thermal_relaxation_error`, `amplitude_damping_error`, `phase_damping_error`, `phase_amplitude_damping_error`; las cuatro leídas completas, sin ejemplos de código). Respalda los Kraus del amortiguamiento de amplitud con parámetro a (A₀ = diag(1, √(1−a)), A₁ = √a |0⟩⟨1|) y del de fase con b (A₀ = diag(1, √(1−b)), A₂ = √b |1⟩⟨1|), y que `thermal_relaxation_error(t1, t2, time)` exige T2 ≤ 2T1 (con T2 ≤ T1 es un reset mixto con unitario; con T1 < T2 ≤ 2T1 es un canal de Kraus general). **La doc no da la conversión de t, T1, T2 a los parámetros.** Además llama a `excited_state_population` población de |0⟩ en una página y de |1⟩ en otra; **lo resolví numéricamente (script 12): es la población de |1⟩ en equilibrio.**

Comprobado con `cuantica/12_relajacion_t1_t2.py`: con a = 1 − e^(−t/T1) la población cae como e^(−t/T1) y la coherencia como e^(−t/2T1); con b = 1 − e^(−2t/Tφ) la coherencia cae como e^(−t/Tφ); su composición da e^(−t/T2) con 1/T2 = 1/(2T1) + 1/Tφ; los Kraus de Aer coinciden con los míos; `thermal_relaxation_error` reproduce e^(−t/T1) y e^(−t/T2) y rechaza T2 = 2,5 T1.

## Qué respaldan, qué no

| Punto de mis páginas | Estado tras estas fuentes |
|---|---|
| Parametrización de la esfera de Bloch | **respaldada** (IBM, `bloch-sphere`) |
| Matriz de densidad: hermítica, traza 1 | **respaldada**, con matiz: semidefinida positiva (IBM, `density-matrix-basics`) |
| Traza parcial; reducido de Bell = I/2 | **respaldada** (IBM, `multiple-systems`) |
| Entropía de entrelazamiento (script 02) | **sin respaldo**: el curso no la menciona |
| NISQ y «decenas a cientos de qubits» | **respaldada y afinada**: 50 a unos pocos cientos (Preskill) |
| Sin corrección de errores completa; ~1000 puertas de 2 qubits | **respaldada** (Preskill, con la cautela de que él mismo la llama ingenua) |
| La ventaja cuántica útil está por demostrar | **respaldada** (Preskill; cauto con QAOA y VQE) |
| Mitigación ≠ corrección; extrapolación a ruido cero; lectura por inversión de matriz | **respaldadas** (Cai et al.) |
| Plegado CX → CX CX CX; «exponencial exacta, lineal subestima» con ruido despolarizante | **sin respaldo textual**: es consecuencia de mi modelo simulado, no del artículo; el artículo solo dice que la inserción de identidades funciona bien con ruido despolarizante y que el ajuste exponencial suele dar menos sesgo que los polinomios |
| T1, T2, Tφ, T2 ≤ 2T1, 1/T2 = 1/(2T1) + 1/Tφ | **respaldados** (Krantz et al. 2019, leído en parte; ver adenda 5) |
| Amortiguamiento de amplitud: Kraus y parámetro | **respaldado** en su forma de Kraus (doc de Qiskit Aer 0.18.2); la relación a = 1 − e^(−t/T1) **no está en ninguna fuente**: es mi derivación, coherente con Krantz |
| Universalidad de {H, T, CNOT} | **sigue sin respaldo** |
| Canal = mapa lineal CPTP; Kraus con Σ A†A = I; Stinespring; Choi | **respaldado** (IBM, *Quantum channels*, leída 2026-11-11; ver abajo) |
| Canales despolarizante y de dephasing (completos y parciales) con sus Kraus | **respaldados**; Kraus de los parciales no los da el curso (los derivé en el script 11) |
| Amortiguamiento de amplitud, bit-flip | **sin respaldo**: no aparecen en las cuatro páginas |

## Ver también

[[conceptos/mecanica-cuantica-basica]], [[entidades/proyecto-cuantica]], [[entidades/curso-ibm-foundations-quantum-error-correction]], [[entidades/curso-ibm-basics-of-quantum-information]]

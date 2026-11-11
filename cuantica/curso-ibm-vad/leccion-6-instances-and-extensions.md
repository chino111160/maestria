# Lección 6 — Instances and extensions (curso «Variational algorithm design»)

Base: `https://quantum.cloud.ibm.com/learning/courses/variational-algorithm-design/instances-and-extensions`. Leída 2026-11-11 con el navegador integrado (30 387 caracteres de texto, con código y salidas de texto; imágenes no vistas; paráfrasis mía). Sin versiones ni preguntas.

## Contenido
- **VQE** como plantilla (referencia U_R, forma variacional, bootstrapping, coste, optimizador). Ejemplo O = 2II − 2XX + 3YY − 3ZZ con `TwoLocal` (rz, ry, cx, reps=1), X en el qubit 0 como referencia, COBYLA desde unos: −5,99999998 con 136 evaluaciones; hardware (`ibm_brisbane`, sesión, `resilience_level=1`, 10 000 disparos) con 96 evaluaciones y un resultado «varios por ciento» fuera del simulador (sin cifra).
- **SSVQE:** k estados de referencia ortogonales; coste Σ w_j ⟨ψ_j|H|ψ_j⟩ con pesos w₀ > w₁ > …; argumento de que U_V conserva la ortogonalidad (unitario) y que el peso mayor prioriza el fundamental. Solo se da un esqueleto de la función de coste para el examen.
- **VQD:** C_k(θ) = ⟨H⟩ + Σ_j β_j |⟨ψ(θ)|ψ(θ_j)⟩|²; equivale a VQE con H + β|ψ_j⟩⟨ψ_j|; β debería ser mayor que λ₁ − λ₀. Código con `TwoLocal` (ry, rz, cz), `calculate_overlaps` (circuito U_A†(θ)U_A(θ_j), probabilidad del estado 0), betas = 33, x0 = ceros: valores ≈ −6,00, 4,02 y 5,61 con 131, 110 y 90 evaluaciones; dice que «lo importante es que los valores crecen».
- **QSR:** el coste es una serie de Fourier a₀ + Σ[a_k cos kθ + b_k sin kθ]; con 2S + 1 muestras (T = Π(2S_i + 1) ≤ (2S_max + 1)ⁿ con n parámetros) se resuelve F†F a = F†c por mínimos cuadrados y se minimiza el modelo clásicamente; sobremuestrear mejora la precisión y submuestrear acelera o elimina mínimos locales. Ventaja alegada: una sola llamada al ordenador cuántico.

## Qué NO aparece
Un ejemplo numérico de SSVQE ni de QSR; el valor de S para las puertas de un qubit; cómo cambia la precisión del modelo con el ruido; ventajas medidas de los algoritmos entre sí.

## Verificación por simulación
`../elementos/30_vqe_ssvqe_vqd_qsr.py` (Qiskit 2.6.2, simulación exacta; el script quedó en `elementos/`):
- **VQE:** el espectro de O es {−6, 4, 4, 6}; COBYLA desde unos llega a −5,999999986 con **92** evaluaciones (la página dice 136; depende de la versión de SciPy).
- **SSVQE (implementación propia):** los estados U_V(θ)|ρ_j⟩ de tres referencias de base tienen matriz de solapamientos igual a la identidad con parámetros al azar, y con pesos (4, 2, 1) las energías de los tres estados salen −6, 4 y 4, los tres menores autovalores exactos.
- **VQD de la página: un resultado que no se reproduce.** Con betas = 33 y x0 = ceros, mis energías son **−6, 4, 4** (el 4 doblemente degenerado), con 169, 200 y 200 evaluaciones (la tercera y la segunda tocan el tope de 200). La página da 4,02 y **5,61**; **5,61 no es un autovalor** (6 es el cuarto), así que su tercer paso no convergió, algo que la página no señala («lo importante es que crecen»). Con 10 inicios al azar por paso obtengo −6, 4, 4.
- **β:** con β = 1 los tres estados salen −6 (el mismo fundamental); con β = 5 (< λ₁ − λ₀ = 10) el tercero no es 4; con β = 10,5 y con 33 salen −6, 4, 4. Respalda la condición «β mayor que λ₁ − λ₀».
- **QSR:** el coste de este ansatz es un polinomio trigonométrico de grado 1 en cada parámetro de este ansatz (4 parámetros libres, 3⁴ = 81 muestras en malla equiespaciada, error máximo de ajuste 4,4e-15 en 200 puntos nuevos); para los 8 parámetros haría falta T = 3⁸ = 6 561 muestras. Con ruido de σ = 0,05 por muestra y puntos al azar, el minimizador del modelo se desvía del verdadero 0,43 con T = 40, **inestable con T = 81** (desviación media 12 745 por mal condicionamiento de F†F al azar), 0,13 con T = 162 y 0,035 con T = 810: sobremuestrear mejora, y con T igual al número de incógnitas el ajuste con puntos al azar no es fiable (la malla equiespaciada sí).
- **No verificado:** hardware, el sobrecoste de sesiones, el submuestreo como forma de eliminar mínimos locales, ni la ventaja de usar una sola llamada.

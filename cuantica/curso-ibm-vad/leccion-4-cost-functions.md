# Lección 4 — Cost functions (curso «Variational algorithm design»)

Base: `https://quantum.cloud.ibm.com/learning/courses/variational-algorithm-design/cost-functions`. Leída 2026-11-11 con el navegador integrado (página completa, con código y fórmulas en LaTeX; paráfrasis mía). Las imágenes de salida no se vieron. La página muestra versiones de Qiskit 1.1.0 y qiskit-ibm-runtime 0.23.0 (al final), es decir, anteriores a las actuales. Sin preguntas de comprobación.

## Contenido
- **Función de coste:** problema → problema de optimización; se evalúa en el ordenador cuántico y el optimizador clásico propone los siguientes parámetros. Se construye con las primitivas **Sampler** y **Estimator**.
- **Sampler:** probabilidades p_k = |⟨k|ψ⟩|² de cada cadena; eficiente solo con distribuciones dispersas.
- **Estimator:** valor esperado ⟨H⟩ = Σ_k w_k ⟨P_k⟩ de un observable descompuesto en Paulis (hasta 4ⁿ términos); cada Pauli se mide con un circuito auxiliar V_k (X: H; Y: S† y luego H; Z: identidad) y ⟨P_k⟩ = Σ_j p_kj λ_kj. Es eficiente solo si hay poly(n) términos no nulos.
- **Ejemplo guiado:** |+⟩ con H = 2X − Z; teórico 2; con Sampler y 10 000 disparos el total salió 1,99580 (X = 1,00000, Z = 0,00420); con Estimator, 1, 0 y 2.
- **Coste de VQE** (`cost_func_vqe`): TwoLocal (rz, ry, cx lineal, reps=1), observable XX − 3YY, salida simulada −0,587 con parámetros aleatorios; en hardware con `Session`, `resilience_level=1` y 10 000 disparos (salida 1,112 con otro punto).
- **Max-cut:** C(x) = Σ w_ij x_i(1 − x_j), z_i = 1 − 2x_i, observable con términos ZZ y un desplazamiento de −2,5; `QAOAAnsatz(reps=2)`, coste inicial 1,473 con parámetros aleatorios.
- **Estrategia de medición, velocidad frente a precisión:** *error suppression* (transpilación, `optimization_level`, dynamical decoupling; recomienda 3), ejemplo con circuito X, H, CP(θ), H y observable ZZ (curva ideal 2 sin²(θ/2) − 1) sobre un simulador con ruido de `ibm_brisbane`; *error mitigation* (`resilience_level`): **T-REx** (nivel 1, giro de Pauli antes de medir, sobrecoste de muestreo 2) y **ZNE** (nivel 2, amplifica el ruido y extrapola; sobrecoste igual al número de factores). Dice que la mitigación no está disponible en simuladores y que mejora el sesgo a costa de varianza.

## Qué NO aparece
Elección de observables para reducir términos (agrupación de Paulis que conmutan), coste de las mediciones frente a la profundidad, barren plateaus, ni resultado numérico de la mitigación (solo una gráfica que no vi); la propia página admite que el efecto se ve «con dificultad».

## Verificación por simulación
`../28_funciones_de_coste.py` (Qiskit 2.6.2, simulador exacto y muestreo):
- **Respaldado:** ⟨+|(2X − Z)|+⟩ = 2 con Estimator exacto; con Sampler el error medio baja como ≈ 1/√N (0,089, 0,021, 0,0075, 0,0022 para N = 10², 10³, 10⁴, 10⁵; algo por debajo de 1/√N). Los V_k diagonalizan X, Y y Z (V†ZV = P). Σ_j p_kj λ_kj = ⟨P_k⟩ con 4 Paulis de 2 qubits. La descomposición en Paulis reconstruye la matriz (hermitiana al azar: 4ⁿ de 4ⁿ términos para n = 1 a 4), mientras que una cadena de Ising solo tiene 2n − 1 (1, 3, 5, 7): ilustra la condición «poly(n) términos».
- **Coste de VQE:** el espectro de XX − 3YY es {−4, −2, 2, 4}; el ansatz tiene 8 parámetros; con parámetros al azar el coste va de −3,65 a +3,69 (el −0,587 de la página cae dentro) y COBYLA alcanza el mínimo −4,00000.
- **Max-cut:** el corte máximo del grafo es 4. Con coeficientes **0,5** por término ZZ (a partir de C = Σ(1 − z_i z_j)/2) y desplazamiento −2,5, −(mín H + desplazamiento) = 4, correcto; con coeficientes unitarios el espectro es [−3, 5] y la misma fórmula daría 5,5, no 4. **No pude confirmar con qué coeficientes escribe la página el hamiltoniano de código** (la lección 7 lo escribe con coeficientes 1 y comete ese error, ver `leccion-7-examples-and-applications.md`); lo que sí se comprobó es que el 1,473 inicial es compatible con ambos rangos (con unitarios y parámetros al azar el coste va de −2,33 a +4,50).
- **Circuito de la sección de supresión de errores:** ⟨ZZ⟩ = 2 sin²(θ/2) − 1 exacto (error 7e-16); es idéntico a −cos θ, así que la curva no distingue ambas escrituras.
- **No verificado:** T-REx y ZNE (la página dice que no están en simuladores; no los reproduje), las sesiones de IBM, la mejora con `optimization_level=3`, ni la ventaja de ningún tipo.

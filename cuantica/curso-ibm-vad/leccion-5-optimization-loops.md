# Lección 5 — Optimization loops (curso «Variational algorithm design»)

Base: `https://quantum.cloud.ibm.com/learning/courses/variational-algorithm-design/optimization-loops`. Leída 2026-11-11 con el navegador integrado (9 864 caracteres de texto de la página, con código y salidas de texto; las imágenes no se vieron; paráfrasis mía). Sin versiones de librerías ni preguntas.

## Contenido
- **Papel del optimizador:** usa las evaluaciones de coste para elegir los siguientes parámetros hasta un estado estable y devuelve θ*.
- **Problema de la página:** referencia X en el qubit 0, `TwoLocal` (rz, ry, cx lineal, reps=1; 8 parámetros), observable XX − 3YY, `StatevectorEstimator`, `cost_func_vqe`.
- **Optimizadores locales:** parten de un punto inicial y se mueven según lo que ven alrededor; convergencia rápida pero dependiente del punto inicial y vulnerables a mínimos locales. Ejemplo SLSQP desde x0 = unos: −3,99999999645, 112 evaluaciones.
- **Globales:** evalúan varias regiones; menos sensibles a mínimos locales e «independientes de la inicialización», pero bastante más lentos.
- **Bootstrapping:** fijar el punto inicial θ₀ a partir de una optimización previa; es distinto del estado de referencia (coinciden si U_V(θ₀) = I). Sugiere optimizar globalmente y refinar localmente (dos cargas de trabajo).
- **Basados en gradiente:** θ_{n+1} = θ_n − η∇C. Ejemplo BFGS: −3,9999999999997, 144 evaluaciones. Desventajas citadas: convergencia lenta y sin garantía de óptimo.
- **Sin gradiente:** útiles cuando el gradiente es difícil, caro o ruidoso; «más robustos para hallar óptimos globales» y más costosos en espacios de alta dimensión. Ejemplo COBYLA: −3,99999997, 137 evaluaciones.
- **Barren plateaus:** el paisaje se aplana; para una amplia familia de circuitos parametrizados, la probabilidad de que el gradiente no sea nulo a una precisión fija **decrece exponencialmente con el número de qubits**. Recomendaciones: bootstrapping, ansätze eficientes en hardware (EfficientSU2), `optimization_level` y `resilience_level`, y optimizadores sin gradiente como COBYLA, «menos probables de verse afectados».

## Qué NO aparece
Optimizadores estocásticos específicos (SPSA, ADAM), el coste del gradiente en hardware (regla de desplazamiento de parámetros), evidencia de que COBYLA evite mesetas, referencias, ni el efecto del ruido o de los disparos finitos sobre los optimizadores (la página usa un estimador exacto).

## Verificación por simulación
`../elementos/29_bucles_de_optimizacion.py` (Qiskit 2.6.2, SciPy; simulación exacta; el script quedó en `elementos/` por la reorganización de la carpeta):
- **Respaldado, reproducido al dígito:** SLSQP −3,9999999965 con 112 evaluaciones; BFGS −4,0000000000 con 144. COBYLA llega a −3,9999999974 pero con 114 evaluaciones (la página dice 137; depende de la versión de SciPy).
- **Mínimos locales: no se vieron.** Desde 60 inicios al azar, SLSQP, BFGS y COBYLA llegaron a −4 el 100 % de las veces (94, 135 y 127 evaluaciones medias). En este problema de 2 qubits el paisaje no atrapa a los locales, así que lo que dice la página sobre su vulnerabilidad no se ilustra aquí.
- **Global más lento: respaldado.** `differential_evolution` llegó a −4 en las 5 semillas, con unas 21 360 evaluaciones medias, unas 170 veces las del optimizador local.
- **Bootstrapping:** un global grueso (1 920 evaluaciones, −3,946) más un refinado con BFGS (99 evaluaciones) llegó a −4,0000000000; funciona, pero cuesta más que el local solo desde el uno.
- **Barren plateaus (comparación propia):** con `efficient_su2` (ry, rz, lineal, capas = n) la varianza de ∂C/∂θ₀ cae al crecer n: coste local (Z en un qubit) 1,9e-1 → 2,7e-3 y coste global (Z⊗…⊗Z) 8,9e-2 → 6,4e-4 entre n = 2 y 10. La caída es consistente con la afirmación y es **más rápida con el coste global**, algo que la página no distingue. Con tan pocos tamaños no ajusto una exponencial.
- **«COBYLA menos afectado»: no respaldado en el caso exacto.** En una meseta de 8 qubits (Z⊗…⊗Z, profundidad 8, 5 inicios), BFGS con 30 iteraciones pasó de ≈0 a ≈−0,9, mientras que COBYLA con 300 iteraciones solo a ≈−0,47. La prueba no usa ruido ni disparos finitos, que es donde la página sitúa la ventaja de COBYLA; sigue sin verificarse allí.
- **No verificado:** el ruido de hardware, otros optimizadores (SPSA, etc.), y que un ansatz eficiente en hardware evite el aplanamiento.

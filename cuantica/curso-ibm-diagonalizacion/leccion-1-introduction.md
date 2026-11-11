# Lección 1 — Introduction (curso «Quantum diagonalization algorithms»)

Base: `https://quantum.cloud.ibm.com/learning/courses/quantum-diagonalization-algorithms/introduction`. Leída 2026-11-11 con el navegador integrado (3 822 caracteres de texto de la página, completa; sin código, fórmulas ni imágenes de salida; paráfrasis mía). Sin versiones de librerías ni preguntas de comprobación (menciona que cada lección las tiene).

## Contenido
- **Motivación:** muchos problemas (finanzas, física, sitios de enlace químicos, redes de distribución, aprendizaje automático) se plantean como diagonalización de matrices; la computación clásica diagonaliza matrices enormes, pero hay problemas que superan los límites de los algoritmos exactos.
- **Dos formas de usar el ordenador cuántico:** (a) estimar valores esperados de la matriz y dejar a un ordenador clásico la optimización variacional (**VQE**); (b) usar las mediciones para **identificar subespacios** sobre los que proyectar la matriz, y diagonalizar la proyección **enteramente en clásico** (**SQD**, «algunos de los métodos más emocionantes de la era actual»).
- **Alcance del curso:** métodos clásicos que motivan los cuánticos, implementación en ordenadores reales y mucha discusión de qué determina el escalado clásico frente al cuántico (para decidir si un problema se beneficia).
- **Objetivos:** identificar aplicaciones industriales, métodos clásicos y sus homólogos cuánticos, factores de eficiencia, fortalezas y debilidades, implementar con primitivas y patrones de Qiskit, qué problemas se prestan, adaptar el ejemplo, y las restricciones antes de la tolerancia a fallos a gran escala.
- **Estructura:** examen de 20 preguntas, mínimo **70 %**, número limitado de intentos. La página numera las lecciones de 0 a 5 (Introduction, VQE, Krylov, SQD, aplicación de SQD, SKQD), lo que difiere de la numeración 1 a 6 del índice.

## Qué NO aparece
Ninguna definición de diagonalización cuántica, ningún resultado, cifra, referencia o comparación de coste; todas las afirmaciones de potencial («mind-boggling», «más emocionantes») están sin respaldo.

## Verificación por simulación
`../elementos/32_sqd_juguete.py` (Qiskit no interviene; NumPy y SciPy). **Es una ilustración propia, no una verificación de la página**, porque esta no demuestra nada: lo único concreto es la descripción de SQD (muestrear, proyectar, diagonalizar clásicamente).
- Modelo: cadena de Ising de campo transversal de 10 qubits, H = −ΣZZ − gΣX; se muestrea el **estado fundamental exacto** (sin hardware ni ruido), se queda uno con los bitstrings distintos y se diagonaliza H proyectado sobre esos estados.
- La proyección **es variacional** (siempre ≥ E₀) y mejora con más bitstrings, pero el error depende mucho de cuán concentrado esté el estado. Con g = 0,3 (participación efectiva 2,4 de 1 024 estados) bastan 26 bitstrings (1 000 disparos) para llegar a error 2e-2; con g = 1 (participación 50) hacen falta 772 bitstrings para 0,18; con g = 2 (participación 554) hacen falta 1 005 bitstrings para 0,11, casi todo el espacio (1 024).
- Lectura: la utilidad de SQD depende de que el estado fundamental tenga **pocas configuraciones relevantes**; lo que la página llama «qué determina el escalado» queda sin contestar aquí. Un hamiltoniano de 10 qubits es trivial de diagonalizar completo, así que esto no dice nada sobre ventaja.
- **No verificado:** ninguna afirmación de la página sobre ventaja, aplicaciones industriales ni hardware.

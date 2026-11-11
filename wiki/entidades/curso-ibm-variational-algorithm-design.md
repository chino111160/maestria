---
tipo: entidad
modulo: [M4, M3]
tags: [cuantica, curso, ibm-quantum-learning, algoritmos-variacionales, optimizacion, fuente-web]
fecha_creacion: 2026-11-11
fecha_actualizacion: 2026-11-11
fuentes: 1
estado: activo
---

# Curso «Variational Algorithm Design» (IBM Quantum Learning)

Curso de nivel avanzado (según el catálogo de IBM Training) sobre cómo escribir algoritmos variacionales (VQE, QAOA y similares) con primitivas de IBM Quantum. Es la base de lo que hacen los scripts de QAOA y QUBO de [[entidades/proyecto-cuantica]] y complementa [[entidades/curso-ibm-quantum-machine-learning]] (que usa el mismo patrón de circuito parametrizado más optimizador clásico, ver [[conceptos/fundamentos-de-optimizacion]]).

- Base: <https://quantum.cloud.ibm.com/learning/courses/variational-algorithm-design>
- Público declarado: gente con algo de experiencia en computación cuántica; instructor y versión de Qiskit no aparecen en la portada.
- Notas por lección: `cuantica/curso-ibm-vad/`.
- Examen en IBM Training con insignia por Credly (se comparten nombre, correo e insignia); no realizado.

## Estado de ingestión

| Lección | Estado |
|---|---|
| 1. Variational algorithms | **leída 2026-11-11** |
| 2. Reference states | pendiente |
| 3. Ansätze and variational forms | pendiente |
| 4. Cost functions | pendiente |
| 5. Optimization loops | pendiente |
| 6. Instances and extensions | pendiente |
| 7. Examples and applications | pendiente |
| Examen | pendiente |

Lectura con el navegador integrado (texto completo de la página; las fórmulas salen rotas y se reconstruyen).

## Lección 1 — qué dice (paráfrasis)

El flujo híbrido tiene tres módulos intercambiables: **función de coste** (combinación lineal de Paulis, evaluada en el ordenador cuántico), **ansatz** (estado de referencia U_R|0⟩ más una forma variacional V(θ)) y **optimizador clásico** que elige los siguientes parámetros; se repite hasta el criterio de parada, con un punto inicial opcional de una solución previa. El **teorema variacional** sostiene todo: la energía esperada de cualquier estado normalizado es una media ponderada de los autovalores y por tanto **≥ λ₀**, así que minimizar ⟨H⟩ sobre estados parametrizados aproxima el fundamental, con igualdad solo si el ansatz contiene a |φ₀⟩. Se generaliza a otros observables y a maximizar si hay cota superior. La página llama a estos algoritmos «candidatos ideales» a la ventaja cuántica, sin respaldarlo. Sin código. Notas en `cuantica/curso-ibm-vad/leccion-1-variational-algorithms.md`.

## Verificación por simulación

`cuantica/25_teorema_variacional.py` (hamiltoniano de 2 qubits con 5 términos de Pauli): la descomposición E = Σ pₖ λₖ y la cota λ_min ≤ E ≤ λ_max en 2000 estados; con 100 000 estados nunca baja del fundamental; un ansatz producto sin CX se queda a 0,251 del fundamental, y los de RY, CX, RY con 4 y con 8 parámetros lo alcanzan (brechas ≤ 2e-10); **un punto inicial cercano al óptimo no redujo las evaluaciones de COBYLA** (141 frente a 136), así que lo que dice la página («podría ayudar») no se reproduce en este caso. No se verificó nada con primitivas de IBM ni ventaja.

## Qué NO cubre lo leído

Lecciones 2 a 7 y examen; cómo escoger referencia, ansatz, coste y optimizador; mitigación de errores; evidencia de ventaja.

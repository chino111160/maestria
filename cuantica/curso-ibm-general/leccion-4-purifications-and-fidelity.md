# Lección 4 — Purifications and fidelity (curso «General formulation of quantum information»)

Base: `https://quantum.cloud.ibm.com/learning/en/courses/general-formulation-of-quantum-information/purifications-and-fidelity/` (más `density-matrices/introduction`).
Leída 2026-11-11 (resumen de un subagente; paráfrasis). Las páginas llegaron completas, pero por un extractor: **las fórmulas son su transcripción**. Sin código de Qiskit. No se leyeron los vídeos ni las diapositivas enlazadas, ni la lección de discriminación a la que la fidelidad remite para la norma traza.

## introduction
La purificación es un estado puro de un sistema mayor que, al trazar el auxiliar, deja ρ; todo estado tiene una si el auxiliar es lo bastante grande. Anuncia la fidelidad y el teorema de Uhlmann.

## purifications
- **Definición:** |ψ⟩ en (X, Y) es una purificación de ρ si Tr_Y(|ψ⟩⟨ψ|) = ρ. **Existe** si Y tiene al menos tantos estados clásicos como X; en general bastan y son necesarios **rango(ρ)** estados de Y.
- **Construcción:** con ρ = Σ pₐ|φₐ⟩⟨φₐ|, la purificación es **|ψ⟩ = Σ √pₐ |φₐ⟩⊗|a⟩** (o con cualquier base ortonormal |γₐ⟩ de Y). La descomposición no tiene que ser espectral.
- **Ejemplos:** ρ = [[3/4, 1/4],[1/4, 1/4]] = cos²(π/8)|ψ_{π/8}⟩⟨ψ_{π/8}| + sin²(π/8)|ψ_{5π/8}⟩⟨ψ_{5π/8}| con |ψ_θ⟩ = cos θ|0⟩ + sin θ|1⟩, purificado por cos(π/8)|ψ_{π/8}⟩|0⟩ + sin(π/8)|ψ_{5π/8}⟩|1⟩; y ρ = ½|0⟩⟨0| + ½|+⟩⟨+| con (|0⟩|0⟩ + |+⟩|1⟩)/√2.
- **Schmidt:** |ψ⟩ = Σ √pₐ |xₐ⟩⊗|yₐ⟩ con pₐ > 0, bases ortonormales; los coeficientes son únicos (salvo orden), los vectores no. Las reducidas de X e Y tienen los mismos autovalores no nulos (los cuadrados de los coeficientes).
- **Equivalencia unitaria:** dos purificaciones del mismo ρ se relacionan por una unitaria que actúa **solo sobre Y**: (I⊗U)|ψ⟩ = |φ⟩.
- **Aplicaciones:** codificación superdensa (los cuatro estados de Bell tienen reducida I/2 en B); imposibilidad del bit commitment perfecto con información solo cuántica; teorema de Hughston–Jozsa–Wootters (para cualquier descomposición de la reducida existe una medición de Y que produce ese conjunto).

## fidelity
- **Definición (sin cuadrado):** **F(ρ, σ) = Tr √(√ρ σ √ρ) = ‖√ρ √σ‖₁ = max_U |Tr(√σ √ρ U)|**. El curso avisa de que otros autores llaman fidelidad al **cuadrado** de esta cantidad (y entonces esta es la «root-fidelity»): hay que fijar la convención.
- **Estados puros:** F(|φ⟩, |ψ⟩) = |⟨φ|ψ⟩|; si uno es puro, F = √⟨φ|σ|φ⟩.
- **Propiedades (sin demostración en la página):** 0 ≤ F ≤ 1, con F = 0 si las imágenes son ortogonales y F = 1 si y solo si ρ = σ; **multiplicativa** en productos tensoriales; **monótona bajo canales** (F(ρ,σ) ≤ F(Φ(ρ),Φ(σ))); **Fuchs–van de Graaf:** 1 − ½‖ρ−σ‖₁ ≤ F ≤ √(1 − ¼‖ρ−σ‖₁²).
- **Lema de la medición suave:** si Tr(P₀ρ) > 1 − ε, entonces F(ρ, √P₀ρ√P₀/Tr(P₀ρ))² > 1 − ε.
- **Teorema de Uhlmann:** si Y tiene al menos tantos estados como X, **F(ρ, σ) = máx |⟨φ|ψ⟩|** sobre las purificaciones |φ⟩ de ρ y |ψ⟩ de σ: la fidelidad es el máximo solape entre purificaciones.

## density-matrices/introduction
Contrasta vectores de estado y matrices de densidad: estas representan mezclas, ruido y subsistemas de estados entrelazados, y unifican lo clásico (diagonales) y lo cuántico; los autovalores describen la aleatoriedad. **No define formalmente** la matriz de densidad.

## Qué NO aparece
Código de Qiskit; las demostraciones de las propiedades de la fidelidad y de Fuchs–van de Graaf; la definición formal de matriz de densidad y de norma traza en estas páginas.

## Verificación por simulación
`../16_purificacion_fidelidad.py`: los dos ejemplos de purificación del curso (ambos con norma 1); la purificación canónica y la libertad unitaria sobre Y (toda purificación es √ρ W con W unitaria); el rango como dimensión mínima del auxiliar; Schmidt; las tres fórmulas equivalentes de la fidelidad (100 pares al azar, error 3e-15), el caso puro, la multiplicatividad; monotonía bajo amortiguamiento de amplitud y despolarizante (0 violaciones en 500 pares), Fuchs–van de Graaf, medición suave (300 casos); y Uhlmann (el solape óptimo coincide con F; ninguna unitaria aleatoria lo supera).

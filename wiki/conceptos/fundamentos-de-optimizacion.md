---
tipo: concepto
modulo: [M3]
tags: [optimizacion, convexidad, minimizadores]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Fundamentos de optimización matemática

Capítulos 1-2 de M3 ("Optimización Matemática", profesor Santiago Torres, PhD). El curso completo se organiza como: introducción → problemas/algoritmos/soluciones → transformación de problemas → optimización lineal → entera-mixta → no-lineal → convexa → combinatoria.

## Motivación e historia (Cap. 1)

Optimización = obtener el mejor resultado bajo circunstancias dadas; en Investigación de Operaciones, encontrar máximo/mínimo de una función objetivo. Desarrollo histórico: Newton/Leibniz/Euler (cálculo diferencial), Lagrange (multiplicadores, cálculo de variaciones), Cauchy (descenso de gradiente), Dantzig (simplex, 1947), Bellman (programación dinámica), Kuhn y Tucker (condiciones de optimalidad no lineal — el asesorado de doctorado de Tucker fue John Nash), von Neumann (teoría de juegos).

**Ejemplo motivacional**: maximizar ingresos de un shuttle al aeropuerto — demanda lineal en función del precio, ingresos = precio×demanda, se maximiza derivando e igualando a cero (Teorema de Fermat: "obtenga la derivada e iguale a cero"), verificando máximo con la segunda derivada negativa. Enfoque general de todo problema de optimización: **definición del problema → modelado → algoritmo de solución**.

## Formalización del problema (Cap. 2)

### Ecuaciones simultáneas (antes de llegar a optimización)

`g(x)=0` con `g:Rⁿ→Rᵐ`. Pueden ser: **lineales** (`g(x)=Ax-b`), **no lineales**, o de **eigenvalores** (`g(λ)=det(A-λI)=0`). Casos: sin solución (inconsistentes), infinitas soluciones (redundantes), o solución única.

**Unicidad**: una función **estrictamente monótona** (`(g(x')-g(x))ᵀ(x'-x)>0` para todo par distinto) tiene a lo sumo una solución de `g(x)=0`. Se caracteriza vía el **Jacobiano**: si es positivo (semi)definido sobre un conjunto convexo, `g` es (estrictamente) monótona ahí.

### El problema de optimización

`f*=min_{x∈S} f(x)`, con `S` el **conjunto factible**. El **conjunto de minimizadores** es `argmin f(x)`. Conceptos clave: **cota inferior**, **conjuntos de nivel/contorno** `Lf(f̃)={x∈S|f(x)≤f̃}`, **ínfimo** (generaliza el mínimo cuando este no existe — casos: función no acotada, restricción con desigualdad estricta, restricciones inconsistentes/infactibles, función discontinua).

**Taxonomía por tipo de restricción**:
- **No restringido**: `S=Rⁿ`.
- **Restringido por igualdades**: `S={x|g(x)=0}` — linealmente restringido si `g` es afín.
- **Restringido por desigualdades**: `S={x|g(x)=0, h(x)≤0}` — casos particulares: no-negativamente restringido (`h(x)=-x`), **programación lineal** (`f`,`g`,`h` afines — algoritmos: simplex, punto interior), **programación cuadrática** (`f` cuadrática), **programación no lineal** (sin restricción de forma).

**Restricciones activas**: `hℓ(x*)=0` es obligatoria/activa en `x*`; `hℓ(x*)<0` es inactiva. El conjunto activo `A(x*)` caracteriza si `x*` está en el interior o en la frontera del conjunto factible (ejemplo geométrico: un dodecaedro en R³ — vértice = 3 restricciones activas, arista = 2, cara = 1, interior = 0).

### Mínimos locales vs. globales, convexidad

**Minimizador local** `x*`: existe una vecindad donde `f(x*)≤f(x)`. El mínimo **global** es también local; pueden existir múltiples minimizadores locales (estrictos o no). Un algoritmo iterativo solo puede garantizar convergencia a un mínimo **local** — salvo que el problema sea **convexo**, en cuyo caso todo mínimo local es global.

**Conjunto convexo**: `∀x,x'∈S, ∀t∈[0,1], (1-t)x+tx'∈S` (sin "indentaciones"). **Función convexa**: la interpolación lineal entre dos puntos de la curva nunca queda por debajo de la función. Teorema clave: sobre un conjunto convexo con `f` convexa, un mínimo local es automáticamente global.

### Análisis de sensibilidad y mal condicionamiento

Parametrizar el problema por `θ∈Rˢ` (ej. `A(θ)x=b(θ)`) y calcular las derivadas parciales del mínimo/minimizador respecto a `θ` alrededor del caso base — evita resolver explícitamente cada variante. **Problema mal condicionado**: un cambio relativo pequeño en la especificación produce un cambio relativo grande en la solución (ejemplo: ecuaciones redundantes: un cambio ínfimo puede pasar de "infinitas soluciones" a "sin solución"; conjuntos de contorno muy excéntricos hacen que la dirección de descenso por gradiente apunte lejos del minimizador real).

### Algoritmos: directos vs. iterativos

**Directos**: lista finita de operaciones que da la solución exacta (bajo precisión infinita) — no siempre existen (ej. polinomios de grado ≥5). **Iterativos**: `x^(k+1)=x^(k)+α^(k)Δx^(k)` — tamaño de paso `α`, dirección `Δx`. **Tasa de convergencia** `R`: lineal (`R=1`), superlineal (`1<R<2`), cuadrática (`R=2`) — a mayor `R`, menos iteraciones para la misma precisión.

## Fuentes

- [`M3_Matematicas Avanzadas/Matemáticas Avanzadas_Cap1.pptx`](<../../M3_Matematicas Avanzadas/Matemáticas Avanzadas_Cap1.pptx>) (35 slides)
- [`M3_Matematicas Avanzadas/Matemáticas Avanzadas_Cap2.pptx`](<../../M3_Matematicas Avanzadas/Matemáticas Avanzadas_Cap2.pptx>) (132 slides)

## Ver también

[[programacion-entera-y-modelado-logico]], [[algoritmos-metaheuristicos-optimizacion]]

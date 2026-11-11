# Lección 3 — Quantum code constructions

Base: `https://quantum.cloud.ibm.com/learning/en/courses/foundations-of-quantum-error-correction/quantum-code-constructions/`
Leída 2026-11-11 (resumen de un subagente; paráfrasis). Las cuatro páginas se leyeron completas (el subagente no abrió la portada); los diagramas son imágenes de las que solo vio el texto alternativo. **Sin código ni versión de Qiskit**; la única mención es la convención de numeración de qubits en la sección de códigos de color.

## introducción (`.../introduction`)

Recuerda los códigos de Shor (9), Steane (7) y el de 5 qubits y dice que toleran solo una tasa de error baja. Anuncia: códigos CSS (por Calderbank, Shor y Steane), el código toroidal (una familia infinita, un código por cada entero mayor que 1) y, brevemente, códigos de superficie y de color.

## códigos CSS (`.../css-codes`)

- **Códigos lineales clásicos:** conjuntos de cadenas binarias cerrados bajo XOR que contienen la cadena de ceros; se describen por generadores (cada generador duplica el tamaño) o por comprobaciones de paridad (cada una lo divide a la mitad), con n = m + r. Ejemplos: repetición de 3 bits y Hamming [7,4,3] (16 palabras, distancia 3, corrige un cambio de bit). Las comprobaciones de paridad corresponden a estabilizadores solo-Z.
- **Definición:** un código CSS es un código estabilizador que se puede escribir con generadores solo-X y solo-Z (sin Y y sin generadores que mezclen X y Z). Ejemplos: el código de Bell (ZZ, XX); **Steane** (3 generadores Z y 3 X, de peso 4); **Shor** (seis ZZ dentro de bloques de tres y dos X de peso 6, XXXXXX en los qubits 1 a 6 y 4 a 9).
- **Compatibilidad:** los generadores X y Z deben conmutar; el curso lo expresa como inclusión de duales, D_Z ⊆ C_X (equivalentemente D_X ⊆ C_Z). No usa la notación matricial H_X H_Zᵀ = 0 (mod 2).
- **Espacio del código:** superposiciones uniformes sobre D_X desplazadas por u ∈ C_Z (y la forma análoga con Hadamard). Steane: |0⟩ y |1⟩ lógicos son sumas sobre las 8 palabras de D_X normalizadas con 1/√8.
- **k:** cada generador de estabilizador reduce en uno el número de qubits codificados. Steane: 7 qubits, 6 generadores, k = 1. El precio de CSS es que k queda por debajo del número de bits clásicos (Hamming codifica 4 bits).
- **Distancia:** si la parte Z corrige j cambios de bit y la X corrige k de fase, el código CSS corrige cualquier error en hasta min(j, k) qubits, porque los errores se discretizan en partes X y Z corregidas por separado. Steane: j = k = 1.

## código toroidal (`.../toric-code`)

- Descubierto por Kitaev en 1997; familia infinita, una por cada L ≥ 2. Propiedades: estabilizadores de peso 4 (LDPC cuántico), localidad geométrica, distancia que crece con L y alta tasa de error tolerable.
- **Disposición:** malla L×L con bordes periódicos (toro); **2L² qubits, uno por arista** (L² horizontales y L² verticales).
- **Estabilizadores:** un generador Z de peso 4 por cara (sobre sus cuatro aristas) y un generador X de peso 4 por vértice. Un generador Z y uno X se solapan en exactamente dos qubits o en ninguno, así que conmutan.
- **Redundancia:** el producto de todos los generadores Z es la identidad, y lo mismo con los X. Quitando uno de cada tipo quedan L² − 1 de cada uno, 2L² − 2 en total, y el código codifica 2L² − (2L² − 2) = **2 qubits**.
- **Parámetros: [[2L², 2, L]]** (enunciado explícitamente).
- **Detección:** los X se detectan con los generadores Z de las caras (un X afecta a las dos caras vecinas; una cadena de X muestra sus extremos). Un lazo cerrado de X que es producto de generadores de vértice está en el estabilizador: no se detecta y es inofensivo. Los operadores lógicos no triviales son lazos cerrados que dan la vuelta al toro con paridad impar sobre alguna línea; el lazo más corto mide L, que es la distancia. Por eso se llama «topológico». La palabra «anyón» no aparece.
- **Corrección:** X y Z por separado, emparejando los extremos del síndrome por emparejamiento perfecto de peso mínimo (algoritmo *blossom* de Edmonds). Funciona bien por debajo de ≈ 10 % de tasa de ruido con errores X, Y, Z independientes y equiprobables; el punto de equilibrio casi no cambia con L, pero el error lógico baja más rápido con L grande. El código es muy degenerado (el síndrome solo revela extremos).

## otras familias (`.../other-code-families`)

- **Códigos de superficie:** el toroidal recortado a un parche plano, con bordes «rugosos» arriba y abajo y «lisos» a los lados, eliminando los términos de qubits ausentes. La versión plana codifica **un** qubit. Los errores no triviales no detectables son cadenas de izquierda a derecha (X) o de arriba a abajo (Z).
- **Superficie rotada:** corte diagonal (diagrama girado 45°); usa menos qubits que la forma sin rotar (ejemplo de distancia 5).
- **Códigos de color:** generalizaciones geométricas del código de Steane; son CSS cuyas caras se pueden colorear con 3 colores. Ejemplo: un grafo de 19 vértices da [[19,1,5]]. Los generadores X y Z actúan sobre los mismos conjuntos de qubits, lo que ayuda a la tolerancia a fallos (lección siguiente).
- **«Código gross»:** presentado como un código estabilizador reciente [[144,12,12]] parecido al toroidal, con estabilizadores de peso 6; no se nombra la construcción (bivariate bicycle). Remite al Error Correction Zoo (errorcorrectionzoo.org).
- No aparecen: GKP, gato u otros códigos bosónicos, códigos concatenados (más allá de Shor), códigos de subsistema ni un tratamiento general de LDPC cuántico.

## Verificación por simulación

`../09_css_toricos.py` (fuerza bruta sobre GF(2), sin Qiskit): Shor [[9,1,3]] CSS, Steane [[7,1,3]] CSS, código de 5 qubits [[5,1,3]] **no CSS**, repeticiones [[3,1,1]] CSS, y el toroidal [[8,2,2]] (L=2) y [[18,2,3]] (L=3) con 2L² − 2 generadores independientes, como dice el curso. El decodificador por emparejamiento y el umbral de ≈ 10 % **no** se verificaron.

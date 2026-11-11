# Lección 4 — Fault-tolerant quantum computing

Base: `https://quantum.cloud.ibm.com/learning/en/courses/foundations-of-quantum-error-correction/fault-tolerant-quantum-computing/`
Leída 2026-11-11 (resumen de un subagente; paráfrasis). Las cuatro páginas y la del examen se leyeron completas; los diagramas (SVG) no se vieron, solo sus pies de figura. **Sin código ni versión de Qiskit.**

## introducción (`.../introduction`)

Puertas, mediciones y preparaciones de estado son imperfectas, y los pasos de corrección de errores pueden introducir errores nuevos. Los qubits lógicos **nunca deben decodificarse** durante el cálculo (quedarían sin protección). Anticipa el teorema del umbral: por debajo de un umbral de ruido se pueden hacer cálculos arbitrariamente grandes de forma fiable en teoría; el umbral depende del código y de los «gadgets», no del tamaño del circuito. Esquema: modelos de ruido, propagación de errores, puertas transversales (con un límite fundamental) y estados mágicos.

## enfoque (`.../approach-to-fault-tolerance`)

- Ejemplo guía: un circuito de teleportación con preparación de e-bit. Casi todo puede fallar: preparación de estados, puertas, mediciones y decoherencia en reposo. La computación clásica se supone perfecta (p. ej. un decodificador de emparejamiento perfecto para el código de superficie).
- **Modelo de ruido:** el estocástico independiente (errores independientes en cada ubicación del circuito, sin correlaciones). El curso lo llama línea base y dice que los dispositivos reales tienen correlaciones; una relajación mantiene la independencia de las ubicaciones pero permite errores correlacionados dentro de cada una.
- **Metodología:** cada preparación, puerta o medición es un «gadget» sobre qubits físicos; la corrección se ejecuta repetida y en paralelo porque se acumula entropía.
- Pregunta clave: «¿esto realmente ayuda?». Por encima del umbral el esquema puede empeorar las cosas, como el código de Shor de 9 qubits por encima de su punto de equilibrio.

## control de la propagación de errores (`.../controlling-error-propagation`)

- Es una carrera entre errores y corrección. Incluso una puerta de dos qubits perfecta propaga errores: un X en el control antes de un CNOT actúa como X en ambos después; Z en el objetivo se propaga de forma análoga. Un CNOT ruidoso puede crear errores correlados de dos qubits. Hay que gestionarlo.
- **Puertas transversales:** gadget de profundidad uno, producto tensorial que toca a lo sumo una posición física por bloque de código. CNOT transversal entre bloques vale para cualquier código CSS; las Pauli son transversales en cualquier código estabilizador. Shor: X y Z lógicos de peso 3. **Steane** (y todos los códigos de color) admite **todos los Clifford** transversales: H lógica = H transversal, S lógica = S† transversal. T no es transversal en Steane (otros códigos sí la permiten). Un gadget transversal no propaga errores dentro de un bloque.
- **Teorema de Eastin–Knill:** para todo código con distancia ≥ 2, las puertas lógicas transversales forman un conjunto discreto salvo fase global, así que no son universales. La demostración no se da (usa grupos de Lie).
- **Estados mágicos:** S es Clifford y T no; con una copia de T|+⟩, una medición en base estándar y puertas controladas clásicamente, un circuito Clifford implementa T (teleportación de puerta simplificada); si la medición da 1 se aplica una S extra, porque S T† = T. La misma idea con S|+⟩ y una Z da S. Los errores de preparación del estado mágico no se propagan al cálculo; hacen falta estados mágicos codificados.
- **Destilación:** varios estados mágicos codificados ruidosos entran en un destilador; todos menos una salida se miden; cualquier resultado 1 obliga a reiniciar; todo ceros da un estado menos ruidoso que puede alimentar otro destilador. Típicamente un codificador de código estabilizador (p. ej. el de 5 qubits) al revés, solo con Clifford. El coste se dice «extremadamente alto» a veces, pero el curso lo califica de «no tan claro». Se nombran deformación y cambio de código como alternativas.
- **Extracción de síndrome tolerante:** los circuitos de estimación de fase de la Lección 2 **no** lo son. Shor usa un estado gato de peso n y repeticiones; Steane solo vale para CSS y propaga los errores a propósito a un espacio de trabajo que se mide; Knill lo extiende a cualquier estabilizador con teleportación. (Banderas/ancillas verificadas: no se mencionan.)

## teorema del umbral (`.../threshold-theorem`)

- **Enunciado informal:** un circuito de tamaño N se puede implementar con alta precisión con un circuito ruidoso si la probabilidad de error por ubicación está por debajo de un p_th fijo y distinto de cero; el tamaño crece como O(N log^c N), c > 0. El umbral no depende de N. Se demuestra para el modelo independiente y para modelos correlados más generales; es un resultado teórico cuya técnica no da directamente un método práctico.
- **Argumento heurístico (Steane):** si p > 1/N es probable que haya un error en alguna parte. El error lógico por ubicación es a lo sumo C p², con C dependiente del código y los gadgets pero no de N: p_th = 1/C. Por encima del umbral puede empeorar (como Shor sobre ≈ 3,23 %).
- **Concatenación:** codificar de nuevo el circuito tolerante; tras k niveles el error lógico queda acotado por (Cp)^(2^k − 1) p, doblemente exponencial en k, mientras el tamaño crece solo exponencialmente en k.
- **Cifras:** para Steane con destilación el umbral es «minúsculo» y probablemente inalcanzable; para códigos de superficie con gadgets de última generación el curso estima **≈ 0,1 % a 1 %**. Espera que los umbrales suban y el ruido físico baje, y dice que la tolerancia a fallos a gran escala «no ocurrirá de la noche a la mañana».
- Sin estado del hardware actual (no usa NISQ, ni cuenta de qubits, ni dice si hoy se está por encima o por debajo del umbral).

## examen (`.../exam`)

20 preguntas, mínimo 16 aciertos (80 %); se hace en IBM Training con un enlace «Launch exam»; sin límite de tiempo declarado; insignia IBM (nivel avanzado según el texto alternativo de la imagen) por Credly al correo del registro; tras dos intentos fallidos se bloquea temporalmente. No lo he hecho.

## Verificación por simulación

`../10_tolerancia_fallos.py`: propagación en CNOT; H, S† y CNOT transversales de Steane son lógicas y T^⊗7 no; T por teleportación con T|+⟩ (fidelidad 1 en m = 0 y m = 1); concatenación del código de Shor en el modelo de capacidad de código, con la cota (Cp)^(2^k−1)p con C = 36 cumplida. No se simuló la destilación, la extracción tolerante de síndrome ni el teorema a nivel de circuito.

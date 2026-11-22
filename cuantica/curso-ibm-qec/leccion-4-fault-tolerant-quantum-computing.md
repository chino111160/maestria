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


## Relectura directa (2026-11-22)

Releí las cuatro páginas yo mismo con el navegador integrado (introducción, `approach-to-fault-tolerance` ≈ 6 700 caracteres, `controlling-error-propagation` ≈ 19 500, `threshold-theorem` ≈ 8 200; el vídeo, los circuitos de gadgets, de destilación y de extracción de síndrome son imágenes que no veo, y la extracción pierde exponentes). El resumen anterior se confirma. Añadidos de la relectura:
- Supuestos: los cálculos clásicos son perfectos; ruido estocástico independiente como línea base (y variantes donde solo las ubicaciones son independientes); los qubits lógicos «nunca se exponen» y la corrección de errores se hace con frecuencia y en paralelo porque se acumula entropía.
- Los Paulis de un código estabilizador son transversales; para el Shor la página da X lógico = Z⊗I⊗I⊗Z⊗I⊗I⊗Z⊗I⊗I y Z lógico = X⊗X⊗X⊗I… (ambos de peso 3, el mínimo). Eastin–Knill se enuncia para distancia ≥ 2 (el conjunto de puertas transversales es discreto) y se justifica solo con la idea intuitiva.
- Destilación: ≥ 5 entradas ruidosas («cuatro más»), el circuito destilador es el codificador de un código estabilizador al revés (p. ej. el de 5 qubits), se mide todo menos un bloque y se reinicia si algún resultado es 1; los estados iniciales se preparan sin tolerancia a fallos. Alternativas: deformación y cambio de código.
- Extracción de síndrome: Shor (estado gato, repetida), Steane (solo CSS, propaga los errores a un espacio de trabajo) y Knill (teleportación, para cualquier estabilizador).
- Teorema del umbral: tamaño O(N log^c N); la cota p_k = (Cp)^(2^k − 1) p con p_th = 1/C; el tamaño crece de forma exponencial simple con k; umbral minúsculo para Steane con destilación y ≈ 0,1 % a 1 % para superficie con gadgets de última generación.

## Verificación por simulación (relectura)

`../elementos/47_tolerancia_a_fallos.py` (NumPy, vectores y matrices densas):
- **Respaldado:** (1) En un CNOT, X en el control pasa a XX y Z en el objetivo a ZZ (Z en el control y X en el objetivo no se propagan). (2) Con la codificación de la página del Shor, ZIIZIIZII intercambia |0_L⟩ y |1_L⟩ y XXXIIIIII actúa como Z lógico; ningún Pauli de peso 1 o 2 es a la vez no detectado y no trivial (el mínimo es 3). (3) Steane: H^⊗7 es H lógica, S†^⊗7 es S lógica y S^⊗7 es S† lógica, T^⊗7 saca el estado del espacio de código, y el CNOT transversal entre dos bloques es el CNOT lógico. (4) T por teleportación: con T|+⟩, CNOT (control el dato, objetivo la magia) y medida de la magia, el resultado 0 da T|ψ⟩ y el 1 da T†|ψ⟩ salvo fase, que S corrige (S T† = T); S|+⟩ con corrección Z da S|ψ⟩; ambos resultados con probabilidad 1/2. (5) Destilación con el código de 5 qubits: la entrada pura del tipo T da probabilidad de aceptar 1/6 y salida pura; con ruido ε el error de salida es ≈ 5 ε² (cociente 5,1 con ε = 0,01), como en la fórmula de Bravyi y Kitaev. (6) Shor: la medida de Z^⊗4 con un estado gato de 4 qubits (un CZ por qubit del gato) da la paridad correcta y un fallo de Pauli en un qubit del gato alcanza a lo sumo un qubit de datos. (7) La iteración p → C p² da exactamente (Cp)^(2^k − 1) p y por encima de 1/C concatenar empeora (p = 0,02 con C = 100 pasa a 655 en cuatro niveles).
- **Matices:** (a) El destilador de 5 qubits que cita la página destila el estado **T-type** (autoestado del Clifford de orden 3, vector de Bloch (1,1,1)/√3), no el T|+⟩ con el que se implementa la puerta T: con T|+⟩ ruidoso la longitud del vector de Bloch de salida apenas cambia (0,7924 frente a 0,8000 con ε = 0,1; 0,974 frente a 0,960 con ε = 0,02), sin la mejora cuadrática. Para T|+⟩ se usa el Reed–Muller de 15 qubits (el 35 ε³ verificado en el paso 43). La página lo dice como ejemplo («potencialmente») y no afirma lo contrario. (b) En la extracción de Steane el estado del ancilla importa: con |+_L⟩ los datos quedan con fidelidad 1 tras corregir, con |0_L⟩ el resultado de medida revela el estado lógico y la fidelidad baja a 0,36 o 0,64 (la superposición se destruye); no veo el circuito de la página para saber cuál usa. (c) El sobrecoste de la concatenación g^k con k ≈ log log N es del orden de (log N)^(log g), como dice la página, pero con un entero de niveles por escalón.
- **Errores o inexactitudes de la página:** ninguno encontrado en lo calculable.
- **No verificado:** el teorema de Eastin–Knill (solo lo intuitivo), O(N log^c N) como demostración, el valor del umbral del Steane con destilación y de la superficie (0,1 % a 1 %), la corrección de errores de Knill, la repetición del estado gato y las figuras.

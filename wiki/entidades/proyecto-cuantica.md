---
tipo: entidad
modulo: []
tags: [cuantica, computacion-cuantica, proyecto, qiskit, cirq, pennylane, personal]
fecha_creacion: 2026-10-29
fecha_actualizacion: 2026-11-11
fuentes: 0
estado: pendiente
---

# Proyecto de computación cuántica (`cuantica/`)

Proyecto nuevo del usuario sobre computación cuántica, en la carpeta `cuantica/` de la raíz del vault. Es un proyecto **personal**, programado en **Qiskit, Cirq y/o PennyLane**. Se versiona en este repo (no está en `.gitignore`).

## Estado

La carpeta se creó el 2026-10-29 y está vacía; todavía no hay fuentes que ingerir. Esta página existe para que el proyecto quede registrado en el wiki y Claude lo reconozca en próximas sesiones. Cuando haya material (código, notas, papers), se ingiere una fuente a la vez como el resto del vault y esta página se amplía: objetivo, alcance, herramientas y resultados.

## Páginas de conceptos asociadas

- [[conceptos/mecanica-cuantica-basica]] (2026-11-11) — qubit, puertas, entrelazamiento, medición; fundamentos sin fuente cruda.
- [[conceptos/programacion-cuantica-circuitos]] (2026-11-11) — modelo de circuito, estado de Bell en Qiskit/Cirq/PennyLane (ejecutado), algoritmos variacionales y parameter-shift.

## Objetivo y alcance (definidos 2026-11-11)

- **Objetivo:** aprender los fundamentos de la computación cuántica con ejercicios graduales. Sin vínculo obligatorio con la tesis.
- **Ejecución:** solo simuladores locales (sin cuentas ni hardware real). Límite práctico ~30 qubits con vector de estado.
- **Frameworks:** Qiskit, Cirq y PennyLane según convenga; la comparación entre ellos es secundaria (ver [[conceptos/programacion-cuantica-circuitos]]).

### Ruta de aprendizaje propuesta (a confirmar con el usuario)

1. Qubit, puertas de un qubit y esfera de Bloch (verificar con vector de estado).
2. Dos qubits: CNOT, estado de Bell, entrelazamiento.
3. Algoritmos pequeños: Deutsch-Jozsa, teleportación, Grover.
4. QFT y estimación de fase; idea de Shor.
5. Variacionales: VQE y QAOA con PennyLane (gradientes).
6. Ruido: simulación con canales de ruido y mitigación básica.

Cada paso sería un script o notebook en `cuantica/` y, al terminarlo, se ingiere como fuente y se enlaza a las páginas de conceptos.

## Avance

- **2026-11-11:** entorno creado en `cuantica/.venv` (ignorado en git; versiones fijadas en `cuantica/requirements.txt`: qiskit 2.6.2, qiskit-aer 0.18.2, cirq-core 1.7.0, pennylane 0.45.1, matplotlib 3.11.2). Paso 1 hecho: `cuantica/01_qubit_bloch.py` verifica con vector de estado exacto las puertas X, H, S, Ry, la fase relativa (|+> vs. |->), la unitariedad (HH = I) y que Rz sobre |0> es fase global. Salida coherente con [[conceptos/mecanica-cuantica-basica]].
- Ejecutar con `cuantica/.venv/Scripts/python cuantica/01_qubit_bloch.py`.
- **2026-11-11, paso 2:** `cuantica/02_bell_entrelazamiento.py` verifica los cuatro estados de Bell (entropía de entrelazamiento 1 bit frente a 0 en el estado producto |+>|+>), las correlaciones de Phi+ (ZZ=+1, XX=+1, YY=−1, ZX=0), la no-señalización (marginales 50/50) y el muestreo (solo 00 y 11, también tras medir en base X). Detalle de endianness: Qiskit etiqueta |q1 q0>; el script reordena a |q0 q1>.
- **2026-11-11, paso 3:** `cuantica/03_algoritmos_pequenos.py`. Deutsch-Jozsa (n=3): P(000)=1 para f constante y 0 para balanceada, con una sola consulta. Teleportación (medición diferida con CX y CZ controladas): fidelidad de Bob 0,5 sin corrección y 1,0 con ella. Grover (n=3, marcado |101>): P(marcado) = 0,125 / 0,781 / 0,945 / 0,330 / 0,012 para k=0..4, idéntico a sin²((2k+1)θ); el óptimo es k=2 y pasarse empeora.

## Pendiente

- Confirmar o ajustar la ruta de aprendizaje y el orden.
- Paso 4: QFT y estimación de fase; idea de Shor.
- Si más adelante se quiere conectar con automatización + IA (M3/M4/M7) o SynchroCity (QUBO/QAOA del control semafórico), se añade como etapa final; hoy es solo una opción.

## Nota sobre versionado

El código y las notas de `cuantica/` se versionan en este repositorio. Ignorar siempre los entornos virtuales (`.venv/`), cachés y resultados pesados (ya cubiertos por `.gitignore`).

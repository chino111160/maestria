---
tipo: concepto
modulo: [M3, M4]
tags: [cuantica, programacion-cuantica, qiskit, cirq, pennylane, circuitos]
fecha_creacion: 2026-11-11
fecha_actualizacion: 2026-11-11
fuentes: 2
estado: activo
---

# Programación cuántica: modelo de circuito y los tres frameworks

Continuación de [[conceptos/mecanica-cuantica-basica]] para el proyecto [[entidades/proyecto-cuantica|`cuantica/`]]. **El código de esta página se ejecutó el 2026-11-11** (primero en un entorno temporal, luego en `cuantica/.venv`) con las versiones indicadas abajo. Fuente externa: la Lección 1 del curso [[entidades/curso-ibm-basics-of-quantum-information|«Basics of quantum information» de IBM]] respalda el uso de `Statevector` y `Operator` de `qiskit.quantum_info`; el curso muestra Qiskit 2.2.3 y estas páginas se probaron con 2.6.2. El resto (comparación con Cirq y PennyLane, variacionales, limitaciones) es conocimiento general y no está respaldado por esa lección; el repaso del 2026-11-11 (ver «Repaso final») marca qué se comprobó ejecutando código y qué se respalda con Preskill 2018.

## 1. El modelo de circuito

Un programa cuántico típico es una receta de cuatro pasos:

1. **Registro** de `n` qubits, todos en `|0…0⟩`.
2. **Circuito**: secuencia de puertas (unitarias) sobre uno o dos qubits. Una puerta de varios qubits es un producto tensorial / puerta controlada.
3. **Medición** de algunos o todos los qubits a bits clásicos.
4. **Repetición** (*shots*) y análisis clásico del histograma de resultados.

Es el mismo flujo de [[conceptos/mecanica-cuantica-basica]] (evolución unitaria + medición probabilística) hecho código. Tres variantes de salida, según lo que se necesite:

- **Muestras / conteos** (`counts`): lo que daría hardware real.
- **Vector de estado** (`statevector`): amplitudes exactas; solo en simulador, imposible en hardware. Útil para depurar.
- **Valor esperado** `⟨ψ|O|ψ⟩` de una observable `O`: la base de los algoritmos variacionales.

## 2. Los tres frameworks

| | **Qiskit** (IBM) | **Cirq** (Google) | **PennyLane** (Xanadu) |
|---|---|---|---|
| Enfoque | Circuitos + transpilación a hardware IBM, ecosistema amplio | Control fino de circuitos y *moments*, orientado a hardware NISQ de Google | **Cómputo diferenciable**: QNodes integrados con autograd/PyTorch/JAX |
| Unidad central | `QuantumCircuit` | `cirq.Circuit` + qubits (`LineQubit`, `GridQubit`) | `@qml.qnode` sobre un `device` |
| Estilo | Imperativo: `qc.h(0)` | Declarativo: lista de operaciones | Función de Python que devuelve una medición |
| Mejor para | Aprender, ejecutar en hardware IBM, primitivas `Sampler`/`Estimator` | Circuitos de bajo nivel, ruido, estudio de topologías | **QML**, VQE/QAOA con optimizadores, gradientes |
| Versión probada | `qiskit 2.6.2` + `qiskit-aer 0.18.2` | `cirq-core 1.7.0` | `pennylane 0.45.1` |

PennyLane es además un meta-framework: puede ejecutar sobre dispositivos de Qiskit o Cirq mediante *plugins*, así que no son excluyentes.

## 3. El mismo circuito en los tres: estado de Bell

H sobre el qubit 0 + CNOT(0→1) + medición. Resultado esperado: ~50 % `00`, ~50 % `11`, nunca `01` ni `10`.

**Qiskit**

```python
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler

qc = QuantumCircuit(2, 2)
qc.h(0); qc.cx(0, 1); qc.measure([0, 1], [0, 1])
res = StatevectorSampler(seed=1).run([qc], shots=1000).result()
print(res[0].data.c.get_counts())   # {'11': 493, '00': 507}
```

**Cirq**

```python
import cirq

q0, q1 = cirq.LineQubit.range(2)
c = cirq.Circuit(cirq.H(q0), cirq.CNOT(q0, q1), cirq.measure(q0, q1, key="m"))
r = cirq.Simulator(seed=1).run(c, repetitions=1000)
print(dict(r.histogram(key="m")))   # {0: 494, 3: 506}  (enteros: 3 = 0b11)
```

**PennyLane**

```python
import pennylane as qml

dev = qml.device("default.qubit", wires=2)

@qml.qnode(dev)
def bell():
    qml.Hadamard(wires=0); qml.CNOT(wires=[0, 1])
    return qml.probs(wires=[0, 1])

print(bell())   # [0.5 0.  0.  0.5]  (probabilidades exactas, no muestras)
```

### Diferencias que sorprenden al empezar

- **Orden de bits (endianness):** Qiskit es *little-endian* (el qubit 0 es el bit menos significativo de la cadena, `'q1q0'`); Cirq y PennyLane muestran el qubit 0 primero (big-endian). Con un circuito simétrico como Bell no se nota; con otro, sí (comprobado el 2026-11-11 aplicando solo una X al qubit 0: Qiskit da `'01'`, Cirq el vector de bits `[1 0]` (entero 2) y PennyLane `[0 0 1 0]`). Fuente frecuente de errores al comparar frameworks. La Lección 3 del curso de IBM confirma la convención de Qiskit (qubit 0 arriba en el diagrama y a la derecha en la cadena) y la califica de «fuente frecuente de confusión».
- **Formato del histograma:** Qiskit devuelve cadenas (`'11'`), Cirq enteros (`3`), PennyLane un vector de probabilidades de tamaño `2ⁿ`.
- **API de Qiskit 2.x:** las primitivas (`Sampler`, `Estimator`) son la vía recomendada; el antiguo `execute()` y `qiskit.Aer` directo ya no son la forma actual. Código de tutoriales antiguos suele fallar: revisar la versión.
- **Muestras vs. exacto:** PennyLane con `probs` o `expval` devuelve el valor exacto en simulador; con `shots=N` en el dispositivo devuelve estimaciones ruidosas, igual que el hardware.

## 4. Algoritmos variacionales (el puente a IA y optimización)

En la era NISQ el patrón dominante es **híbrido cuántico-clásico**:

```
Parámetros θ ──► circuito parametrizado U(θ) ──► medir ⟨O⟩ = costo C(θ)
      ▲                                                  │
      └────── optimizador clásico (gradiente, COBYLA, Adam) ◄──┘
```

- **VQE** (*Variational Quantum Eigensolver*): minimiza `⟨ψ(θ)|H|ψ(θ)⟩` para hallar el estado de menor energía.
- **QAOA**: circuito de capas alternas (costo + mezclador) para problemas combinatorios expresados como QUBO / Ising.
- **QML / clasificadores cuánticos**: circuito parametrizado como "modelo" entrenado igual que una red neuronal.

**Gradientes:** como el circuito corre en hardware, no se puede derivar por retropropagación. Se usa la regla *parameter-shift*: para una rotación `R(θ)=exp(−iθP/2)`, `∂C/∂θ = [C(θ+π/2) − C(θ−π/2)]/2`. Comprobación ejecutada en PennyLane:

```python
import pennylane as qml, pennylane.numpy as pnp
dev = qml.device("default.qubit", wires=2)

@qml.qnode(dev, diff_method="parameter-shift")
def f(t):
    qml.RY(t, wires=0)
    return qml.expval(qml.PauliZ(0))     # f(t) = cos t

t = pnp.array(0.5, requires_grad=True)
print(f(t), qml.grad(f)(t))   # 0.8776  -0.4794  (= -sin 0.5, coincide con el análisis)
```

Por eso PennyLane es el natural para [[conceptos/fundamentos-de-optimizacion|optimización]] y aprendizaje automático: trata el circuito como una función diferenciable más.

## 5. Limitaciones prácticas del estado actual

- **Simulación clásica:** el vector de estado ocupa `2ⁿ` complejos (16 B c/u en doble precisión): ~16 GB a 30 qubits. Simular más de ~30–35 qubits con estado completo no es práctico en un portátil.
- **Hardware real:** ruido, conectividad limitada de qubits, profundidad de circuito acotada por el ruido (Preskill 2018: regla ingenua de ~1000 puertas de dos qubits, y profundidades «menores de 100, quizá mucho menos» para NISQ; ver [[entidades/fuentes-nisq-ruido-y-matrices-de-densidad]]). Un circuito "bonito" se **transpila** (se reescribe a las puertas y topología nativas), lo que puede aumentar su profundidad.
- **Barren plateaus:** en circuitos variacionales grandes los gradientes pueden volverse exponencialmente pequeños, y el entrenamiento se estanca (conocimiento general; ninguna fuente leída lo trata).
- **Sin ventaja demostrada** para QAOA y VQE en NISQ (Preskill 2018: «nadie lo sabe»); para control/ML es generalización mía. Ver [[conceptos/mecanica-cuantica-basica]].

## 6. Cómo se conecta con la maestría

- **Tesis / SynchroCity:** un problema como asignar fases a semáforos puede codificarse como QUBO y probarse con QAOA en simulador, comparándolo contra los métodos clásicos de [[conceptos/programacion-entera-y-modelado-logico]] y [[conceptos/algoritmos-metaheuristicos-optimizacion]]. Como hipótesis de exploración, no como afirmación de ventaja.
- **M4:** los clasificadores cuánticos de PennyLane comparten ciclo de entrenamiento con [[conceptos/modelos-de-clasificacion-y-regresion]].
- **M7:** el control de un qubit mediante pulsos es un problema de control óptimo sobre un sistema lineal-unitario ([[conceptos/espacio-de-estados]]).

## Entorno para el proyecto

Por convención del vault, el entorno virtual vive dentro de `cuantica/` y se ignora en git (`.venv/`). Instalación sugerida:

```bash
python -m venv cuantica/.venv
cuantica/.venv/Scripts/python -m pip install qiskit qiskit-aer cirq-core pennylane
```

(El entorno de las pruebas iniciales de esta página fue temporal; los scripts de `cuantica/` ya usan `cuantica/.venv`.)

## Repaso final (2026-11-11)

- **Comprobado ejecutando:** los tres códigos de Bell (resultados citados), el orden de bits (X sobre el qubit 0 en los tres frameworks), la regla parameter-shift (cos t → −sin t), y el tamaño del vector de estado (2³⁰ × 16 B ≈ 17 GB; «16 GB» en la sección 5 es 16 GiB).
- **Respaldado por fuente:** el uso de `Statevector` y `Operator` y la convención de Qiskit (curso de IBM), y los límites de profundidad y la incertidumbre sobre QAOA/VQE (Preskill 2018, lectura parcial).
- **Conocimiento general sin fuente leída:** la tabla comparativa de frameworks («mejor para» es opinión), que Qiskit 2.x deje atrás `execute()`, la definición de VQE y QAOA, los barren plateaus, que la transpilación puede aumentar la profundidad, y las conexiones con la maestría.

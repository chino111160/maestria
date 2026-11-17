"""Paso 12: relajacion T1 y desfase T2 (Krantz et al. 2019 + documentacion de Qiskit Aer 0.18.2).

Se verifica con matrices exactas y contra Qiskit Aer:
  1. Amortiguamiento de amplitud (Kraus de la doc de Aer) : poblacion e^{-t/T1} y coherencia e^{-t/2T1}.
  2. Desfase puro: coherencia e^{-t/Tphi} con la poblacion intacta.
  3. Composicion: 1/T2 = 1/(2 T1) + 1/Tphi (Krantz, ec. 42) y el limite T2 <= 2 T1.
  4. Aer: amplitude_damping_error y thermal_relaxation_error reproducen mi modelo; y se resuelve la
     inconsistencia de la doc sobre 'excited_state_population' (|0> o |1>?).
  5. Lo que Krantz advierte: con ruido 1/f la caida de fase es gaussiana, no exponencial.
NO se simula: medida de T1/T2 con pulsos (Ramsey, Hahn), ruido de flujo, Lindblad.
"""
import numpy as np
from qiskit_aer.noise import (amplitude_damping_error, phase_damping_error,
                              thermal_relaxation_error)
from qiskit.quantum_info import SuperOp

I2 = np.eye(2, dtype=complex)
E = lambda a, b: np.outer(np.eye(2)[a], np.eye(2)[b]).astype(complex)


def aplicar(K, r):
    return sum(A @ r @ A.conj().T for A in K)


def ad_kraus(a):                      # Kraus de amplitude_damping_error con p1 = 0 (doc de Aer)
    return [np.array([[1, 0], [0, np.sqrt(1 - a)]], dtype=complex),
            np.array([[0, np.sqrt(a)], [0, 0]], dtype=complex)]


def pd_kraus(b):                      # Kraus de phase_damping_error (doc de Aer): A0, A2
    return [np.array([[1, 0], [0, np.sqrt(1 - b)]], dtype=complex),
            np.array([[0, 0], [0, np.sqrt(b)]], dtype=complex)]


plus = np.array([[0.5, 0.5], [0.5, 0.5]], dtype=complex)        # |+><+|
T1, Tphi = 100.0, 150.0
T2 = 1 / (1 / (2 * T1) + 1 / Tphi)

# ---------------------------------------------------------------- 1. amplitud
print("== 1. Amortiguamiento de amplitud con a = 1 - exp(-t/T1) ==")
for t in (10.0, 50.0, 200.0):
    a = 1 - np.exp(-t / T1)
    p = aplicar(ad_kraus(a), E(1, 1))[1, 1].real
    c = abs(aplicar(ad_kraus(a), plus)[0, 1]) / 0.5
    print(f"  t={t:>5}: P(|1>)={p:.4f} (e^-t/T1={np.exp(-t / T1):.4f})   coherencia x{c:.4f} (e^-t/2T1={np.exp(-t / (2 * T1)):.4f})")

# ---------------------------------------------------------------- 2. desfase
print("\n== 2. Desfase puro con b = 1 - exp(-2 t/Tphi) ==")
for t in (10.0, 50.0, 200.0):
    b = 1 - np.exp(-2 * t / Tphi)
    out = aplicar(pd_kraus(b), plus)
    print(f"  t={t:>5}: coherencia x{abs(out[0, 1]) / 0.5:.4f} (e^-t/Tphi={np.exp(-t / Tphi):.4f})   poblaciones intactas: {np.allclose(np.diag(out), [0.5, 0.5])}")
print("  (en el Kraus de fase de la doc de Aer la coherencia se multiplica por sqrt(1-b) = e^-t/Tphi con este b)")

# ---------------------------------------------------------------- 3. composicion
print("\n== 3. Composicion: 1/T2 = 1/(2T1) + 1/Tphi ==")
print(f"  T1={T1}, Tphi={Tphi} -> T2 = {T2:.3f}  (limite 2*T1 = {2 * T1})")
for t in (10.0, 50.0, 200.0):
    a = 1 - np.exp(-t / T1)
    b = 1 - np.exp(-2 * t / Tphi)
    r = aplicar(pd_kraus(b), aplicar(ad_kraus(a), plus))
    print(f"  t={t:>5}: coherencia {abs(r[0, 1]) / 0.5:.4f} vs e^-t/T2 = {np.exp(-t / T2):.4f}")
T2_sin_fase = 1 / (1 / (2 * T1) + 0)
print(f"  sin desfase puro (Tphi -> inf): T2 = {T2_sin_fase} = 2*T1 (Krantz: 'T2 nunca mayor que 2T1')")

# ---------------------------------------------------------------- 4. contra Aer
print("\n== 4. Contra Qiskit Aer 0.18.2 ==")
S = lambda err: SuperOp(err.to_quantumchannel()).data
S_mio = lambda K: sum(np.kron(A.conj(), A) for A in K)           # orden de Qiskit: vec por columnas
a = 0.2
print("  amplitude_damping_error(0.2) == mis Kraus :", np.allclose(S(amplitude_damping_error(a)), S_mio(ad_kraus(a))))
b = 0.3
print("  phase_damping_error(0.3) == mis Kraus     :", np.allclose(S(phase_damping_error(b)), S_mio(pd_kraus(b))))

# inconsistencia de la doc: excited_state_population, p1 = 0.2 aplicado muchas veces a |0>
err = amplitude_damping_error(0.5, excited_state_population=0.2)
ch = err.to_quantumchannel()
sup = np.array(SuperOp(ch).data)
vec = E(0, 0).reshape(-1, order="F")
for _ in range(60):
    vec = sup @ vec
rho_eq = vec.reshape(2, 2, order="F")
print("  estado estacionario con p=0.2, a=0.5:", np.round(np.diag(rho_eq).real, 3),
      "-> p es la poblacion de |1> en equilibrio" if abs(rho_eq[1, 1].real - 0.2) < 1e-6 else "-> ¡p es la poblacion de |0>!")

# thermal_relaxation_error: ¿que parametros usa para (t1, t2, tiempo)?
t = 30.0
tr = thermal_relaxation_error(T1, T2, t)
sup = np.array(SuperOp(tr.to_quantumchannel()).data)
pop = (sup @ E(1, 1).reshape(-1, order="F")).reshape(2, 2, order="F")[1, 1].real
coh = (sup @ plus.reshape(-1, order="F")).reshape(2, 2, order="F")[0, 1]
print(f"  thermal_relaxation_error(T1={T1}, T2={T2:.1f}, t={t}):")
print(f"     P(|1>) = {pop:.4f} vs e^-t/T1 = {np.exp(-t / T1):.4f}")
print(f"     coherencia x{abs(coh) / 0.5:.4f} vs e^-t/T2 = {np.exp(-t / T2):.4f}")
try:
    thermal_relaxation_error(T1, 2.5 * T1, t)
    print("  T2 = 2.5 T1: ACEPTADO (inesperado)")
except Exception as e:
    print("  T2 = 2.5 T1 -> error, como dice la doc (T2 <= 2 T1):", type(e).__name__)
tr2 = thermal_relaxation_error(T1, 1.5 * T1, t)                  # T1 < T2 <= 2T1: Kraus general
tr3 = thermal_relaxation_error(T1, 0.8 * T1, t)                  # T2 <= T1: reset + unitario mixto
print("  T1 < T2 <= 2 T1 aceptado (Kraus general):", tr2 is not None, "| T2 <= T1 aceptado (reset+unitario):", tr3 is not None)

# ---------------------------------------------------------------- 5. ruido 1/f
print("\n== 5. Caida gaussiana (ruido cuasi estatico) vs exponencial ==")
rng = np.random.default_rng(0)
sigma = 2 * np.pi * 0.004                                        # desintonia aleatoria por disparo (rad/us)
delta = rng.normal(0, sigma, 20000)
for t in (10.0, 50.0, 100.0, 200.0):
    visib = np.mean(np.cos(delta * t))                           # Ramsey promediado sobre disparos
    print(f"  t={t:>5}: visibilidad {visib:.4f}  gaussiana e^-(t sigma)^2/2 = {np.exp(-(t * sigma) ** 2 / 2):.4f}")
print("(modelo simplificado: desintonia estatica gaussiana por disparo, no un espectro 1/f completo)")
print("(Krantz: con ruido 1/f la fase cae como gaussiana y no se puede escribir exp(-t/T2) formalmente)")

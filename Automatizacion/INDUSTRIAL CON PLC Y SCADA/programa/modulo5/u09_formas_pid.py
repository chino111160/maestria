"""U9 — Escalamiento con SCP y conversión de parámetros PID entre Siemens y Rockwell."""
from plc import scp, FOPDT, PID

print("1) SCP: transmisor de presión PT-201, 0–10 bar, módulo configurado en cuentas 0..32767")
for raw in (0, 8192, 16384, 32767):
    print(f"   raw {raw:5d} -> {scp(raw, 0, 32767, 0.0, 10.0):6.3f} bar")
print("   Con módulos 1756/5069 se suele escalar en la propia configuración del módulo")
print("   (canal en unidades de ingeniería) y SCP queda para casos especiales.")

# Parámetros en la forma estándar (ISA, «dependiente»): Kc, Ti, Td
KC, TI_S, TD_S = 2.4, 90.0, 15.0
print("\n2) Un mismo controlador escrito en tres formas")
print(f"   Siemens PID_Compact (estándar):  Gain = {KC},  Ti = {TI_S} s,  Td = {TD_S} s")
print(f"   Rockwell PIDE dependiente:       Gain = {KC},  Ti = {TI_S / 60:.3f} min,  Td = {TD_S / 60:.3f} min")
ki_s, kd_s = KC / TI_S, KC * TD_S
print(f"   Forma independiente (paralela):  Kp = {KC},  Ki = Kc/Ti = {ki_s:.4f} 1/s = {ki_s * 60:.3f} 1/min,  "
      f"Kd = Kc·Td = {kd_s:.1f} s = {kd_s / 60:.3f} min")
print("   Errores típicos: Ti en segundos donde el bloque espera minutos -> integral 60 veces más lenta;")
print("   Ti en minutos (1.5) donde espera segundos -> integral 60 veces más rápida.")


class PIDParalelo:
    """u = Kp·e + Ki·∫e dt − Kd·d(PV)/dt (derivada sobre la PV, sin filtro para comparar)."""
    def __init__(self, kp, ki, kd, dt):
        self.kp, self.ki, self.kd, self.dt, self.i, self.pv_ant = kp, ki, kd, dt, 0.0, None

    def __call__(self, sp, pv):
        if self.pv_ant is None:
            self.pv_ant = pv
        e = sp - pv
        inc = self.ki * e * self.dt
        u = self.kp * e + self.i + inc - self.kd * (pv - self.pv_ant) / self.dt
        if 0.0 <= u <= 100.0:
            self.i += inc
        self.pv_ant = pv
        return min(max(u, 0.0), 100.0)


def lazo(ctrl):
    p = FOPDT(0.9, 150.0, 20.0, 1.0, y0=40.0, u0=40.0)
    ys = []
    for _ in range(900):
        ys.append(p.paso(ctrl(55.0, p.y)))
    return ys


y_std = lazo(PID(KC, TI_S, TD_S, dt=1.0, n=1e9))         # n muy grande = sin filtro derivativo
y_par = lazo(PIDParalelo(KC, ki_s, kd_s, 1.0))
y_mal = lazo(PIDParalelo(KC, KC / (TI_S / 60), kd_s, 1.0))  # Ti = 1.5 (minutos) cargado como si fueran segundos
dif = max(abs(a - b) for a, b in zip(y_std, y_par))
print(f"\n3) Verificación en un lazo simulado (SP 40 -> 55):")
print(f"   máxima diferencia entre forma estándar y paralela convertida: {dif:.2e} (iguales)")
print(f"   sobreimpulso con la conversión correcta: {max(y_std) - 55:5.2f}")
print(f"   sobreimpulso con Ti mal convertido:      {max(y_mal) - 55:5.2f}  <- integral 60 veces más fuerte")

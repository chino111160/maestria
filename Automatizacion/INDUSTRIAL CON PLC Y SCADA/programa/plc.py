"""plc.py — biblioteca didáctica del programa «Automatización, instrumentación y
control industrial con PLC y SCADA».

Emula en Python, de forma simplificada, las piezas que el curso usa en un PLC real:
escalamiento de señales, instrucciones IEC 61131-3 (TON, TOF, TP, CTU, R_TRIG, SR/RS),
sus equivalentes Rockwell (TON/RTO/CTU con bits EN-TT-DN), modelos de proceso
(tanque, primer orden con retardo), un PID con antiwindup, alarmas ISA-18.2,
compresión de históricos y el formato de trama Modbus TCP.

No reemplaza a TIA Portal ni a Studio 5000: sirve para entender qué hace cada
instrucción y probar ideas antes de llevarlas al PLC.
"""
import math
import socket
import socketserver
import struct
import threading

# ════════════════════════════════════════════════════════════════════════
# 1. Señales de campo y escalamiento
# ════════════════════════════════════════════════════════════════════════

def ma_a_ing(ma, lo, hi):
    """4–20 mA -> unidades de ingeniería (lineal, cero vivo en 4 mA)."""
    return lo + (ma - 4.0) / 16.0 * (hi - lo)


def ing_a_ma(x, lo, hi):
    return 4.0 + 16.0 * (x - lo) / (hi - lo)


def estado_namur(ma):
    """Clasifica una corriente según NAMUR NE43."""
    if ma <= 3.6:
        return "FALLA baja (<=3.6 mA: lazo abierto o sensor dañado)"
    if ma < 3.8:
        return "bajo rango (3.6–3.8 mA)"
    if ma <= 20.5:
        return "ok"
    if ma < 21.0:
        return "sobre rango (20.5–21 mA)"
    return "FALLA alta (>=21 mA)"


# Siemens S7-1200/1500: el rango nominal de una entrada analógica es 0..27648.
S7_NOMINAL = 27648
S7_SOBRERRANGO = 32511
S7_DESBORDE = 32767   # 7FFF: desborde o rotura de hilo (con diagnóstico activo)


def norm_x(minimo, valor, maximo):
    """NORM_X de Siemens: lleva un valor al rango 0.0..1.0."""
    return (valor - minimo) / (maximo - minimo)


def scale_x(minimo, valor, maximo):
    """SCALE_X de Siemens: lleva un 0.0..1.0 al rango de ingeniería."""
    return valor * (maximo - minimo) + minimo


def scp(entrada, in_min, in_max, out_min, out_max):
    """SCP de Rockwell (Scale with Parameters): una sola instrucción lineal."""
    return (entrada - in_min) * (out_max - out_min) / (in_max - in_min) + out_min


# Pt100 (IEC 60751, Callendar–Van Dusen para T >= 0 °C)
PT_A, PT_B = 3.9083e-3, -5.775e-7


def pt100_r(t, r0=100.0):
    return r0 * (1 + PT_A * t + PT_B * t * t)


def pt100_t(r, r0=100.0):
    """Inversa exacta de Callendar–Van Dusen (T >= 0 °C)."""
    return (-PT_A + math.sqrt(PT_A ** 2 - 4 * PT_B * (1 - r / r0))) / (2 * PT_B)


def caudal_dp(dp, dp_max, q_max, corte=0.0):
    """Caudal por presión diferencial (placa orificio): Q = Qmax·sqrt(dP/dPmax)."""
    frac = max(dp, 0.0) / dp_max
    q = q_max * math.sqrt(frac)
    return 0.0 if q < corte * q_max else q


# ════════════════════════════════════════════════════════════════════════
# 2. Instrucciones IEC 61131-3 (como en S7-1200 / Codesys)
# ════════════════════════════════════════════════════════════════════════

class TON:
    """Retardo a la conexión: Q = 1 cuando IN lleva PT segundos en 1."""
    def __init__(self, pt):
        self.pt, self.et, self.q = pt, 0.0, False

    def __call__(self, entrada, dt):
        self.et = min(self.et + dt, self.pt) if entrada else 0.0
        self.q = entrada and self.et >= self.pt
        return self.q


class TOF:
    """Retardo a la desconexión: Q sigue en 1 PT segundos después de que IN cae."""
    def __init__(self, pt):
        self.pt, self.et, self.q = pt, 0.0, False

    def __call__(self, entrada, dt):
        if entrada:
            self.et, self.q = 0.0, True
        elif self.q:
            self.et = min(self.et + dt, self.pt)
            self.q = self.et < self.pt
        return self.q


class TP:
    """Impulso: un flanco de subida en IN da un pulso de PT segundos."""
    def __init__(self, pt):
        self.pt, self.et, self.q, self._ant = pt, 0.0, False, False

    def __call__(self, entrada, dt):
        if entrada and not self._ant and not self.q:
            self.q, self.et = True, 0.0
        if self.q:
            self.et += dt
            if self.et >= self.pt:
                self.q = False
        self._ant = entrada
        return self.q


class R_TRIG:
    """Detector de flanco de subida (un solo ciclo en 1)."""
    def __init__(self):
        self._ant, self.q = False, False

    def __call__(self, clk):
        self.q = clk and not self._ant
        self._ant = clk
        return self.q


class CTU:
    """Contador ascendente IEC: cuenta flancos de CU; Q = CV >= PV; R pone CV = 0."""
    def __init__(self, pv):
        self.pv, self.cv, self.q, self._f = pv, 0, False, R_TRIG()

    def __call__(self, cu, r=False):
        flanco = self._f(cu)
        if r:
            self.cv = 0
        elif flanco:
            self.cv += 1
        self.q = self.cv >= self.pv
        return self.q


def SR(s, r, q):
    """Biestable con prioridad al SET."""
    return s or (q and not r)


def RS(s, r, q):
    """Biestable con prioridad al RESET (el preferido para marcha/paro)."""
    return (s or q) and not r


# ════════════════════════════════════════════════════════════════════════
# 3. Instrucciones Rockwell (Logix 5000): estructuras con bits EN/TT/DN
# ════════════════════════════════════════════════════════════════════════

class TON_AB:
    """TON de Logix: PRE y ACC en ms; bits EN (habilitado), TT (temporizando), DN (hecho)."""
    def __init__(self, pre_ms):
        self.PRE, self.ACC, self.EN, self.TT, self.DN = pre_ms, 0, False, False, False

    def __call__(self, rung, dt_ms):
        self.EN = rung
        if rung:
            self.ACC = min(self.ACC + dt_ms, self.PRE)
            self.DN = self.ACC >= self.PRE
        else:
            self.ACC, self.DN = 0, False
        self.TT = self.EN and not self.DN
        return self.DN


class RTO_AB(TON_AB):
    """RTO: como TON pero ACC se conserva cuando el renglón cae. Se borra con RES."""
    def __call__(self, rung, dt_ms):
        self.EN = rung
        if rung:
            self.ACC = min(self.ACC + dt_ms, self.PRE)
        self.DN = self.ACC >= self.PRE
        self.TT = self.EN and not self.DN
        return self.DN

    def RES(self):
        self.ACC, self.DN = 0, False


class CTU_AB:
    """CTU de Logix: cuenta transiciones falso->verdadero del renglón; DN = ACC >= PRE."""
    def __init__(self, pre):
        self.PRE, self.ACC, self.CU, self.DN, self.OV = pre, 0, False, False, False

    def __call__(self, rung):
        if rung and not self.CU:
            self.ACC += 1
            if self.ACC > 2147483647:
                self.ACC, self.OV = -2147483648, True
        self.CU = rung
        self.DN = self.ACC >= self.PRE
        return self.DN

    def RES(self):
        self.ACC, self.DN, self.OV = 0, False, False


# ════════════════════════════════════════════════════════════════════════
# 4. Modelos de proceso
# ════════════════════════════════════════════════════════════════════════

class Tanque:
    """Tanque abierto: A·dh/dt = q_in − Cv·apertura·sqrt(h).  h en m, q en m³/min."""
    def __init__(self, area=2.0, h=1.0, h_max=4.0, cv=0.5):
        self.area, self.h, self.h_max, self.cv = area, h, h_max, cv

    def q_out(self, apertura):
        return self.cv * apertura * math.sqrt(max(self.h, 0.0))

    def paso(self, q_in, apertura, dt):
        self.h += (q_in - self.q_out(apertura)) / self.area * dt
        self.h = min(max(self.h, 0.0), self.h_max)
        return self.h


class FOPDT:
    """Proceso de primer orden con tiempo muerto: K·e^{-θs}/(τs+1), discretizado."""
    def __init__(self, k, tau, theta, dt, y0=0.0, u0=0.0):
        self.k, self.tau, self.dt = k, tau, dt
        self.buf = [u0] * max(int(round(theta / dt)), 0)
        self.y, self.y0, self.u0 = y0, y0, u0
        self.a = math.exp(-dt / tau)

    def paso(self, u):
        self.buf.append(u)
        u_ret = self.buf.pop(0)   # entrada de hace θ segundos (o la actual si θ = 0)
        # Solución exacta para entrada constante en el intervalo (ZOH)
        y_ss = self.y0 + self.k * (u_ret - self.u0)
        self.y = self.a * self.y + (1 - self.a) * y_ss
        return self.y


# ════════════════════════════════════════════════════════════════════════
# 5. PID (forma estándar ISA: u = Kp·[e + 1/Ti ∫e dt + Td de/dt])
# ════════════════════════════════════════════════════════════════════════

class PID:
    """PID posicional con:
    - derivada sobre la PV (no sobre el error): sin «golpe» al cambiar el SP;
    - filtro de primer orden en la derivada (N = 10);
    - antiwindup por integración condicional;
    - acción inversa (calentar, llenar: e = SP − PV) o directa (enfriar: e = PV − SP);
    - modo manual con transferencia sin salto (bumpless)."""
    def __init__(self, kp, ti, td=0.0, dt=1.0, u_min=0.0, u_max=100.0, directa=False, n=10.0):
        self.kp, self.ti, self.td, self.dt = kp, ti, td, dt
        self.u_min, self.u_max, self.signo, self.n = u_min, u_max, (-1 if directa else 1), n
        self.i, self.d, self.pv_ant, self.u = 0.0, 0.0, None, 0.0
        self.auto = True

    def manual(self, u):
        self.auto, self.u = False, u

    def __call__(self, sp, pv):
        if self.pv_ant is None:
            self.pv_ant = pv
        e = self.signo * (sp - pv)
        if not self.auto:                     # seguimiento: la integral copia la salida manual
            self.i = self.u - self.kp * e
            self.pv_ant = pv
            return self.u
        p = self.kp * e
        if self.td > 0:
            a = self.td / (self.td + self.n * self.dt)
            self.d = a * self.d - self.signo * self.kp * self.td * self.n / (self.td + self.n * self.dt) * (pv - self.pv_ant)
        inc = self.kp * self.dt / self.ti * e if self.ti > 0 else 0.0
        u = p + self.i + inc + self.d
        # integración condicional: no integrar si eso empuja más allá del límite
        if (u > self.u_max and inc > 0) or (u < self.u_min and inc < 0):
            u = p + self.i + self.d
        else:
            self.i += inc
        self.pv_ant = pv
        self.u = min(max(u, self.u_min), self.u_max)
        return self.u

    def retomar_auto(self):
        self.auto = True


def fopdt_dos_puntos(t, y, du):
    """Método de Smith: τ = 1.5·(t63 − t28), θ = t63 − τ, K = Δy/Δu.
    t, y: respuesta al escalón (el escalón se aplica en t = 0)."""
    y0, yf = y[0], y[-1]
    dy = yf - y0
    t28 = next(ti for ti, yi in zip(t, y) if (yi - y0) / dy >= 0.283)
    t63 = next(ti for ti, yi in zip(t, y) if (yi - y0) / dy >= 0.632)
    tau = 1.5 * (t63 - t28)
    return dy / du, tau, max(t63 - tau, 0.0)


def sintonia_zn(k, tau, theta):
    """Ziegler–Nichols lazo abierto (curva de reacción), PID."""
    return 1.2 * tau / (k * theta), 2.0 * theta, 0.5 * theta


def sintonia_lambda(k, tau, theta, lam):
    """Lambda (IMC) para PI: Kp = τ/(K(λ+θ)), Ti = τ. λ grande = lazo suave."""
    return tau / (k * (lam + theta)), tau, 0.0


def metricas(t, y, sp, t0=0.0):
    """IAE, sobreimpulso (%) y tiempo de establecimiento al 2 % tras un escalón en t0."""
    dt = t[1] - t[0]
    idx = [i for i, ti in enumerate(t) if ti >= t0]
    y0 = y[idx[0]]
    salto = sp - y0
    iae = sum(abs(sp - y[i]) * dt for i in idx)
    pico = max(y[i] for i in idx) if salto > 0 else min(y[i] for i in idx)
    sobre = max(0.0, (pico - sp) / salto * 100) if salto != 0 else 0.0
    banda = 0.02 * abs(salto)
    ts = None
    for i in reversed(idx):
        if abs(y[i] - sp) > banda:
            ts = t[min(i + 1, len(t) - 1)] - t0
            break
    return iae, sobre, ts if ts is not None else 0.0


# ════════════════════════════════════════════════════════════════════════
# 6. SCADA: alarmas (ISA-18.2) e históricos
# ════════════════════════════════════════════════════════════════════════

class Alarma:
    """Alarma analógica alta ('H') o baja ('L') con banda muerta y retardo de activación.
    Estados ISA-18.2 simplificados: NORMAL, ACTIVA_NO_REC, ACTIVA_REC, RTN_NO_REC."""
    def __init__(self, tag, limite, tipo="H", banda=0.0, retardo=0.0):
        self.tag, self.lim, self.tipo, self.banda, self.retardo = tag, limite, tipo, banda, retardo
        self.estado, self.cond, self._t_cond = "NORMAL", False, 0.0

    def _excede(self, pv):
        if self.tipo == "H":
            return pv > self.lim if not self.cond else pv > self.lim - self.banda
        return pv < self.lim if not self.cond else pv < self.lim + self.banda

    def actualizar(self, pv, dt):
        """Devuelve el evento ('ACTIVA', 'RETORNO') si lo hay."""
        exc = self._excede(pv)
        self._t_cond = self._t_cond + dt if exc else 0.0
        evento = None
        if not self.cond and exc and self._t_cond >= self.retardo:
            self.cond, evento = True, "ACTIVA"
            self.estado = "ACTIVA_NO_REC"
        elif self.cond and not exc:
            self.cond, evento = False, "RETORNO"
            self.estado = "RTN_NO_REC" if self.estado == "ACTIVA_NO_REC" else "NORMAL"
        return evento

    def reconocer(self):
        self.estado = {"ACTIVA_NO_REC": "ACTIVA_REC", "RTN_NO_REC": "NORMAL"}.get(self.estado, self.estado)


def banda_muerta(t, y, db):
    """Registro por excepción: se guarda un punto solo si cambió más que db."""
    idx = [0]
    for i in range(1, len(y)):
        if abs(y[i] - y[idx[-1]]) > db:
            idx.append(i)
    if idx[-1] != len(y) - 1:
        idx.append(len(y) - 1)
    return idx


def puerta_giratoria(t, y, e):
    """Compresión «swinging door» (la de los historiadores tipo PI): devuelve los
    índices a guardar de modo que la interpolación lineal quede a ±e de los datos."""
    n, idx, a = len(y), [0], 0
    arriba, abajo = -math.inf, math.inf
    i = 1
    while i < n:
        dt = t[i] - t[a]
        arriba = max(arriba, (y[i] - y[a] - e) / dt)
        abajo = min(abajo, (y[i] - y[a] + e) / dt)
        if arriba > abajo:           # la puerta se abrió: se archiva el punto anterior
            a = i - 1
            idx.append(a)
            arriba, abajo = -math.inf, math.inf
            continue
        i += 1
    if idx[-1] != n - 1:
        idx.append(n - 1)
    return idx


def interpolar(t, y, idx):
    """Reconstruye la serie a partir de los puntos guardados."""
    out, k = [], 0
    for ti in t:
        while k < len(idx) - 2 and t[idx[k + 1]] < ti:
            k += 1
        t0, t1 = t[idx[k]], t[idx[k + 1]]
        y0, y1 = y[idx[k]], y[idx[k + 1]]
        out.append(y0 + (y1 - y0) * (ti - t0) / (t1 - t0) if t1 > t0 else y0)
    return out


# ════════════════════════════════════════════════════════════════════════
# 7. Modbus TCP (formato de trama y un servidor mínimo)
# ════════════════════════════════════════════════════════════════════════

EXCEPCIONES = {1: "función ilegal", 2: "dirección ilegal", 3: "valor ilegal"}


def mbap(tid, unidad, pdu):
    """Cabecera MBAP: transacción (2), protocolo = 0 (2), longitud (2), unidad (1)."""
    return struct.pack(">HHHB", tid, 0, len(pdu) + 1, unidad) + pdu


def pedir_fc03(tid, unidad, inicio, cantidad):
    return mbap(tid, unidad, struct.pack(">BHH", 3, inicio, cantidad))


def pedir_fc06(tid, unidad, direccion, valor):
    return mbap(tid, unidad, struct.pack(">BHH", 6, direccion, valor & 0xFFFF))


def pedir_fc16(tid, unidad, inicio, valores):
    datos = b"".join(struct.pack(">H", v & 0xFFFF) for v in valores)
    return mbap(tid, unidad, struct.pack(">BHHB", 16, inicio, len(valores), len(datos)) + datos)


def float_a_regs(x, orden="ABCD"):
    """Un REAL de 32 bits ocupa 2 registros. ABCD = big-endian; CDAB = palabras invertidas."""
    a, b = struct.unpack(">HH", struct.pack(">f", x))
    return [a, b] if orden == "ABCD" else [b, a]


def regs_a_float(r, orden="ABCD"):
    a, b = (r[0], r[1]) if orden == "ABCD" else (r[1], r[0])
    return struct.unpack(">f", struct.pack(">HH", a, b))[0]


def hexa(b):
    return " ".join(f"{x:02X}" for x in b)


class _Manejador(socketserver.BaseRequestHandler):
    def handle(self):
        regs = self.server.regs
        while True:
            cab = self.request.recv(7)
            if len(cab) < 7:
                return
            tid, _, largo, unidad = struct.unpack(">HHHB", cab)
            pdu = self.request.recv(largo - 1)
            fc = pdu[0]
            try:
                if fc == 3:
                    ini, cant = struct.unpack(">HH", pdu[1:5])
                    if not 1 <= cant <= 125:
                        raise ValueError(3)
                    if ini + cant > len(regs):
                        raise ValueError(2)
                    datos = b"".join(struct.pack(">H", v) for v in regs[ini:ini + cant])
                    resp = struct.pack(">BB", 3, len(datos)) + datos
                elif fc == 6:
                    dirc, val = struct.unpack(">HH", pdu[1:5])
                    if dirc >= len(regs):
                        raise ValueError(2)
                    regs[dirc] = val
                    resp = pdu[:5]
                elif fc == 16:
                    ini, cant, _ = struct.unpack(">HHB", pdu[1:6])
                    if ini + cant > len(regs):
                        raise ValueError(2)
                    for k in range(cant):
                        regs[ini + k] = struct.unpack(">H", pdu[6 + 2 * k:8 + 2 * k])[0]
                    resp = struct.pack(">BHH", 16, ini, cant)
                else:
                    raise ValueError(1)
            except ValueError as ex:
                resp = struct.pack(">BB", fc | 0x80, ex.args[0])
            self.request.sendall(mbap(tid, unidad, resp))


class ServidorModbus(socketserver.ThreadingTCPServer):
    """Servidor Modbus TCP mínimo (solo registros de retención, FC 03/06/16) en localhost."""
    allow_reuse_address = True
    daemon_threads = True

    def __init__(self, n_regs=100):
        super().__init__(("127.0.0.1", 0), _Manejador)
        self.regs = [0] * n_regs
        threading.Thread(target=self.serve_forever, daemon=True).start()

    @property
    def puerto(self):
        return self.server_address[1]


class ClienteModbus:
    def __init__(self, puerto, unidad=1):
        self.s = socket.create_connection(("127.0.0.1", puerto), timeout=2)
        self.unidad, self.tid, self.ultima_trama = unidad, 0, (b"", b"")

    def _tx(self, trama):
        self.s.sendall(trama)
        cab = self.s.recv(7)
        largo = struct.unpack(">H", cab[4:6])[0]
        resto = self.s.recv(largo - 1)
        self.ultima_trama = (trama, cab + resto)
        if resto[0] & 0x80:
            raise IOError(f"excepción Modbus {resto[1]}: {EXCEPCIONES.get(resto[1], '?')}")
        return resto

    def leer(self, inicio, cantidad):
        self.tid += 1
        r = self._tx(pedir_fc03(self.tid, self.unidad, inicio, cantidad))
        return [struct.unpack(">H", r[2 + 2 * k:4 + 2 * k])[0] for k in range(cantidad)]

    def escribir(self, direccion, valor):
        self.tid += 1
        self._tx(pedir_fc06(self.tid, self.unidad, direccion, valor))

    def escribir_varios(self, inicio, valores):
        self.tid += 1
        self._tx(pedir_fc16(self.tid, self.unidad, inicio, valores))

    def cerrar(self):
        self.s.close()

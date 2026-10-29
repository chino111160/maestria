"""Solver SPICE minimo (R, C, V, E, G, .subckt, .include) para 05-opamp-inversor.cir.

Resuelve .OP, .AC y .TRAN por analisis nodal modificado y genera bode.png,
transitorio.png y resultados.md. Existe porque en el equipo no hay ngspice/LTspice;
el mismo .cir se puede correr en cualquiera de ellos y debe dar lo mismo.

Uso:  python simular.py
"""
import math
import re
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.linalg import lu_factor, lu_solve

AQUI = Path(__file__).parent
GMIN = 1e-12

SUFIJOS = [("MEG", 1e6), ("T", 1e12), ("G", 1e9), ("K", 1e3), ("M", 1e-3),
           ("U", 1e-6), ("N", 1e-9), ("P", 1e-12), ("F", 1e-15)]


def valor(txt):
    t = txt.upper()
    m = re.match(r"^([-+]?[0-9]*\.?[0-9]+(?:E[-+]?[0-9]+)?)([A-Z]*)$", t)
    if not m:
        raise ValueError(f"valor no valido: {txt}")
    num, suf = float(m.group(1)), m.group(2)
    for s, mult in SUFIJOS:
        if suf.startswith(s):
            return num * mult
    return num


def lineas(path):
    out = []
    for raw in Path(path).read_text().splitlines():
        s = raw.strip()
        if not s or s.startswith("*"):
            continue
        if s.upper().startswith(".INCLUDE"):
            out += lineas(path.parent / s.split(None, 1)[1].strip().strip('"'))
        else:
            out.append(s)
    return out


def leer_netlist(path):
    subckts, principal, cur = {}, [], None
    for s in lineas(path):
        u = s.upper()
        if u.startswith(".SUBCKT"):
            p = s.split()
            cur = {"nombre": p[1].upper(), "pines": p[2:], "cuerpo": []}
        elif u.startswith(".ENDS"):
            subckts[cur["nombre"]] = cur
            cur = None
        elif cur is not None:
            cur["cuerpo"].append(s)
        else:
            principal.append(s)
    elems, directivas = [], []

    def agregar(linea, prefijo, mapa):
        p = linea.split()
        nombre = (prefijo + p[0]) if prefijo else p[0]
        tipo = p[0][0].upper()
        nodo = lambda n: mapa.get(n.lower(), (prefijo + n.lower()) if n != "0" else "0")
        if tipo == "X":
            sub = subckts[p[-1].upper()]
            nodos = [nodo(n) for n in p[1:-1]]
            m2 = {pin.lower(): n for pin, n in zip(sub["pines"], nodos)}
            m2["0"] = "0"
            for l in sub["cuerpo"]:
                agregar(l, nombre + ".", m2)
        elif tipo in "RC":
            elems.append((tipo, nombre, nodo(p[1]), nodo(p[2]), valor(p[3])))
        elif tipo == "V":
            dc, ac, sen = 0.0, 0.0, None
            rest = " ".join(p[3:])
            m = re.search(r"DC\s+(\S+)", rest, re.I)
            if m:
                dc = valor(m.group(1))
            m = re.search(r"AC\s+(\S+)", rest, re.I)
            if m:
                ac = valor(m.group(1))
            m = re.search(r"SIN\(([^)]*)\)", rest, re.I)
            if m:
                a = [valor(x) for x in m.group(1).split()]
                sen = (a[0], a[1], a[2])
            elems.append(("V", nombre, nodo(p[1]), nodo(p[2]), (dc, ac, sen)))
        elif tipo in "EG":
            elems.append((tipo, nombre, nodo(p[1]), nodo(p[2]), nodo(p[3]), nodo(p[4]), valor(p[5])))
        else:
            raise ValueError(f"elemento no soportado: {linea}")

    for l in principal:
        if l.startswith("."):
            directivas.append(l)
        else:
            agregar(l, "", {"0": "0"})
    return elems, directivas


class Circuito:
    def __init__(self, elems):
        self.elems = elems
        nodos = []
        for e in elems:
            for n in (e[2], e[3]) + ((e[4], e[5]) if e[0] in "EG" else ()):
                if n != "0" and n not in nodos:
                    nodos.append(n)
        self.nodos = nodos
        self.idx = {n: i for i, n in enumerate(nodos)}
        self.ramas = [e[1] for e in elems if e[0] in "VE"]
        self.N = len(nodos) + len(self.ramas)

    def i(self, n):
        return self.idx.get(n, None)

    def estampar(self, s, dt=None):
        """Matriz A y termino de fuentes b (AC=fasores con s=jw; DC: s=0; tran: dt)."""
        N = self.N
        dtype = complex if isinstance(s, complex) else float
        A = np.zeros((N, N), dtype=dtype)
        b = np.zeros(N, dtype=dtype)
        for k in range(len(self.nodos)):
            A[k, k] += GMIN
        nb = len(self.nodos)
        rama = 0
        for e in self.elems:
            t = e[0]
            if t in "RC":
                a, c = self.i(e[2]), self.i(e[3])
                if t == "R":
                    g = 1.0 / e[4]
                elif dt is not None:
                    g = 2.0 * e[4] / dt
                else:
                    g = s * e[4]
                for x, y, sg in ((a, a, 1), (c, c, 1), (a, c, -1), (c, a, -1)):
                    if x is not None and y is not None:
                        A[x, y] += sg * g
            elif t == "V":
                a, c = self.i(e[2]), self.i(e[3])
                r = nb + rama
                rama += 1
                if a is not None:
                    A[a, r] += 1
                    A[r, a] += 1
                if c is not None:
                    A[c, r] -= 1
                    A[r, c] -= 1
            elif t == "E":
                a, c, cp, cn = self.i(e[2]), self.i(e[3]), self.i(e[4]), self.i(e[5])
                r = nb + rama
                rama += 1
                if a is not None:
                    A[a, r] += 1
                    A[r, a] += 1
                if c is not None:
                    A[c, r] -= 1
                    A[r, c] -= 1
                if cp is not None:
                    A[r, cp] -= e[6]
                if cn is not None:
                    A[r, cn] += e[6]
            elif t == "G":
                a, c, cp, cn = self.i(e[2]), self.i(e[3]), self.i(e[4]), self.i(e[5])
                for fila, sg in ((a, 1), (c, -1)):
                    if fila is None:
                        continue
                    if cp is not None:
                        A[fila, cp] += sg * e[6]
                    if cn is not None:
                        A[fila, cn] -= sg * e[6]
        return A, b

    def fuentes(self, modo, t=0.0):
        b = np.zeros(self.N, dtype=complex if modo == "ac" else float)
        nb = len(self.nodos)
        rama = 0
        for e in self.elems:
            if e[0] in "VE":
                r = nb + rama
                rama += 1
                if e[0] == "V":
                    dc, ac, sen = e[4]
                    if modo == "ac":
                        b[r] = ac
                    elif modo == "tran" and sen:
                        off, amp, f = sen
                        b[r] = off + amp * math.sin(2 * math.pi * f * t)
                    else:
                        b[r] = dc if not (modo == "tran" and sen) else sen[0]
        return b

    def op(self):
        A, _ = self.estampar(0.0)
        return np.linalg.solve(A, self.fuentes("dc"))

    def ac(self, freqs):
        res = []
        for f in freqs:
            A, _ = self.estampar(1j * 2 * math.pi * f)
            res.append(np.linalg.solve(A, self.fuentes("ac")))
        return np.array(res)

    def tran(self, dt, tstop):
        A, _ = self.estampar(0.0, dt=dt)
        lu = lu_factor(A)
        x = self.op()
        caps = [(e[2], e[3], e[4]) for e in self.elems if e[0] == "C"]
        v = lambda x, n: 0.0 if n == "0" else x[self.idx[n]]
        i_cap = [0.0] * len(caps)
        ts, xs = [0.0], [x.copy()]
        n = int(round(tstop / dt))
        for k in range(1, n + 1):
            t = k * dt
            b = self.fuentes("tran", t)
            for m, (a, c, C) in enumerate(caps):
                geq = 2 * C / dt
                ieq = geq * (v(x, a) - v(x, c)) + i_cap[m]
                if a != "0":
                    b[self.idx[a]] += ieq
                if c != "0":
                    b[self.idx[c]] -= ieq
            xn = lu_solve(lu, b)
            for m, (a, c, C) in enumerate(caps):
                geq = 2 * C / dt
                i_cap[m] = geq * (v(xn, a) - v(xn, c)) - (geq * (v(x, a) - v(x, c)) + i_cap[m])
            x = xn
            ts.append(t)
            xs.append(x.copy())
        return np.array(ts), np.array(xs)


def cruce(f, mag, nivel, subiendo):
    for i in range(len(f) - 1):
        a, b = mag[i], mag[i + 1]
        if (a - nivel) * (b - nivel) < 0 and (b > a) == subiendo:
            frac = (nivel - a) / (b - a)
            return 10 ** (math.log10(f[i]) + frac * (math.log10(f[i + 1]) - math.log10(f[i])))
    return float("nan")


def main():
    elems, directivas = leer_netlist(AQUI / "05-opamp-inversor.cir")
    ck = Circuito(elems)
    n = lambda x, nodo: x[ck.idx[nodo]]

    # --- .OP
    xop = ck.op()
    op = {nodo: float(xop[ck.idx[nodo]].real) for nodo in ["vcc", "vref", "in", "c1b", "inv", "outa", "out"]}

    # --- .AC
    freqs = np.logspace(0, 7, 141)
    X = ck.ac(freqs)
    h_out = np.array([n(x, "out") for x in X])
    h_outa = np.array([n(x, "outa") for x in X])
    mag_db = 20 * np.log10(np.abs(h_out))
    fase = np.degrees(np.unwrap(np.angle(h_out)))
    fase = fase - 360 * np.round(fase[len(fase) // 2] / 360)
    i_mid = int(np.argmin(np.abs(freqs - 1e4)))
    g_mid = mag_db[i_mid]
    fL = cruce(freqs, mag_db, g_mid - 3.0103, True)
    fH = cruce(freqs, mag_db, g_mid - 3.0103, False)

    # --- .TRAN
    dt, tstop = 2e-6, 10e-3
    t, xs = ck.tran(dt, tstop)
    col = lambda nodo: xs[:, ck.idx[nodo]]
    vin, vout, vouta = col("in"), col("out"), col("outa")
    m = t >= 5e-3
    amp_out = (vout[m].max() - vout[m].min()) / 2
    amp_in = (vin[m].max() - vin[m].min()) / 2
    w = 2 * math.pi * 1e3
    fase_in = math.atan2(np.sum(vin[m] * np.cos(w * t[m])), np.sum(vin[m] * np.sin(w * t[m])))
    fase_out = math.atan2(np.sum(vout[m] * np.cos(w * t[m])), np.sum(vout[m] * np.sin(w * t[m])))
    desfase = math.degrees(fase_out - fase_in)
    desfase = (desfase + 180) % 360 - 180
    ganancia_tran = amp_out / amp_in

    # --- valores de referencia (calculo a mano de la guia)
    R3, R4, C1 = 1e3, 10e3, 1e-6
    fL_teo = 1 / (2 * math.pi * R3 * C1)
    fH_teo = 3e6 / (1 + R4 / R3)
    g_teo = 20 * math.log10(R4 / R3)
    g1k_teo = (R4 / R3) / math.sqrt(1 + (fL_teo / 1e3) ** 2)
    ph1k_teo = -(180 - math.degrees(math.atan(fL_teo / 1e3)))

    # --- graficos
    fig, ax = plt.subplots(2, 1, figsize=(8, 6.5), sharex=True)
    ax[0].semilogx(freqs, mag_db, lw=2, label="V(OUT)/V(IN)")
    ax[0].semilogx(freqs, 20 * np.log10(np.abs(h_outa)), "--", lw=1, label="V(OUTA)/V(IN)")
    ax[0].axhline(g_mid - 3.0103, color="gray", ls=":", label="-3 dB")
    ax[0].axvline(fL, color="tab:red", ls=":")
    ax[0].axvline(fH, color="tab:red", ls=":")
    ax[0].set_ylabel("Ganancia [dB]")
    ax[0].set_ylim(-20, 25)
    ax[0].grid(True, which="both", alpha=0.3)
    ax[0].legend(loc="lower center")
    ax[0].set_title(f"Ejemplo 05 - AC: fL = {fL:.0f} Hz, fH = {fH / 1e3:.0f} kHz, G = {g_mid:.2f} dB")
    ax[1].semilogx(freqs, fase, lw=2)
    ax[1].set_ylabel("Fase [grados]")
    ax[1].set_xlabel("Frecuencia [Hz]")
    ax[1].grid(True, which="both", alpha=0.3)
    fig.tight_layout()
    fig.savefig(AQUI / "bode.png", dpi=110)

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(t * 1e3, vin, label="IN (J1)")
    ax.plot(t * 1e3, vouta, label="OUTA (antes de C4)")
    ax.plot(t * 1e3, vout, label="OUT (J2)")
    ax.plot(t * 1e3, col("vref"), label="VREF", ls="--")
    ax.set_xlabel("t [ms]")
    ax.set_ylabel("V")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="center right")
    ax.set_title("Ejemplo 05 - Transitorio (100 mV pico, 1 kHz)")
    fig.tight_layout()
    fig.savefig(AQUI / "transitorio.png", dpi=110)

    salida = f"""# Resultados de simulacion - Ejemplo 05

Generado por `simular.py` a partir de `05-opamp-inversor.cir` (TL072 = macromodelo
lineal `TL072_macro.lib`, GBW 3 MHz). Es un solver propio, no Altium/ngspice.

## .OP (punto de operacion)
| Nodo | Tension [V] | Esperado |
|---|---|---|
| VCC | {op['vcc']:.3f} | 5.000 |
| VREF | {op['vref']:.3f} | 2.500 (divisor R1/R2) |
| INV (IN-) | {op['inv']:.3f} | 2.500 (cortocircuito virtual) |
| OUTA | {op['outa']:.3f} | 2.500 (Vref, sin senal) |
| C1B | {op['c1b']:.3f} | 2.500 (C1 bloquea DC) |
| OUT (J2) | {op['out']:.3f} | 0.000 (C4 bloquea DC) |

## .AC (barrido 1 Hz - 10 MHz)
| Parametro | Simulado | Teorico | Origen del teorico |
|---|---|---|---|
| Ganancia en banda media (10 kHz) | {g_mid:.2f} dB ({10 ** (g_mid / 20):.2f} V/V) | {g_teo:.2f} dB (10 V/V) | -R4/R3 |
| Frecuencia de corte inferior fL | {fL:.1f} Hz | {fL_teo:.1f} Hz | 1/(2 pi R3 C1) |
| Frecuencia de corte superior fH | {fH / 1e3:.1f} kHz | {fH_teo / 1e3:.1f} kHz | GBW/(1+R4/R3) |

## .TRAN (1 kHz, 100 mV pico, t = 5-10 ms)
| Parametro | Simulado | Teorico |
|---|---|---|
| Amplitud de OUT | {amp_out * 1e3:.1f} mV | {g1k_teo * 100:.1f} mV |
| Ganancia a 1 kHz | {ganancia_tran:.2f} V/V | {g1k_teo:.2f} V/V |
| Desfase OUT vs IN | {desfase:.1f} grados | {ph1k_teo:.1f} grados |
| Valor medio de OUT | {vout[m].mean() * 1e3:.2f} mV | 0 mV |
| Valor medio de OUTA | {vouta[m].mean():.3f} V | 2.500 V |
| Excursion de OUTA | {vouta[m].min():.3f} a {vouta[m].max():.3f} V | dentro de 0-5 V |
"""
    (AQUI / "resultados.md").write_text(salida, encoding="utf-8")
    print(salida)


if __name__ == "__main__":
    main()

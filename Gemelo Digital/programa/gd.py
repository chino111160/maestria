"""gd.py - Gemelo digital de una linea de produccion con SimPy (modulos 3 a 6).

Entradas : tabla de estaciones (CSV) y, opcionalmente, tabla de productos (CSV).
Salidas  : produccion, tiempos de ciclo, esperas, WIP, utilizacion, OEE y costos por estacion.
Permite  : flow shop / job shop, buffers finitos (bloqueo), fallas MTBF/MTTR, setups,
           variabilidad de tiempos, semillas y replicas.
"""
import random
import numpy as np
import pandas as pd
import simpy
from scipy import stats


def cargar_parametros(ruta="datos/linea_botellas.csv"):
    return pd.read_csv(ruta)


def cargar_productos(ruta="datos/productos.csv"):
    p = pd.read_csv(ruta)
    p["ruta"] = p["ruta"].str.split(">")
    return p


class Linea:
    def __init__(self, params, productos=None, ia_min=2.0, llegadas="exp", t_sim=480.0,
                 semilla=1, buffer_cap=None, fallas=True, factor_desv=1.0, setup=False,
                 plazo_min=None, wip_inicial=0):
        self.p = params.set_index("estacion")
        self.orden = list(params["estacion"])
        if productos is None:
            productos = pd.DataFrame({"producto": ["A"], "ruta": [self.orden],
                                      "factor_tiempo": [1.0], "prob": [1.0]})
        self.prod = productos.set_index("producto")
        self.ia, self.llegadas, self.t_sim = ia_min, llegadas, t_sim
        self.buffer_cap, self.setup, self.fd, self.plazo = buffer_cap, setup, factor_desv, plazo_min
        self.rng = random.Random(semilla)
        self.env = simpy.Environment()
        self.maq = {e: simpy.PreemptiveResource(self.env, capacity=int(self.p.loc[e, "recursos"]))
                    for e in self.orden}
        self.buf = ({e: simpy.Resource(self.env, capacity=buffer_cap) for e in self.orden}
                    if buffer_cap else None)
        self.visitas, self.piezas = [], []
        self.paro = {e: 0.0 for e in self.orden}
        self.ultimo = {e: None for e in self.orden}
        self.wip = 0
        self.serie = []                      # (t, wip, {estacion: cola})
        nombres0, pesos0 = list(self.prod.index), list(self.prod["prob"])
        for k in range(wip_inicial):                      # condicion inicial: piezas ya en la linea
            self.env.process(self._pieza(-(k + 1), self.rng.choices(nombres0, pesos0)[0]))
        self.env.process(self._fuente())
        self.env.process(self._monitor())
        if fallas:
            for e in self.orden:
                if self.p.loc[e, "mtbf_min"] > 0:
                    self.env.process(self._falla(e))

    # ---------- procesos ----------
    def _fuente(self):
        nombres, pesos = list(self.prod.index), list(self.prod["prob"])
        i = 0
        while True:
            dt = self.rng.expovariate(1 / self.ia) if self.llegadas == "exp" else self.ia
            yield self.env.timeout(dt)
            i += 1
            self.env.process(self._pieza(i, self.rng.choices(nombres, pesos)[0]))

    def _monitor(self):
        while True:
            self.serie.append((self.env.now, self.wip,
                               {e: len(self.maq[e].queue) for e in self.orden}))
            yield self.env.timeout(1.0)

    def _falla(self, e):
        mtbf, mttr = self.p.loc[e, "mtbf_min"], self.p.loc[e, "mttr_min"]
        while True:
            yield self.env.timeout(self.rng.expovariate(1 / mtbf))
            with self.maq[e].request(priority=-1, preempt=True) as rq:
                yield rq
                d = self.rng.expovariate(1 / mttr)
                self.paro[e] += d
                yield self.env.timeout(d)

    def _esperar(self, ev):
        while True:
            try:
                yield ev
                return
            except simpy.Interrupt:
                continue

    def _pieza(self, i, prod):
        env = self.env
        reg = {"pieza": i, "producto": prod, "t_ent": env.now, "t_sal": np.nan, "defecto": False}
        self.piezas.append(reg)
        self.wip += 1
        ruta = self.prod.loc[prod, "ruta"]
        fac = self.prod.loc[prod, "factor_tiempo"]
        prev, vis_prev = None, None
        for k, e in enumerate(ruta):
            row = self.p.loc[e]
            t_llega = env.now
            bslot = None
            if self.buf is not None and prev is not None:
                bslot = self.buf[e].request()
                yield from self._esperar(bslot)          # bloqueo: sigue ocupando la maquina anterior
            if prev is not None:
                self.maq[prev[0]].release(prev[1])
                vis_prev["t_salida"] = env.now
            dur = max(0.05 * row.tiempo_proceso_min * fac,
                      self.rng.gauss(row.tiempo_proceso_min * fac, row.desv_min * fac * self.fd))
            t_set = row.setup_min if (self.setup and self.ultimo[e] not in (None, prod)) else 0.0
            self.ultimo[e] = prod
            restante, inicio, ocupado = dur + t_set, None, 0.0
            while restante > 1e-9:
                req = self.maq[e].request(priority=1)
                yield req
                if bslot is not None:
                    self.buf[e].release(bslot)
                    bslot = None
                if inicio is None:
                    inicio = env.now
                ini = env.now
                try:
                    yield env.timeout(restante)
                    restante = 0.0
                except simpy.Interrupt:                   # una falla desalojo la pieza
                    restante -= env.now - ini
                ocupado += env.now - ini
            defecto = self.rng.random() > row.calidad
            reg["defecto"] = reg["defecto"] or defecto
            vis_prev = {"pieza": i, "producto": prod, "estacion": e, "t_llega": t_llega,
                        "t_inicio": inicio, "t_fin": env.now, "t_salida": np.nan,
                        "t_cola": inicio - t_llega, "t_proceso": dur, "t_setup": t_set,
                        "t_ocupado": ocupado, "t_ideal": row.tiempo_ideal_min * fac,
                        "defecto": defecto}
            self.visitas.append(vis_prev)
            prev = (e, req)
        self.maq[prev[0]].release(prev[1])
        vis_prev["t_salida"] = env.now
        reg["t_sal"] = env.now
        self.wip -= 1

    # ---------- ejecucion y resultados ----------
    def correr(self):
        self.env.run(until=self.t_sim)
        return self.resultados()

    def tablas(self):
        return pd.DataFrame(self.visitas), pd.DataFrame(self.piezas)

    def resultados(self):
        vis, pz = self.tablas()
        term = pz[pz.t_sal.notna()]
        ciclo = term.t_sal - term.t_ent
        esp = vis.groupby("pieza")["t_cola"].sum().reindex(term.pieza)
        wips = np.array([s[1] for s in self.serie])
        r = {"ingresadas": len(pz), "terminadas": len(term),
             "buenas": int((~term.defecto).sum()),
             "ciclo_medio": float(ciclo.mean()) if len(term) else np.nan,
             "espera_media": float(esp.mean()) if len(term) else np.nan,
             "wip_prom": float(wips.mean()), "wip_max": int(wips.max())}
        if self.plazo is not None:
            edad = np.concatenate([ciclo.values, (self.t_sim - pz[pz.t_sal.isna()].t_ent).values])
            r["tardias"] = int((edad > self.plazo).sum())
        filas = []
        for e in self.orden:
            v = vis[vis.estacion == e]
            n_rec = int(self.p.loc[e, "recursos"])
            busy = (v.t_proceso + v.t_setup).sum()
            colas = np.array([s[2][e] for s in self.serie])
            disp = 1 - self.paro[e] / self.t_sim
            rend = v.t_ideal.sum() / v.t_proceso.sum() if len(v) else np.nan
            cal = 1 - v.defecto.mean() if len(v) else np.nan
            filas.append({"estacion": e, "piezas": len(v), "util": busy / (self.t_sim * n_rec),
                          "cola_media": colas.mean(), "cola_max": int(colas.max()),
                          "espera_media": v.t_cola.mean(), "paro_min": self.paro[e],
                          "disp": disp, "rend": rend, "cal": cal, "oee": disp * rend * cal})
        r["estaciones"] = pd.DataFrame(filas)
        return r


KPI = ["terminadas", "buenas", "ciclo_medio", "espera_media", "wip_prom", "wip_max"]


def replicar(params, n=10, semilla0=100, **kw):
    """Corre n replicas (semillas semilla0..semilla0+n-1). Devuelve DataFrame de KPIs y lista de resultados."""
    res = [Linea(params, semilla=semilla0 + k, **kw).correr() for k in range(n)]
    cols = KPI + (["tardias"] if "tardias" in res[0] else [])
    return pd.DataFrame([{c: r[c] for c in cols} for r in res]), res


def ic95(x):
    x = np.asarray(x, dtype=float)
    if len(x) < 2:
        return float("nan")
    return float(stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x)))


def resumen(df):
    """Media +/- IC95 por columna."""
    return pd.DataFrame({"media": df.mean(), "ic95": df.apply(ic95)})


def modificar(params, cambios):
    """Copia de la tabla de estaciones con cambios {(estacion, columna): valor}. Ej.: modificar(p, {("Etiquetado", "recursos"): 2})"""
    q = params.copy()
    for (e, col), v in cambios.items():
        q[col] = q[col].astype(float)
        q.loc[q.estacion == e, col] = float(v)
    return q


def cargar_costos(ruta="datos/costos.csv"):
    return pd.read_csv(ruta)


def economia(l, res, costos, productos, c_wip=0.05, c_pen=1.0):
    """Resultado economico de una corrida (Linea ya ejecutada, res = l.correr()).
    ingreso   = margen de contribucion de las piezas BUENAS terminadas (precio - materiales)
    c_maquina = costo/hora de cada maquina propia x horas del horizonte
    c_mo      = operarios por maquina x costo/hora x horas
    c_wip     = WIP promedio x horas x costo de almacenar una unidad-hora
    c_pen     = piezas tardias (ciclo > plazo) x penalizacion"""
    horas = l.t_sim / 60
    pz = pd.DataFrame(l.piezas)
    buenas = pz[pz.t_sal.notna() & ~pz.defecto]
    margen = productos.set_index("producto")["margen_usd"]
    ingreso = float(buenas["producto"].map(margen).sum())
    c = costos.set_index("estacion").loc[l.orden]
    rec = l.p["recursos"].loc[l.orden]
    c_maq = float((c.costo_maquina_h * rec).sum() * horas)
    c_mo = float((c.operarios_por_maq * rec * c.costo_operario_h).sum() * horas)
    c_w = float(res["wip_prom"] * horas * c_wip)
    c_p = float(res.get("tardias", 0) * c_pen)
    total = c_maq + c_mo + c_w + c_p
    return {"buenas": len(buenas), "ingreso": ingreso, "c_maquina": c_maq, "c_mo": c_mo, "c_wip": c_w,
            "c_pen": c_p, "costo_total": total, "utilidad": ingreso - total,
            "costo_unitario": total / max(len(buenas), 1)}


def evaluar(params, productos, costos, n=10, semilla0=100, c_wip=0.05, c_pen=1.0, **kw):
    """n replicas con resultado economico. Devuelve DataFrame (una fila por replica)."""
    filas = []
    for k in range(n):
        l = Linea(params, productos, semilla=semilla0 + k, **kw)
        r = l.correr()
        filas.append({**{c: r[c] for c in KPI + (["tardias"] if "tardias" in r else [])},
                      "ingresadas": r["ingresadas"], **economia(l, r, costos, productos, c_wip, c_pen)})
    return pd.DataFrame(filas)

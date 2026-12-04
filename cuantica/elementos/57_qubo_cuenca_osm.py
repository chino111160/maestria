"""Paso 57: QUBO de coordinacion semaforica sobre la TOPOLOGIA REAL de Cuenca (OSM -> SUMO).

Lee la red SUMO generada desde OpenStreetMap para la tesis (no versionada, ver
wiki/entidades/red-osm-cuenca.md):
    sombra digital/Desarrollo y produccion/Datos/osm/cuenca_urbana.net.xml
y arma el QUBO con la biblioteca qubo_red.py (pasos 54-55).

LA TOPOLOGIA ES REAL; LOS COSTOS SON PROVISIONALES. No hay todavia flujos fusionados (OE3)
ni planes reales de la EMOV-EP, asi que:
  * flujo de cada acceso = carriles x flujo tipico por carril segun la jerarquia OSM
    (troncal 700, primaria 600, secundaria 450, terciaria 350, links 300, residencial 120,
    servicio y living_street 60 veh/h/carril); saturacion 1800 veh/h/carril;
  * ciclo de 90 s (el que netconvert pone por defecto) con 10 s perdidos.

Modelo (2 planes por semaforo):
  * ejes: los accesos de cada semaforo se agrupan en dos ejes por orientacion (eje 0 = el del
    acceso de mayor flujo, eje 1 = el resto, a mas de 45 grados);
  * plan k = dar prioridad al eje k (60 % del verde efectivo frente a 40 %);
  * costo local d_ik = retraso de Webster total (veh.h por hora) con ese reparto;
  * corredor i -> j (semaforos conectados por una calle de 500 m o menos): la onda verde se
    rompe si uno de los dos prioriza el eje de esa calle y el otro no. Costo = flujo x 10 s de
    parada extra. Como cada extremo tiene su propio eje, la arista es una matriz 2x2 propia.
Aqui la frustracion no se impone: aparece sola si, al dar la vuelta a un ciclo de calles, los
ejes no encajan (cuadras irregulares, diagonales, rotondas).
"""
import heapq
import math
import os
import xml.etree.ElementTree as ET
from collections import defaultdict

import numpy as np

import qubo_red as qr

RED = os.path.join("..", "..", "sombra digital", "Desarrollo y produccion", "Datos", "osm", "cuenca_urbana.net.xml")
Q_CARRIL = {"trunk": 700, "primary": 600, "secondary": 450, "tertiary": 350, "unclassified": 150,
            "residential": 120, "living_street": 60, "service": 60}
SAT, CICLO, PERDIDO, REPARTO = 1800.0, 90.0, 10.0, 0.6
DIST_MAX, PARADA_S = 500.0, 10.0
JUNCIONES_CENTRO = {"81 Miguel Velez y Simon Bolivar": "493946925", "82 Miguel Velez y Mariscal Lamar": "525278471",
                    "86 Miguel Velez y Sangurima": "321424849"}
N_SUBRED = 16


def q_carril(tipo):
    base = (tipo or "").replace("highway.", "")
    if base.endswith("_link"):
        return 300
    return Q_CARRIL.get(base, 100)


def rumbo(p, q):
    return math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) % 180.0


def dif_ejes(a, b):
    d = abs(a - b) % 180.0
    return min(d, 180.0 - d)


def webster(q, S, g):
    """Retraso medio por vehiculo (s); extrapolacion lineal sobre x = 0,9 para no divergir."""
    if q <= 0 or S <= 0:
        return 0.0
    lam = g / CICLO

    def d(x):
        qs = x * lam * S / 3600.0
        return CICLO * (1 - lam) ** 2 / (2 * (1 - lam * x)) + x * x / (2 * qs * (1 - x))
    x = q / (lam * S)
    if x <= 0.9:
        return d(x)
    pendiente = (d(0.9) - d(0.8999)) / 1e-4
    return d(0.9) + pendiente * (x - 0.9)


# ------------------------------------------------------------------ lectura de la red
reloj = qr.cronometro()
aristas_red, juncion_xy, conexiones, tls = {}, {}, [], set()
for _, el in ET.iterparse(RED, events=("end",)):
    if el.tag == "edge" and el.get("function") != "internal":
        carriles = el.findall("lane")
        forma = [tuple(map(float, p.split(","))) for p in carriles[0].get("shape").split()]
        aristas_red[el.get("id")] = dict(de=el.get("from"), a=el.get("to"), tipo=el.get("type"),
                                         nombre=el.get("name") or "", carriles=len(carriles),
                                         largo=float(carriles[0].get("length")), forma=forma)
        el.clear()
    elif el.tag == "junction":
        juncion_xy[el.get("id")] = (float(el.get("x")), float(el.get("y")))
        el.clear()
    elif el.tag == "connection":
        if not el.get("from").startswith(":"):
            conexiones.append((el.get("from"), el.get("to"), el.get("tl")))
        el.clear()
    elif el.tag == "tlLogic":
        tls.add(el.get("id"))
        el.clear()
print(f"Red leida en {reloj():.0f} s: {len(aristas_red)} aristas, {len(juncion_xy)} juntas, "
      f"{len(conexiones)} conexiones, {len(tls)} programas semaforicos")

siguientes = defaultdict(set)
controla = {}                                  # arista de entrada -> semaforo que la controla
entradas, salidas = defaultdict(set), defaultdict(set)
for de, a, tl in conexiones:
    if de in aristas_red and a in aristas_red:
        siguientes[de].add(a)
        if tl:
            controla[de] = tl
            entradas[tl].add(de)
            salidas[tl].add(a)
semaforos = sorted(t for t in tls if entradas[t])
pos = {t: k for k, t in enumerate(semaforos)}

# ------------------------------------------------------------------ ejes y costo local
eje_ref, d, centro, nombres = {}, [], {}, {}
for t in semaforos:
    ent = sorted(entradas[t])
    flujo = {e: aristas_red[e]["carriles"] * q_carril(aristas_red[e]["tipo"]) for e in ent}
    ref_e = max(ent, key=lambda e: flujo[e])
    f = aristas_red[ref_e]["forma"]
    eje_ref[t] = rumbo(f[-2], f[-1])
    Q, S = [0.0, 0.0], [0.0, 0.0]
    for e in ent:
        f = aristas_red[e]["forma"]
        k = 0 if dif_ejes(rumbo(f[-2], f[-1]), eje_ref[t]) < 45 else 1
        Q[k] += flujo[e]
        S[k] += aristas_red[e]["carriles"] * SAT
    verde = CICLO - PERDIDO
    costo = []
    for plan in (0, 1):
        g = [verde * (REPARTO if eje == plan else 1 - REPARTO) for eje in (0, 1)]
        costo.append(sum(Q[e] * webster(Q[e], S[e], g[e]) for e in (0, 1)) / 3600.0)
    d.append(costo)
    xs = [juncion_xy[aristas_red[e]["a"]] for e in ent]
    centro[t] = tuple(np.mean(xs, axis=0))
    nombres[t] = " / ".join(sorted({aristas_red[e]["nombre"] for e in ent if aristas_red[e]["nombre"]}))[:70]


def eje_de(t, arista, al_inicio):
    f = aristas_red[arista]["forma"]
    r = rumbo(f[0], f[1]) if al_inicio else rumbo(f[-2], f[-1])
    return 0 if dif_ejes(r, eje_ref[t]) < 45 else 1


# ------------------------------------------------------------------ corredores entre semaforos
enlaces = {}                                    # (i, j) -> lista de (eje_i, eje_j, peso)
for t in semaforos:
    for e0 in salidas[t]:
        if controla.get(e0) == t:              # arista interna de un semaforo agrupado
            continue
        peso = aristas_red[e0]["carriles"] * q_carril(aristas_red[e0]["tipo"]) * PARADA_S / 3600.0
        mejor = {}
        cola = [(aristas_red[e0]["largo"], e0)]
        visto = set()
        while cola:
            dist, e = heapq.heappop(cola)
            if e in visto or dist > DIST_MAX:
                continue
            visto.add(e)
            dueno = controla.get(e)
            if dueno and dueno != t:
                if dueno not in mejor:
                    mejor[dueno] = (dist, e)
                continue                       # no se atraviesa otro semaforo
            for s in siguientes[e]:
                heapq.heappush(cola, (dist + aristas_red[s]["largo"], s))
        for u, (dist, e_llegada) in mejor.items():
            i, j = pos[t], pos[u]
            enlaces.setdefault((i, j), []).append((eje_de(t, e0, True), eje_de(u, e_llegada, False), peso))

matrices = defaultdict(lambda: np.zeros((2, 2)))
for (i, j), lista in enlaces.items():
    ai, aj, w = max(lista, key=lambda x: x[2])  # la salida de mayor flujo entre ese par
    M = np.array([[w * ((k == ai) != (l == aj)) for l in (0, 1)] for k in (0, 1)])
    a, b = (i, j) if i < j else (j, i)
    matrices[(a, b)] += M if i < j else M.T
aristas = [(i, j, "matriz", M) for (i, j), M in matrices.items() if M.any()]
ciudad = qr.Red(d, aristas)
print(f"Modelo: {ciudad.N} semaforos, {len(aristas)} corredores (calles de <= {DIST_MAX:.0f} m entre semaforos); "
      f"armado en {reloj():.0f} s")


def desglose(red, planes):
    local = sum(red.d[i][planes[i]] for i in range(red.N))
    return local, red.costo(planes) - local


def informe(red, etiqueta, exacto_bf=False, con_qaoa=False):
    q = qr.a_qubo(red)
    fr = qr.frustracion(q)
    print(f"\n== {etiqueta}: {red.N} semaforos, {len(red.aristas)} corredores ==")
    print(f"frustracion: {'NO (el corte minimo es exacto)' if fr is None else 'SI (' + fr + ')'}")
    base = [int(np.argmin(x)) for x in red.d]
    bl, bo = desglose(red, base)
    print(f"sin coordinar (cada semaforo elige solo su mejor plan): costo {bl + bo:.2f} veh.h/h "
          f"= retraso local {bl:.2f} + ondas verdes rotas {bo:.2f}")
    t = qr.cronometro()
    fi, pi_, ok = qr.ilp(red, limite_s=120)
    il, io = desglose(red, pi_)
    print(f"ILP {'(optimo)' if ok else '(NO probado)'} en {t():.2f} s: costo {fi:.2f} = {il:.2f} + {io:.2f}; "
          f"mejora {100 * (1 - fi / (bl + bo)):.1f} % sobre no coordinar; "
          f"{sum(a != b for a, b in zip(base, pi_))} semaforos cambian de plan")
    if fr is None:
        cm = qr.corte_minimo(q)
        print(f"corte minimo: {cm[0]:.2f} -> {'coincide con el ILP' if np.isclose(cm[0], fi) else 'DIFIERE'}")
    t = qr.cronometro()
    sa = [qr.recocido(red, np.random.default_rng(s), pasos=10 * red.N)[0] for s in range(100)]
    print(f"recocido (10 N pasos, 100 corridas, {t():.1f} s): mejor {min(sa):.2f}, "
          f"P(optimo) = {np.mean(np.isclose(sa, fi)):.2f}")
    loc = [qr.busqueda_local(red, np.random.default_rng(s))[0] for s in range(100)]
    print(f"busqueda local (100 corridas): mejor {min(loc):.2f}, P(optimo) = {np.mean(np.isclose(loc, fi)):.2f}")
    if exacto_bf:
        opt, optimos, E = qr.exacto(q)
        print(f"fuerza bruta (2^{q.n} = {E.size}): optimo {opt:.2f} -> {'coincide con el ILP' if np.isclose(opt, fi) else 'DIFIERE'}; "
              f"P(optimo) al azar = {len(optimos) / E.size:.1e}")
        if con_qaoa:
            t = qr.cronometro()
            semilla = None
            for p in (1, 2, 3):
                cq, po, _, th = qr.qaoa(E, q.n, p, arranques=4, rng=np.random.default_rng(p), semilla_param=semilla)
                semilla = np.r_[th[:p], th[p - 1], th[p:], th[-1]]
                print(f"QAOA p={p}: <C> = {cq:.2f} (azar {E.mean():.2f}, optimo {opt:.2f}), "
                      f"r = {(cq - opt) / (E.mean() - opt):.3f}, P(optimo) por disparo = {po:.3f}")
            print(f"(QAOA en {t():.0f} s, simulador ideal)")
    return fi, pi_


# ------------------------------------------------------------------ 1. ciudad completa
informe(ciudad, "Cuenca completa (area urbana de OSM)")

# ------------------------------------------------------------------ 2. subred del Centro Historico
juncion_tl = {}
for t in semaforos:
    for e in entradas[t]:
        juncion_tl[aristas_red[e]["a"]] = t
vecinos = defaultdict(set)
for i, j, _, _ in ciudad.aristas:
    vecinos[i].add(j); vecinos[j].add(i)
print("\n== Semaforos de los conteos de 2023 en Miguel Velez ==")
inicio = []
for etiqueta, jid in JUNCIONES_CENTRO.items():
    t = juncion_tl.get(jid)
    print(f"conteo {etiqueta}: junta {jid} -> semaforo {t} ({nombres.get(t, '?')}) "
          f"plan local preferido: eje {int(np.argmin(d[pos[t]])) if t else '-'}")
    if t:
        inicio.append(pos[t])
orden, cola, visto = [], list(inicio), set(inicio)
while cola and len(orden) < N_SUBRED:          # BFS por corredores desde los semaforos con conteo
    u = cola.pop(0)
    orden.append(u)
    for v in sorted(vecinos[u], key=lambda v: math.dist(centro[semaforos[u]], centro[semaforos[v]])):
        if v not in visto:
            visto.add(v); cola.append(v)
sub = {u: k for k, u in enumerate(orden)}
red_sub = qr.Red([ciudad.d[u] for u in orden],
                 [(sub[i], sub[j], "matriz", M) for (i, j, _, _), M in zip(ciudad.aristas, ciudad.M)
                  if i in sub and j in sub])
print(f"\nsubred: {len(orden)} semaforos alrededor de Miguel Velez (BFS por corredores):")
for u in orden:
    print(f"  {semaforos[u]:<28} {nombres[semaforos[u]]}")
informe(red_sub, f"Subred Centro Historico ({len(orden)} semaforos)", exacto_bf=True, con_qaoa=True)
print(f"\n(tiempo total {reloj() / 60:.1f} min)")

# =============================================================================
#  ANALISIS N-2:  ¿que pasa si caen DOS lineas al mismo tiempo?
#  Caso: IEEE 24-bus
#
#  IDEA:
#  -----
#  N-1 (que ya vimos) prueba la caida de UNA linea cada vez. N-2 prueba
#  TODOS los PARES posibles de lineas. Con 38 lineas existentes hay
#     C(38,2) = 38*37/2 = 703 pares
#  Es 703 veces mas trabajo, pero da una vision MUCHO mas robusta de la
#  vulnerabilidad del sistema.
#
#  AQUI ES DONDE BFS SE LUCE:
#  --------------------------
#  Antes de cada flujo de potencia DC, ejecutamos BFS para ver si la red
#  sigue conectada despues de quitar las 2 lineas. Si no lo esta, ni
#  siquiera vale la pena correr el flujo: ya sabemos que ese par es
#  catastrofico (hay buses aislados).
#
#  CLASIFICACION DE LOS 703 PARES:
#     - ISLA       : la red se parte en dos o mas trozos
#     - SOBRECARGA : todo sigue conectado pero hay flujos > rateA
#     - OK         : todo sigue conectado y sin sobrecargas
# =============================================================================

import numpy as np
from itertools import combinations

BASE_MVA = 100
TOTAL_BUSES = 24
SLACK_BUS = 1

cargas_mw = [324,291,540,222,213,408,375,513,525,585,0,0,795,582,951,300,
             0,999,543,384,0,0,0,0]
generadores_pmax = {1:576,2:576,7:900,13:1773,15:645,16:465,18:1200,
                    21:1200,22:900,23:1980}
lineas_datos = [
    (1,2,0.0139,200),(1,3,0.2112,220),(1,5,0.0845,220),(2,4,0.1267,220),
    (2,6,0.1920,220),(3,9,0.1190,220),(3,24,0.0839,600),(4,9,0.1037,220),
    (5,10,0.0883,220),(6,10,0.0605,200),(7,8,0.0614,220),(8,9,0.1651,220),
    (8,10,0.1651,220),(9,11,0.0839,600),(9,12,0.0839,600),(10,11,0.0839,600),
    (10,12,0.0839,600),(11,13,0.0476,625),(11,14,0.0418,625),(12,13,0.0476,625),
    (12,23,0.0966,625),(13,23,0.0865,625),(14,16,0.0389,625),(15,16,0.0173,625),
    (15,21,0.0490,625),(15,21,0.0490,625),(15,24,0.0519,625),(16,17,0.0259,625),
    (16,19,0.0231,625),(17,18,0.0144,625),(17,22,0.1053,625),(18,21,0.0259,625),
    (18,21,0.0259,625),(19,20,0.0396,625),(19,20,0.0396,625),(20,23,0.0216,625),
    (20,23,0.0216,625),(21,22,0.0678,625),
]

factor = sum(cargas_mw) / sum(generadores_pmax.values())
gen_pg = {b: pmax*factor for b, pmax in generadores_pmax.items()}

# ---------- BFS ----------
def construir_grafo(lineas):
    g = {b: [] for b in range(1, TOTAL_BUSES+1)}
    for (f,t,_x,_r) in lineas:
        g[f].append(t); g[t].append(f)
    return g

def bfs(grafo, ini):
    vis = {ini}; cola=[ini]
    while cola:
        a = cola.pop(0)
        for v in grafo[a]:
            if v not in vis:
                vis.add(v); cola.append(v)
    return vis

# ---------- Flujo DC ----------
def flujo_dc(lineas):
    n = TOTAL_BUSES
    P = np.zeros(n)
    for b, pg in gen_pg.items(): P[b-1] += pg/BASE_MVA
    for i, pd in enumerate(cargas_mw): P[i] -= pd/BASE_MVA
    B = np.zeros((n,n))
    for (f,t,x,_r) in lineas:
        b = 1.0/x
        B[f-1,f-1]+=b; B[t-1,t-1]+=b; B[f-1,t-1]-=b; B[t-1,f-1]-=b
    keep = [i for i in range(n) if i != SLACK_BUS-1]
    theta = np.zeros(n)
    try:
        theta[keep] = np.linalg.solve(B[np.ix_(keep,keep)], P[keep])
    except np.linalg.LinAlgError:
        return None
    return [((theta[f-1]-theta[t-1])/x*BASE_MVA, r) for (f,t,x,r) in lineas]

# -----------------------------------------------------------------------------
# Barrido N-2
# -----------------------------------------------------------------------------

def analizar_n2():
    n_lineas = len(lineas_datos)
    pares = list(combinations(range(n_lineas), 2))
    print(f"Probando {len(pares)} pares de contingencias N-2...")
    print()

    categorias = {"OK": [], "SOBRECARGA": [], "ISLA": []}
    bfs_count = 0
    flujos_count = 0

    for (i, j) in pares:
        activas = [l for k, l in enumerate(lineas_datos) if k!=i and k!=j]

        # PASO 1: BFS para ver si el sistema sigue conectado
        bfs_count += 1
        alcanzables = bfs(construir_grafo(activas), SLACK_BUS)
        aislados = set(range(1, TOTAL_BUSES+1)) - alcanzables

        if aislados:
            categorias["ISLA"].append((i+1, j+1, sorted(aislados)))
            continue   # no corremos flujo, ya sabemos que es malo

        # PASO 2: si esta conectada, calculamos flujo DC y buscamos sobrecargas
        flujos_count += 1
        flujos = flujo_dc(activas)
        if flujos is None:
            categorias["ISLA"].append((i+1, j+1, ["error matricial"]))
            continue

        sobrecargas = [(idx, abs(mw), r, abs(mw)/r*100)
                       for idx, (mw, r) in enumerate(flujos)
                       if abs(mw) > r]

        if sobrecargas:
            categorias["SOBRECARGA"].append((i+1, j+1, len(sobrecargas),
                                             max(s[3] for s in sobrecargas)))
        else:
            categorias["OK"].append((i+1, j+1))

    return categorias, bfs_count, flujos_count


# -----------------------------------------------------------------------------
# Programa principal
# -----------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 70)
    print("  ANALISIS N-2 SOBRE LA RED IEEE 24-BUS")
    print("=" * 70)
    print()

    cats, bfs_c, flj_c = analizar_n2()

    total = len(cats["OK"]) + len(cats["SOBRECARGA"]) + len(cats["ISLA"])
    print(f"Llamadas a BFS         : {bfs_c}")
    print(f"Llamadas a flujo DC    : {flj_c}")
    print(f"Casos evitados por BFS : {bfs_c - flj_c}  "
          f"(habria sido inutil correr flujo en estos)")
    print()
    print("RESULTADOS:")
    print("-" * 70)
    print(f"  OK (sin problemas)            : {len(cats['OK']):4d}  "
          f"({100*len(cats['OK'])/total:.1f}%)")
    print(f"  Con sobrecargas               : {len(cats['SOBRECARGA']):4d}  "
          f"({100*len(cats['SOBRECARGA'])/total:.1f}%)")
    print(f"  Dejan isla (BFS lo detecto)   : {len(cats['ISLA']):4d}  "
          f"({100*len(cats['ISLA'])/total:.1f}%)")
    print()

    # Detalle: los pares que dejan isla
    print("Pares N-2 que parten la red en islas:")
    print("-" * 70)
    # Agrupar por que bus queda aislado
    por_aislado = {}
    for (i, j, ais) in cats["ISLA"]:
        clave = tuple(ais)
        por_aislado.setdefault(clave, []).append((i, j))
    for clave, lista in sorted(por_aislado.items(), key=lambda x:(len(x[0]), x[0])):
        print(f"  Aisla bus(es) {list(clave)}:")
        for (i, j) in lista[:5]:   # primeros 5 ejemplos
            li = lineas_datos[i-1]
            lj = lineas_datos[j-1]
            print(f"    lineas {i:2d} ({li[0]}-{li[1]})  y  "
                  f"{j:2d} ({lj[0]}-{lj[1]})")
        if len(lista) > 5:
            print(f"    ... y {len(lista)-5} pares mas")
    print()

    # Los 10 pares mas severos en cuanto a sobrecarga
    print("Top 10 pares mas severos (mayor % de sobrecarga):")
    print("-" * 70)
    cats["SOBRECARGA"].sort(key=lambda x: -x[3])
    for (i, j, n_sobr, peor_pct) in cats["SOBRECARGA"][:10]:
        li = lineas_datos[i-1]; lj = lineas_datos[j-1]
        print(f"  lineas {i:2d} ({li[0]}-{li[1]}) + {j:2d} ({lj[0]}-{lj[1]}): "
              f"{n_sobr} sobrecargas, peor caso {peor_pct:.0f}%")
    print()

    print("Observacion: BFS fue indispensable para descartar rapidamente los")
    print("casos que crean islas, ahorrando muchas resoluciones de flujo.")

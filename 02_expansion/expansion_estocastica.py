# =============================================================================
#  EXPANSION ESTOCASTICA  -  MILP con multiples escenarios de demanda
#
#  CONTEXTO PARA PRINCIPIANTES:
#  ----------------------------
#  Hasta ahora hemos optimizado para UNA situacion de demanda fija
#  (los Pd del archivo, que suman 8550 MW). Pero el futuro es incierto:
#     - En invierno la demanda puede ser un 20% mayor.
#     - En primavera puede ser un 20% menor.
#     - Y debemos planear las lineas HOY, sin saber que escenario tocara.
#
#  IDEA DEL PLANEAMIENTO ESTOCASTICO:
#  ----------------------------------
#  En lugar de optimizar para un solo caso, modelamos varios ESCENARIOS
#  DE DEMANDA con sus probabilidades, y exigimos que el plan de lineas
#  funcione en TODOS ellos (mas las contingencias N-1 de cada uno).
#
#  Si antes teniamos 4 escenarios (base + 3 contingencias N-1), ahora
#  con 3 niveles de demanda tendremos:
#        4 contingencias × 3 demandas = 12 escenarios
#
#  El plan resultante es mas ROBUSTO: el sistema funciona en cualquier
#  realizacion plausible del futuro. El costo de las lineas suele subir
#  un poco respecto al deterministico, pero es la prima de seguridad.
#
#  COMO INSTALAR Y EJECUTAR (igual que expansion_milp.py):
#     pip install pulp numpy
#     python expansion_estocastica.py
# =============================================================================

import pulp
import numpy as np

# -----------------------------------------------------------------------------
# DATOS (mismos del archivo case24IEEE_P_Glo_r.m)
# -----------------------------------------------------------------------------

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
candidatos = [
    (1,2,0.0139,200,3),(1,3,0.2112,220,55),(1,5,0.0845,220,22),
    (1,8,0.1344,220,35),(2,4,0.1267,220,33),(2,6,0.1920,220,50),
    (2,8,0.1267,220,33),(3,9,0.1190,220,31),(3,24,0.0839,600,50),
    (4,9,0.1037,220,27),(5,10,0.0883,220,23),(6,7,0.1920,220,50),
    (6,10,0.0605,200,16),(7,8,0.0614,220,16),(8,9,0.1651,220,43),
    (8,10,0.1651,220,43),(9,11,0.0839,600,50),(9,12,0.0839,600,50),
    (10,11,0.0839,600,50),(10,12,0.0839,600,50),(11,13,0.0476,625,66),
    (11,14,0.0418,625,58),(12,13,0.0476,625,66),(12,23,0.0966,625,134),
    (13,14,0.0447,625,62),(13,23,0.0865,625,120),(14,16,0.0389,625,54),
    (14,23,0.0620,625,86),(15,16,0.0173,625,24),(15,21,0.0490,625,68),
    (15,24,0.0519,625,72),(16,17,0.0259,625,36),(16,19,0.0231,625,32),
    (16,23,0.0822,625,114),(17,18,0.0144,625,20),(17,22,0.1053,625,146),
    (18,21,0.0259,625,36),(19,20,0.0396,625,55),(19,23,0.0606,625,84),
    (20,23,0.0216,625,30),(21,22,0.0678,625,94),
]

CONTINGENCIAS = [5, 10, 22]
BIG_M = 5000.0

# -----------------------------------------------------------------------------
# ESCENARIOS DE DEMANDA  (esta es la diferencia clave con el MILP normal)
# -----------------------------------------------------------------------------
# Cada escenario tiene:
#   - un multiplicador que escala todas las cargas
#   - una probabilidad (para reportar el costo esperado)
#
# Aqui usamos 3 escenarios. Podrias anadir mas (por ejemplo "demanda muy
# alta" para verano extremo) si tu sistema lo requiere.

escenarios_demanda = [
    ("bajo",   0.80, 0.25),   # 80% de la demanda nominal, prob 25%
    ("normal", 1.00, 0.50),   # demanda nominal, prob 50%
    ("alto",   1.20, 0.25),   # 120% de demanda, prob 25%
]

# Despacho proporcional para CADA escenario de demanda
def calcular_inyecciones(mult_demanda):
    """
    Devuelve {bus: inyeccion_MW} para un nivel de demanda dado.
    La generacion se escala proporcionalmente para cuadrar el balance.
    """
    cargas = [pd * mult_demanda for pd in cargas_mw]
    total_pd = sum(cargas)
    total_pmax = sum(generadores_pmax.values())
    factor = total_pd / total_pmax
    pg = {b: pmax*factor for b, pmax in generadores_pmax.items()}
    inyeccion = {}
    for b in range(1, TOTAL_BUSES + 1):
        inyeccion[b] = pg.get(b, 0.0) - cargas[b-1]
    return inyeccion


# =============================================================================
# CONSTRUCCION DEL MODELO MILP ESTOCASTICO
# =============================================================================

# Lista de TODOS los escenarios (combinacion de demanda x contingencia)
escenarios = []
for (nombre_d, mult, prob) in escenarios_demanda:
    escenarios.append((f"{nombre_d}_base", mult, prob/4, None))
    for c in CONTINGENCIAS:
        escenarios.append((f"{nombre_d}_K{c}", mult, prob/4, c))
# Cada escenario tiene: (nombre, mult_demanda, prob_conjunta, linea_caida)

print(f"Total de escenarios a considerar: {len(escenarios)}")
for (n, m, p, c) in escenarios:
    print(f"  {n:14s}  mult={m:.2f}  prob={p:.4f}  "
          f"contingencia={c if c else 'ninguna'}")
print()

modelo = pulp.LpProblem("ExpansionEstocastica", pulp.LpMinimize)

# x[c] = 1 si construimos el candidato (misma decision para todos los escenarios)
x = {c: pulp.LpVariable(f"x_{c}", cat="Binary")
     for c in range(len(candidatos))}

# theta y flujos: uno por bus/linea por escenario
theta = {}; P_e = {}; P_c = {}
for (nombre, _m, _p, _ck) in escenarios:
    for b in range(1, TOTAL_BUSES + 1):
        theta[(b, nombre)] = pulp.LpVariable(f"th_{b}_{nombre}",
                                             lowBound=-3.14, upBound=3.14)
    for l, (f, t, xl, rate) in enumerate(lineas_datos):
        P_e[(l, nombre)] = pulp.LpVariable(f"Pe_{l}_{nombre}",
                                           lowBound=-rate, upBound=rate)
    for c, (f, t, xc, rate, _cost) in enumerate(candidatos):
        P_c[(c, nombre)] = pulp.LpVariable(f"Pc_{c}_{nombre}",
                                           lowBound=-rate, upBound=rate)

# Slack angle = 0 en cada escenario
for (nombre, _m, _p, _ck) in escenarios:
    modelo += theta[(SLACK_BUS, nombre)] == 0, f"slack_{nombre}"

# (1) Balance de potencia en cada bus y escenario
for (nombre, mult, _p, _ck) in escenarios:
    inyec = calcular_inyecciones(mult)
    for b in range(1, TOTAL_BUSES + 1):
        flujos = []
        for l, (fb, tb, xl, r) in enumerate(lineas_datos):
            if fb == b: flujos.append(-P_e[(l, nombre)])
            elif tb == b: flujos.append( P_e[(l, nombre)])
        for c, (fc, tc, xc, r, _co) in enumerate(candidatos):
            if fc == b: flujos.append(-P_c[(c, nombre)])
            elif tc == b: flujos.append( P_c[(c, nombre)])
        modelo += (pulp.lpSum(flujos) == inyec[b]), f"bal_{b}_{nombre}"

# (2) Fisica de las lineas existentes
for (nombre, _m, _p, contingencia) in escenarios:
    for l, (f, t, xl, r) in enumerate(lineas_datos):
        if contingencia is not None and l == contingencia - 1:
            modelo += P_e[(l, nombre)] == 0, f"out_{l}_{nombre}"
        else:
            modelo += (P_e[(l, nombre)]
                       == (theta[(f, nombre)] - theta[(t, nombre)])
                       * BASE_MVA / xl), f"fis_{l}_{nombre}"

# (3) Fisica disjuntiva de las candidatas
for (nombre, _m, _p, _ck) in escenarios:
    for c, (f, t, xc, r, _co) in enumerate(candidatos):
        e = P_c[(c, nombre)] - (theta[(f, nombre)] - theta[(t, nombre)]) * BASE_MVA / xc
        modelo += e <=  BIG_M * (1 - x[c]), f"dy_p_{c}_{nombre}"
        modelo += e >= -BIG_M * (1 - x[c]), f"dy_n_{c}_{nombre}"

# (4) Capacidad de candidatas
for (nombre, _m, _p, _ck) in escenarios:
    for c, (f, t, xc, r, _co) in enumerate(candidatos):
        modelo += P_c[(c, nombre)] <=  r * x[c], f"cp_{c}_{nombre}"
        modelo += P_c[(c, nombre)] >= -r * x[c], f"cn_{c}_{nombre}"

# Objetivo: minimizar el costo de las lineas construidas
modelo += pulp.lpSum(candidatos[c][4] * x[c]
                     for c in range(len(candidatos))), "costo_lineas"


# =============================================================================
# RESOLVER
# =============================================================================

print("Resolviendo MILP estocastico con CBC...")
print("  (con 12 escenarios puede tardar de 10 a 60 segundos)")
print()
estado = modelo.solve(pulp.PULP_CBC_CMD(msg=0, timeLimit=300))
print(f"Estado del solver  : {pulp.LpStatus[estado]}")
print(f"Costo optimo total : {pulp.value(modelo.objective):.1f} unidades")
print()

construidos = [c for c in range(len(candidatos)) if x[c].value() > 0.5]
print(f"Lineas a construir : {len(construidos)}")
print()
print("Detalle:")
for c in construidos:
    f, t, xc, r, co = candidatos[c]
    print(f"  candidato #{c+1:2d}  ({f:2d}-{t:2d})  rateA={r}  costo={co}")

print()
print("Verificacion en cada escenario:")
print("-" * 65)
for (nombre, mult, prob, _ck) in escenarios:
    max_pct = 0.0
    for l, (f, t, xl, r) in enumerate(lineas_datos):
        if abs(P_e[(l, nombre)].value()) / r > max_pct/100:
            max_pct = abs(P_e[(l, nombre)].value()) / r * 100
    for c in construidos:
        rate = candidatos[c][3]
        if abs(P_c[(c, nombre)].value()) / rate > max_pct/100:
            max_pct = abs(P_c[(c, nombre)].value()) / rate * 100
    print(f"  {nombre:14s}  prob={prob:.4f}  "
          f"carga maxima en alguna linea: {max_pct:5.1f}%")

print()
print("COMPARACION CON EL CASO DETERMINISTICO:")
print(f"  Deterministico (3 escenarios)   : ~260 unidades  (8 lineas)")
print(f"  Estocastico    (12 escenarios)  : {pulp.value(modelo.objective):.0f} unidades  "
      f"({len(construidos)} lineas)")
print()
print("La diferencia es la 'prima de seguridad' que pagamos para que el plan")
print("aguante tambien escenarios de alta demanda. En la practica, este tipo")
print("de planeamiento es lo que usan las empresas que diseñan redes nuevas:")
print("toman varios futuros plausibles y se aseguran de cubrirlos todos.")

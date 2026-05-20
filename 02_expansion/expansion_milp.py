# =============================================================================
#  EXPANSION DE TRANSMISION  -  MODELO MILP EXACTO CON PULP
#  Caso: IEEE 24-bus con candidatos de mpc.ne_branch
#
#  QUE HACE ESTE SCRIPT (resumen para principiantes):
#  --------------------------------------------------
#  Resuelve el MISMO problema que el script greedy, pero en lugar de
#  ir tomando decisiones de una en una, formula TODO como un problema
#  matematico unico y le pide a un solver matematico que encuentre la
#  solucion OPTIMA (la mas barata posible que cumple todas las reglas).
#
#  El tipo de problema se llama:
#     MILP = Mixed-Integer Linear Programming (programacion lineal
#            entera mixta).
#
#  "Mixta" porque combina:
#     - Variables BINARIAS (0 o 1): construir o no construir cada candidato.
#     - Variables CONTINUAS: angulos en cada bus y flujos por cada linea.
#
#  COMO INSTALAR Y EJECUTAR:
#  -------------------------
#  Primero abre una terminal (cmd en Windows, Terminal en Mac/Linux) y haz:
#       pip install pulp numpy
#  Despues, en la misma carpeta donde guardes este archivo:
#       python expansion_milp.py
#
#  PuLP trae incluido un solver llamado CBC (gratuito y de codigo abierto)
#  asi que no tienes que instalar nada mas.
#
#  TIEMPO DE EJECUCION ESPERADO:
#  Con 4 escenarios (base + 3 contingencias) y 40 candidatos, CBC suele
#  resolverlo en pocos segundos en una laptop normal.
# =============================================================================

import pulp
import numpy as np

# -----------------------------------------------------------------------------
# DATOS DE ENTRADA (los mismos del archivo case24IEEE_P_Glo_r.m)
# -----------------------------------------------------------------------------

BASE_MVA = 100
TOTAL_BUSES = 24
SLACK_BUS = 1

cargas_mw = [
    324, 291, 540, 222, 213, 408, 375, 513, 525, 585,
      0,   0, 795, 582, 951, 300,   0, 999, 543, 384,
      0,   0,   0,   0,
]

generadores_pmax = {
    1: 576, 2: 576, 7: 900, 13: 1773, 15: 645, 16: 465,
    18: 1200, 21: 1200, 22: 900, 23: 1980,
}

# Lineas existentes:  (from, to, x, rateA)
lineas_datos = [
    (1, 2,  0.0139, 200), (1, 3,  0.2112, 220), (1, 5,  0.0845, 220),
    (2, 4,  0.1267, 220), (2, 6,  0.1920, 220), (3, 9,  0.1190, 220),
    (3,24,  0.0839, 600), (4, 9,  0.1037, 220), (5,10,  0.0883, 220),
    (6,10,  0.0605, 200), (7, 8,  0.0614, 220), (8, 9,  0.1651, 220),
    (8,10,  0.1651, 220), (9,11,  0.0839, 600), (9,12,  0.0839, 600),
    (10,11, 0.0839, 600), (10,12, 0.0839, 600), (11,13, 0.0476, 625),
    (11,14, 0.0418, 625), (12,13, 0.0476, 625), (12,23, 0.0966, 625),
    (13,23, 0.0865, 625), (14,16, 0.0389, 625), (15,16, 0.0173, 625),
    (15,21, 0.0490, 625), (15,21, 0.0490, 625), (15,24, 0.0519, 625),
    (16,17, 0.0259, 625), (16,19, 0.0231, 625), (17,18, 0.0144, 625),
    (17,22, 0.1053, 625), (18,21, 0.0259, 625), (18,21, 0.0259, 625),
    (19,20, 0.0396, 625), (19,20, 0.0396, 625), (20,23, 0.0216, 625),
    (20,23, 0.0216, 625), (21,22, 0.0678, 625),
]

# Candidatos:  (from, to, x, rateA, costo)
candidatos = [
    ( 1, 2,  0.0139, 200,   3), ( 1, 3,  0.2112, 220,  55),
    ( 1, 5,  0.0845, 220,  22), ( 1, 8,  0.1344, 220,  35),
    ( 2, 4,  0.1267, 220,  33), ( 2, 6,  0.1920, 220,  50),
    ( 2, 8,  0.1267, 220,  33), ( 3, 9,  0.1190, 220,  31),
    ( 3,24,  0.0839, 600,  50), ( 4, 9,  0.1037, 220,  27),
    ( 5,10,  0.0883, 220,  23), ( 6, 7,  0.1920, 220,  50),
    ( 6,10,  0.0605, 200,  16), ( 7, 8,  0.0614, 220,  16),
    ( 8, 9,  0.1651, 220,  43), ( 8,10,  0.1651, 220,  43),
    ( 9,11,  0.0839, 600,  50), ( 9,12,  0.0839, 600,  50),
    (10,11,  0.0839, 600,  50), (10,12,  0.0839, 600,  50),
    (11,13,  0.0476, 625,  66), (11,14,  0.0418, 625,  58),
    (12,13,  0.0476, 625,  66), (12,23,  0.0966, 625, 134),
    (13,14,  0.0447, 625,  62), (13,23,  0.0865, 625, 120),
    (14,16,  0.0389, 625,  54), (14,23,  0.0620, 625,  86),
    (15,16,  0.0173, 625,  24), (15,21,  0.0490, 625,  68),
    (15,24,  0.0519, 625,  72), (16,17,  0.0259, 625,  36),
    (16,19,  0.0231, 625,  32), (16,23,  0.0822, 625, 114),
    (17,18,  0.0144, 625,  20), (17,22,  0.1053, 625, 146),
    (18,21,  0.0259, 625,  36), (19,20,  0.0396, 625,  55),
    (19,23,  0.0606, 625,  84), (20,23,  0.0216, 625,  30),
    (21,22,  0.0678, 625,  94),
]

# Contingencias declaradas en mpc.N1contingency del archivo
CONTINGENCIAS = [5, 10, 22]   # indices de lineas existentes (1-indexed)

# Big-M para la restriccion disjuntiva. Tiene que ser lo suficientemente
# grande para "soltar" la restriccion cuando el candidato no se construye,
# pero no tan grande que cause problemas numericos.
BIG_M = 5000.0   # en MW

# -----------------------------------------------------------------------------
# Despacho de generacion (igual que antes: proporcional al pmax)
# -----------------------------------------------------------------------------

total_carga = sum(cargas_mw)
total_pmax = sum(generadores_pmax.values())
factor = total_carga / total_pmax
generadores_pg_mw = {b: pmax * factor for b, pmax in generadores_pmax.items()}

# Inyeccion neta en cada bus (gen - carga) en MW
inyeccion_mw = {}
for bus in range(1, TOTAL_BUSES + 1):
    pg = generadores_pg_mw.get(bus, 0.0)
    pd = cargas_mw[bus - 1]
    inyeccion_mw[bus] = pg - pd


# =============================================================================
# CONSTRUCCION DEL MODELO MILP
# =============================================================================

# Definimos los ESCENARIOS:
#   - 'base' representa el sistema con todas las lineas en servicio
#   - cada contingencia (numero de linea) representa un escenario donde
#     esa linea esta fuera de servicio
escenarios = ["base"] + [f"K{c}" for c in CONTINGENCIAS]

def linea_caida(escenario):
    """Devuelve el indice (0-based) de la linea que esta fuera en cada
    escenario, o None si es el caso base."""
    if escenario == "base":
        return None
    num = int(escenario[1:])   # quitar la 'K' y convertir a entero
    return num - 1             # pasar a 0-based

# Crear el modelo: minimizar costo total
modelo = pulp.LpProblem("ExpansionTransmision", pulp.LpMinimize)

# -------------- VARIABLES DE DECISION --------------

# x[c] = 1 si construimos el candidato c, 0 si no
x = {}
for c in range(len(candidatos)):
    x[c] = pulp.LpVariable(f"x_{c}", cat="Binary")

# theta[b, k] = angulo en el bus b en el escenario k (radianes, p.u.)
theta = {}
for b in range(1, TOTAL_BUSES + 1):
    for k in escenarios:
        theta[(b, k)] = pulp.LpVariable(f"theta_{b}_{k}",
                                        lowBound=-3.14, upBound=3.14)

# Fijar theta del slack = 0 en cada escenario
for k in escenarios:
    modelo += theta[(SLACK_BUS, k)] == 0, f"slack_{k}"

# P_e[l, k] = flujo (en MW) por la linea existente l en el escenario k
P_e = {}
for l, (f, t, xl, rate) in enumerate(lineas_datos):
    for k in escenarios:
        P_e[(l, k)] = pulp.LpVariable(f"Pe_{l}_{k}",
                                      lowBound=-rate, upBound=rate)

# P_c[c, k] = flujo por la linea candidata c en el escenario k
P_c = {}
for c, (f, t, xc, rate, _cost) in enumerate(candidatos):
    for k in escenarios:
        P_c[(c, k)] = pulp.LpVariable(f"Pc_{c}_{k}",
                                      lowBound=-rate, upBound=rate)


# -------------- RESTRICCIONES --------------

# (1) BALANCE DE POTENCIA EN CADA BUS Y ESCENARIO
#     "lo que entra = lo que sale" en cada nodo
for b in range(1, TOTAL_BUSES + 1):
    for k in escenarios:
        flujos_que_entran_o_salen = []

        # Lineas existentes que tocan al bus b
        for l, (fb, tb, xl, rate) in enumerate(lineas_datos):
            if fb == b:
                flujos_que_entran_o_salen.append(-P_e[(l, k)])   # sale
            elif tb == b:
                flujos_que_entran_o_salen.append( P_e[(l, k)])   # entra

        # Lineas candidatas que tocan al bus b
        for c, (fc, tc, xc, rate, _cost) in enumerate(candidatos):
            if fc == b:
                flujos_que_entran_o_salen.append(-P_c[(c, k)])
            elif tc == b:
                flujos_que_entran_o_salen.append( P_c[(c, k)])

        # Suma = inyeccion neta del bus  (en MW)
        modelo += (pulp.lpSum(flujos_que_entran_o_salen)
                   == inyeccion_mw[b]), f"balance_{b}_{k}"


# (2) ECUACION FISICA DE FLUJO POR LAS LINEAS EXISTENTES
#     P = (theta_from - theta_to) / x   en p.u.  ->  multiplicar por BASE_MVA
#     Si la linea cae en el escenario k, fijamos su flujo a 0 y NO aplicamos
#     la ecuacion de flujo.
for l, (f, t, xl, rate) in enumerate(lineas_datos):
    for k in escenarios:
        if linea_caida(k) == l:
            # Linea fuera de servicio en este escenario
            modelo += P_e[(l, k)] == 0, f"out_{l}_{k}"
        else:
            modelo += (P_e[(l, k)]
                       == (theta[(f, k)] - theta[(t, k)]) * BASE_MVA / xl
                       ), f"fisica_{l}_{k}"


# (3) ECUACION FISICA DE FLUJO POR LAS CANDIDATAS (DISJUNTIVA, Big-M)
#     Si x[c] = 1, la candidata se comporta como linea normal.
#     Si x[c] = 0, la diferencia entre P_c y la fisica puede ser "cualquier
#                 cosa" (acotada por Big-M), pero P_c esta fijado a 0 por la
#                 restriccion de capacidad de abajo.
for c, (f, t, xc, rate, _cost) in enumerate(candidatos):
    for k in escenarios:
        # |P_c - (theta_from - theta_to)*BASE/xc| <= M*(1 - x[c])
        expr = P_c[(c, k)] - (theta[(f, k)] - theta[(t, k)]) * BASE_MVA / xc
        modelo += expr <=  BIG_M * (1 - x[c]), f"disyM_pos_{c}_{k}"
        modelo += expr >= -BIG_M * (1 - x[c]), f"disyM_neg_{c}_{k}"


# (4) LIMITES DE CAPACIDAD DE LAS CANDIDATAS
#     Solo pueden llevar flujo si fueron construidas: |P_c| <= rateA * x[c]
for c, (f, t, xc, rate, _cost) in enumerate(candidatos):
    for k in escenarios:
        modelo += P_c[(c, k)] <=  rate * x[c], f"capP_{c}_{k}"
        modelo += P_c[(c, k)] >= -rate * x[c], f"capN_{c}_{k}"


# -------------- FUNCION OBJETIVO --------------
# Minimizar la suma de costos de los candidatos construidos
modelo += pulp.lpSum(candidatos[c][4] * x[c]
                     for c in range(len(candidatos))), "costo_total"


# =============================================================================
# RESOLVER
# =============================================================================

print("Resolviendo el MILP con CBC...")
print("  (puede tardar unos segundos, no te asustes si parece colgado)")
print()

# msg=0 silencia el solver; cambia a msg=1 si quieres ver su log detallado
estado = modelo.solve(pulp.PULP_CBC_CMD(msg=0, timeLimit=120))

print(f"Estado del solver  : {pulp.LpStatus[estado]}")
print(f"Costo optimo total : {pulp.value(modelo.objective):.1f} unidades")
print()


# =============================================================================
# REPORTAR LA SOLUCION
# =============================================================================

print("=" * 65)
print("  PLAN DE EXPANSION OPTIMO")
print("=" * 65)

construidos = []
for c in range(len(candidatos)):
    if x[c].value() > 0.5:   # variable binaria 'aproximadamente 1'
        construidos.append(c)

if not construidos:
    print("  No es necesario construir ninguna linea.")
else:
    print(f"  Lineas a construir : {len(construidos)}")
    print(f"  Costo total        : "
          f"{sum(candidatos[c][4] for c in construidos)} unidades")
    print()
    print("  Detalle:")
    for c in construidos:
        f, t, xc, rate, costo = candidatos[c]
        print(f"    candidato #{c+1:2d}  ({f:2d}-{t:2d})  "
              f"x={xc:.4f}  rateA={rate}  costo={costo}")

print()
print("Verificacion en cada escenario:")
print("-" * 65)
for k in escenarios:
    # Encontrar la sobrecarga maxima (debe ser 0)
    max_pct = 0.0
    for l, (f, t, xl, rate) in enumerate(lineas_datos):
        if abs(P_e[(l, k)].value()) / rate > max_pct / 100:
            max_pct = abs(P_e[(l, k)].value()) / rate * 100
    for c in construidos:
        f, t, xc, rate, _ = candidatos[c]
        if abs(P_c[(c, k)].value()) / rate > max_pct / 100:
            max_pct = abs(P_c[(c, k)].value()) / rate * 100
    print(f"  escenario {k:5s}: carga maxima en alguna linea = {max_pct:5.1f}%")

print()
print("Nota:  si quieres comparar con la solucion greedy, mira el costo total.")
print("       El MILP encuentra la solucion mas barata posible que cumple las")
print("       restricciones. Si tu greedy llego a 275 y el MILP dice 260,")
print("       quiere decir que el greedy se quedo en un optimo local.")

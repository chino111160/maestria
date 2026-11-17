"""Comprobaciones sobre el registro serie (Partes 2 y 3 de la Práctica 5).

Uso: python -I tests/verificar_log.py evidencia/serial.log [--acks N] [--max-latencia-us 50000]

1. Panel ordenado: cada panel son líneas seguidas (encabezado, Corriente, Temperatura, LED/relé y,
   si hay sobrecorriente, el aviso) sin ninguna otra salida en medio. Lo mismo para la tabla de
   métricas de T_monitor (Parte 3), delimitada por '--- METRICAS' y '--- FIN METRICAS ---'.
2. Reconocimientos: si se pasa --acks N, exactamente N líneas 'Alarma reconocida'; todas con
   latencia menor al máximo (50 ms por defecto, el requisito de la guía).
3. Un solo arranque ('rst:') y ninguna señal de fallo (Guru Meditation, panic, abort, canary,
   stack overflow, brownout).

El registro de la CLI de Wokwi a veces pierde el salto de línea en el borde entre dos trozos de la
salida serie; antes de revisar se restituye delante de cada marcador conocido.
"""
import re
import sys

args = sys.argv[1:]
ruta = args[0]
acks_esperados = int(args[args.index("--acks") + 1]) if "--acks" in args else None
max_lat = int(args[args.index("--max-latencia-us") + 1]) if "--max-latencia-us" in args else 50000

texto = open(ruta, encoding="utf-8", errors="replace").read()
marcadores = (r"(--- PANEL|--- METRICAS|--- FIN METRICAS|Corriente:|Temperatura:|LED alarma:|AVISO:|"
              r"Alarma reconocida|\[T_(?:alarma|corriente|temperatura|panel|monitor)\]|OPT_|Opciones activas)")
texto = re.sub(r"(?<![T_(?:alarma|corriente|temperatura|panel|monitor)])" + marcadores, r"\n\1", texto)
lineas = [l.rstrip() for l in texto.splitlines() if l.strip()]
ok = True


def fallo(msg):
    global ok
    ok = False
    print("FALLA:", msg)


# 1a. Paneles
paneles = [i for i, l in enumerate(lineas) if l.startswith("--- PANEL")]
rotos = completos = 0
for i in paneles:
    bloque = lineas[i + 1:i + 3]
    siguiente = lineas[i + 3:i + 5]
    if len(bloque) < 2 or len(siguiente) < 1:
        continue  # el registro terminó a mitad de panel
    completos += 1
    bien = (bloque[0].startswith("Corriente:") and bloque[1].startswith("Temperatura:")
            and siguiente[0].startswith("LED alarma:"))
    if not bien:
        rotos += 1
print(f"Paneles completos: {completos}, desordenados: {rotos}")
if rotos or not completos:
    fallo("paneles desordenados o ausentes")

# 1b. Tablas de métricas
tablas = [i for i, l in enumerate(lineas) if l.startswith("--- METRICAS")]
rotas = cerradas = 0
for i in tablas:
    fin = next((j for j in range(i + 1, len(lineas)) if lineas[j].startswith("--- FIN METRICAS")), None)
    if fin is None:
        continue  # el registro terminó a mitad de tabla
    cerradas += 1
    interior = lineas[i + 1:fin]
    if any(l.startswith(("--- PANEL", "Alarma reconocida", "AVISO", "[T_")) for l in interior):
        rotas += 1
if tablas:
    print(f"Tablas de metricas: {cerradas}, mezcladas con otra salida: {rotas}")
    if rotas or not cerradas:
        fallo("tablas de métricas mezcladas o incompletas")

# 2. Reconocimientos
acks = [l for l in lineas if l.startswith("Alarma reconocida")]
lat = [int(m.group(1)) for l in acks if (m := re.search(r"latencia:\s*(\d+)\s*us", l))]
if acks:
    print(f"Reconocimientos: {len(acks)}; latencia min/media/max = {min(lat)}/{sum(lat)//len(lat)}/{max(lat)} us")
    if len(lat) != len(acks) or max(lat) >= max_lat:
        fallo(f"latencia >= {max_lat} us o ilegible")
else:
    print("Reconocimientos: 0")
if acks_esperados is not None and len(acks) != acks_esperados:
    fallo(f"se esperaban {acks_esperados} reconocimientos y hay {len(acks)}")

# 3. Reinicios y fallos
arranques = sum(1 for l in lineas if "rst:" in l)
fallos = [l for l in lineas if re.search(r"Guru|panic|abort[T_(?:alarma|corriente|temperatura|panel|monitor)]\)|canary|overflow|Brownout|Backtrace", l, re.I)]
print(f"Arranques (rst:): {arranques}; lineas de fallo: {len(fallos)}")
if arranques != 1 or fallos:
    fallo("reinicio o fallo en el registro")

print("RESULTADO:", "CUMPLE" if ok else "FALLA")
sys.exit(0 if ok else 1)

"""Comprobaciones sobre el log serie de la Parte 2 (borrador provisional).
Uso: python -I tests/verificar_log.py evidencia/serial_escenario.log

1. Entre 'RECONOCIDA' y el rearme (primer panel con LED APAGADO) no debe haber ningún 'AVISO'.
2. Cada panel debe salir con sus 4 líneas seguidas (sin intercalar otra tarea).
3. Sin 'mensajes perdidos', fallos de mutex, pánicos ni reinicios (un solo 'rst:' = el arranque).
"""
import re
import sys

texto = open(sys.argv[1], encoding="utf-8", errors="replace").read()

# El registro de la CLI de Wokwi a veces pierde el salto de línea en el borde entre dos trozos de
# la salida serie. Se restituye antes de cada marcador conocido para revisar línea a línea.
marcadores = r"(\[T_(?:corriente|temperatura|panel)\]|--- PANEL|Corriente:|Temperatura:|LED alarma:|AVISO:|RECONOCIDA:)"
texto = re.sub(r"(?<!\n)" + marcadores, r"\n\1", texto)
texto = re.sub(r"(Rele ventilador: (?:ENCENDIDO|APAGADO))(?!\n)", r"\1\n", texto)
lineas = [l for l in texto.splitlines() if l.strip()]
ok = True

# 1. Avisos tras el reconocimiento, hasta el primer panel con LED APAGADO
reco = next((i for i, l in enumerate(lineas) if l.startswith("RECONOCIDA")), None)
if reco is None:
    print("FALLA: no aparece RECONOCIDA")
    ok = False
else:
    fin = next((i for i in range(reco, len(lineas)) if lineas[i].startswith("LED alarma: APAGADO")), len(lineas))
    avisos = [i + 1 for i in range(reco, fin) if lineas[i].startswith("AVISO")]
    print(f"Avisos entre RECONOCIDA (linea {reco + 1}) y el rearme (linea {fin + 1}): {len(avisos)}")
    ok &= not avisos and fin < len(lineas)

# 2. Atomicidad de los paneles
paneles = [i for i, l in enumerate(lineas) if l.startswith("[T_panel]")]
esperado = ["--- PANEL DEL TABLERO ---", "Corriente:", "Temperatura:", "LED alarma:"]
rotos = 0
completos = 0
for i in paneles:
    bloque = lineas[i + 1:i + 5]
    if len(bloque) < 4:
        continue  # el log terminó a mitad de panel
    completos += 1
    if not all(b.startswith(e) for b, e in zip(bloque, esperado)):
        rotos += 1
print(f"Paneles completos: {completos}, mezclados con otra salida: {rotos}")
ok &= rotos == 0 and completos > 0

# 3. Errores y reinicios
malos = [l for l in lineas if re.search(r"perdidos|mutex|panic|Guru|overflow", l)]
arranques = sum(1 for l in lineas if "rst:" in l)
print(f"Lineas de error: {len(malos)}; arranques (rst:): {arranques}")
ok &= not malos and arranques == 1

print("RESULTADO:", "CUMPLE" if ok else "FALLA")
sys.exit(0 if ok else 1)

"""Prueba de ADR (L10, 28-nov-2026): activa el ADR del nodo2 por serie y registra con marca de hora todo lo que
imprime (lineas TX con DR/SF/frecuencia y avisos de bajada).
Uso: .venv\Scripts\python.exe resultados\registro_adr.py COM3 salida.log minutos [--sin-adr]
"""
import datetime, sys, time
sys.path.insert(0, r"C:\Users\chino\Documents\maestria\M8_Informatica Industrial\Laboratorio_L10_LoRa")
from enviar_comando import abrir

puerto, salida, minutos = sys.argv[1], sys.argv[2], float(sys.argv[3])
s = abrir(puerto); time.sleep(0.5)
with open(salida, "a", encoding="utf-8") as f:
    def nota(t):
        l = f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S} {t}"; print(l, flush=True); f.write(l + "\n"); f.flush()
    if "--sin-adr" not in sys.argv:
        s.write(b"adr\n"); nota(">> adr")
    fin = time.time() + 60 * minutos
    while time.time() < fin:
        try:
            l = s.readline().decode(errors="replace").strip()
        except Exception as e:  # p. ej. se desconecto el USB
            nota(f"## puerto cerrado: {e}"); break
        if l and not l.startswith("# boton"):
            nota(l)

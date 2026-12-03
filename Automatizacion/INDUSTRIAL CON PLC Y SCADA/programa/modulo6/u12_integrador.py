"""U12 — Proyecto integrador: campo -> PLC -> red -> SCADA -> plataforma de datos.

  Campo     : tanque, bomba con variador, transmisor LT-101 4-20 mA (cuentas 0..27648)
  PLC (1 s) : escalamiento, PID de nivel, alarmas LAH/LAL, horas de marcha (RTO),
              mapa de registros Modbus
  Red       : Modbus TCP real sobre 127.0.0.1
  SCADA (5 s): sondeo FC03, registro de alarmas, histórico comprimido, escritura del SP (FC16)
  I4.0      : resumen de KPI en JSON, listo para publicar por MQTT u OPC UA hacia un MES/nube

Guion: SP 2.0 m; t = 600 s el operador sube el SP a 2.8 m; t = 1200 s se dispara el variador
(caudal 0); t = 1500 s se rearma."""
import json
import matplotlib.pyplot as plt
from plc import (Tanque, PID, Alarma, RTO_AB, norm_x, scale_x, S7_NOMINAL, ServidorModbus,
                 ClienteModbus, float_a_regs, regs_a_float, puerta_giratoria)

T_FIN, DT_PLC, DT_SCADA = 2100, 1, 5
# ── mapa de registros (documentarlo es parte del entregable) ──
MAPA = {"nivel_m": (0, 2), "velocidad_pct": (2, 2), "alarmas": (4, 1), "min_marcha": (5, 1), "sp_m": (10, 2)}

planta = Tanque(area=2.0, h=2.0, cv=0.5)
srv = ServidorModbus(n_regs=20)
srv.regs[10:12] = float_a_regs(2.0)                  # SP inicial
pid = PID(kp=150, ti=120, dt=DT_PLC)                 # Kp %/m, Ti s
pid.manual(53.0), pid(2.0, 2.0), pid.retomar_auto()   # arranque sin salto desde el punto de equilibrio
lah, lal = Alarma("LAH-101", 3.2, "H", 0.05, 5), Alarma("LAL-101", 1.2, "L", 0.05, 5)
horas = RTO_AB(10_000 * 3600 * 1000)
scada = ClienteModbus(srv.puerto)

hist_t, hist_h, log_alarmas, alarmas_prev = [], [], [], 0
serie = {"t": [], "h": [], "sp": [], "u": []}
for t in range(T_FIN):
    # ─────────── PLC: un ciclo de la tarea de 1 s ───────────
    cuentas = int(round(planta.h / 4.0 * S7_NOMINAL))             # LT-101 0–4 m
    nivel = scale_x(0.0, norm_x(0, cuentas, S7_NOMINAL), 4.0)
    sp = regs_a_float(srv.regs[10:12])                            # SP escrito por el SCADA
    u = pid(sp, nivel)
    falla_vdf = 1200 <= t < 1500
    alarmas = 0
    for bitn, al in ((0, lah), (1, lal)):
        al.actualizar(nivel, DT_PLC)
        alarmas |= int(al.cond) << bitn
    alarmas |= int(falla_vdf) << 2
    horas(u > 5 and not falla_vdf, 1000)
    srv.regs[0:2] = float_a_regs(nivel)
    srv.regs[2:4] = float_a_regs(u)
    srv.regs[4] = alarmas
    srv.regs[5] = horas.ACC // 60000
    # ─────────── planta ───────────
    q_bomba = 0.0 if falla_vdf else 1.2 * u / 100
    planta.paso(q_bomba, 0.9 if t < 900 else 1.0, DT_PLC / 60)   # Tanque trabaja en minutos
    serie["t"].append(t), serie["h"].append(planta.h), serie["sp"].append(sp), serie["u"].append(u)

    # ─────────── SCADA: sondeo cada 5 s ───────────
    if t % DT_SCADA == 0:
        r = scada.leer(0, 6)
        h_s, u_s, al_s = regs_a_float(r[0:2]), regs_a_float(r[2:4]), r[4]
        hist_t.append(t), hist_h.append(h_s)
        cambios = al_s ^ alarmas_prev
        for bitn, nombre in ((0, "LAH-101 nivel alto"), (1, "LAL-101 nivel bajo"), (2, "falla del variador")):
            if cambios >> bitn & 1:
                log_alarmas.append((t, nombre, "ACTIVA" if al_s >> bitn & 1 else "normal", round(h_s, 2)))
        alarmas_prev = al_s
        if t == 600:
            scada.escribir_varios(10, float_a_regs(2.8))           # el operador cambia el SP

scada.cerrar()
srv.shutdown()

print("Mapa de registros Modbus (retención, dirección desde 0):")
for k, (d, n) in MAPA.items():
    print(f"   {k:14} 4{d + 1:04d}{'-4%04d' % (d + n) if n > 1 else '      '}  ({'REAL' if n == 2 else 'INT'})")

print("\nRegistro de alarmas visto por el SCADA (resolución 5 s):")
for t, nombre, est, h in log_alarmas:
    print(f"   t = {t:5d} s  {nombre:20} {est:7} nivel {h:.2f} m")

idx = puerta_giratoria(hist_t, hist_h, 0.02)
print(f"\nHistórico: {len(hist_h)} muestras sondeadas -> {len(idx)} guardadas (puerta giratoria ±2 cm)")

def media(a, b, k):
    v = serie[k][a:b]
    return sum(v) / len(v)

kpi = {
    "planta": "tanque-101",
    "periodo_s": T_FIN,
    "nivel_medio_m": {"sp_2.0": round(media(300, 600, "h"), 3), "sp_2.8": round(media(900, 1200, "h"), 3)},
    "velocidad_media_pct": round(media(900, 1200, "u"), 1),
    "minutos_marcha_bomba": srv.regs[5],
    "alarmas_activadas": sum(1 for a in log_alarmas if a[2] == "ACTIVA"),
    "nivel_minimo_en_falla_m": round(min(serie["h"][1200:1500]), 2),
    "segundos_saturado_100pct": sum(1 for x in serie["u"] if x >= 99.9),
}
print("\nResumen para la plataforma (JSON que publicaría un gateway por MQTT / OPC UA):")
print(json.dumps(kpi, indent=2, ensure_ascii=False))

fig, (a1, a2) = plt.subplots(2, 1, figsize=(8, 4.5), sharex=True)
a1.plot(serie["t"], serie["h"], lw=1, label="nivel real")
a1.plot(serie["t"], serie["sp"], "k:", lw=1, label="SP")
a1.plot([hist_t[i] for i in idx], [hist_h[i] for i in idx], "o", ms=3, label="histórico guardado")
a1.axhline(1.2, color="r", lw=0.6, ls="--"), a1.set_ylabel("m"), a1.legend(fontsize=7)
a2.plot(serie["t"], serie["u"], lw=1, color="C2"), a2.set_ylabel("velocidad %"), a2.set_xlabel("s")
a2.axvspan(1200, 1500, color="r", alpha=0.1, label="falla del variador"), a2.legend(fontsize=7)
fig.tight_layout(), fig.savefig("figs/u12_integrador.png", dpi=110)
print("Figura: figs/u12_integrador.png")

# Modelamiento de operaciones como procesos programados: secuencia de actividades con espera
import simpy

ACT = [("Lavado", 1.2), ("Llenado", 1.8), ("Tapado", 1.5)]
ESPERA_TRANSFERENCIA = 0.3

def unidad(env, nombre, bitacora):
    t0 = env.now
    for act, t in ACT:
        bitacora.append((round(env.now, 2), nombre, f"inicia {act}"))
        yield env.timeout(t)
        bitacora.append((round(env.now, 2), nombre, f"termina {act}"))
        if act != ACT[-1][0]:
            yield env.timeout(ESPERA_TRANSFERENCIA)      # tiempo de espera/transferencia
    bitacora.append((round(env.now, 2), nombre, f"SALE (tiempo total {env.now - t0:.2f})"))

env = simpy.Environment()
bit = []
env.process(unidad(env, "U1", bit))
env.process(unidad(env, "U2", bit))                      # dos unidades en paralelo (sin recursos limitados aun)
env.run()
for fila in sorted(bit):
    print(f"t={fila[0]:5.2f}  {fila[1]}  {fila[2]}")
print(f"\nTiempo esperado por unidad = {sum(t for _, t in ACT)} + 2*{ESPERA_TRANSFERENCIA} = {sum(t for _, t in ACT) + 2*ESPERA_TRANSFERENCIA:.1f} min")

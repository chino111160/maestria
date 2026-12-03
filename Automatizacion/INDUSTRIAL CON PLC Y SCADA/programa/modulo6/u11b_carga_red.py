"""U11 — Dimensionar una red de automatización: carga cíclica de PROFINET / EtherNet/IP
y capacidad de sondeo de un SCADA por Modbus TCP."""

ENLACE = 100e6                         # 100 Mbit/s


def bits_trama(datos_bytes):
    """Trama Ethernet en el cable: preámbulo+SFD 8 + cabecera 14 + datos (mín. 46) + FCS 4 + IFG 12."""
    return (8 + 14 + max(datos_bytes, 46) + 4 + 12) * 8


print("1) Carga cíclica de E/S distribuidas en el puerto del controlador")
print("   (Ethernet conmutada full duplex: cada equipo envía una trama por ciclo hacia el")
print("   controlador; se mide el sentido más cargado, equipos -> controlador)")
print(f"   {'red':20} {'equipos':>7} {'bytes E/S':>9} {'ciclo':>6} {'carga':>7}")
casos = [("PROFINET RT", 16, 32, 0.004), ("PROFINET RT", 64, 64, 0.002), ("PROFINET RT", 128, 100, 0.001),
         ("EtherNet/IP (RPI)", 30, 64, 0.010), ("EtherNet/IP (RPI)", 30, 64, 0.002)]
for red, n, datos, ciclo in casos:
    # PROFINET RT y EtherNet/IP llevan cabeceras propias (~10 y ~42 bytes sobre Ethernet)
    extra = 10 if "PROFINET" in red else 42
    bps = n * bits_trama(datos + extra) / ciclo
    print(f"   {red:20} {n:7d} {datos:9d} {ciclo * 1000:4.0f} ms {bps / ENLACE:6.1%}")
print("   Regla práctica: mantener la carga cíclica por debajo de ~50 % del enlace; en anillos")
print("   y con tráfico de diagnóstico/HMI se reserva el resto.")

print("\n2) ¿Cuántos tags puede sondear un SCADA por Modbus TCP?")
print("   Cada petición FC03 trae hasta 125 registros; el tiempo de ida y vuelta lo pone el equipo.")
print(f"   {'tags (registros)':>16} {'peticiones':>10} {'resp. 10 ms':>11} {'resp. 50 ms':>11}")
for tags in (100, 1000, 5000, 20000):
    pet = -(-tags // 125)
    print(f"   {tags:16,d} {pet:10d} {pet * 0.010:9.2f} s {pet * 0.050:9.2f} s")
print("   Con 20 000 registros y 50 ms por respuesta, un barrido secuencial tarda 8 s:")
print("   se agrupan direcciones contiguas, se reparten tags por clases de refresco (1 s / 10 s / 60 s)")
print("   o se cambia a un modelo por suscripción (OPC UA, MQTT) en vez de sondeo.")

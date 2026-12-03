"""U11 — Modbus TCP por dentro: tramas MBAP, funciones 03/06/16, excepciones y REAL en
dos registros. Servidor y cliente reales sobre TCP en 127.0.0.1."""
from plc import ServidorModbus, ClienteModbus, float_a_regs, regs_a_float, hexa

srv = ServidorModbus(n_regs=20)
srv.regs[0:2] = float_a_regs(2.37)               # nivel (m) como REAL en 40001-40002
srv.regs[2] = 1                                  # estado de la bomba en 40003
cli = ClienteModbus(srv.puerto, unidad=1)

print("1) Leer 3 registros de retención desde la dirección 0 (= 40001 en notación «Modicon»)")
regs = cli.leer(0, 3)
tx, rx = cli.ultima_trama
print(f"   petición  : {hexa(tx)}")
print("               tid=0001 proto=0000 largo=0006 unidad=01 | FC=03 inicio=0000 cantidad=0003")
print(f"   respuesta : {hexa(rx)}")
print(f"               FC=03 bytes=06 | {regs}")
print(f"   nivel = regs_a_float({regs[:2]}) = {regs_a_float(regs[:2]):.2f} m; bomba = {regs[2]}")

print("\n2) El mismo REAL leído con el orden de palabras equivocado (CDAB en vez de ABCD)")
print(f"   {regs_a_float(regs[:2], 'CDAB'):.4g}  <- típico al integrar equipos de marcas distintas")

print("\n3) Escribir un setpoint: FC16 (varios registros) con un REAL de 2.80 m en 40011-40012")
cli.escribir_varios(10, float_a_regs(2.80))
print(f"   petición  : {hexa(cli.ultima_trama[0])}")
print(f"   en el servidor: {regs_a_float(srv.regs[10:12]):.2f} m")

print("\n4) FC06 (un registro) y una excepción")
cli.escribir(2, 0)
print(f"   bomba := 0 -> servidor regs[2] = {srv.regs[2]}")
try:
    cli.leer(18, 5)
except IOError as e:
    print(f"   leer 5 registros desde 18 (solo hay 20): {e}")
    print(f"   respuesta : {hexa(cli.ultima_trama[1])}   (FC 03 + 0x80 = 0x83, código 02)")

cli.cerrar()
srv.shutdown()

print("\n5) Notación de direcciones (fuente frecuente de errores de «uno»)")
for area, rango, fc in (("Bobinas (coils)", "00001–09999", "01 leer / 05, 15 escribir"),
                        ("Entradas discretas", "10001–19999", "02 leer"),
                        ("Registros de entrada", "30001–39999", "04 leer"),
                        ("Registros de retención", "40001–49999", "03 leer / 06, 16 escribir")):
    print(f"   {area:24} {rango:12} FC {fc}")
print("   En la trama la dirección es la posición desde 0: 40001 -> 0, 40011 -> 10.")

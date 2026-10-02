from pymodbus.client import ModbusTcpClient

c = ModbusTcpClient('172.28.0.30', port=5020)
c.connect()

print('--- LECTURA INICIAL (una sola peticion cada tabla) ---')
entradas = c.read_discrete_inputs(0, count=4, device_id=1).bits[:4]
print('4 entradas (Marcha,Paro,Emergencia,Puerta):', entradas)
salidas = c.read_coils(0, count=5, device_id=1).bits[:5]
print('5 salidas (verde,rojo,ventilador,bomba,sirena):', salidas)

print()
print('--- Arrancar la bomba sola (FC05 sobre coil 3) ---')
c.write_coil(3, True, device_id=1)
salidas = c.read_coils(0, count=5, device_id=1).bits[:5]
print('5 salidas ahora:', salidas)

print()
print('--- PARADA DE EMERGENCIA (FC15 desde el coil 0): verde OFF, rojo ON, ventilador ON, bomba OFF, sirena ON ---')
prediccion = [False, True, True, False, True]
print('Prediccion (bits):', [int(b) for b in prediccion])
c.write_coils(0, prediccion, device_id=1)
salidas = c.read_coils(0, count=5, device_id=1).bits[:5]
print('5 salidas tras la emergencia:', salidas)
print('Coincide con la prediccion:', salidas == prediccion)

c.close()

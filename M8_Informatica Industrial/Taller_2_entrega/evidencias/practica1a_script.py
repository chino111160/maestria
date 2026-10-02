from pymodbus.client import ModbusTcpClient

c = ModbusTcpClient('172.28.0.30', port=5020)
c.connect()
print('--- LECTURA INICIAL ---')
print('Pulsador (discrete input, FC02):', c.read_discrete_inputs(0, count=1, device_id=1).bits[0])
print('LED, Ventilador (coils, FC01):  ', c.read_coils(0, count=2, device_id=1).bits[:2])
print('Temp, CO (input reg, FC04):     ', c.read_input_registers(0, count=2, device_id=1).registers)
print('Consigna, Umbral (holding, FC03):', c.read_holding_registers(0, count=2, device_id=1).registers)

print()
print('--- ESCRITURA (FC05): encender LED ---')
c.write_coil(0, True, device_id=1)
print('LED, Ventilador ahora:', c.read_coils(0, count=2, device_id=1).bits[:2])

print()
print('--- ESCRITURA (FC15): LED y ventilador ON juntos ---')
c.write_coils(0, [True, True], device_id=1)
print('LED, Ventilador ahora:', c.read_coils(0, count=2, device_id=1).bits[:2])

print()
print('--- ESCRITURA (FC06): subir consigna a 28.0 C ---')
c.write_register(0, 280, device_id=1)
print('Consigna, Umbral ahora:', c.read_holding_registers(0, count=2, device_id=1).registers)

print()
print('--- ESCRITURA (FC16): consigna 26.0C + umbral 1000ppm juntos ---')
c.write_registers(0, [260, 1000], device_id=1)
print('Consigna, Umbral ahora:', c.read_holding_registers(0, count=2, device_id=1).registers)

c.close()

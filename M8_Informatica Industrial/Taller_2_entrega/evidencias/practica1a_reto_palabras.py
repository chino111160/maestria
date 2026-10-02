from pymodbus.client import ModbusTcpClient

c = ModbusTcpClient('172.28.0.30', port=5020)
c.connect()

print('--- LECTURA INICIAL ---')
medidas = c.read_input_registers(0, count=4, device_id=1).registers
print('4 medidas (Temp,Humedad,CO,Presion):', medidas, '-> 23.5C, 48.0%, 612ppm, 1013hPa')
parametros = c.read_holding_registers(0, count=5, device_id=1).registers
print('5 parametros (ConsignaT,ConsignaH,UmbralCO,Ventilador%,Modo):', parametros)

print()
print('--- Subir solo el ventilador a 75% (FC06 sobre HR3) ---')
c.write_register(3, 75, device_id=1)
parametros = c.read_holding_registers(0, count=5, device_id=1).registers
print('5 parametros ahora:', parametros)

print()
print('--- MODO VERANO (FC16 desde HR0): 24.0C, 55.0%, 1000ppm, 60%, modo auto ---')
valores = [240, 550, 1000, 60, 1]
print('Prediccion: bytes de datos = 2*5 =', 2*5, 'bytes; longitud PDU = 1+4+1+2*5 =', 1+4+1+2*5)
c.write_registers(0, valores, device_id=1)
parametros = c.read_holding_registers(0, count=5, device_id=1).registers
print('5 parametros tras modo verano:', parametros)
print('Coincide con la prediccion:', parametros == valores)

print()
print('--- Pregunta de cierre: valores fuera de rango ---')
try:
    c.write_register(2, 70000, device_id=1)
    print('write_register(2, 70000): el esclavo lo acepto sin quejarse (pymodbus no valido)')
except Exception as e:
    print('write_register(2, 70000) fallo en pymodbus ANTES de enviar:', type(e).__name__, e)

try:
    c.write_register(0, -5, device_id=1)
    print('write_register(0, -5): el esclavo lo acepto sin quejarse')
except Exception as e:
    print('write_register(0, -5) fallo en pymodbus ANTES de enviar:', type(e).__name__, e)

print()
print('--- Escribir 5 valores desde HR3 (desborda mas alla de HR4 declarado) ---')
r = c.write_registers(3, [1,2,3,4,5], device_id=1)
print('Resultado:', 'error' if r.isError() else 'aceptado', r)
print('Lectura HR0..HR7:', c.read_holding_registers(0, count=8, device_id=1).registers)

c.close()

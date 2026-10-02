from pymodbus.client import ModbusTcpClient
c = ModbusTcpClient('172.28.0.30', port=5020); c.connect()
print('Coils en modbus-sim (LED, Ventilador):', c.read_coils(0, count=2, device_id=1).bits[:2])
c.close()

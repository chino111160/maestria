from pymodbus.client import ModbusTcpClient

c = ModbusTcpClient("127.0.0.1", port=5020)
c.connect()
U = 1

print("1 read_discrete_inputs(0, 4)      ->", c.read_discrete_inputs(0, count=4, device_id=U).bits[:4])
print("2 read_coils(0, 5)                ->", c.read_coils(0, count=5, device_id=U).bits[:5])
print("3 write_coil(3, True)             ->", c.write_coil(3, True, device_id=U))
print("4 write_coils(0, [F,T,T,F,T])     ->", c.write_coils(0, [False, True, True, False, True], device_id=U))
print("5 read_input_registers(0, 4)      ->", c.read_input_registers(0, count=4, device_id=U).registers)
print("6 read_holding_registers(0, 5)    ->", c.read_holding_registers(0, count=5, device_id=U).registers)
print("7 write_register(3, 75)           ->", c.write_register(3, 75, device_id=U))
print("8 write_registers(0, [240,...])   ->", c.write_registers(0, [240, 550, 1000, 60, 1], device_id=U))
print("9 write_registers(3, [1,2,3,4,5]) ->", c.write_registers(3, [1, 2, 3, 4, 5], device_id=U))

c.close()

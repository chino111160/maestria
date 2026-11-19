// Taller 3b - ESP32 PLC 14 como esclavo Modbus TCP por Ethernet (IP 192.168.10.12, puerto 502).
// Copiado de la lamina 17 de la guia del docente; NO probado en placa.
// Los nombres de pin (I0_0, Q0_0, I0_5) dependen del modelo exacto de la placa:
// si no compila, abrir File > Examples > Tools40 y partir del ejemplo de tu modelo.
// Autor: Efrain Alvarado

#include <Ethernet.h>
#include <ModbusTCPSlave.h>

byte mac[] = {0xDE, 0xAD, 0xBE, 0xEF, 0x00, 0x12};
IPAddress ip(192, 168, 10, 12);
ModbusTCPSlave modbus(502);

bool coils[4];
bool dinputs[4];
uint16_t hregs[4];
uint16_t iregs[4];

void setup() {
  Ethernet.begin(mac, ip);
  modbus.begin();
  modbus.setCoils(coils, 4);
  modbus.setDiscreteInputs(dinputs, 4);
  modbus.setHoldingRegisters(hregs, 4);
  modbus.setInputRegisters(iregs, 4);
}

void loop() {
  dinputs[0] = digitalRead(I0_0);
  iregs[0] = analogRead(I0_5);       // entrada analogica
  digitalWrite(Q0_0, coils[0]);      // el SCADA escribe el coil 0 y sale por Q0.0
  modbus.update();
}

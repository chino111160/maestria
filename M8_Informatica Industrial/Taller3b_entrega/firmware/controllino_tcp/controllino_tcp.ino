// Taller 3b - Controllino como esclavo Modbus TCP (IP 192.168.10.11, puerto 502).
// Copiado de la lamina 18 de la guia del docente; NO probado en placa.
// Tablas: 8 coils, 8 entradas discretas, 8 holding registers.
// Pines: CONTROLLINO_D0 = salida a rele; CONTROLLINO_A0 = entrada digital a 24 V.
// Autor: Efrain Alvarado

#include <Controllino.h>
#include <SPI.h>
#include <Ethernet.h>
#include <ArduinoRS485.h>
#include <ArduinoModbus.h>

byte mac[] = {0xDE, 0xAD, 0xBE, 0xEF, 0x00, 0x11};
EthernetServer server(502);
ModbusTCPServer modbusTCP;

void setup() {
  Ethernet.begin(mac, IPAddress(192, 168, 10, 11));
  server.begin();
  modbusTCP.begin();
  modbusTCP.configureCoils(0, 8);
  modbusTCP.configureDiscreteInputs(0, 8);
  modbusTCP.configureHoldingRegisters(0, 8);
  pinMode(CONTROLLINO_D0, OUTPUT);
  pinMode(CONTROLLINO_A0, INPUT);
}

void loop() {
  EthernetClient client = server.available();
  if (client) {
    modbusTCP.accept(client);
    while (client.connected()) {
      modbusTCP.poll();
      modbusTCP.discreteInputWrite(0, digitalRead(CONTROLLINO_A0));
      digitalWrite(CONTROLLINO_D0, modbusTCP.coilRead(0));
    }
  }
}

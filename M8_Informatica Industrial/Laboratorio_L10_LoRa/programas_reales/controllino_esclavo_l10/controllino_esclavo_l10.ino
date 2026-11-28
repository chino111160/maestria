// Practica L10 (EQUIPOS REALES) - esclavo Modbus RTU del Controllino, direccion 1, 19200 8N1 por RS-485.
//   [0]   A0 (potenciometro P1, temperatura)  0-1023
//   [1-7] sin uso en esta practica (valen 0)
//   [8]   A1 (potenciometro P2, nivel)         0-1023
//   [9]   palabra de estado: b0 = alarma T (fuera de [5, 30] C), b1 = alarma nivel (fuera de [20, 90] %)
// Las analogicas del banco leen 0-24 V -> 0-1023. Conversion usada por el nodo LoRa: 0-1023 -> 0,0-100,0
// (decimas) con  c * 1000 / 1023.
#include <Controllino.h>
#include <ArduinoRS485.h>
#include <ArduinoModbus.h>

RS485Class RS485bus(Serial3, CONTROLLINO_RS485_TX, CONTROLLINO_RS485_DE, CONTROLLINO_RS485_nRE);

const int  ESCLAVO = 1;
const long BAUDIOS = 19200;
const int  N_REGS  = 10;

// 0-1023 -> decimas (0..1000), igual que aDecimas() de la plantilla del nodo.
uint16_t aDecimas(uint16_t c) { return (uint32_t)c * 1000UL / 1023UL; }

void setup() {
  Serial.begin(115200);
  if (!ModbusRTUServer.begin(RS485bus, ESCLAVO, BAUDIOS, SERIAL_8N1)) {
    Serial.println("No arranca el servidor Modbus RTU");
    while (true) {}
  }
  ModbusRTUServer.configureHoldingRegisters(0x0000, N_REGS);
  Serial.println("Esclavo L10 listo: direccion 1, 19200 8N1, 10 registros");
}

void loop() {
  uint16_t a0 = analogRead(CONTROLLINO_A0);
  uint16_t a1 = analogRead(CONTROLLINO_A1);
  uint16_t t  = aDecimas(a0);          // decimas de grado C
  uint16_t n  = aDecimas(a1);          // decimas de %

  uint16_t estado = 0;
  if (t < 50 || t > 300) estado |= 0x01;   // alarma T: fuera de [5, 30] C
  if (n < 200 || n > 900) estado |= 0x02;  // alarma nivel: fuera de [20, 90] %

  ModbusRTUServer.holdingRegisterWrite(0, a0);
  ModbusRTUServer.holdingRegisterWrite(8, a1);
  ModbusRTUServer.holdingRegisterWrite(9, estado);

  ModbusRTUServer.poll();              // atiende como mucho una peticion

  static unsigned long ultimo = 0;
  if (millis() - ultimo >= 2000UL) {
    ultimo = millis();
    Serial.print("A0=");  Serial.print(a0);
    Serial.print(" A1="); Serial.print(a1);
    Serial.print(" estado="); Serial.println(estado, BIN);
  }
}

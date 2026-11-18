// Practica L10 - Parte IV, paso 13: receptor SF12 en modo radio directo (ESP32 PLC del tablero 2,
// con su antena puesta). "radio set wdt 0" quita el perro guardian de 15 s de fabrica.
#include <rn2xx3.h>

#define LORA_SERIAL loraSerial
rn2xx3 lora(LORA_SERIAL);

void ordenes(const char* c) {
  String r = lora.sendRawCommand(String(c));
  Serial.printf("> %s -> %s\n", c, r.c_str());
}

void setup() {
  Serial.begin(115200);
  LORA_SERIAL.begin(57600);
  delay(1000);
  lora.autobaud();
  ordenes("mac pause");
  ordenes("radio set mod lora");
  ordenes("radio set freq 903900000");
  ordenes("radio set bw 125");
  ordenes("radio set cr 4/5");
  ordenes("radio set sf sf12");
  ordenes("radio set wdt 0");          // escucha indefinida
}

void loop() {
  String r = lora.sendRawCommand("radio rx 0");        // "ok": escuchando
  while (!LORA_SERIAL.available()) delay(20);          // escucha indefinida (wdt 0): esperar sin limite
  String dato = LORA_SERIAL.readStringUntil('\n');     // "radio_rx  <hex>" o "radio_err"
  dato.trim();
  String snr = lora.sendRawCommand("radio get snr");   // SNR del ultimo paquete (dB, entero)
  Serial.printf("RX %s  SNR=%s dB\n", dato.c_str(), snr.c_str());
}

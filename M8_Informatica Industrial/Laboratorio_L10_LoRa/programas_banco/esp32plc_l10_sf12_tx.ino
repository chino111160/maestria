// Practica L10 - Parte IV, paso 13 (Listado L10.5): emisor SF12 en modo radio directo.
// US915 detiene la subida LoRaWAN en SF10 (DR0), asi que SF12 se mide saliendo de la MAC:
// "mac pause" + "radio tx". Carga de 8 B ("SF12" + contador de 4 cifras) -> 991,2 ms en el aire.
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
  ordenes("mac pause");                // suspende la MAC LoRaWAN
  ordenes("radio set mod lora");
  ordenes("radio set freq 903900000"); // canal 8, sub-banda 2
  ordenes("radio set bw 125");
  ordenes("radio set cr 4/5");         // imprescindible
  ordenes("radio set sf sf12");
}

void loop() {
  static uint16_t n = 0;
  char hex[17];
  snprintf(hex, sizeof(hex), "%02X%02X%02X%02X%02X%02X%02X%02X", 'S', 'F', '1', '2',
           '0' + (n / 1000) % 10, '0' + (n / 100) % 10, '0' + (n / 10) % 10, '0' + n % 10);
  uint32_t t0 = millis();
  String r1 = lora.sendRawCommand(String("radio tx ") + hex);       // "ok" al aceptar
  while (!LORA_SERIAL.available()) delay(5);                        // SF12 tarda ~1 s: readStringUntil se rinde a 1 s
  String r2 = LORA_SERIAL.readStringUntil('\n');                    // "radio_tx_ok" al terminar
  r2.trim();
  Serial.printf("TX %u %s  %lu ms hasta %s\n", n, hex, (unsigned long)(millis() - t0), r2.c_str());
  n++;
  delay(10000);                                                     // 1 envio cada 10 s
}

// Practica L10 - Parte IV: barrido de SF. El nodo se une por OTAA (siempre en DR0), fija el DR
// y repite la misma trama de 9 B cada INTERVALO_MS. La posicion (P1/P2/P3) se cambia desde el
// portal; el ADR queda apagado (rn2xx3 manda "mac set adr off"), asi que el SF lo fija este programa.
//   DR_BARRIDO 3 = SF7/125 kHz   (56,6 ms con 22 B;  periodo minimo al 1 %:  5,7 s)
//   DR_BARRIDO 1 = SF9/125 kHz   (205,8 ms;                                  20,6 s)
// Las claves van como marcadores: no se versionan.
#include <rn2xx3.h>

#define LORA_SERIAL loraSerial
#ifndef DR_BARRIDO
#define DR_BARRIDO 3
#endif
#ifndef INTERVALO_MS
#define INTERVALO_MS 6000UL
#endif

const char* JOIN_EUI = "__JOIN_EUI__";
const char* APP_KEY  = "__APP_KEY__";

rn2xx3 lora(LORA_SERIAL);
uint8_t trama[9] = {0x18, 0x01, 0x56, 0x02, 0x19, 0x6A, 0xF5, 0x2E, 0x08};  // 34,2 C, 53,7 %, alarma T

void setup() {
  Serial.begin(115200);
  LORA_SERIAL.begin(57600);
  delay(1000);
  lora.autobaud();
  lora.setFrequencyPlan(TTN_US);      // sub-banda 2, antes de initOTAA
  while (!lora.initOTAA(JOIN_EUI, APP_KEY)) {
    Serial.println("Join rechazado; reintento en 30 s");
    delay(30000);
  }
  lora.setDR(DR_BARRIDO);
  Serial.printf("Union completada; DR=%d\n", DR_BARRIDO);
}

void loop() {
  static uint32_t n = 0;
  uint32_t t0 = millis();
  TX_RETURN_TYPE r = lora.txBytes(trama, sizeof(trama));
  n++;
  Serial.printf("TX %lu DR%d %s\n", (unsigned long)n, DR_BARRIDO, r == TX_FAIL ? "fallo" : "ok");
  while (millis() - t0 < INTERVALO_MS) delay(10);   // espaciado fijo entre inicios de envio
}

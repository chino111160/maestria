// Practica L10 - Reto 2: nodo LoRaWAN real (Heltec WiFi LoRa 32 V3, ESP32-S3 + SX1262) con RadioLib 7.
// Hace lo mismo que el nodo del banco virtual (Listado L10.3): trama de 9 B, FPort 1, OTAA, US915 sub-banda 2, DR0 (SF10/125 kHz),
// ADR apagado, clase A. Solo cambia la radio (SX1262 + RadioLib en lugar del RN2903), no la trama ni el decodificador.
//
// Trama (9 B): b0 = VER(1)<<4 | 0x08 alarma T | 0x04 alarma N; b1-2 temperatura en decimas (big endian);
// b3-4 nivel en decimas; b5-8 marca de tiempo (segundos). SIN RTC: la marca es millis()/1000 desde el arranque,
// no hora real (decirlo en el informe; con WiFi se podria poner por NTP).
// Potenciometros en GPIO2 («A0», temperatura) y GPIO3 («A1», nivel). Si no estan conectados, ponga POTENCIOMETROS 0
// y se usan valores fijos de prueba (350 y 550 cuentas = 34,2 C y 53,7 %), que NO son medidas.
//
// DevNonce: RadioLib lo lleva por contador y ChirpStack rechaza un join repetido tras un reset. Se guardan nonces y sesion
// en la memoria no volatil (NVS): al reiniciar se recupera la sesion y no hace falta «Flush OTAA device nonces».
#include <Arduino.h>
#include <Preferences.h>
#include <RadioLib.h>
#include <SPI.h>
#include "claves.h"

#ifndef POTENCIOMETROS
#define POTENCIOMETROS 1
#endif
#ifndef INTERVALO_S
#define INTERVALO_S 60            // s entre ascendentes: 60 para medir un punto rapido; en uso normal 600
#endif
#define DR_FIJO 0                 // DR0 = SF10/125 kHz, el unico que admite el limite de permanencia en US915 LoRaWAN

constexpr int PIN_NSS = 8, PIN_DIO1 = 14, PIN_RST = 12, PIN_BUSY = 13;
constexpr int PIN_SCK = 9, PIN_MISO = 11, PIN_MOSI = 10;
constexpr int PIN_LED = 35, PIN_A0 = 2, PIN_A1 = 3;

SX1262 radio = new Module(PIN_NSS, PIN_DIO1, PIN_RST, PIN_BUSY, SPI);
LoRaWANNode node(&radio, &US915, 2);
Preferences nvs;

uint8_t trama[9];
uint32_t numEnvio = 0;

void guardar() {
  nvs.begin("lorawan", false);
  nvs.putBytes("nonces", node.getBufferNonces(), RADIOLIB_LORAWAN_NONCES_BUF_SIZE);
  nvs.putBytes("sesion", node.getBufferSession(), RADIOLIB_LORAWAN_SESSION_BUF_SIZE);
  nvs.end();
}

void parar(const char* msg, int e) {
  Serial.printf("ERROR %s (codigo %d)\n", msg, e);
  while (true) { digitalWrite(PIN_LED, !digitalRead(PIN_LED)); delay(250); }
}

void armarTrama(uint16_t cuentasT, uint16_t cuentasN) {
  uint16_t t = (uint32_t)cuentasT * 1000UL / 1023UL, n = (uint32_t)cuentasN * 1000UL / 1023UL;   // decimas
  bool aT = (t < 50 || t > 300), aN = (n < 200 || n > 900);                                       // T<5 o >30 C; N<20 o >90 %
  uint32_t ts = millis() / 1000UL;
  trama[0] = (1 << 4) | (aT ? 0x08 : 0) | (aN ? 0x04 : 0);
  trama[1] = t >> 8; trama[2] = t & 0xFF;
  trama[3] = n >> 8; trama[4] = n & 0xFF;
  trama[5] = ts >> 24; trama[6] = ts >> 16; trama[7] = ts >> 8; trama[8] = ts & 0xFF;
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_LED, OUTPUT);
  delay(2000);
  Serial.println("\nL10 Reto 2: nodo LoRaWAN Heltec V3 + RadioLib");
  SPI.begin(PIN_SCK, PIN_MISO, PIN_MOSI, PIN_NSS);
  int e = radio.begin(915.0, 125.0, 10, 5, RADIOLIB_LORAWAN_LORA_SYNC_WORD, 10, 8, 1.8f);   // TCXO a 1,8 V como en p2p_nodo
  if (e != RADIOLIB_ERR_NONE) e = radio.begin(915.0, 125.0, 10, 5, RADIOLIB_LORAWAN_LORA_SYNC_WORD, 10, 8, 0.0f);
  if (e != RADIOLIB_ERR_NONE) parar("radio.begin", e);

  e = node.beginOTAA(JOIN_EUI, DEV_EUI, NULL, APP_KEY);       // nwkKey NULL = LoRaWAN 1.0.x (una sola clave: la AppKey)
  if (e != RADIOLIB_ERR_NONE) parar("beginOTAA", e);

  nvs.begin("lorawan", true);                                    // recupera nonces y sesion si existen
  uint8_t bn[RADIOLIB_LORAWAN_NONCES_BUF_SIZE], bs[RADIOLIB_LORAWAN_SESSION_BUF_SIZE];
  bool hayN = nvs.getBytes("nonces", bn, sizeof(bn)) == sizeof(bn);
  bool hayS = nvs.getBytes("sesion", bs, sizeof(bs)) == sizeof(bs);
  nvs.end();
  if (hayN) node.setBufferNonces(bn);
  if (hayN && hayS) node.setBufferSession(bs);

  node.setADR(false);
  while (true) {
    Serial.println("Union OTAA (o recuperacion de sesion)...");
    e = node.activateOTAA();
    if (e == RADIOLIB_LORAWAN_NEW_SESSION || e == RADIOLIB_LORAWAN_SESSION_RESTORED) break;
    Serial.printf("Join sin respuesta (codigo %d); reintento en 30 s\n", e);
    delay(30000);
  }
  Serial.println(e == RADIOLIB_LORAWAN_NEW_SESSION ? "Sesion NUEVA" : "Sesion RECUPERADA de la memoria");
  guardar();
  node.setDatarate(DR_FIJO);
}

void loop() {
#if POTENCIOMETROS
  uint16_t a0 = analogRead(PIN_A0) >> 2, a1 = analogRead(PIN_A1) >> 2;     // 12 bit -> 10 bit (0..1023), como el Controllino
#else
  uint16_t a0 = 350, a1 = 550;
#endif
  armarTrama(a0, a1);
  digitalWrite(PIN_LED, HIGH);
  int16_t r = node.sendReceive(trama, sizeof(trama), 1);                  // FPort 1, sin confirmar
  digitalWrite(PIN_LED, LOW);
  numEnvio++;
  Serial.printf("TX %lu FCnt=%lu A0=%u A1=%u T=%u.%u N=%u.%u ToA=%lu ms resultado=%d (%s)\n",
                (unsigned long)numEnvio, (unsigned long)node.getFCntUp(), a0, a1,
                ((uint32_t)a0 * 1000 / 1023) / 10, ((uint32_t)a0 * 1000 / 1023) % 10,
                ((uint32_t)a1 * 1000 / 1023) / 10, ((uint32_t)a1 * 1000 / 1023) % 10,
                (unsigned long)(node.getLastToA() / 1000), r, r >= 0 ? "ok" : "fallo");
  if (r > 0) Serial.printf("  bajada recibida en RX%d, RSSI %.0f dBm, SNR %.1f dB\n", r, radio.getRSSI(), radio.getSNR());
  guardar();
  delay(INTERVALO_S * 1000UL);
}

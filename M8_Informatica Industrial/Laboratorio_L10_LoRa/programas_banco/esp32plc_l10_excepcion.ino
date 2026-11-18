// Practica L10 - Reto 1: transmitir solo cuando el dato lo merezca.
// Lee el Controllino por Modbus (como en la Parte III) y envia un ascendente de 9 B (Fig. L10.4) solo si:
//   - es la primera lectura, o
//   - la temperatura cambia 2,0 C o mas respecto a la ULTIMA ENVIADA, o
//   - el nivel cambia 2,0 % o mas respecto al ULTIMO ENVIADO, o
//   - cambia alguna alarma, o
//   - pasaron 30 min desde el ultimo envio (latido: para saber que el nodo vive).
// Si el envio en DR0 falla (carga + respuesta MAC pendiente > 11 B), se reintenta una vez en DR1.
// Separacion minima entre envios: 40 s (el periodo minimo al 1 % de ciclo de trabajo en DR0 es 37,1 s).
// Las claves van como marcadores: no se versionan.
#include <ModbusRTU.h>
#include <RTClib.h>
#include <rn2xx3.h>

#define LORA_SERIAL loraSerial
#define SLAVE_ID 1
#define N_REGS 10

const uint16_t UMBRAL_DEC      = 20;                  // 2,0 C o 2,0 % en decimas
const uint32_t LATIDO_MS       = 30UL * 60UL * 1000UL;
const uint32_t SEPARACION_MS   = 40000UL;

const char* JOIN_EUI = "__JOIN_EUI__";
const char* APP_KEY  = "__APP_KEY__";

ModbusRTU mb;
RTC_DS3231 rtc;
rn2xx3 lora(LORA_SERIAL);
uint16_t reg[N_REGS];
uint8_t trama[9];
volatile bool listo = false;

bool cbLectura(Modbus::ResultCode ev, uint16_t, void*) {
  listo = (ev == Modbus::EX_SUCCESS);
  return true;
}

uint16_t aDecimas(uint16_t c) { return (uint32_t)c * 1000UL / 1023UL; }

void setup() {
  Serial.begin(115200);
  RS485.begin(19200, SERIAL_8N1);
  mb.begin(&RS485); mb.master();
  rtc.begin();
  LORA_SERIAL.begin(57600);
  delay(1000);
  lora.autobaud();
  lora.setFrequencyPlan(TTN_US);
  while (!lora.initOTAA(JOIN_EUI, APP_KEY)) {
    Serial.println("Join rechazado; reintento en 30 s");
    delay(30000);
  }
  lora.setDR(0);
  Serial.println("Union completada");
}

void loop() {
  if (!mb.slave()) { listo = false; mb.readHreg(SLAVE_ID, 0, reg, N_REGS, cbLectura); }
  mb.task(); yield();

  static bool hay = false;                       // ya se envio algo
  static uint16_t tUlt = 0, nUlt = 0;
  static bool aTUlt = false, aNUlt = false;
  static uint32_t tTx = 0, cuenta = 0;
  if (!listo) return;

  uint16_t temp = aDecimas(reg[0]), niv = aDecimas(reg[8]);
  bool aT = (reg[9] & 0x01) != 0, aN = (reg[9] & 0x02) != 0;

  char motivo = 0;
  if (!hay) motivo = 'I';                                              // inicial
  else if (aT != aTUlt || aN != aNUlt) motivo = 'A';                   // alarma
  else if (abs((int)temp - (int)tUlt) >= UMBRAL_DEC) motivo = 'T';     // temperatura
  else if (abs((int)niv - (int)nUlt) >= UMBRAL_DEC) motivo = 'N';      // nivel
  else if (millis() - tTx >= LATIDO_MS) motivo = 'L';                  // latido
  if (!motivo) return;
  if (hay && millis() - tTx < SEPARACION_MS) return;                   // respeta el 1 %

  uint32_t ts = rtc.now().unixtime();
  trama[0] = (1 << 4) | (aT ? 0x08 : 0) | (aN ? 0x04 : 0);
  trama[1] = temp >> 8; trama[2] = temp & 0xFF;
  trama[3] = niv >> 8;  trama[4] = niv & 0xFF;
  trama[5] = ts >> 24;  trama[6] = ts >> 16; trama[7] = ts >> 8; trama[8] = ts & 0xFF;
  TX_RETURN_TYPE r = lora.txBytes(trama, sizeof(trama));
  bool dr1 = false;
  if (r == TX_FAIL) {                      // DR0 admite 11 B: 9 B + respuesta MAC pendiente (3 B) = 12 B -> invalid_data_len
    lora.setDR(1);                         // DR1 (SF9) admite 53 B y deja salir la respuesta MAC
    r = lora.txBytes(trama, sizeof(trama));
    lora.setDR(0);
    dr1 = true;
  }
  hay = true; tUlt = temp; nUlt = niv; aTUlt = aT; aNUlt = aN; tTx = millis();
  cuenta++;
  Serial.printf("TX %lu motivo=%c T=%u.%u N=%u.%u aT=%d aN=%d %s\n", (unsigned long)cuenta, motivo,
                temp / 10, temp % 10, niv / 10, niv % 10, aT, aN, r == TX_FAIL ? "fallo" : (dr1 ? "ok_dr1" : "ok"));
}

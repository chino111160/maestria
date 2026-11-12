// Practica L10 - Partes I y III: el ESP32 PLC 1 como pasarela entre el Controllino (esclavo Modbus 1
// por RS-485) y LoRaWAN (nodo de clase A, US915 sub-banda 2, union OTAA).
//
// Trama de 9 B (Fig. L10.4), big-endian:
//   byte 0      b7-b4 VER = 1 | b3 alarma T | b2 alarma nivel | b1-b0 reservados
//   bytes 1-2   TEMP  en decimas de grado C   (del registro [0] = A0)
//   bytes 3-4   NIV   en decimas de %         (del registro [8] = A1)
//   bytes 5-8   marca de tiempo Unix (UTC) del DS3231
//
// Las claves NO van en este archivo cuando se entrega: en la practica real van en credenciales.h
// (que se ignora en git). El portal compila un solo .ino, por eso aqui son constantes.
#include <ModbusRTU.h>              // modbus-esp8266 (maestro, como en L6)
#include <RTClib.h>                 // DS3231 por I2C
#include <rn2xx3.h>                 // RN2483-Arduino-Library (jpmeijers)

#define LORA_SERIAL loraSerial      // nombre del puerto del slot LORA en este paquete de placas
#define SLAVE_ID 1
#define N_REGS 10                   // [0..7] canonicos + [8] A1 + [9] estado

// Identidades OTAA del servidor de red (ChirpStack).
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
  if (!listo) Serial.printf("Modbus error 0x%02X\n", ev);
  return true;
}

// 0-1023 (cuentas del ADC del Controllino) -> decimas, 0..1000, como en el esclavo.
uint16_t aDecimas(uint16_t c) { return (uint32_t)c * 1000UL / 1023UL; }

void empaquetar() {
  uint16_t temp = aDecimas(reg[0]);                   // decimas de grado C
  uint16_t niv  = aDecimas(reg[8]);                   // decimas de %
  bool alarmaT = (reg[9] & 0x01) != 0;                // b0 del estado: T fuera de [5, 30] C
  bool alarmaN = (reg[9] & 0x02) != 0;                // b1 del estado: nivel fuera de [20, 90] %
  uint32_t ts = rtc.now().unixtime();                 // UTC del laboratorio

  trama[0] = (1 << 4) | (alarmaT ? 0x08 : 0) | (alarmaN ? 0x04 : 0);   // VER = 1
  trama[1] = temp >> 8;  trama[2] = temp & 0xFF;
  trama[3] = niv >> 8;   trama[4] = niv & 0xFF;
  trama[5] = ts >> 24;   trama[6] = ts >> 16;  trama[7] = ts >> 8;  trama[8] = ts & 0xFF;

  Serial.printf("TEMP=%u.%u C  NIV=%u.%u %%  alarmaT=%d alarmaN=%d  ts=%lu\n",
                temp / 10, temp % 10, niv / 10, niv % 10, alarmaT, alarmaN, (unsigned long)ts);
}

void setup() {
  Serial.begin(115200);
  RS485.begin(19200, SERIAL_8N1);   // valores canonicos del banco
  mb.begin(&RS485); mb.master();
  rtc.begin();
  LORA_SERIAL.begin(57600);
  delay(1000);
  lora.autobaud();
  Serial.println(lora.hweui());     // DevEUI de fabrica: el que se registra
  Serial.println(lora.sysver());

  lora.setFrequencyPlan(TTN_US);    // sub-banda 2 (canales 8-15 y 64-71); ANTES de initOTAA
  while (!lora.initOTAA(JOIN_EUI, APP_KEY)) {
    Serial.println("Join rechazado; reintento en 30 s");
    delay(30000);
  }
  Serial.println("Union completada: sesion activa");
  lora.setDR(0);                    // DR0 = SF10/125 kHz (370,7 ms con 22 B); ADR ya viene apagado
}

void loop() {
  if (!mb.slave()) {                // bus libre: nueva consulta
    listo = false;
    mb.readHreg(SLAVE_ID, 0, reg, N_REGS, cbLectura);       // FC3, base 0
  }
  mb.task(); yield();

  static uint32_t ultimo = 0;
  static bool primero = true;       // el primer ascendente sale nada mas leer el PLC
  if (listo && (primero || millis() - ultimo >= 600000UL)) {  // despues, 1 envio / 10 min
    primero = false;
    ultimo = millis();
    empaquetar();
    TX_RETURN_TYPE r = lora.txBytes(trama, sizeof(trama));  // 9 B de FRMPayload
    Serial.println(r == TX_FAIL ? "Envio fallido" : "Ascendente enviado (9 B)");
  }
}

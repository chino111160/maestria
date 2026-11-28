// Practica L10 (EQUIPOS REALES) - Partes I y III: ESP32 PLC 14 como pasarela entre el Controllino
// (esclavo Modbus RTU 1 por RS-485, 19200 8N1) y LoRaWAN (RN2903, clase A, US915 sub-banda 1, OTAA).
//
// Version para equipos reales de programas_banco/esp32plc_l10_nodo.ino. Cambios frente al banco:
//   - radio: el RN2903 del slot LORA se habla por SerialPIC (puente PIC por I2C) con comandos "mac ...",
//     sin la libreria rn2xx3 (que solo trae la sub-banda 2); el curso usa la sub-banda 1 (canales 0-7 + 64);
//   - RS-485: RS485.begin(baudios, HALFDUPLEX, SERIAL_8N1) del paquete de Industrial Shields (DE/RE por hardware);
//   - reloj: el ESP32 PLC 14 no trae RTC (el banco usaba un DS3231): reloj por software que se pone en hora
//     desde el PC con "hora <unix>"; si el modelo tiene RTC (HAVE_RTC), se usa ese;
//   - DevEUI = HWEUI de fabrica del RN2903; JoinEUI = ceros; AppKey en credenciales.h (fuera de git).
//
// Trama de 9 B (Fig. L10.4), big-endian, puerto 10:
//   byte 0      b7-b4 VER = 1 | b3 alarma T | b2 alarma nivel | b1-b0 reservados
//   bytes 1-2   TEMP en decimas de grado C (registro [0] = A0)
//   bytes 3-4   NIV  en decimas de %       (registro [8] = A1)
//   bytes 5-8   marca de tiempo Unix (UTC); 0 mientras el reloj no se haya puesto en hora
//
// IDE: Placa "14 IOS PLC Family" > Model "ESP32 PLC 14 (...)" > Extension module 1 = "LoRa (America)".
// ANTENA de 915 MHz en el slot LORA ANTES de dar alimentacion (sin antena se puede danar el modulo).
//
// Comandos por el monitor serie (115200, fin de linea LF): enviar | estado | dr <0-4> | periodo <s> |
//   adr on|off | hora <unix> | unir
#include <HardwareSerialPIC.h>
#include <RS485.h>
#if defined(HAVE_RTC)
  #include <RTC.h>
#endif
#include <ModbusRTU.h>          // modbus-esp8266 (maestro, como en L6)
#include "credenciales.h"       // const char APP_KEY_HEX[] = "...32 hex..."; (ver credenciales.ejemplo.h)

#if !defined(EXPANSION_MODULE_LORA_AMERICA)
  #error "Selecciona en el IDE: Herramientas > Extension module 1 > LoRa (America)"
#endif

#define SLAVE_ID        1
#define N_REGS          10      // [0..7] canonicos + [8] A1 + [9] estado
#define MODBUS_BAUD     19200
#define SUB_BANDA       1       // 1 = canales 0-7 (902,3-903,7 MHz) + 64 (903,0 MHz)
#define FPORT           10
#define DR_INICIAL      0       // DR0 = SF10/125 kHz (guia L10); 9 B caben en DR0 (max. 11 B)
#define PWRIDX          5       // US915: 30 - 2*5 = 20 dBm EIRP
#define PERIODO_S       60      // en el laboratorio; la guia pide 600 s (cambiar con "periodo 600")
#define LECTURA_MS      1000    // una consulta Modbus por segundo
#define DATO_VALIDO_MS  5000    // no se envia una lectura mas vieja que esto

ModbusRTU mb;
uint16_t reg[N_REGS];
uint16_t regTmp[N_REGS];
uint32_t tLectura = 0;          // millis() de la ultima lectura Modbus correcta (0 = ninguna)
uint32_t lecturasOk = 0, lecturasError = 0;

bool     unido = false;
int      drActual = DR_INICIAL;
uint32_t periodoMs = PERIODO_S * 1000UL;
uint32_t tUltimoEnvio = 0;
uint32_t envios = 0, enviosOk = 0;
String   hweui;
String   lineaSerie;

// ----------------------------------------------------------------- Modbus
bool cbLectura(Modbus::ResultCode ev, uint16_t, void*) {
  if (ev == Modbus::EX_SUCCESS) {
    memcpy(reg, regTmp, sizeof(reg));
    tLectura = millis();
    if (tLectura == 0) tLectura = 1;
    lecturasOk++;
  } else {
    lecturasError++;
    Serial.printf("MB,error,0x%02X\n", ev);   // 0xE4 = sin respuesta: cableado A/B, direccion o baudios
  }
  return true;
}

uint16_t aDecimas(uint16_t c) { return (uint32_t)c * 1000UL / 1023UL; }   // 0-1023 -> 0..1000

// ----------------------------------------------------------------- RN2903
String leerLinea(uint32_t ms) {
  String s; uint32_t t0 = millis();
  while (millis() - t0 < ms) {
    while (SerialPIC.available()) {
      char ch = (char)SerialPIC.read();
      if (ch == '\n') { s.trim(); return s; }
      if (ch != '\r') s += ch;
    }
    mb.task();                                  // el bus Modbus sigue atendido mientras se espera
    delay(2);
  }
  s.trim();
  return s;
}

String cmd(const String& c, uint32_t ms = 2000) {
  delay(50);
  while (SerialPIC.available()) SerialPIC.read();
  SerialPIC.print(c); SerialPIC.print("\r\n");
  return leerLinea(ms);
}

bool cfg(const String& c, const char* mostrar = nullptr) {   // debe responder "ok"
  String r = cmd(c);
  if (r != "ok") {
    Serial.printf("!! '%s' -> '%s'\n", mostrar ? mostrar : c.c_str(), r.c_str());
    return false;
  }
  return true;
}

void radioReset() {
  pinMode(LORA_RST, OUTPUT);
  digitalWrite(LORA_RST, HIGH); delay(10);
  digitalWrite(LORA_RST, LOW);  delay(10);
  digitalWrite(LORA_RST, HIGH); delay(10);
}

bool arrancarRadio() {
  radioReset();
  SerialPIC.begin(57600);
  delay(1000);
  for (int i = 0; i < 10; i++) {                // autobaud: break + 0x55
    SerialPIC.write((uint8_t)0x00); SerialPIC.write((uint8_t)0x55); SerialPIC.print("\r\n");
    delay(300);
    String v = cmd("sys get ver");
    if (v.startsWith("RN2903")) { Serial.printf("Modulo: %s\n", v.c_str()); return true; }
    delay(700);
  }
  Serial.println("[ERROR] el RN2903 no responde: Extension module 1 = LoRa (America), modulo y antena.");
  return false;
}

void configurarMac() {
  bool ok = cfg("mac reset");
  ok = cfg("mac set deveui " + hweui) && ok;
  ok = cfg("mac set appeui 0000000000000000") && ok;
  ok = cfg(String("mac set appkey ") + APP_KEY_HEX, "mac set appkey ****") && ok;   // la clave no se imprime
  ok = cfg(String("mac set pwridx ") + PWRIDX) && ok;
  ok = cfg("mac set adr off") && ok;
  ok = cfg("mac set ar off") && ok;
  const int primero = (SUB_BANDA - 1) * 8, ch500 = 64 + (SUB_BANDA - 1);
  int errores = 0;
  for (int ch = 0; ch < 72; ch++) {
    bool on = (ch >= primero && ch <= primero + 7) || ch == ch500;
    if (cmd(String("mac set ch status ") + ch + (on ? " on" : " off"), 600) != "ok") errores++;
  }
  Serial.printf("MAC configurada (%s): sub-banda %d = canales %d-%d + %d, %d errores de canal\n",
                ok ? "ok" : "con errores", SUB_BANDA, primero, primero + 7, ch500, errores);
}

bool claveVacia() { return String(APP_KEY_HEX) == "00000000000000000000000000000000"; }

bool unirse() {
  unido = false;
  if (claveVacia()) {                           // sin AppKey no se transmite nada: solo se muestra el HWEUI
    Serial.printf("[SIN CLAVE] registra el DevEUI %s en ChirpStack y pon su AppKey en credenciales.h\n", hweui.c_str());
    return false;
  }
  for (int i = 1; i <= 5; i++) {
    uint32_t t0 = millis();
    String r1 = cmd("mac join otaa", 3000);
    if (r1 != "ok") { Serial.printf("JOIN,%d,rechazo_inmediato,%s\n", i, r1.c_str()); delay(2000); continue; }
    String r2 = leerLinea(20000);
    Serial.printf("JOIN,%d,%s,%lu ms\n", i, r2.length() ? r2.c_str() : "sin_respuesta", (unsigned long)(millis() - t0));
    if (r2 == "accepted") {
      cfg(String("mac set dr ") + drActual);
      Serial.printf("Union OTAA completada: DevAddr %s, DR%d\n", cmd("mac get devaddr").c_str(), drActual);
      unido = true;
      return true;
    }
    delay(1500);
  }
  return false;
}

// ----------------------------------------------------------------- Trama y envio
uint32_t horaBase = 0, tHoraBase = 0;   // reloj por software: Unix horaBase en el instante millis() = tHoraBase
uint32_t marcaTiempo() {
#if defined(HAVE_RTC)
  if (RTC.read() && RTC.getTime() > 1700000000UL) return RTC.getTime();
#endif
  return horaBase ? horaBase + (millis() - tHoraBase) / 1000UL : 0;
}

void enviar() {
  if (!tLectura || millis() - tLectura > DATO_VALIDO_MS) {
    Serial.println("TX,omitido,sin lectura Modbus reciente (revisa el RS-485 y el Controllino)");
    return;
  }
  if (!unido && !unirse()) return;

  uint16_t temp = aDecimas(reg[0]);
  uint16_t niv  = aDecimas(reg[8]);
  bool aT = reg[9] & 0x01, aN = reg[9] & 0x02;
  uint32_t ts = marcaTiempo();
  uint8_t t[9];
  t[0] = (1 << 4) | (aT ? 0x08 : 0) | (aN ? 0x04 : 0);
  t[1] = temp >> 8; t[2] = temp & 0xFF;
  t[3] = niv >> 8;  t[4] = niv & 0xFF;
  t[5] = ts >> 24;  t[6] = ts >> 16; t[7] = ts >> 8; t[8] = ts & 0xFF;
  char hex[19];
  for (int i = 0; i < 9; i++) sprintf(hex + 2 * i, "%02X", t[i]);

  String fcnt = cmd("mac get upctr");
  String r1;
  for (int i = 0; i < 3; i++) {
    r1 = cmd(String("mac tx uncnf ") + FPORT + " " + hex, 3000);
    if (r1 != "busy") break;
    delay(1000);
  }
  String r2 = (r1 == "ok") ? leerLinea(15000) : r1;   // mac_tx_ok | mac_rx <puerto> <datos> | mac_err
  envios++;
  if (r2 == "mac_tx_ok" || r2.startsWith("mac_rx")) enviosOk++;
  if (r1 == "not_joined" || r1 == "frame_counter_err_rejoin_needed") unido = false;
  // Linea CSV para el registrador: TX,fcnt,dr,temp,niv,aT,aN,ts,payload,resultado
  Serial.printf("TX,%s,%d,%u.%u,%u.%u,%d,%d,%lu,%s,%s\n", fcnt.c_str(), drActual, temp / 10, temp % 10,
                niv / 10, niv % 10, aT, aN, (unsigned long)ts, hex, r2.length() ? r2.c_str() : "sin_respuesta");
}

void estado() {
  Serial.printf("HWEUI (DevEUI) %s | unido %d | DR%d | periodo %lu s | envios %lu (ok %lu)\n", hweui.c_str(), unido,
                drActual, (unsigned long)(periodoMs / 1000), (unsigned long)envios, (unsigned long)enviosOk);
  Serial.printf("Modbus: ok %lu, error %lu | ultima lectura hace %ld ms | A0=%u A1=%u estado=0x%02X\n",
                (unsigned long)lecturasOk, (unsigned long)lecturasError, tLectura ? (long)(millis() - tLectura) : -1L,
                reg[0], reg[8], reg[9]);
  Serial.printf("Reloj: %lu (Unix UTC; 0 = sin poner en hora)\n", (unsigned long)marcaTiempo());
}

void comando(String l) {
  l.trim();
  if (l == "enviar") enviar();
  else if (l == "estado") estado();
  else if (l == "unir") { configurarMac(); unirse(); }
  else if (l.startsWith("dr ")) {
    int d = l.substring(3).toInt();
    if (d >= 0 && d <= 4 && cfg(String("mac set dr ") + d)) { drActual = d; Serial.printf("DR%d\n", d); }
  }
  else if (l.startsWith("periodo ")) {
    long s = l.substring(8).toInt();
    if (s >= 10) { periodoMs = s * 1000UL; Serial.printf("periodo %ld s\n", s); }
  }
  else if (l == "adr on" || l == "adr off") cfg("mac set " + l);
  else if (l.startsWith("hora ")) {
    uint32_t u = (uint32_t)strtoul(l.substring(5).c_str(), nullptr, 10);
    horaBase = u; tHoraBase = millis();
#if defined(HAVE_RTC)
    RTC.setTime(u); RTC.write();
#endif
    Serial.printf("Reloj en hora: %lu\n", (unsigned long)u);
  }
  else Serial.println("Comandos: enviar | estado | dr <0-4> | periodo <s> | adr on|off | hora <unix> | unir");
}

// ----------------------------------------------------------------- setup / loop
void setup() {
  Serial.begin(115200);
  delay(1500);
  Serial.println("\n=== L10 real: Controllino (Modbus RTU) -> ESP32 PLC 14 -> LoRaWAN (RN2903, US915 SB1) ===");

  RS485.begin(MODBUS_BAUD, HALFDUPLEX, SERIAL_8N1);
  mb.begin(&RS485);
  mb.master();

  Serial.println("[AVISO] reloj sin poner en hora: envia 'hora <unix>' (la marca de tiempo vale 0 hasta entonces)");

  if (arrancarRadio()) {
    hweui = cmd("sys get hweui");
    Serial.printf("HWEUI de fabrica (registralo como DevEUI en ChirpStack): %s\n", hweui.c_str());
    configurarMac();
    unirse();
  }
  tUltimoEnvio = millis() - periodoMs + 5000;   // primer envio a los 5 s
}

void loop() {
  static uint32_t tConsulta = 0;
  if (!mb.slave() && millis() - tConsulta >= LECTURA_MS) {
    tConsulta = millis();
    mb.readHreg(SLAVE_ID, 0, regTmp, N_REGS, cbLectura);   // FC3, base 0
  }
  mb.task();

  while (Serial.available()) {
    char ch = (char)Serial.read();
    if (ch == '\r') continue;
    if (ch == '\n') { if (lineaSerie.length()) comando(lineaSerie); lineaSerie = ""; }
    else if (lineaSerie.length() < 80) lineaSerie += ch;
  }

  if (periodoMs && millis() - tUltimoEnvio >= periodoMs) {
    tUltimoEnvio = millis();
    enviar();
  }
}

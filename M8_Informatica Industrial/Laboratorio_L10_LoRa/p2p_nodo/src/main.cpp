// Laboratorio L10 - Parte 0: enlace LoRa P2P para medir RSSI, SNR y PDR frente a distancia y SF.
//
// Un solo programa para los dos nodos:
//   - Version "tx": transmite cada 2 s el texto "<n>,<valor>" (n = contador, valor = numero simulado).
//   - Version "rx": escucha. Si no sabe con que parametros transmite el otro nodo, ESCANEA
//     (SF 7-12, BW 125/250/500 kHz, palabra de sincronia 0x12 y 0x34) hasta recibir un paquete con
//     CRC correcto; entonces fija los parametros y registra RSSI, SNR y paquetes perdidos.
//
// Comandos por el puerto serie (115200, terminar con Enter):
//   STATUS                 muestra los parametros y los contadores
//   SET FREQ 915.0         frecuencia en MHz        SET SF 9      factor de dispersion (7-12)
//   SET BW 125             ancho de banda en kHz    SET SYNC 18   palabra de sincronia (18 = 0x12, 52 = 0x34)
//   SET PWR 10             potencia en dBm (-9 a 22)
//   SCAN                   (solo rx) vuelve a escanear     RESET   pone a cero los contadores
//   ROLE TX / ROLE RX      cambia de funcion sin recompilar
//   SAVE                   guarda los parametros actuales (p. ej. tras un SCAN) en la memoria del nodo
//   DEFAULTS               restaura los valores de fabrica (915 MHz, SF7, 125 kHz, sync 0x12, 10 dBm) y los borra
//   OFF / APAGAR           apaga el nodo (sueño profundo); BOTON  muestra si el boton esta pulsado
// Boton (GPIO0, supuesto): mantenerlo 3 s APAGA el nodo (la pantalla hace cuenta atras); pulsarlo una vez lo enciende.
// Cada SET y cada ROLE se GUARDAN solos y se cargan al arrancar. Con ajustes guardados el receptor no escanea.
//
// Pines de la Heltec WiFi LoRa 32 V3 (SUPUESTOS: si el radio no inicia, la placa es otra).

#include <Arduino.h>
#include <RadioLib.h>
#include <U8g2lib.h>
#include <Preferences.h>
#include <driver/rtc_io.h>
#include <esp_sleep.h>

#ifndef ROL_TX
#define ROL_TX 0
#endif

constexpr int PIN_NSS = 8, PIN_DIO1 = 14, PIN_RST = 12, PIN_BUSY = 13;
constexpr int PIN_SCK = 9, PIN_MISO = 11, PIN_MOSI = 10;
constexpr int PIN_VEXT = 36, PIN_OLED_SDA = 17, PIN_OLED_SCL = 18, PIN_OLED_RST = 21, PIN_LED = 35;
constexpr int PIN_BOTON = 0;                    // boton PRG (SUPUESTO: puede no ser el de la caja; cada pulsacion se registra por serie)
constexpr uint32_t APAGAR_TRAS_MS = 3000;       // pulsacion larga para apagar
constexpr uint32_t AVISO_DESDE_MS = 800;        // a partir de aqui la pantalla avisa de la cuenta atras

SX1262 radio = new Module(PIN_NSS, PIN_DIO1, PIN_RST, PIN_BUSY, SPI);
U8G2_SSD1306_128X64_NONAME_F_HW_I2C oled(U8G2_R0, PIN_OLED_RST, PIN_OLED_SCL, PIN_OLED_SDA);

// ---- parametros de radio ----
float freqMHz = 915.0f;
float bwkHz = 125.0f;
uint8_t sf = 7;
uint8_t cr = 5;            // 4/5
uint8_t syncWord = 0x12;   // red "privada"
int8_t potDbm = 10;
constexpr uint16_t PREAMBULO = 8;

// ---- estado ----
bool esTx = (ROL_TX == 1);
bool radioOk = false;
bool oledOk = false;
bool escaneando = !esTx;
volatile bool rxFlag = false;

// escaneo
const uint8_t SFS[] = {7, 8, 9, 10, 11, 12};
const float BWS[] = {125.0f, 250.0f, 500.0f};
const uint8_t SYNCS[] = {0x12, 0x34};
size_t idxScan = 0;
uint32_t tCambioScan = 0;
constexpr uint32_t DWELL_MS = 4500;

// estadisticas rx
uint32_t nRx = 0, nCrc = 0, nPerdidos = 0;
long ultimaSeq = -1;
float ultRssi = 0, ultSnr = 0;
uint32_t ultRxMs = 0;

// tx
uint32_t nTx = 0, tProxTx = 0;

// ---- ajustes guardados (memoria NVS, espacio de nombres propio "l10": no toca otras claves del nodo) ----
Preferences prefs;
bool hayGuardados = false;
constexpr uint8_t ROL_FW = ROL_TX;  // rol por defecto de ESTA compilacion

void cargarAjustes() {
  prefs.begin("l10", false);   // modo normal: crea el espacio de nombres si no existe (evita el aviso NOT_FOUND)
  hayGuardados = prefs.getBool("valido", false);
  if (hayGuardados) {
    freqMHz = prefs.getFloat("freq", freqMHz);
    bwkHz = prefs.getFloat("bw", bwkHz);
    sf = prefs.getUChar("sf", sf);
    cr = prefs.getUChar("cr", cr);
    syncWord = prefs.getUChar("sync", syncWord);
    potDbm = prefs.getChar("pwr", potDbm);
    // El rol guardado solo vale si se cargo la misma version (rx/tx): al cambiar de version manda la nueva.
    if (prefs.isKey("rol") && prefs.getUChar("rolfw", 255) == ROL_FW) esTx = (prefs.getUChar("rol", esTx ? 1 : 0) == 1);
  }
  prefs.end();
}

void guardarAjustes() {
  prefs.begin("l10", false);
  prefs.putBool("valido", true);
  prefs.putFloat("freq", freqMHz);
  prefs.putFloat("bw", bwkHz);
  prefs.putUChar("sf", sf);
  prefs.putUChar("cr", cr);
  prefs.putUChar("sync", syncWord);
  prefs.putChar("pwr", potDbm);
  prefs.putUChar("rol", esTx ? 1 : 0);
  prefs.putUChar("rolfw", ROL_FW);
  prefs.end();
  hayGuardados = true;
}

void borrarAjustes() {
  prefs.begin("l10", false);
  prefs.clear();
  prefs.end();
  hayGuardados = false;
}

void IRAM_ATTR alRecibir() { rxFlag = true; }

void ledParpadeo() {
  digitalWrite(PIN_LED, HIGH);
  delay(15);
  digitalWrite(PIN_LED, LOW);
}

int aplicarRadio() {
  int e = radio.begin(freqMHz, bwkHz, sf, cr, syncWord, potDbm, PREAMBULO, 1.8f);
  if (e != RADIOLIB_ERR_NONE) e = radio.begin(freqMHz, bwkHz, sf, cr, syncWord, potDbm, PREAMBULO, 0.0f);
  if (e == RADIOLIB_ERR_NONE) {
    radio.setCRC(2);
    radio.setDio1Action(alRecibir);
  }
  return e;
}

void empezarRx() {
  rxFlag = false;
  radio.startReceive();
}

void aplicarCombinacion(size_t i) {
  const size_t nBw = sizeof(BWS) / sizeof(BWS[0]);
  const size_t nSy = sizeof(SYNCS) / sizeof(SYNCS[0]);
  sf = SFS[i / (nBw * nSy)];
  bwkHz = BWS[(i / nSy) % nBw];
  syncWord = SYNCS[i % nSy];
  radio.setSpreadingFactor(sf);
  radio.setBandwidth(bwkHz);
  radio.setSyncWord(syncWord);
  empezarRx();
  tCambioScan = millis();
}

void estado() {
  Serial.printf("# STATUS rol=%s radio=%s freq=%.3f MHz SF=%u BW=%.0f kHz CR=4/%u sync=0x%02X pot=%d dBm ajustes_guardados=%s%s\n",
                esTx ? "TX" : "RX", radioOk ? "OK" : "ERROR", freqMHz, sf, bwkHz, cr, syncWord, potDbm,
                hayGuardados ? "SI" : "NO", escaneando ? " (ESCANEANDO)" : "");
  if (esTx) Serial.printf("# STATUS enviados=%lu\n", (unsigned long)nTx);
  else Serial.printf("# STATUS recibidos=%lu crc_malo=%lu perdidos=%lu ultimo_rssi=%.1f ultimo_snr=%.1f\n",
                     (unsigned long)nRx, (unsigned long)nCrc, (unsigned long)nPerdidos, ultRssi, ultSnr);
}

void pantalla() {
  if (!oledOk) return;
  oled.clearBuffer();
  oled.setFont(u8g2_font_6x10_tf);
  char l[40];
  snprintf(l, sizeof(l), "%s  SF%u BW%.0f", esTx ? "TX" : "RX", sf, bwkHz);
  oled.drawStr(0, 10, l);
  snprintf(l, sizeof(l), "%.1f MHz sync %02X", freqMHz, syncWord);
  oled.drawStr(0, 22, l);
  if (!radioOk) {
    oled.drawStr(0, 40, "RADIO: ERROR");
  } else if (esTx) {
    snprintf(l, sizeof(l), "enviados: %lu", (unsigned long)nTx);
    oled.drawStr(0, 40, l);
  } else if (escaneando) {
    oled.drawStr(0, 40, "ESCANEANDO...");
  } else {
    snprintf(l, sizeof(l), "rx:%lu perd:%lu", (unsigned long)nRx, (unsigned long)nPerdidos);
    oled.drawStr(0, 40, l);
    snprintf(l, sizeof(l), "RSSI %.0f  SNR %.1f", ultRssi, ultSnr);
    oled.drawStr(0, 54, l);
  }
  oled.sendBuffer();
}

// Cuenta atras en pantalla mientras se mantiene pulsado el boton.
void avisoApagado(uint32_t pulsadoMs) {
  if (!oledOk) return;
  int restante = (int)((APAGAR_TRAS_MS - pulsadoMs + 999) / 1000);
  oled.clearBuffer();
  oled.setFont(u8g2_font_6x10_tf);
  oled.drawStr(0, 20, "Manten para APAGAR");
  char l[24];
  snprintf(l, sizeof(l), "en %d s...", restante);
  oled.drawStr(0, 36, l);
  oled.drawStr(0, 56, "(suelta para cancelar)");
  oled.sendBuffer();
}

// "Apagado" = sueño profundo: radio dormido, pantalla y su alimentacion cortadas, solo el boton despierta el nodo.
// No es un corte electrico: la placa conserva un consumo muy bajo (la bateria dura mucho mas, pero no infinito).
void apagar() {
  Serial.println("# APAGANDO (sueño profundo). Pulsa el boton para encender de nuevo.");
  if (radioOk) radio.sleep();
  if (oledOk) {
    oled.clearBuffer();
    oled.setFont(u8g2_font_6x10_tf);
    oled.drawStr(0, 30, "APAGADO");
    oled.drawStr(0, 46, "pulsa el boton");
    oled.drawStr(0, 58, "para encender");
    oled.sendBuffer();
    delay(1200);
    oled.setPowerSave(1);
  }
  digitalWrite(PIN_LED, LOW);
  digitalWrite(PIN_VEXT, HIGH);                 // corta la alimentacion del OLED (activa en bajo)
  while (digitalRead(PIN_BOTON) == LOW) delay(10);   // si sigue pulsado, se despertaria al instante
  delay(100);
  rtc_gpio_pullup_en((gpio_num_t)PIN_BOTON);
  rtc_gpio_pulldown_dis((gpio_num_t)PIN_BOTON);
  esp_sleep_enable_ext0_wakeup((gpio_num_t)PIN_BOTON, 0);   // despierta cuando el boton se pulsa (nivel bajo)
  Serial.flush();
  esp_deep_sleep_start();
}

bool botonLiberadoTrasArranque = false;   // el pulso que despierta el nodo no cuenta como "pulsacion larga"
bool botonAntes = false;
uint32_t tBotonBajo = 0, tAviso = 0;

void vigilarBoton() {
  bool bajo = (digitalRead(PIN_BOTON) == LOW);
  if (!botonLiberadoTrasArranque) {
    if (!bajo) botonLiberadoTrasArranque = true;
    botonAntes = bajo;
    return;
  }
  uint32_t ahora = millis();
  if (bajo && !botonAntes) { tBotonBajo = ahora; Serial.println("# boton: pulsado"); }
  if (!bajo && botonAntes) Serial.printf("# boton: soltado tras %lu ms\n", (unsigned long)(ahora - tBotonBajo));
  if (bajo) {
    uint32_t t = ahora - tBotonBajo;
    if (t >= APAGAR_TRAS_MS) apagar();
    else if (t >= AVISO_DESDE_MS && ahora - tAviso > 200) { tAviso = ahora; avisoApagado(t); }
  }
  botonAntes = bajo;
}

void procesarRx() {
  rxFlag = false;
  String carga;
  int e = radio.readData(carga);
  if (e == RADIOLIB_ERR_CRC_MISMATCH) {
    nCrc++;
    Serial.println("# paquete con CRC incorrecto");
  } else if (e == RADIOLIB_ERR_NONE) {
    ultRssi = radio.getRSSI();
    ultSnr = radio.getSNR();
    ultRxMs = millis();
    nRx++;
    // El contador n es el numero antes de la primera coma ("n,valor"); si no existe, no se calcula PDR.
    long seq = -1;
    int coma = carga.indexOf(',');
    if (coma > 0) seq = carga.substring(0, coma).toInt();
    if (escaneando) {
      escaneando = false;
      Serial.printf("# FIJADO: freq=%.3f MHz SF=%u BW=%.0f kHz sync=0x%02X\n", freqMHz, sf, bwkHz, syncWord);
      Serial.println("# columnas: RX,ms,seq,carga,largo,rssi_dBm,snr_dB,error_frec_Hz,freq_MHz,SF,BW_kHz");
    }
    carga.replace(",", ";");  // la carga lleva una coma ("n,valor"): se cambia para no romper las columnas del CSV
    if (seq >= 0 && ultimaSeq >= 0 && seq > ultimaSeq + 1) nPerdidos += (uint32_t)(seq - ultimaSeq - 1);
    if (seq >= 0) ultimaSeq = seq;
    Serial.printf("RX,%lu,%ld,%s,%d,%.1f,%.1f,%.0f,%.3f,%u,%.0f\n", (unsigned long)millis(), seq, carga.c_str(),
                  (int)carga.length(), ultRssi, ultSnr, radio.getFrequencyError(), freqMHz, sf, bwkHz);
    ledParpadeo();
  }
  empezarRx();
}

void enviar() {
  float valor = 18.0f + (float)(esp_random() % 1700) / 100.0f;  // 18.00 a 34.99, "temperatura" simulada
  nTx++;
  String carga = String(nTx) + "," + String(valor, 1);
  uint32_t t0 = millis();
  int e = radio.transmit(carga);
  uint32_t ms = millis() - t0;
  if (e == RADIOLIB_ERR_NONE) {
    Serial.printf("TX #%lu -> %s  (%lu ms en el aire, SF%u BW%.0f)\n", (unsigned long)nTx, carga.c_str(),
                  (unsigned long)ms, sf, bwkHz);
    ledParpadeo();
  } else {
    Serial.printf("# error al transmitir: %d\n", e);
  }
}

void comando(String linea) {
  linea.trim();
  linea.toUpperCase();
  if (linea.length() == 0) return;
  if (linea == "STATUS") { estado(); return; }
  if (linea == "OFF" || linea == "APAGAR") { apagar(); return; }
  if (linea == "BOTON") { Serial.printf("# boton (GPIO%d): %s\n", PIN_BOTON, digitalRead(PIN_BOTON) == LOW ? "PULSADO" : "suelto"); return; }
  if (linea == "RESET") { nRx = nCrc = nPerdidos = nTx = 0; ultimaSeq = -1; Serial.println("# contadores a cero"); return; }
  if (linea == "SCAN") { esTx = false; escaneando = true; idxScan = 0; aplicarCombinacion(0); Serial.println("# escaneando"); return; }
  if (linea == "ROLE TX" || linea == "ROLE RX") {
    esTx = (linea == "ROLE TX");
    escaneando = false;
    if (!esTx) empezarRx();
    tProxTx = millis();
    guardarAjustes();
    estado();
    return;
  }
  if (linea == "SAVE") { guardarAjustes(); Serial.println("# ajustes guardados"); estado(); return; }
  if (linea == "DEFAULTS") {
    borrarAjustes();
    freqMHz = 915.0f; bwkHz = 125.0f; sf = 7; cr = 5; syncWord = 0x12; potDbm = 10;
    esTx = (ROL_TX == 1);
    escaneando = !esTx;
    if (radioOk) {
      aplicarRadio();
      if (!esTx) aplicarCombinacion(0);
    }
    Serial.println("# ajustes de fabrica restaurados y borrados de la memoria");
    estado();
    return;
  }
  if (linea.startsWith("SET ")) {
    char campo[8];
    float v = 0;
    if (sscanf(linea.c_str(), "SET %7s %f", campo, &v) == 2) {
      String c = String(campo);
      escaneando = false;
      if (c == "FREQ") { freqMHz = v; radio.setFrequency(v); }
      else if (c == "SF") { sf = (uint8_t)v; radio.setSpreadingFactor(sf); }
      else if (c == "BW") { bwkHz = v; radio.setBandwidth(v); }
      else if (c == "SYNC") { syncWord = (uint8_t)v; radio.setSyncWord(syncWord); }
      else if (c == "PWR") { potDbm = (int8_t)v; radio.setOutputPower(potDbm); }
      else { Serial.println("# campo desconocido"); return; }
      if (!esTx) empezarRx();
      guardarAjustes();   // el ajuste sobrevive a un reinicio
      estado();
      return;
    }
  }
  Serial.println("# comando no reconocido (STATUS, SET ..., SCAN, RESET, ROLE TX|RX)");
}

void setup() {
  Serial.begin(115200);
  delay(300);
  Serial.println();
  Serial.printf("# L10 P2P  rol=%s  chip=%s rev %d  flash=%lu MB\n", esTx ? "TX" : "RX", ESP.getChipModel(),
                ESP.getChipRevision(), (unsigned long)(ESP.getFlashChipSize() / (1024 * 1024)));
  cargarAjustes();
  escaneando = !esTx && !hayGuardados;   // con ajustes guardados el receptor NO escanea: usa los guardados
  Serial.printf("# ajustes guardados: %s\n", hayGuardados ? "SI (se usan)" : "NO (valores de fabrica)");
  pinMode(PIN_BOTON, INPUT_PULLUP);
  pinMode(PIN_LED, OUTPUT);
  pinMode(PIN_VEXT, OUTPUT);
  digitalWrite(PIN_VEXT, LOW);  // alimenta el OLED (activo en bajo)
  delay(50);
  oledOk = oled.begin();
  SPI.begin(PIN_SCK, PIN_MISO, PIN_MOSI, PIN_NSS);
  int e = aplicarRadio();
  radioOk = (e == RADIOLIB_ERR_NONE);
  if (!radioOk) Serial.printf("# ERROR al iniciar el radio SX1262: codigo %d (¿pines distintos a la Heltec V3?)\n", e);
  else Serial.println("# radio SX1262 iniciado");
  if (radioOk && !esTx) {
    if (escaneando) aplicarCombinacion(0);
    else empezarRx();
  }
  estado();
  pantalla();
}

void loop() {
  static String linea;
  while (Serial.available()) {
    char c = (char)Serial.read();
    if (c == '\n' || c == '\r') { comando(linea); linea = ""; }
    else if (linea.length() < 60) linea += c;
  }
  if (radioOk) {
    if (esTx) {
      if ((int32_t)(millis() - tProxTx) >= 0) { enviar(); tProxTx = millis() + 2000; }
    } else {
      if (rxFlag) procesarRx();
      if (escaneando && millis() - tCambioScan > DWELL_MS) {
        idxScan = (idxScan + 1) % (sizeof(SFS) * sizeof(BWS) / sizeof(BWS[0]) * sizeof(SYNCS));
        aplicarCombinacion(idxScan);
      }
    }
  }
  vigilarBoton();
  static uint32_t tPant = 0;
  if (millis() - tPant > 1000 && !(botonAntes && millis() - tBotonBajo >= AVISO_DESDE_MS)) { tPant = millis(); pantalla(); }
}

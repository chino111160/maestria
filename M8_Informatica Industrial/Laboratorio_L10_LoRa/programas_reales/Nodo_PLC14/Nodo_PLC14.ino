// =====================================================================
//  Nodo LoRaWAN clase A - ESP32 PLC 14 (Industrial Shields) + modulo RN2903
//  Practica L10: union OTAA a una pasarela US915 (sub-banda configurable: SUB_BANDA)
//  Servidor de red: ChirpStack.
//
//  OBJETIVO DE ESTA VERSION: VER TODO EL PROTOCOLO.
//   - Cada comando enviado al modulo RN2903 (">>") y cada respuesta ("<<") se imprime
//     con su marca de tiempo (traza). Las claves se ocultan (****).
//   - La union OTAA y cada envio se explican paso a paso: lo que ocurre en el aire,
//     el tiempo en el aire teorico, los contadores de trama y el motivo de cada fallo.
//   - No usa ninguna libreria externa (solo la del paquete de Industrial Shields).
//
//  PRUEBA: usa las MISMAS credenciales que el nodo Heltec V3 (credenciales.h).
//  >> No enciendas a la vez la Heltec y el PLC: son el mismo DevEUI. <<
//
//  Mensaje (puerto 10, 4 bytes), igual que la Heltec:
//     [0..1] contador de mensajes   [2..3] Vdd del modulo RN2903 en mV (big-endian)
//
//  Monitor serie (USB, 115200):
//     enviar        envia un mensaje ahora
//     auto N        envio automatico cada N segundos (0 = apagado)
//     dr N          tasa de datos 0..3  (DR0=SF10, DR1=SF9, DR2=SF8, DR3=SF7, todos 125 kHz)
//     pot N         potencia, indice 5, 7, 8, 9 o 10  (5 = maxima, 10 = minima)
//     traza on|off  muestra u oculta los comandos del modulo
//     join          repite la union a la red
//     canales       lista los canales activos del modulo
//     estado        estado del nodo y contadores
//     at <comando>  comando directo al RN2903 (ej.: at sys get ver)
//     ayuda
//
//  IDE de Arduino:  Placa  "14 IOS PLC Family"  >  Modelo "ESP32 PLC 14 (4-20 mA)"
//                   Extension module 1 = "LoRa (America)"      <-- imprescindible
//  ANTENA de 915 MHz en el slot LORA ANTES de energizar el PLC (sin antena se daña el modulo).
// =====================================================================
#include <HardwareSerialPIC.h>      // puerto serie virtual del slot LORA (PIC puente por I2C)
#include "credenciales.h"

#if !defined(EXPANSION_MODULE_LORA_AMERICA)
  #error "Selecciona en el IDE: Herramientas > Extension module 1 > LoRa (America)"
#endif

#define SUB_BANDA          1        // sub-banda US915 que escucha la pasarela (1..8):
                                    //   1 = canales 0-7 + 64   2 = canales 8-15 + 65   ...   8 = 56-63 + 71
#define FPORT              10
#define DR_INICIAL         3        // SF7/125 kHz, como el nodo Heltec en sus primeros envios
#define PWRIDX_INICIAL     5        // 5 = maxima potencia del modulo (US915: 30 - 2*indice dBm EIRP)
#define JOIN_INTENTOS      5        // Join-Request por cada llamada a unirse()
#define REINTENTO_JOIN_S   10
#define ENVIO_AUTO_S       60       // 0 = solo envia con el comando "enviar"
#define FALLOS_PARA_REUNIR 3        // tras estos envios fallidos seguidos se vuelve a unir

// ---------------------------------------------------------------------
//  Traza: envuelve el puerto del modulo y muestra todo lo que pasa por el
// ---------------------------------------------------------------------
class StreamTraza : public Stream {
 public:
  bool activa = true;
  explicit StreamTraza(Stream& s) : s_(s) {}
  int    available() override { return s_.available(); }
  int    read() override      { int c = s_.read(); if (c >= 0) acumular(lrx_, (char)c, "<<"); return c; }
  int    peek() override      { return s_.peek(); }
  void   flush() override     { s_.flush(); }
  size_t write(uint8_t b) override { acumular(ltx_, (char)b, ">>"); return s_.write(b); }
  size_t write(const uint8_t* p, size_t n) override {
    for (size_t i = 0; i < n; i++) acumular(ltx_, (char)p[i], ">>");
    return s_.write(p, n);
  }
  using Print::write;
 private:
  Stream& s_;
  String  lrx_, ltx_;
  void acumular(String& l, char c, const char* flecha) {
    if (c == '\n') { if (activa && l.length()) imprimir(l, flecha); l = ""; }
    else if (c >= 32 && c < 127 && l.length() < 600) l += c;
  }
  void imprimir(String l, const char* flecha) {
    // las claves nunca se muestran
    if (l.startsWith("mac set appkey ") || l.startsWith("mac set appskey ") || l.startsWith("mac set nwkskey "))
      l = l.substring(0, l.lastIndexOf(' ') + 1) + "****************************";
    Serial.printf("   [%8.3f] RN2903 %s %s\n", millis() / 1000.0, flecha, l.c_str());
  }
};

StreamTraza RN(SerialPIC);

bool     unido = false;
uint16_t contador = 0;
uint8_t  fallosSeguidos = 0;
int      drActual = DR_INICIAL;
uint32_t periodoMs = ENVIO_AUTO_S * 1000UL;
uint32_t tUltimoEnvio = 0;
String   lineaSerie;

// ---------------------------------------------------------------------
//  Utilidades de comunicacion con el modulo
// ---------------------------------------------------------------------
static String leerLinea(uint32_t ms) {
  String s; uint32_t t0 = millis();
  while (millis() - t0 < ms) {
    while (RN.available()) {
      char ch = (char)RN.read();
      if (ch == '\n') { s.trim(); return s; }
      if (ch != '\r') s += ch;
    }
    delay(2);
  }
  s.trim();
  return s;                                   // vacio si no hubo respuesta a tiempo
}

static String cmd(const String& c, uint32_t ms = 2000) {
  delay(60);
  while (RN.available()) RN.read();           // descarta lo que haya quedado
  RN.println(c);
  return leerLinea(ms);
}

static bool cfg(const String& c) {            // comando de configuracion: debe responder "ok"
  String r = cmd(c);
  if (r != "ok") { Serial.printf("   !! '%s' respondio '%s' (se esperaba 'ok')\n", c.c_str(), r.c_str()); return false; }
  return true;
}

static String hex(const uint8_t* b, size_t n) {
  String s; char t[3];
  for (size_t i = 0; i < n; i++) { snprintf(t, sizeof(t), "%02X", b[i]); s += t; }
  return s;
}

static void idABytes(uint64_t v, uint8_t* out) {       // primer byte = el mas significativo
  for (int i = 7; i >= 0; i--) { out[i] = (uint8_t)(v & 0xFF); v >>= 8; }
}

// Reinicio por hardware del modulo (igual que LoRa.begin() de la libreria del fabricante)
static void radioReset() {
  pinMode(LORA_RST, OUTPUT);
  digitalWrite(LORA_RST, HIGH); delay(10);
  digitalWrite(LORA_RST, LOW);  delay(10);
  digitalWrite(LORA_RST, HIGH); delay(10);
}

// Tasas de datos de subida US915 (LoRaWAN Regional Parameters)
static void drInfo(int dr, uint8_t& sf, uint32_t& bw) {
  switch (dr) {
    case 0: sf = 10; bw = 125000; break;
    case 1: sf = 9;  bw = 125000; break;
    case 2: sf = 8;  bw = 125000; break;
    case 3: sf = 7;  bw = 125000; break;
    default: sf = 8; bw = 500000; break;       // DR4
  }
}

// Tiempo en el aire teorico (ec. L10.2): CR 4/5, preambulo 8, cabecera explicita, CRC activo
static float toaMs(uint8_t sf, uint32_t bw, uint8_t pl) {
  float ts = (float)(1UL << sf) * 1000.0f / bw;
  float de = (sf >= 11 && bw == 125000) ? 2.0f : 0.0f;
  float num = 8.0f * pl - 4.0f * sf + 28.0f + 16.0f;
  float k = ceilf(num / (4.0f * (sf - de)));
  float npl = 8.0f + fmaxf(k * 5.0f, 0.0f);
  return (8.0f + 4.25f + npl) * ts;
}

static const char* explicaJoin(const String& r) {
  if (r == "keys_not_init") return "faltan claves (DevEUI/AppEUI/AppKey)";
  if (r == "no_free_ch")    return "no hay canales disponibles (plan de canales mal configurado)";
  if (r == "silent")        return "modulo en estado Silent Immediately";
  if (r == "busy")          return "el MAC no esta en reposo (hay una operacion en curso)";
  if (r == "mac_paused")    return "MAC pausado (se uso 'mac pause' sin 'mac resume')";
  if (r == "invalid_param") return "parametro invalido";
  return "respuesta inesperada";
}

static const char* explicaTx(const String& r) {
  if (r == "not_joined")    return "el nodo no esta unido a la red";
  if (r == "no_free_ch")    return "no hay canal libre (limite de tiempo de permanencia o ciclo de trabajo)";
  if (r == "frame_counter_err_rejoin_needed") return "el contador de trama se desbordo: hay que volver a unirse";
  if (r == "busy")          return "el MAC no esta en reposo (envio anterior aun en curso)";
  if (r == "invalid_data_len") return "la carga supera el maximo para la tasa de datos actual";
  if (r == "silent")        return "modulo en estado Silent Immediately";
  if (r == "mac_paused")    return "MAC pausado";
  if (r == "invalid_param") return "parametro invalido";
  if (r == "mac_err")       return "transmision sin exito";
  return "respuesta inesperada";
}

// ---------------------------------------------------------------------
//  Plan de canales US915 segun SUB_BANDA: 8 canales de 125 kHz consecutivos y el de 500 kHz asociado.
//  Es lo unico que escucha la pasarela; los otros canales solo harian perder intentos.
// ---------------------------------------------------------------------
static void configurarCanales() {
  bool t = RN.activa;  RN.activa = false;      // 72 comandos: se resume en una linea
  int errores = 0;
  const int primero = (SUB_BANDA - 1) * 8;                       // primer canal de 125 kHz de la sub-banda
  for (int ch = 0; ch < 72; ch++) {
    bool on = (ch >= primero && ch <= primero + 7) || ch == 64 + (SUB_BANDA - 1);
    if (cmd(String("mac set ch status ") + ch + (on ? " on" : " off"), 600) != "ok") errores++;
  }
  RN.activa = t;
  Serial.printf("   plan de canales (sub-banda %d): activos %d-%d (%.1f a %.1f MHz, 125 kHz, DR0-3) y %d (%.1f MHz, 500 kHz, DR4). Errores: %d\n",
                SUB_BANDA, primero, primero + 7, 902.3 + 0.2 * primero, 902.3 + 0.2 * (primero + 7),
                64 + (SUB_BANDA - 1), 903.0 + 1.6 * (SUB_BANDA - 1), errores);
}

static void listarCanales() {
  bool t = RN.activa;  RN.activa = false;
  Serial.println("---- canales activos ----");
  int n = 0;
  for (int ch = 0; ch < 72; ch++) {
    if (cmd(String("mac get ch status ") + ch, 600) == "on") {
      String f = cmd(String("mac get ch freq ") + ch, 600);
      String d = cmd(String("mac get ch drrange ") + ch, 600);
      Serial.printf("  canal %2d  %s Hz  DR %s\n", ch, f.c_str(), d.c_str());
      n++;
    }
  }
  RN.activa = t;
  Serial.printf("  total: %d canales activos\n-------------------------\n", n);
}

// ---------------------------------------------------------------------
//  Union OTAA, paso a paso
// ---------------------------------------------------------------------
static bool unirse(bool reconfigurar = true) {
  uint8_t appEui[8], devEui[8], appKey[16];
  idABytes(LW_JOIN_EUI, appEui);
  idABytes(LW_DEV_EUI, devEui);
  memcpy(appKey, LW_APP_KEY, sizeof(appKey));
  unido = false;

  Serial.println("\n===== UNION OTAA (LoRaWAN 1.0.x) =====");
  bool ok = true;
  if (reconfigurar) {                                           // la configuracion tarda ~25 s: solo la primera vez
  Serial.println("1) Configuracion del modulo: identificadores, clave, potencia y canales");
  ok = cfg("mac reset");                                        // borra la configuracion MAC previa
  ok = cfg("mac set deveui " + hex(devEui, 8)) && ok;           // identifica al dispositivo
  ok = cfg("mac set appeui " + hex(appEui, 8)) && ok;           // JoinEUI: ceros, como pide la guia
  ok = cfg("mac set appkey " + hex(appKey, 16)) && ok;          // raiz de la seguridad (no se muestra)
  ok = cfg(String("mac set pwridx ") + PWRIDX_INICIAL) && ok;
  ok = cfg("mac set adr off") && ok;                            // la tasa de datos se fija a mano
  ok = cfg("mac set ar off") && ok;                             // sin respuestas automaticas
  configurarCanales();
  if (!ok) { Serial.println("   !! la configuracion no se acepto por completo; la union puede fallar"); }
  } else Serial.println("1) Configuracion ya aplicada: solo se repite el Join-Request");

  Serial.println("2) Join-Request (MHDR | JoinEUI | DevEUI | DevNonce | MIC, 23 B)");
  Serial.println("   El servidor responde con un Join-Accept en RX1 (5 s despues) o RX2 (6 s despues).");
  for (int i = 1; i <= JOIN_INTENTOS; i++) {
    Serial.printf("   -- intento %d de %d --\n", i, JOIN_INTENTOS);
    uint32_t t0 = millis();
    String r1 = cmd("mac join otaa", 3000);
    if (r1 != "ok") {
      Serial.printf("   respuesta inmediata '%s': %s\n", r1.c_str(), explicaJoin(r1));
      delay(2000);
      continue;
    }
    Serial.println("   el modulo transmitio el Join-Request; esperando el resultado ...");
    String r2 = leerLinea(20000);
    uint32_t dt = millis() - t0;
    if (r2 == "accepted") {
      Serial.printf("3) Join-Accept recibido %lu ms despues de la peticion\n", (unsigned long)dt);
      Serial.println("   Contiene AppNonce, NetID, DevAddr, RxDelay y CFList. Con AppNonce y DevNonce el");
      Serial.println("   modulo y el servidor derivan, cada uno por su lado, NwkSKey y AppSKey (AES-128).");
      cfg(String("mac set dr ") + DR_INICIAL);
      drActual = DR_INICIAL;
      Serial.println("4) Parametros de la sesion:");
      Serial.printf("   DevAddr %s | DR %s | indice de potencia %s | RX1 %s ms | RX2 %s ms\n",
                    cmd("mac get devaddr").c_str(), cmd("mac get dr").c_str(), cmd("mac get pwridx").c_str(),
                    cmd("mac get rxdelay1").c_str(), cmd("mac get rxdelay2").c_str());
      Serial.printf("   contador de subida %s | contador de bajada %s\n",
                    cmd("mac get upctr").c_str(), cmd("mac get dnctr").c_str());
      unido = true;
      fallosSeguidos = 0;
      Serial.println("===== UNION COMPLETADA =====\n");
      return true;
    }
    if (r2 == "denied") {
      Serial.printf("   RECHAZADO tras %lu ms: no llego un Join-Accept valido en RX1 ni RX2.\n", (unsigned long)dt);
      Serial.println("   Causas posibles: la pasarela no oyo la peticion (canal, distancia, antena), el servidor la");
      Serial.println("   rechazo (AppKey/DevEUI, perfil de dispositivo, DevNonce repetido) o el downlink no llego.");
    } else {
      Serial.printf("   sin resultado a tiempo (respuesta '%s')\n", r2.c_str());
    }
    delay(1500);
  }
  Serial.println("===== UNION FALLIDA =====\n");
  return false;
}

// ---------------------------------------------------------------------
//  Envio de un mensaje, con su explicacion
// ---------------------------------------------------------------------
static void enviar() {
  if (!unido && !unirse()) return;

  int vdd = cmd("sys get vdd").toInt();
  if (vdd < 0) vdd = 0;
  uint8_t up[4] = { (uint8_t)(contador >> 8), (uint8_t)contador, (uint8_t)(vdd >> 8), (uint8_t)vdd };
  String payload = hex(up, sizeof(up));
  uint32_t fcnt = (uint32_t)cmd("mac get upctr").toInt();       // contador que llevara esta trama
  uint8_t sf; uint32_t bw;  drInfo(drActual, sf, bw);
  uint8_t phy = 13 + sizeof(up);                                // 13 B de cabecera+MIC de LoRaWAN
  String devaddr = cmd("mac get devaddr");

  Serial.printf("\n===== ENVIO #%u =====\n", contador);
  Serial.printf("Carga util (%u B, puerto %d): %s   [contador=%u, Vdd=%d mV]\n", (unsigned)sizeof(up), FPORT, payload.c_str(), contador, vdd);
  Serial.printf("Trama LoRaWAN de %u B: MHDR(1)=40 | DevAddr(4)=%s | FCtrl(1) | FCnt(2)=%lu | FPort(1)=%d | FRMPayload(%u, cifrado con AppSKey) | MIC(4)\n",
                phy, devaddr.c_str(), (unsigned long)fcnt, FPORT, (unsigned)sizeof(up));
  Serial.printf("Radio: DR%d = SF%u / %lu kHz, CR 4/5, preambulo 8 | tiempo en el aire teorico %.1f ms\n",
                drActual, sf, (unsigned long)(bw / 1000), toaMs(sf, bw, phy));

  String r1;
  for (int i = 0; i < 3; i++) {                                 // "busy": el envio anterior aun termina
    r1 = cmd("mac tx uncnf " + String(FPORT) + " " + payload, 3000);
    if (r1 != "busy") break;
    Serial.println("   modulo ocupado, reintento en 1 s");
    delay(1000);
  }
  if (r1 != "ok") {
    Serial.printf("RESULTADO: FALLO inmediato '%s' -> %s\n", r1.c_str(), explicaTx(r1));
    if (r1 == "not_joined" || r1 == "frame_counter_err_rejoin_needed") unido = false;
    else if (++fallosSeguidos >= FALLOS_PARA_REUNIR) { unido = false; Serial.println("demasiados fallos: se repetira la union"); }
    return;
  }

  uint32_t t0 = millis();
  Serial.println("El modulo transmitio; ahora abre RX1 (1 s despues) y RX2 (2 s despues) por si hay downlink ...");
  String r2 = leerLinea(12000);
  uint32_t dt = millis() - t0;

  if (r2 == "mac_tx_ok") {
    Serial.printf("RESULTADO: mac_tx_ok (%lu ms hasta cerrar las ventanas) - transmitido, sin downlink (normal)\n", (unsigned long)dt);
  } else if (r2.startsWith("mac_rx")) {
    Serial.printf("RESULTADO: DOWNLINK recibido: '%s' | SNR %s dB\n", r2.c_str(), cmd("radio get snr").c_str());
  } else {
    Serial.printf("RESULTADO: FALLO '%s' -> %s\n", r2.c_str(), explicaTx(r2));
    if (++fallosSeguidos >= FALLOS_PARA_REUNIR) { unido = false; Serial.println("demasiados fallos: se repetira la union"); }
    return;
  }
  fallosSeguidos = 0;
  contador++;
  Serial.printf("Contadores del modulo: subida %s | bajada %s\n", cmd("mac get upctr").c_str(), cmd("mac get dnctr").c_str());
  Serial.println("Compruebalo en ChirpStack: Device > Events (up) y LoRaWAN frames (RSSI, SNR, canal, tiempo en el aire).");
  Serial.println("=====================\n");
}

// ---------------------------------------------------------------------
//  Estado, ayuda y comandos
// ---------------------------------------------------------------------
static void estado() {
  uint8_t sf; uint32_t bw;  drInfo(drActual, sf, bw);
  Serial.println("---- estado ----");
  Serial.printf("DevEUI usado   : %016llX\n", (unsigned long long)LW_DEV_EUI);
  Serial.printf("Union          : %s\n", unido ? "SI" : "NO");
  Serial.printf("Mensajes       : %u   (auto cada %lu s)\n", contador, (unsigned long)(periodoMs / 1000));
  Serial.printf("Modulo         : %s\n", cmd("sys get ver").c_str());
  Serial.printf("HWEUI de fabr. : %s\n", cmd("sys get hweui").c_str());
  Serial.printf("DevAddr        : %s\n", cmd("mac get devaddr").c_str());
  Serial.printf("DR / potencia  : DR%d (SF%u/%lu kHz) | indice de potencia %s\n", drActual, sf, (unsigned long)(bw / 1000), cmd("mac get pwridx").c_str());
  Serial.printf("Contadores     : subida %s | bajada %s\n", cmd("mac get upctr").c_str(), cmd("mac get dnctr").c_str());
  Serial.printf("Estado MAC     : 0x%s (bit0 = unido; bits 1-3 = fase: 0 reposo, 1 TX, 2-5 ventanas RX)\n", cmd("mac get status").c_str());
  Serial.printf("Vdd modulo     : %s mV\n", cmd("sys get vdd").c_str());
  Serial.printf("Traza          : %s\n", RN.activa ? "activada" : "desactivada");
  Serial.println("----------------");
}

static void ayuda() {
  Serial.println("Comandos: enviar | auto N | dr N | pot N | traza on|off | join | canales | estado | at <comando> | ayuda");
}

static void comando(String l) {
  l.trim();
  String c = l, a = "";
  int sp = l.indexOf(' ');
  if (sp > 0) { c = l.substring(0, sp); a = l.substring(sp + 1); a.trim(); }
  c.toLowerCase();
  if      (c == "enviar" || c == "send") enviar();
  else if (c == "auto") {
    periodoMs = (uint32_t)a.toInt() * 1000UL;  tUltimoEnvio = millis();
    if (periodoMs) Serial.printf("[CFG] envio automatico cada %ld s\n", a.toInt()); else Serial.println("[CFG] envio automatico apagado");
  }
  else if (c == "dr") {
    int d = a.toInt();
    if (d >= 0 && d <= 3 && cfg(String("mac set dr ") + d)) { drActual = d; Serial.printf("[CFG] DR%d fijado\n", d); }
    else Serial.println("dr debe estar entre 0 y 3 (US915, canales de 125 kHz)");
  }
  else if (c == "pot") {
    int p = a.toInt();
    if ((p == 5 || (p >= 7 && p <= 10)) && cfg(String("mac set pwridx ") + p)) Serial.printf("[CFG] indice de potencia %d (EIRP %d dBm segun US915)\n", p, 30 - 2 * p);
    else Serial.println("pot debe ser 5, 7, 8, 9 o 10");
  }
  else if (c == "traza") { RN.activa = !(a == "off" || a == "0"); Serial.printf("[CFG] traza %s\n", RN.activa ? "activada" : "desactivada"); }
  else if (c == "join")     unirse();
  else if (c == "canales")  listarCanales();
  else if (c == "estado" || c == "status") estado();
  else if (c == "at") {
    if (!a.length()) { ayuda(); return; }
    bool t = RN.activa;  RN.activa = false;                     // aqui se imprime a mano para no duplicar
    delay(60);  while (RN.available()) RN.read();
    RN.println(a);
    uint32_t t0 = millis();
    while (millis() - t0 < 2500) {                              // recoge todas las lineas (algunas ordenes dan dos)
      String r = leerLinea(300);
      if (r.length()) { Serial.printf("   << %s\n", r.c_str()); t0 = millis() - 1500; }
    }
    RN.activa = t;
  }
  else ayuda();
}

// ---------------------------------------------------------------------
void setup() {
  Serial.begin(115200);
  delay(1500);
  Serial.printf("\n=== Nodo LoRaWAN ESP32 PLC 14 (RN2903) - US915 sub-banda %d ===\n", SUB_BANDA);
  Serial.printf("DevEUI (credenciales.h): %016llX\n", (unsigned long long)LW_DEV_EUI);
  Serial.println("Formato de la traza:  >> comando enviado al modulo   << respuesta del modulo");

  radioReset();
  SerialPIC.begin(57600);                 // el PIC traduce 57600 al codigo interno de velocidad
  delay(1000);

  bool t = RN.activa;  RN.activa = false; // el "autobaud" envia bytes de sincronizacion: no se muestran
  bool responde = false;
  for (int i = 0; i < 10 && !responde; i++) {
    delay(1000);
    RN.write((uint8_t)0x00); RN.write((uint8_t)0x55); RN.println();
    responde = cmd("sys get ver", 2000).length() > 0;
  }
  RN.activa = t;

  String ver = cmd("sys get ver");
  Serial.printf("Modulo: %s\n", ver.c_str());
  Serial.printf("HWEUI de fabrica: %s\n", cmd("sys get hweui").c_str());
  if (!ver.startsWith("RN2903")) {
    Serial.println("[ERROR] el modulo no responde como RN2903.");
    Serial.println("        Revisa: Extension module 1 = LoRa (America), modulo bien montado, antena conectada.");
  }

  bool reconf = true;                           // tras el primer fallo solo se repite el Join-Request
  while (!unirse(reconf)) {
    reconf = false;
    Serial.printf("[JOIN] reintento en %d s\n", REINTENTO_JOIN_S);
    delay(REINTENTO_JOIN_S * 1000UL);
  }
  tUltimoEnvio = millis() - periodoMs + 3000;   // primer envio automatico a los 3 s
  ayuda();
}

void loop() {
  while (Serial.available()) {
    char ch = (char)Serial.read();
    if (ch == '\r') continue;
    if (ch == '\n') { if (lineaSerie.length()) comando(lineaSerie); lineaSerie = ""; }
    else if (lineaSerie.length() < 100) lineaSerie += ch;
  }
  if (periodoMs && millis() - tUltimoEnvio >= periodoMs) {
    tUltimoEnvio = millis();
    enviar();
  }
}

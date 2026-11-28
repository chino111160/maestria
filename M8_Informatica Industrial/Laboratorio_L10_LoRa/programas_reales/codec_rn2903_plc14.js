// Codec de ChirpStack v4 para el perfil "RN2903 us915_0" (ESP32 PLC 14 + RN2903), puerto 10.
// Reconoce las dos tramas que puede enviar el PLC:
//   4 B  programa base Nodo_PLC14.ino: contador (uint16 BE) | Vdd del RN2903 en mV (uint16 BE)
//   9 B  trama del L10 (esp32plc14_modbus_lorawan.ino): VER/alarmas | TEMP | NIV | marca de tiempo Unix
function decodeUplink(input) {
  var b = input.bytes;
  if (b.length === 4) {
    var vdd = (b[2] << 8) | b[3];
    return { data: {
      trama: "base_plc14",
      contador: (b[0] << 8) | b[1],
      vdd_mV: vdd,
      vdd_V: vdd / 1000.0
    }};
  }
  if (b.length === 9) {
    if (((b[0] >> 4) & 0x0F) !== 1) { return { errors: ["version de trama L10 no soportada"] }; }
    var ts = ((b[5] << 24) >>> 0) + (b[6] << 16) + (b[7] << 8) + b[8];
    return { data: {
      trama: "l10",
      temperatura: ((b[1] << 8) | b[2]) / 10.0,
      nivel: ((b[3] << 8) | b[4]) / 10.0,
      alarma_temp: ((b[0] >> 3) & 0x01) === 1,
      alarma_nivel: ((b[0] >> 2) & 0x01) === 1,
      ts_nodo: ts,
      ts_iso: ts ? new Date(ts * 1000).toISOString() : null
    }};
  }
  return { errors: ["longitud no reconocida: " + b.length + " B (se esperan 4 o 9)"] };
}

function encodeDownlink(input) {
  return { fPort: 10, bytes: [] };
}

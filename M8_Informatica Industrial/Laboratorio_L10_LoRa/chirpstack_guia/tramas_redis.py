r"""Exporta a CSV las tramas que ChirpStack v4 guarda en Redis (stream gw:{EUI}:stream:frame, el de «LoRaWAN frames»).

Cada entrada es un api.UplinkFrameLog (protobuf). Se decodifica a mano (sin el paquete chirpstack-api) con los
campos que interesan: hora, frecuencia, BW, SF, RSSI, SNR, canal, tipo de mensaje, DevAddr / DevEUI y PHYPayload.
Redis solo conserva las ultimas tramas (TTL corto): exportar al acabar cada sesion.

Uso (desde Laboratorio_L10_LoRa):  .venv\Scripts\python.exe chirpstack_guia\tramas_redis.py [salida.csv] [gateway_eui]
"""
import csv, datetime, struct, subprocess, sys

SALIDA = sys.argv[1] if len(sys.argv) > 1 else "tramas_chirpstack.csv"
GW = sys.argv[2] if len(sys.argv) > 2 else "40d63cfffe8411db"
MTYPE = {0: "JoinRequest", 1: "JoinAccept", 2: "UnconfirmedDataUp", 3: "UnconfirmedDataDown",
         4: "ConfirmedDataUp", 5: "ConfirmedDataDown", 6: "RejoinRequest", 7: "Proprietary"}


def varint(b, i):
    r = s = 0
    while True:
        c = b[i]; i += 1
        r |= (c & 0x7F) << s; s += 7
        if not c & 0x80:
            return r, i


def campos(b):
    """Devuelve {numero: [valores]} de un mensaje protobuf (varint -> int, len -> bytes, 32 bits -> bytes)."""
    out, i = {}, 0
    while i < len(b):
        k, i = varint(b, i)
        n, t = k >> 3, k & 7
        if t == 0:
            v, i = varint(b, i)
        elif t == 2:
            l, i = varint(b, i); v = b[i:i + l]; i += l
        elif t == 5:
            v = b[i:i + 4]; i += 4
        elif t == 1:
            v = b[i:i + 8]; i += 8
        else:
            raise ValueError(f"tipo de cable {t}")
        out.setdefault(n, []).append(v)
    return out


def con_signo(v):
    return v - (1 << 64) if v >= 1 << 63 else v


def leer_stream():
    # redis-cli no da binario limpio; se usa un script Lua que devuelve los valores en hexadecimal
    lua = ("local r = redis.call('XRANGE', KEYS[1], '-', '+'); local o = {}; "
           "for _, e in ipairs(r) do local f = e[2]; for j = 1, #f, 2 do "
           "local h = string.gsub(f[j + 1], '.', function(c) return string.format('%02x', string.byte(c)) end); "
           "table.insert(o, e[1] .. ' ' .. f[j] .. ' ' .. h) end end; return o")
    p = subprocess.run(["docker", "exec", "redis", "redis-cli", "--raw", "EVAL", lua, "1",
                        f"gw:{{{GW}}}:stream:frame"], capture_output=True, text=True)
    return [l.split(" ") for l in p.stdout.strip().splitlines() if l.strip()]


filas = []
for id_, tipo, hexa in leer_stream():
    m = campos(bytes.fromhex(hexa))
    phy = m.get(1, [b""])[0]
    tx = campos(m[2][0]) if 2 in m else {}
    freq = tx.get(1, [0])[0]
    lora = {}
    if 2 in tx:
        mod = campos(tx[2][0])
        lora = campos(mod[3][0]) if 3 in mod else {}   # Modulation: 3 = lora, 4 = fsk, 5 = lr_fhss
    bw = lora.get(1, [0])[0]
    sf = lora.get(2, [0])[0]
    for rx_b in m.get(3, [b""]):
        rx = campos(rx_b)
        rssi = con_signo(rx.get(6, [0])[0])
        snr = struct.unpack("<f", rx[7][0])[0] if 7 in rx else ""
        canal = rx.get(8, [0])[0]
        ms = int(id_.split("-")[0])
        filas.append({
            "hora_local": datetime.datetime.fromtimestamp(ms / 1000).strftime("%Y-%m-%d %H:%M:%S"),
            "sentido": tipo,
            "mtype": MTYPE.get(m.get(4, [0])[0], "?"),
            "dev_addr": m.get(5, [b""])[0].decode(),
            "dev_eui": m.get(6, [b""])[0].decode(),
            "freq_hz": freq, "bw_khz": bw // 1000 if bw > 1000 else bw, "sf": sf,
            "rssi_dbm": rssi, "snr_db": round(snr, 1) if snr != "" else "", "canal": canal,
            # FCnt (2 B little-endian tras MHDR + DevAddr + FCtrl) solo en tramas de datos
            "fcnt": int.from_bytes(phy[6:8], "little") if (phy[:1] and phy[0] >> 5 in (2, 4)) else "",
            "phy_bytes": len(phy), "phy_hex": phy.hex(),
        })

with open(SALIDA, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(filas[0].keys()) if filas else ["vacio"])
    w.writeheader(); w.writerows(filas)
print(f"{len(filas)} tramas -> {SALIDA}")
for r in filas:
    print(r["hora_local"], r["mtype"], r["dev_addr"] or r["dev_eui"], r["freq_hz"], f"SF{r['sf']}/{r['bw_khz']}",
          r["rssi_dbm"], r["snr_db"], r["phy_bytes"])

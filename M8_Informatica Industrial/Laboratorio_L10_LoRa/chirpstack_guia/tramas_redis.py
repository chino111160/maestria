r"""Exporta a CSV las tramas que ChirpStack v4 guarda en Redis (stream gw:{EUI}:stream:frame, el de «LoRaWAN frames»).

Cada entrada es un api.UplinkFrameLog (sentido "up") o un api.DownlinkFrameLog ("down", p. ej. JoinAccept). Se decodifica a mano (sin el paquete chirpstack-api) con los
campos que interesan: hora, frecuencia, BW, SF, RSSI, SNR, canal, tipo de mensaje, DevAddr / DevEUI y PHYPayload.
Redis solo conserva las ultimas tramas (TTL corto): exportar al acabar cada sesion.

Uso (desde Laboratorio_L10_LoRa):  .venv\Scripts\python.exe chirpstack_guia\tramas_redis.py [salida.csv] [gateway_eui]
                                   [--dispositivos DEVEUI ...]
Con --dispositivos lee las colas de cada dispositivo (device:{DevEUI}:stream:frame), que guardan mas historia
que la de la pasarela y solo traen tramas de ese nodo; sin la opcion, lee la cola de la pasarela.
"""
import csv, datetime, struct, subprocess, sys

args = sys.argv[1:]
DISP = args[args.index("--dispositivos") + 1:] if "--dispositivos" in args else []
args = args[:args.index("--dispositivos")] if "--dispositivos" in args else args
SALIDA = args[0] if len(args) > 0 else "tramas_chirpstack.csv"
GW = args[1] if len(args) > 1 else "40d63cfffe8411db"
CLAVES = [f"device:{{{e.lower()}}}:stream:frame" for e in DISP] or [f"gw:{{{GW}}}:stream:frame"]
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


def leer_stream(clave):
    # redis-cli no da binario limpio; se usa un script Lua que devuelve los valores en hexadecimal
    lua = ("local r = redis.call('XRANGE', KEYS[1], '-', '+'); local o = {}; "
           "for _, e in ipairs(r) do local f = e[2]; for j = 1, #f, 2 do "
           "local h = string.gsub(f[j + 1], '.', function(c) return string.format('%02x', string.byte(c)) end); "
           "table.insert(o, e[1] .. ' ' .. f[j] .. ' ' .. h) end end; return o")
    p = subprocess.run(["docker", "exec", "redis", "redis-cli", "--raw", "EVAL", lua, "1",
                        clave], capture_output=True, text=True)
    return [l.split(" ") for l in p.stdout.strip().splitlines() if l.strip()]


def modulacion(tx, campo):
    """BW y SF de la modulacion LoRa (Modulation: 3 = lora {1 bw, 2 sf}, 4 = fsk, 5 = lr_fhss)."""
    if campo not in tx:
        return 0, 0
    mod = campos(tx[campo][0])
    lora = campos(mod[3][0]) if 3 in mod else {}
    return lora.get(1, [0])[0], lora.get(2, [0])[0]


filas = []
for clave in CLAVES:
  for id_, tipo, hexa in leer_stream(clave):
    m = campos(bytes.fromhex(hexa))
    ms = int(id_.split("-")[0])
    if tipo == "down":
        # api.DownlinkFrameLog: 2 phy, 3 tx_info (gw.DownlinkTxInfo: 1 freq, 2 potencia, 3 modulacion),
        # 6 m_type, 7 dev_addr, 8 dev_eui. Sin RSSI/SNR (los mide el nodo, no la pasarela).
        phy, ftipo, fad, feui = m.get(2, [b""])[0], 6, 7, 8
        tx = campos(m[3][0]) if 3 in m else {}
        bw, sf = modulacion(tx, 3)
        recepciones = [{"potencia_dbm": tx.get(2, [""])[0]}]
    else:
        # api.UplinkFrameLog: 1 phy, 2 tx_info (gw.UplinkTxInfo: 1 freq, 2 modulacion), 3 rx_info (6 rssi,
        # 7 snr, 8 canal), 4 m_type, 5 dev_addr, 6 dev_eui
        phy, ftipo, fad, feui = m.get(1, [b""])[0], 4, 5, 6
        tx = campos(m[2][0]) if 2 in m else {}
        bw, sf = modulacion(tx, 2)
        recepciones = []
        for rx_b in m.get(3, [b""]):
            rx = campos(rx_b)
            recepciones.append({"rssi_dbm": con_signo(rx.get(6, [0])[0]),
                                "snr_db": round(struct.unpack("<f", rx[7][0])[0], 1) if 7 in rx else "",
                                "canal": rx.get(8, [0])[0]})
    for rx in recepciones:
        filas.append({
            "fuente": clave,
            "hora_local": datetime.datetime.fromtimestamp(ms / 1000).strftime("%Y-%m-%d %H:%M:%S"),
            "sentido": tipo,
            "mtype": MTYPE.get(m.get(ftipo, [0])[0], "?"),
            "dev_addr": m.get(fad, [b""])[0].decode(),
            "dev_eui": m.get(feui, [b""])[0].decode(),
            "freq_hz": tx.get(1, [0])[0], "bw_khz": bw // 1000 if bw > 1000 else bw, "sf": sf,
            "rssi_dbm": rx.get("rssi_dbm", ""), "snr_db": rx.get("snr_db", ""), "canal": rx.get("canal", ""),
            "potencia_dbm": rx.get("potencia_dbm", ""),
            # FCnt (2 B little-endian tras MHDR + DevAddr + FCtrl) solo en tramas de datos (MType 2-5)
            "fcnt": int.from_bytes(phy[6:8], "little") if (phy[:1] and 2 <= phy[0] >> 5 <= 5) else "",
            "phy_bytes": len(phy), "phy_hex": phy.hex(),
        })

filas.sort(key=lambda r: (r["hora_local"], r["sentido"] == "down"))
with open(SALIDA, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(filas[0].keys()) if filas else ["vacio"])
    w.writeheader(); w.writerows(filas)
print(f"{len(filas)} tramas -> {SALIDA}")
for r in filas:
    print(r["hora_local"], r["mtype"], r["dev_addr"] or r["dev_eui"], r["freq_hz"], f"SF{r['sf']}/{r['bw_khz']}",
          r["rssi_dbm"], r["snr_db"], r["phy_bytes"])

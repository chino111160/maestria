"""Registrador del puerto serie para el firmware del docente (NodoHeltecL10.ino), L10 en el laboratorio.

Hace tres cosas a la vez:
  1. Muestra en pantalla todo lo que imprime el nodo (como el monitor serie, 115200 baudios).
  2. Guarda TODO en un .log con la hora del PC, y las lineas `TX,...` en un .csv con dos columnas extra:
     la hora del PC y el punto de medida que tu marques. Asi el PDR se calcula con lo ENVIADO (FCnt del nodo)
     frente a lo RECIBIDO (FCnt en ChirpStack), sin depender de los huecos.
  3. Te deja escribir los comandos del firmware: ?, dr <0-3>, adr, periodo <s>, modo per|exc, sb <1-8>.

Comandos locales (empiezan con #, NO se mandan a la placa):
  #punto P1 junto a la pasarela 3 m    -> marca el punto en las lineas siguientes del .csv
  #nota texto libre                     -> escribe una nota en el .log (distancia, altura, quien estaba cerca...)
  #salir                                -> cierra (tambien Ctrl+C)

Uso:
  ..\\.venv\\Scripts\\python.exe registro_serie.py --com COM5
  ..\\.venv\\Scripts\\python.exe registro_serie.py --listar      (muestra los puertos disponibles)

Detecta las lineas de union del firmware y imprime el tiempo JoinRequest -> JoinAccept (Parte II).
Ojo: el .log puede contener los ultimos 4 digitos de la AppKey (el firmware los imprime asi); nunca la clave entera.
SIN PROBAR en una placa (2026-11-25): si al abrir el puerto la placa se reinicia, vuelve a DR3 con ADR encendido.
"""
import argparse, os, re, sys, threading, time

try:
    import serial
    from serial.tools import list_ports
except ImportError:
    sys.exit("Falta pyserial: ..\\.venv\\Scripts\\python.exe -m pip install pyserial")

CAB_TX = ["pc_hora", "punto", "n", "millis", "motivo", "fcnt", "dr", "sf", "freq_hz", "toa_ms",
          "temp_C", "niv_pct", "almT", "almN", "ts", "hex", "downlink"]
RE_JOIN_REQ = re.compile(r"^\[(\d+) ms\] Join OTAA")
RE_JOIN_OK = re.compile(r"^\[(\d+) ms\] JoinAccept OK")


def ahora():
    return time.strftime("%Y-%m-%d %H:%M:%S")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--com", help="puerto, p. ej. COM5")
    ap.add_argument("--baud", type=int, default=115200)
    ap.add_argument("--salida", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultados", "serie"))
    ap.add_argument("--etiqueta", default="nodo", help="se pone en el nombre de los archivos (p. ej. nodoA)")
    ap.add_argument("--listar", action="store_true", help="lista los puertos serie y sale")
    a = ap.parse_args()

    if a.listar or not a.com:
        for p in list_ports.comports():
            print("%-8s %s" % (p.device, p.description))
        if not a.com:
            print("\nIndica el puerto con --com")
        return

    os.makedirs(a.salida, exist_ok=True)
    base = os.path.join(a.salida, "%s_%s" % (a.etiqueta, time.strftime("%Y%m%d_%H%M%S")))
    f_log = open(base + ".log", "a", encoding="utf-8", buffering=1)
    nuevo_csv = not os.path.exists(base + ".csv")
    f_csv = open(base + ".csv", "a", encoding="utf-8", buffering=1, newline="")
    if nuevo_csv:
        f_csv.write(",".join(CAB_TX) + "\n")

    # Abrir sin mover DTR/RTS: en la Heltec V3 esas lineas van al circuito de reinicio automatico.
    ser = serial.serial_for_url(a.com, do_not_open=True)   # admite tambien loop:// para probar sin placa
    ser.baudrate, ser.timeout = a.baud, 0.5
    ser.dtr = False
    ser.rts = False
    ser.open()

    estado = {"punto": "", "seguir": True, "t_req": None}
    print("Registrando %s en %s.log / .csv  (#punto ..., #nota ..., #salir)" % (a.com, base))
    f_log.write("%s # inicio, puerto %s\n" % (ahora(), a.com))

    def leer():
        buf = b""
        while estado["seguir"]:
            try:
                buf += ser.read(256)
            except serial.SerialException as e:
                print("\n!!! Puerto perdido: %s (¿se desconecto el USB?)" % e)
                estado["seguir"] = False
                break
            while b"\n" in buf:
                crudo, buf = buf.split(b"\n", 1)
                ln = crudo.decode("utf-8", errors="replace").rstrip("\r")
                print(ln)
                f_log.write("%s | %s\n" % (ahora(), ln))
                m = RE_JOIN_REQ.match(ln)
                if m and estado["t_req"] is None:
                    estado["t_req"] = int(m.group(1))
                m = RE_JOIN_OK.match(ln)
                if m and estado["t_req"] is not None:
                    dt = (int(m.group(1)) - estado["t_req"]) / 1000.0
                    msg = "union: %.1f s desde el primer JoinRequest (incluye reintentos)" % dt
                    print(">>> " + msg)
                    f_log.write("%s # %s\n" % (ahora(), msg))
                    estado["t_req"] = None
                if ln.startswith("TX,"):
                    campos = ln[3:].split(",")
                    if len(campos) >= 14:
                        hexa = campos[13].split()[0] if campos[13].split() else ""
                        dl = "si" if "downlink" in campos[13] else ""
                        fila = [ahora(), estado["punto"]] + campos[:13] + [hexa, dl]
                        f_csv.write(",".join('"%s"' % c if "," in c else c for c in fila) + "\n")

    th = threading.Thread(target=leer, daemon=True)
    th.start()
    try:
        while estado["seguir"]:
            ln = sys.stdin.readline()
            if not ln:
                break
            ln = ln.strip()
            if not ln:
                continue
            if ln.startswith("#punto"):
                estado["punto"] = ln[6:].strip()
                f_log.write("%s # punto = %s\n" % (ahora(), estado["punto"]))
                print(">>> punto: %s" % estado["punto"])
            elif ln.startswith("#nota"):
                f_log.write("%s # nota: %s\n" % (ahora(), ln[5:].strip()))
                print(">>> nota guardada")
            elif ln.startswith("#salir"):
                break
            elif ln.startswith("#"):
                print(">>> comando local desconocido (usa #punto, #nota o #salir)")
            else:
                ser.write((ln + "\n").encode())
                f_log.write("%s > %s\n" % (ahora(), ln))
    except KeyboardInterrupt:
        pass
    estado["seguir"] = False
    time.sleep(0.6)
    ser.close()
    f_log.write("%s # fin\n" % ahora())
    f_log.close(); f_csv.close()
    print("Guardado en %s.log y %s.csv" % (base, base))


if __name__ == "__main__":
    main()

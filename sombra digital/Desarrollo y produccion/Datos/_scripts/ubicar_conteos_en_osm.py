"""Ubica cada conteo de 2023 en la red SUMO generada desde OSM.

1. Por nombres: cruza los dos nombres de calle del conteo con los de las aristas de la red.
2. A mano: los que no salen por nombre se toman de ubicacion_manual_conteos.csv (en esta carpeta,
   versionado), con coordenadas, referencia OSM, confianza y criterio; se asignan al cruce SUMO
   más cercano (prefiriendo uno semaforizado a menos de 60 m).

Entrada: ../conteos_movilidad_2023_procesado/resumen_por_conteo.csv, ../osm/cuenca_urbana.net.xml,
         ../osm/cuenca_urbana_vias.osm (coordenadas de los nodos) y ubicacion_manual_conteos.csv
Salida:  ../conteos_movilidad_2023_procesado/ubicacion_en_osm.csv
         (n_conteo, interseccion, estado_osm, nodos_sumo separados por espacio, tipos, lat, lon,
          metodo, confianza, distancia_m)
Uso: python ubicar_conteos_en_osm.py [red.net.xml]   (solo biblioteca estándar)
"""
import collections
import csv
import math
import os
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
PROC = os.path.join(HERE, "..", "conteos_movilidad_2023_procesado")
NET = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "osm", "cuenca_urbana.net.xml")
OSM = os.path.join(HERE, "..", "osm", "cuenca_urbana_vias.osm")
MANUAL = os.path.join(HERE, "ubicacion_manual_conteos.csv")
RADIO_M, RADIO_TLS_M = 120, 60
STOP = r"\b(avenida|av|calle|pasaje|psje|del|de|la|las|los|el|general|gral|coronel|cnel|dr|doctor|y)\b"


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    s = re.sub(STOP, " ", s)
    return re.sub(r"\s+", " ", s).strip()


def match(tok, names):
    words = [w for w in tok.split() if len(w) > 2]
    return any(all(w in n for w in words[:2]) for n in names) if words else False


def dist_m(a, b):
    return math.hypot((a[0] - b[0]) * 110574, (a[1] - b[1]) * 111320 * math.cos(math.radians(a[0])))


def osm_coords(path):
    pos = {}
    for _, el in ET.iterparse(path, events=("end",)):
        if el.tag == "node":
            pos[el.get("id")] = (float(el.get("lat")), float(el.get("lon")))
        el.clear()
    return pos


def junction_coords(jtype, pos):
    """Coordenadas (lat, lon) de cada cruce SUMO: media de los nodos OSM que lo forman."""
    out = {}
    for jid, t in jtype.items():
        if t in ("internal", "dead_end"):
            continue
        pts = [pos[i] for i in re.findall(r"\d+", jid) if i in pos]
        if pts:
            out[jid] = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
    return out


def main():
    root = ET.parse(NET).getroot()
    jtype = {j.get("id"): j.get("type") for j in root.iter("junction")}
    jpos = junction_coords(jtype, osm_coords(OSM))
    manual = {r["n_conteo"]: r for r in csv.DictReader(open(MANUAL, encoding="utf-8"))}
    names_at = collections.defaultdict(set)
    for e in root.iter("edge"):
        if e.get("function") == "internal":
            continue
        n = norm(e.get("name"))
        if n:
            for j in (e.get("from"), e.get("to")):
                names_at[j].add(n)
    out, stats = [], collections.Counter()
    for row in csv.DictReader(open(os.path.join(PROC, "resumen_por_conteo.csv"), encoding="utf-8")):
        raw = row["interseccion"]
        parts = [norm(p) for p in re.split(r"\s+y\s+|\s+-\s+", raw, flags=re.I) if norm(p)]
        hits = []
        if len(parts) >= 2:
            a, b = parts[0], parts[1]
            hits = [j for j, ns in names_at.items() if match(a, ns) and match(b, ns)]
        lat = lon = dist = ""
        metodo, conf = ("nombres", "exacta") if hits else ("", "")
        m = manual.get(row["n_conteo"].lstrip("0") or "0") or manual.get(row["n_conteo"])
        if not hits and m:
            metodo, conf = "manual", m["confianza"]
            if m["lat"]:
                p = (float(m["lat"]), float(m["lon"]))
                lat, lon = m["lat"], m["lon"]
                near = sorted((dist_m(p, q), j) for j, q in jpos.items())[:20]
                tls = [(d, j) for d, j in near if d <= RADIO_TLS_M and jtype[j] == "traffic_light"]
                best = tls[0] if tls else (near[0] if near and near[0][0] <= RADIO_M else None)
                if best:
                    hits, dist = [best[1]], f"{best[0]:.0f}"
        elif hits:
            q = jpos.get(hits[0])
            if q:
                lat, lon = f"{q[0]:.6f}", f"{q[1]:.6f}"
        if not hits:
            k = "fuera de la red OSM" if lat else "sin ubicar"
        elif any(jtype.get(j) == "traffic_light" for j in hits):
            k = "semaforizado"
        else:
            k = "sin semaforo en OSM"
        stats[k] += 1
        out.append({"n_conteo": row["n_conteo"], "interseccion": raw, "estado_osm": k,
                    "nodos_sumo": " ".join(hits[:3]), "tipos": " ".join(sorted({jtype.get(j) for j in hits})),
                    "lat": lat, "lon": lon, "metodo": metodo, "confianza": conf, "distancia_m": dist})
    with open(os.path.join(PROC, "ubicacion_en_osm.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(dict(stats))


if __name__ == "__main__":
    main()

"""Ubica cada conteo de 2023 en la red SUMO generada desde OSM cruzando los dos nombres de calle.

Entrada: ../conteos_movilidad_2023_procesado/resumen_por_conteo.csv y ../osm/cuenca_urbana.net.xml
Salida:  ../conteos_movilidad_2023_procesado/ubicacion_en_osm.csv
         (n_conteo, interseccion, estado_osm, nodos_sumo separados por espacio, tipos)
Uso: python ubicar_conteos_en_osm.py [red.net.xml]   (solo biblioteca estándar)
"""
import collections
import csv
import os
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
PROC = os.path.join(HERE, "..", "conteos_movilidad_2023_procesado")
NET = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "osm", "cuenca_urbana.net.xml")
STOP = r"\b(avenida|av|calle|pasaje|psje|del|de|la|las|los|el|general|gral|coronel|cnel|dr|doctor|y)\b"


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    s = re.sub(STOP, " ", s)
    return re.sub(r"\s+", " ", s).strip()


def match(tok, names):
    words = [w for w in tok.split() if len(w) > 2]
    return any(all(w in n for w in words[:2]) for n in names) if words else False


def main():
    root = ET.parse(NET).getroot()
    jtype = {j.get("id"): j.get("type") for j in root.iter("junction")}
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
        if not hits:
            k = "sin ubicar"
        elif any(jtype.get(j) == "traffic_light" for j in hits):
            k = "semaforizado"
        else:
            k = "sin semaforo en OSM"
        stats[k] += 1
        out.append({"n_conteo": row["n_conteo"], "interseccion": raw, "estado_osm": k,
                    "nodos_sumo": " ".join(hits[:3]), "tipos": " ".join(sorted({jtype.get(j) for j in hits}))})
    with open(os.path.join(PROC, "ubicacion_en_osm.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(dict(stats))


if __name__ == "__main__":
    main()

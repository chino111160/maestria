"""Lista las intersecciones con conteo ubicadas en la red OSM y sus 3 vecinas con conteo más cercanas.

Sirve para encontrar corredores o subredes con conteos (wiki/tesis/zona-de-estudio.md).
Requiere sumolib (pip install sumolib o el de la instalación de SUMO).
Uso: python candidatas_zona_estudio.py [red.net.xml]
"""
import csv
import math
import os
import sys

import sumolib

HERE = os.path.dirname(os.path.abspath(__file__))
PROC = os.path.join(HERE, "..", "conteos_movilidad_2023_procesado")
NET = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "osm", "cuenca_urbana.net.xml")


def main():
    net = sumolib.net.readNet(NET, withInternal=False)
    res = {r["n_conteo"]: r for r in csv.DictReader(open(os.path.join(PROC, "resumen_por_conteo.csv"), encoding="utf-8"))}
    rows = []
    for u in csv.DictReader(open(os.path.join(PROC, "ubicacion_en_osm.csv"), encoding="utf-8")):
        node = None
        for nid in u["nodos_sumo"].split():  # el primer nodo de la lista que exista en la red
            if net.hasNode(nid):
                node = net.getNode(nid)
                break
        if node is None:
            continue
        r = res.get(u["n_conteo"], {})
        rows.append(dict(n=u["n_conteo"], inter=u["interseccion"][:45], est=u["estado_osm"], xy=node.getCoord(),
                         fecha=r.get("fecha", ""), acc=r.get("accesos", ""), tot=int(r.get("total") or 0),
                         pico=r.get("vol_hora_pico", ""), alerta=r.get("alertas", "")))
    sem = sum(r["est"] == "semaforizado" for r in rows)
    print(f"{len(rows)} conteos con coordenadas en la red, {sem} en cruces semaforizados\n")
    for r in sorted(rows, key=lambda r: -r["tot"]):
        near = sorted((math.dist(r["xy"], o["xy"]), o["n"]) for o in rows if o is not r)[:3]
        print(f'{r["n"]:>4} {r["inter"]:45} {r["est"][:12]:12} {r["fecha"]} acc={r["acc"]:5} tot={r["tot"]:>6} '
              f'pico={r["pico"]:>5} {"ALERTA" if r["alerta"] else "":6} vecinas=' + ", ".join(f"{b}@{a:.0f}m" for a, b in near))


if __name__ == "__main__":
    main()

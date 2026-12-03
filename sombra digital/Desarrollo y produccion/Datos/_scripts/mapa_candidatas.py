"""Mapa de las intersecciones con conteo vehicular 2023 sobre la red vial de OpenStreetMap.

Entrada: ../osm/cuenca_urbana_vias.osm, ../conteos_movilidad_2023_procesado/ubicacion_en_osm.csv
         y resumen_por_conteo.csv
Salida:  la carpeta dada como argumento (por defecto sombra digital/Desarrollo y produccion/Reunion_DGM_EMOV/): mapa_intersecciones_candidatas.png (300 ppp)
         y .pdf
Codificación: color = semáforo según OSM; relleno = ubicación confirmada (hueco = por confirmar);
área = vehículos de 6 a 20 h; estrella = intersección propuesta en el oficio N.º 2311.
Uso: python mapa_candidatas.py [carpeta_salida]   (requiere matplotlib)
"""
import csv
import math
import os
import sys
import xml.etree.ElementTree as ET

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OSM = os.path.join(HERE, "..", "osm", "cuenca_urbana_vias.osm")
PROC = os.path.join(HERE, "..", "conteos_movilidad_2023_procesado")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "..", "Reunion_DGM_EMOV")

# Paleta validada (validate_palette.js, modo claro): azul = con semáforo, naranja = sin semáforo.
C_SEM, C_NOSEM = "#257de0", "#f47230"
TEXT, TEXT2, ROAD, ROAD_MINOR, SURF = "#191919", "#666666", "#b4b4b4", "#e3e3e3", "#ffffff"
OFICIO = {"Américas y\nOrdóñez Lasso": "4717352572", "Huayna Cápac y\nGran Colombia": "4183242491"}
# Posición de cada rótulo del oficio: (dx, dy en puntos, ha, va, con línea guía)
OFICIO_TXT = {"Américas y\nOrdóñez Lasso": (3, 9, "left", "bottom", False),
              "Huayna Cápac y\nGran Colombia": (30, -40, "left", "top", True)}
# Rótulo de cada grupo: ((dx, dy) en puntos, ha, va); se ancla al punto extremo del lado del rótulo
GRUPO_TXT = {"Edwin Sacoto": ((-16, 0), "right", "center"),
             "España–Benalcázar": ((22, -2), "left", "center"),
             "Puente Fabián Alarcón": ((-22, 0), "right", "center")}
GRUPOS = {  # etiqueta: conteos que la forman (ver wiki/tesis/zona-de-estudio.md)
    "Corredor Miguel Vélez": ["80", "81", "82", "86", "87", "76"],
    "Edwin Sacoto": ["100", "106"],
    "España–Benalcázar": ["70", "71", "72"],
    "Puente Fabián Alarcón": ["69"],
}
MAJOR = {"trunk", "primary", "secondary", "tertiary", "trunk_link", "primary_link", "secondary_link"}
MINOR = {"residential", "unclassified", "living_street", "tertiary_link"}


def leer_osm():
    pos, vias, oficio = {}, [], {}
    for _, el in ET.iterparse(OSM, events=("end",)):
        if el.tag == "node":
            pos[el.get("id")] = (float(el.get("lon")), float(el.get("lat")))
        elif el.tag == "way":
            hw = next((t.get("v") for t in el.findall("tag") if t.get("k") == "highway"), None)
            if hw in MAJOR or hw in MINOR:
                vias.append((hw in MAJOR, [n.get("ref") for n in el.findall("nd")]))
            el.clear()
    for k, nid in OFICIO.items():
        if nid in pos:
            oficio[k] = pos[nid]
    return pos, vias, oficio


def leer_conteos():
    res = {r["n_conteo"]: r for r in csv.DictReader(open(os.path.join(PROC, "resumen_por_conteo.csv"), encoding="utf-8"))}
    pts = []
    for u in csv.DictReader(open(os.path.join(PROC, "ubicacion_en_osm.csv"), encoding="utf-8")):
        if not u.get("lat"):
            continue
        pts.append(dict(n=u["n_conteo"].lstrip("0") or "0", lon=float(u["lon"]), lat=float(u["lat"]),
                        sem=u["estado_osm"] == "semaforizado", conf=u["confianza"] == "exacta",
                        tot=int(res.get(u["n_conteo"], {}).get("total") or 0)))
    return pts


def area(tot):  # área del marcador proporcional al volumen (pt²)
    return 18 + tot / 85


def dibujar(ax, pos, vias, pts, oficio, bbox, etiquetas, fs):
    x0, x1, y0, y1 = bbox
    for major, nds in vias:
        xy = [pos[n] for n in nds if n in pos]
        if not xy or not any(x0 <= x <= x1 and y0 <= y <= y1 for x, y in xy):
            continue
        xs, ys = zip(*xy)
        ax.plot(xs, ys, color=ROAD if major else ROAD_MINOR, lw=0.9 if major else 0.35, zorder=1,
                solid_capstyle="round")
    for p in sorted(pts, key=lambda p: -p["tot"]):  # los grandes debajo
        c = C_SEM if p["sem"] else C_NOSEM
        ax.scatter(p["lon"], p["lat"], s=area(p["tot"]), facecolor=c if p["conf"] else SURF, edgecolor=c if not p["conf"] else SURF,
                   linewidth=1.6 if not p["conf"] else 0.9, zorder=3)
        if etiquetas(p) and x0 <= p["lon"] <= x1 and y0 <= p["lat"] <= y1:
            dx, dy = OFFS.get(p["n"], (4, 3))
            ax.annotate(p["n"], (p["lon"], p["lat"]), xytext=(dx, dy), textcoords="offset points", fontsize=fs,
                        color=TEXT, zorder=5, ha="left" if dx >= 0 else "right", va="bottom" if dy >= 0 else "top")
    for k, (x, y) in oficio.items():
        if x0 <= x <= x1 and y0 <= y <= y1:
            ax.scatter(x, y, marker="*", s=150, facecolor=SURF, edgecolor=TEXT, linewidth=1.1, zorder=4)
            dx, dy, ha, va, guia = OFICIO_TXT[k]
            ax.annotate(k, (x, y), xytext=(dx, dy), textcoords="offset points", fontsize=fs - 0.5, color=TEXT2,
                        style="italic", ha=ha, va=va, zorder=5,
                        arrowprops=dict(arrowstyle="-", color=TEXT2, lw=0.6, shrinkB=5) if guia else None)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_aspect(1 / math.cos(math.radians((y0 + y1) / 2)))
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_color(ROAD)


# Desplazamientos de etiqueta (puntos) para pares muy cercanos.
OFFS = {"111": (-4, 3), "112": (4, -3), "109": (4, -3), "110": (-4, 3), "68": (-4, -3), "102": (4, 3),
        "72": (4, -4), "71": (-4, 4), "70": (4, 3), "97": (-4, 3), "107": (4, -3), "62": (-4, -3), "66": (-4, 3),
        "80": (-4, -3), "81": (4, -3), "82": (4, 3), "86": (-4, 3), "87": (4, 3), "76": (-4, -3), "74": (4, -4),
        "89": (4, 3), "100": (-4, 3), "106": (4, -3)}


def main():
    os.makedirs(OUT, exist_ok=True)
    pos, vias, oficio = leer_osm()
    pts = leer_conteos()
    lons = [p["lon"] for p in pts] + [x for x, _ in oficio.values()]
    lats = [p["lat"] for p in pts] + [y for _, y in oficio.values()]
    m = 0.008
    full = (min(lons) - m, max(lons) + m, min(lats) - m, max(lats) + m)
    mv = [p for p in pts if p["n"] in GRUPOS["Corredor Miguel Vélez"]]
    mi = 0.0022
    ins = (min(p["lon"] for p in mv) - mi, max(p["lon"] for p in mv) + mi,
           min(p["lat"] for p in mv) - mi, max(p["lat"] for p in mv) + mi)

    plt.rcParams.update({"font.family": "DejaVu Sans"})
    fig = plt.figure(figsize=(16.5, 9.8), facecolor=SURF)
    ax = fig.add_axes([0.02, 0.07, 0.70, 0.80])
    ax.set_anchor("N")
    dibujar(ax, pos, vias, pts, oficio, full,
            lambda p: not (ins[0] <= p["lon"] <= ins[1] and ins[2] <= p["lat"] <= ins[3]), 7.5)
    ax.add_patch(Rectangle((ins[0], ins[2]), ins[1] - ins[0], ins[3] - ins[2], fill=False, edgecolor=TEXT2,
                           lw=0.9, ls="--", zorder=6))
    for nombre, ids in GRUPOS.items():
        g = [p for p in pts if p["n"] in ids]
        if not g or nombre not in GRUPO_TXT:
            continue
        (dx, dy), ha, va = GRUPO_TXT[nombre]
        gx = (max if dx > 0 else min)(p["lon"] for p in g)
        gy = sum(p["lat"] for p in g) / len(g)
        ax.annotate(nombre, (gx, gy), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va, fontsize=9.5,
                    fontweight="bold", color=TEXT, zorder=6)
    ax.annotate("Corredor\nMiguel Vélez", ((ins[0] + ins[1]) / 2, ins[3]), xytext=(0, 4), textcoords="offset points",
                ha="center", va="bottom", fontsize=9.5, fontweight="bold", color=TEXT, zorder=6)

    axi = fig.add_axes([0.745, 0.42, 0.24, 0.45])
    axi.set_anchor("NW")
    dibujar(axi, pos, vias, pts, oficio, ins, lambda p: True, 9)
    axi.set_title("Ampliación: corredor Av. Miguel Vélez\n(Centro Histórico)", fontsize=9.5, color=TEXT, loc="left")

    fig.text(0.02, 0.952, "Intersecciones con conteo vehicular 2023 sobre la red vial de Cuenca", fontsize=17,
             fontweight="bold", color=TEXT)
    n_sem = sum(p["sem"] for p in pts)
    fig.text(0.02, 0.915, f"{len(pts)} de 44 conteos ubicados ({n_sem} en cruces con semáforo según OpenStreetMap). "
             "El número junto a cada punto es el del conteo (ver Anexo A). Propuesta de partida, no selección.",
             fontsize=10.5, color=TEXT2)

    sz = [5000, 20000, 50000]
    h = [Line2D([], [], ls="", marker="o", ms=9, mfc=C_SEM, mec=SURF, label="Con semáforo (según OSM)"),
         Line2D([], [], ls="", marker="o", ms=9, mfc=C_NOSEM, mec=SURF, label="Sin semáforo en OSM"),
         Line2D([], [], ls="", marker="o", ms=9, mfc=SURF, mec=TEXT2, mew=1.6, label="Ubicación por confirmar (hueco)"),
         Line2D([], [], ls="", marker="*", ms=13, mfc=SURF, mec=TEXT, label="Intersección propuesta en el oficio N.º 2311")]
    h += [Line2D([], [], ls="", marker="o", ms=math.sqrt(area(v)), mfc="#9c9c9c", mec=SURF,
                 label=f"{v:,} vehículos (6 a 20 h)".replace(",", " ")) for v in sz]
    fig.legend(handles=h, loc="upper left", bbox_to_anchor=(0.745, 0.37), frameon=False, fontsize=9.5,
               labelcolor=TEXT, handletextpad=0.8, labelspacing=1.1, borderaxespad=0)
    fig.text(0.02, 0.025, "Fuentes: «Conteos de Movilidad 2023», GAD Municipal de Cuenca / EMOV-EP (Cuenca en Datos, "
             "licencia CC No Comercial); red vial © colaboradores de OpenStreetMap (ODbL), extracto del 3-dic-2026. Sin ubicar: "
             "83 (Av. Américas y Los Laderos) y 105 (Miguel Uzhca y vía al Guabo).", fontsize=8, color=TEXT2)
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(OUT, f"mapa_intersecciones_candidatas.{ext}"), dpi=300, facecolor=SURF)
    print("ok:", OUT)


if __name__ == "__main__":
    main()

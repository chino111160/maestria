"""Convierte los 45 .ods de «Conteos de Movilidad 2023» (Cuenca en Datos) a una tabla larga.

Salida (en ../conteos_movilidad_2023_procesado/):
  conteos_2023_largo.csv   archivo, n_conteo, interseccion, fecha, hoja, inicio, fin,
                           acceso, movimiento, codigo, clase, vehiculos
  resumen_por_conteo.csv   una fila por archivo: fecha, horario cubierto, accesos,
                           movimientos, totales por clase, hora pico y su volumen
  problemas.txt            lo que no se pudo leer

Uso: python conteos_2023_a_tabla.py   (requiere solo la biblioteca estándar + ods_reader.py)
No guarda el nombre del aforador (dato personal).
"""
import csv
import glob
import os
import re
import sys
from datetime import date, datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ods_reader import read_ods  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "conteos_movilidad_2023")
OUT = os.path.join(HERE, "..", "conteos_movilidad_2023_procesado")
CODE = re.compile(r"^([A-G])(\d)?(?:\s+(IZQ|RECT|DER)\w*)?$", re.I)
GIRO = {"IZQ": "izquierda", "RECT": "recto", "DER": "derecha"}
CLASSES = {"LIVIANOS": "livianos", "LIVIANO": "livianos", "BUSES": "buses", "CAMIONES": "camiones"}


def parse_time(v):
    """Devuelve minutos desde medianoche o None."""
    if v is None:
        return None
    s = str(v).strip()
    m = re.fullmatch(r"PT(\d+)H(\d+)M(\d+(?:\.\d+)?)S", s)
    if m:
        return int(m[1]) * 60 + int(m[2])
    m = re.fullmatch(r"(\d{1,2}):(\d{2})(?::\d{2})?", s)
    if m:
        return int(m[1]) * 60 + int(m[2])
    m = re.fullmatch(r"\d{4}-\d{2}-\d{2}T(\d{2}):(\d{2}):\d{2}(?:\.\d+)?", s)
    if m:
        return int(m[1]) * 60 + int(m[2])
    try:
        f = float(s)
    except ValueError:
        return None
    if 0 <= f < 1.0001:  # fraccion de dia
        return round(f * 1440)
    return None


def date_from_name(fname):
    m = re.search(r"(\d{1,2})-(\d{1,2})-(20\d{2})", fname)
    return date(int(m[3]), int(m[2]), int(m[1])) if m else None


def parse_date(v, fname):
    if v:
        s = str(v)
        m = re.match(r"(\d{4})-(\d{2})-(\d{2})", s)
        if m:
            return date(int(m[1]), int(m[2]), int(m[3]))
        m = re.search(r"(\d{1,2})/(\d{1,2})/(\d{2,4})", s)
        if m:
            y = int(m[3]) + (2000 if len(m[3]) == 2 else 0)
            return date(y, int(m[2]), int(m[1]))
    m = re.search(r"(\d{1,2})-(\d{1,2})-(20\d{2})", fname)  # respaldo: fecha en el nombre
    if m:
        return date(int(m[3]), int(m[2]), int(m[1]))
    return None


def num(v):
    if v is None or str(v).strip() == "":
        return 0.0
    try:
        return float(v)
    except ValueError:
        return None


def label_value(rows, label):
    for r in rows[:12]:
        for i, c in enumerate(r):
            if isinstance(c, str) and c.strip().upper().startswith(label):
                rest = [x for x in r[i + 1:] if x not in (None, "")]
                return rest[0] if rest else None
    return None


def parse_sheet(rows):
    """Devuelve lista de (inicio, fin, codigo, clase, valor) y lista de problemas."""
    recs, issues = [], []
    i = 0
    while i < len(rows) - 1:
        r = rows[i]
        codes = [(j, c.strip()) for j, c in enumerate(r) if isinstance(c, str) and CODE.match(c.strip())]
        nxt = rows[i + 1]
        cls = [(j, CLASSES.get(c.strip().upper())) for j, c in enumerate(nxt) if isinstance(c, str) and c.strip().upper() in CLASSES]
        if len(codes) >= 2 and len(cls) >= 2:
            colmap = {}
            for j, k in cls:
                owner = [c for jj, c in codes if jj <= j]
                if owner:
                    colmap[j] = (owner[-1], k)
            k = i + 2
            while k < len(rows):
                row = rows[k]
                t0 = parse_time(row[0] if row else None)
                t1 = parse_time(row[1] if len(row) > 1 else None)
                if t0 is None or t1 is None:
                    if row and any(row):
                        break
                    k += 1
                    continue
                for j, (code, klass) in colmap.items():
                    v = num(row[j] if j < len(row) else None)
                    if v is None:
                        issues.append(f"valor no numerico fila {k} col {j}: {row[j]!r}")
                        continue
                    recs.append((t0, t1, code, klass, v))
                k += 1
            i = k
        else:
            i += 1
    return recs, issues


def hhmm(m):
    return f"{m // 60:02d}:{m % 60:02d}"


def main():
    os.makedirs(OUT, exist_ok=True)
    long_rows, summary, problems = [], [], []
    for fn in sorted(glob.glob(os.path.join(SRC, "*.ods"))):
        base = os.path.basename(fn)
        n = re.match(r"(\d+)", base)
        sheets = read_ods(fn)
        veh = [k for k in sheets if "VEHICULAR" in k.upper() and not k.startswith("'file")]
        if not veh:
            problems.append(f"{base}: sin hoja vehicular ({list(sheets)})")
            continue
        file_recs = []
        for sh in veh:
            rows = sheets[sh]
            inter = label_value(rows, "DIRECCI")
            fecha = parse_date(label_value(rows, "FECHA"), base)
            recs, iss = parse_sheet(rows)
            problems += [f"{base} [{sh}]: {x}" for x in iss[:5]]
            if not recs:
                problems.append(f"{base} [{sh}]: no se encontraron datos")
            for t0, t1, code, klass, v in recs:
                m = CODE.match(code)
                long_rows.append({
                    "archivo": base, "n_conteo": n[1] if n else "", "interseccion": (inter or "").strip(),
                    "fecha": fecha.isoformat() if fecha else "", "hoja": sh,
                    "inicio": hhmm(t0), "fin": hhmm(t1), "acceso": m[1].upper(), "movimiento": m[2] or "",
                    "giro_rotulado": GIRO.get((m[3] or "").upper()[:4].rstrip("E") if m[3] else "", ""),
                    "codigo": f"{m[1].upper()}{m[2] or ''}", "clase": klass, "vehiculos": v,
                })
                file_recs.append((t0, code, klass, v, inter, fecha))
        if not file_recs:
            continue
        by_t = {}
        for t0, code, klass, v, *_ in file_recs:
            by_t[t0] = by_t.get(t0, 0) + v
        ts = sorted(by_t)
        best = max(((sum(by_t.get(t + 15 * q, 0) for q in range(4)), t) for t in ts), default=(0, None))
        tot = {k: sum(v for _, _, kk, v, *_ in file_recs if kk == k) for k in ("livianos", "buses", "camiones")}
        inter, fecha = file_recs[0][4], file_recs[0][5]
        fn_date = date_from_name(base)
        alertas = []
        if fecha and fn_date and fecha != fn_date:
            alertas.append(f"fecha de la hoja {fecha} distinta de la del nombre {fn_date}")
        if fecha and fecha.year != 2023:
            alertas.append(f"año {fecha.year}")
        if ts[0] != 360:
            alertas.append(f"empieza a las {hhmm(ts[0])}")
        if sum(by_t.values()) == 0:
            alertas.append("todo en cero")
        summary.append({
            "archivo": base, "n_conteo": n[1] if n else "", "interseccion": (inter or "").strip(),
            "fecha": fecha.isoformat() if fecha else "", "fecha_nombre_archivo": fn_date.isoformat() if fn_date else "",
            "dia_semana": fecha.strftime("%A") if fecha else "", "alertas": "; ".join(alertas),
            "desde": hhmm(ts[0]), "hasta": hhmm(ts[-1] + 15), "intervalos_15min": len(ts),
            "accesos": "".join(sorted({c[0] for _, c, *_ in file_recs})),
            "movimientos": len({c for _, c, *_ in file_recs}),
            "livianos": int(tot["livianos"]), "buses": int(tot["buses"]), "camiones": int(tot["camiones"]),
            "total": int(sum(tot.values())),
            "hora_pico": f"{hhmm(best[1])}-{hhmm(best[1] + 60)}" if best[1] is not None else "",
            "vol_hora_pico": int(best[0]),
        })
    with open(os.path.join(OUT, "conteos_2023_largo.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(long_rows[0]))
        w.writeheader(); w.writerows(long_rows)
    with open(os.path.join(OUT, "resumen_por_conteo.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0]))
        w.writeheader(); w.writerows(summary)
    with open(os.path.join(OUT, "problemas.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(problems) + "\n")
    print(f"{len(summary)} conteos leidos, {len(long_rows)} filas, {len(problems)} problemas")


if __name__ == "__main__":
    main()

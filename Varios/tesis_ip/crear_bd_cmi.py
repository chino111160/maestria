# ============================================================================
# CREACIÓN Y POBLACIÓN DE LA BASE DE DATOS DEL CMI - TECNOCYCLO S.A.
#
#   python crear_bd_cmi.py            -> crea cmi.db si no existe
#   python crear_bd_cmi.py --reset    -> borra y vuelve a crear todo
# ============================================================================

import argparse
import os
import sqlite3

import datos_cmi as D

BD_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cmi.db")

DDL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS perspectivas (
    id          TEXT PRIMARY KEY,
    nombre      TEXT NOT NULL,
    nivel       INTEGER NOT NULL,
    color       TEXT NOT NULL,
    definicion  TEXT
);

CREATE TABLE IF NOT EXISTS objetivos (
    id                   TEXT PRIMARY KEY,
    perspectiva_id       TEXT NOT NULL REFERENCES perspectivas(id),
    tema_critico         TEXT NOT NULL,
    asunto_critico       TEXT,
    objetivo             TEXT NOT NULL,
    kpi                  TEXT NOT NULL,
    unidad               TEXT NOT NULL,
    tipo                 TEXT NOT NULL CHECK (tipo IN ('incremento','limite')),
    linea_base           REAL NOT NULL,
    meta                 REAL NOT NULL,
    meses_horizonte      INTEGER NOT NULL,
    estrategia           TEXT,
    presupuesto          REAL NOT NULL DEFAULT 0,
    responsable_primario TEXT,
    responsable_apoyo    TEXT,
    recursos_personal    TEXT,
    recursos_fisicos     TEXT,
    evidencia            TEXT,
    objetivo_corto_plazo TEXT,
    trimestre_inicio     INTEGER,
    trimestre_fin        INTEGER,
    nota                 TEXT
);

CREATE TABLE IF NOT EXISTS mediciones (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    objetivo_id  TEXT NOT NULL REFERENCES objetivos(id),
    periodo      TEXT NOT NULL,              -- 'YYYY-MM'
    mes          INTEGER NOT NULL,           -- 1..n desde el inicio del plan
    valor        REAL NOT NULL,
    observacion  TEXT,
    UNIQUE (objetivo_id, periodo)
);

CREATE TABLE IF NOT EXISTS relaciones (
    origen  TEXT NOT NULL REFERENCES objetivos(id),
    destino TEXT NOT NULL REFERENCES objetivos(id),
    PRIMARY KEY (origen, destino)
);

CREATE TABLE IF NOT EXISTS poa (
    id           TEXT PRIMARY KEY,
    objetivo_id  TEXT NOT NULL REFERENCES objetivos(id),
    accion       TEXT NOT NULL,
    personal     TEXT,
    fisicos      TEXT,
    presupuesto  REAL NOT NULL DEFAULT 0,
    primario     TEXT,
    apoyo        TEXT,
    evidencia    TEXT,
    mes_inicio   INTEGER,
    mes_fin      INTEGER
);

CREATE INDEX IF NOT EXISTS idx_med_objetivo ON mediciones(objetivo_id);
CREATE INDEX IF NOT EXISTS idx_med_periodo  ON mediciones(periodo);
CREATE INDEX IF NOT EXISTS idx_obj_persp    ON objetivos(perspectiva_id);

CREATE VIEW IF NOT EXISTS vw_ultima_medicion AS
SELECT m.objetivo_id, m.periodo, m.mes, m.valor
FROM mediciones m
JOIN (SELECT objetivo_id, MAX(mes) AS mx FROM mediciones GROUP BY objetivo_id) u
  ON u.objetivo_id = m.objetivo_id AND u.mx = m.mes;

CREATE VIEW IF NOT EXISTS vw_presupuesto_perspectiva AS
SELECT p.nombre AS perspectiva, ROUND(SUM(o.presupuesto), 2) AS presupuesto
FROM objetivos o JOIN perspectivas p ON p.id = o.perspectiva_id
GROUP BY p.nombre;
"""


def crear(reset: bool = False) -> str:
    if reset and os.path.exists(BD_FILE):
        os.remove(BD_FILE)

    conn = sqlite3.connect(BD_FILE)
    conn.executescript(DDL)
    cur = conn.cursor()

    cur.executemany(
        "INSERT OR REPLACE INTO perspectivas VALUES (?,?,?,?,?)",
        [(p["id"], p["nombre"], p["nivel"], p["color"], p["definicion"]) for p in D.PERSPECTIVAS],
    )

    cur.executemany(
        """INSERT OR REPLACE INTO objetivos VALUES
           (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        [(o.id, o.perspectiva, o.tema_critico, o.asunto_critico, o.objetivo, o.kpi,
          o.unidad, o.tipo, o.linea_base, o.meta, o.meses_horizonte, o.estrategia,
          o.presupuesto, o.responsable_primario, o.responsable_apoyo,
          o.recursos_personal, o.recursos_fisicos, o.evidencia,
          o.objetivo_corto_plazo, o.trimestre_inicio, o.trimestre_fin, o.nota)
         for o in D.TABLERO],
    )

    cur.executemany("INSERT OR REPLACE INTO relaciones VALUES (?,?)", D.RELACIONES)

    cur.executemany(
        "INSERT OR REPLACE INTO poa VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        [(a["id"], a["objetivo"], a["accion"], a["personal"], a["fisicos"],
          a["presupuesto"], a["primario"], a["apoyo"], a["evidencia"],
          a["mes_inicio"], a["mes_fin"]) for a in D.POA],
    )

    # mediciones de demostración (sólo si la tabla está vacía)
    if cur.execute("SELECT COUNT(*) FROM mediciones").fetchone()[0] == 0:
        periodos = D.etiquetas_meses()
        filas = []
        for obj in D.TABLERO:
            for i, valor in enumerate(D.serie_demo(obj), start=1):
                filas.append((obj.id, periodos[i - 1], i, valor, "demo"))
        cur.executemany(
            "INSERT INTO mediciones (objetivo_id, periodo, mes, valor, observacion) VALUES (?,?,?,?,?)",
            filas,
        )

    conn.commit()
    conn.close()
    return BD_FILE


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Crea la base de datos del CMI de Tecnocyclo S.A.")
    ap.add_argument("--reset", action="store_true", help="borra cmi.db y la reconstruye")
    args = ap.parse_args()
    ruta = crear(reset=args.reset)
    print(f"Base de datos lista: {ruta}")

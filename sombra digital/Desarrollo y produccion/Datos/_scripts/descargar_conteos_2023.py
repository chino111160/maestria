"""Descarga los .ods de «Conteos de Movilidad 2023» desde Cuenca en Datos (CKAN).

Guarda en ../conteos_movilidad_2023/ los archivos y los metadatos (_metadatos_ckan.json).
No vuelve a bajar los archivos que ya existen. Licencia del dataset: CC No Comercial.

Uso: python descargar_conteos_2023.py   (solo biblioteca estándar)
"""
import json
import os
import urllib.parse
import urllib.request

API = "https://cuencaendatos.cuenca.gob.ec/api/3/action/package_show?id=conteos-de-movilidad-2023"
UA = {"User-Agent": "academic-traffic-research/0.1"}
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "conteos_movilidad_2023")


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        return r.read()


def main():
    os.makedirs(OUT, exist_ok=True)
    meta = json.loads(get(API))
    with open(os.path.join(OUT, "_metadatos_ckan.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    res = meta["result"]["resources"]
    nuevos = 0
    for r in res:
        name = os.path.basename(urllib.parse.unquote(urllib.parse.urlparse(r["url"]).path)) or r["name"]
        dest = os.path.join(OUT, name)
        if os.path.exists(dest):
            continue
        with open(dest, "wb") as f:
            f.write(get(r["url"]))
        nuevos += 1
    print(f"{len(res)} recursos en CKAN, {nuevos} descargados ahora")


if __name__ == "__main__":
    main()

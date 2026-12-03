#!/usr/bin/env bash
# Descarga de Overpass las vías (highway) y las restricciones de giro del área urbana de Cuenca.
# La consulta vive en ../osm/consulta_overpass.txt; la salida es ../osm/cuenca_urbana_vias.osm (unos 23 MB).
# Overpass rechaza (406) los User-Agent de navegador: usar uno genérico propio.
set -euo pipefail
D="$(cd "$(dirname "$0")/../osm" && pwd)"
curl -fsS -A "academic-traffic-research/0.1 (curl)" \
  --data-urlencode "data@$D/consulta_overpass.txt" \
  -o "$D/cuenca_urbana_vias.osm" https://overpass-api.de/api/interpreter
ls -l "$D/cuenca_urbana_vias.osm"

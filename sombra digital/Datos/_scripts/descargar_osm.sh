#!/usr/bin/env bash
# Descarga de Overpass las vías (highway) y las restricciones de giro de Cuenca.
# Área (consulta_overpass.txt, versionada en esta carpeta): latitud -2.960 a -2.800 y longitud -79.080 a -78.890,
# que cubre el área urbana más Challuabamba, Ricaurte y la vía a El Guabo (ampliada el 3-dic-2026).
# Salida: ../osm/cuenca_urbana_vias.osm. Overpass rechaza (406) los User-Agent de navegador: usar uno genérico.
# Si responde 502 (saturado), reintenta con esperas crecientes.
set -euo pipefail
S="$(cd "$(dirname "$0")" && pwd)"
D="$(cd "$S/../osm" && pwd)"
cd "$S"
for espera in 0 30 60 120; do
  sleep "$espera"
  code=$(curl -sS -w "%{http_code}" -A "academic-traffic-research/0.1 (curl)" \
    --data-urlencode "data@consulta_overpass.txt" \
    -o "$D/cuenca_urbana_vias.osm.part" https://overpass-api.de/api/interpreter) || code=000
  echo "HTTP $code"
  if [ "$code" = 200 ]; then mv "$D/cuenca_urbana_vias.osm.part" "$D/cuenca_urbana_vias.osm"; ls -l "$D/cuenca_urbana_vias.osm"; exit 0; fi
done
echo "Overpass no respondió; se conserva el extracto anterior" >&2; exit 1

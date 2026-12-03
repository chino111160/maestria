#!/usr/bin/env bash
# Convierte el extracto de OSM en una red SUMO de prueba (solo vehículos livianos).
# Uso: red_osm_a_sumo.sh [ruta/a/netconvert]   (por defecto, el de SUMO 1.28.0 en WSL: ~/ds/m/1.28.0/bin/netconvert)
# Salida: ../osm/cuenca_urbana.net.xml. Los programas semafóricos que genera son los de 90 s por defecto,
# no los planes reales de la EMOV-EP.
set -euo pipefail
NETCONVERT="${1:-$HOME/ds/m/1.28.0/bin/netconvert}"
D="$(cd "$(dirname "$0")/../osm" && pwd)"
"$NETCONVERT" --osm-files "$D/cuenca_urbana_vias.osm" -o "$D/cuenca_urbana.net.xml" \
  --keep-edges.by-vclass passenger --remove-edges.isolated --geometry.remove \
  --roundabouts.guess --ramps.guess --junctions.join \
  --tls.guess-signals --tls.discard-simple --tls.join --output.street-names

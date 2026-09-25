#!/usr/bin/env bash
# bitacora.sh -- evidencia de las tareas del Taller 1
set -x                       # imprime cada comando antes de ejecutarlo

EV=evidencias; mkdir -p $EV

docker version        > $EV/00_version.txt 2>&1
docker images         > $EV/01_images.txt 2>&1
docker ps -a          > $EV/02_ps.txt  2>&1
docker compose up -d  > $EV/03_up.log  2>&1
docker compose ps     > $EV/04_ps.txt  2>&1
docker compose exec -T ub1 ping -c 3 ub5 > $EV/05_ping.txt 2>&1
docker network inspect $(docker network ls -q -f name=red_ot) \
                      > $EV/06_red.json 2>&1
docker compose logs --no-color -t > $EV/07_compose.log 2>&1
docker stats --no-stream > $EV/08_stats.txt 2>&1

tar czf T1_evidencias.tgz $EV # esto es lo que se entrega

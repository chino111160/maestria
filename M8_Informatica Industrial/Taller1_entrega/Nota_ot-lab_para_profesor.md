# Observaciones sobre el repositorio ot-lab (Taller 1)

**Para:** Ph.D. Pablo Barbecho — Informática Industrial (1220), MCIE
**De:** Efraín Adolfo Alvarado Plasencia (efrain.alvarado@ucuenca.edu.ec)
**Fecha:** 23 de septiembre de 2026

Estimado profesor:

Al instalar ot-lab en mi laptop encontré dos detalles del repositorio que quizá le sirvan para otros compañeros. Probé el commit `5d225b1` (7-sep-2026) con Windows 11, Docker Desktop 29.8 y el backend WSL 2 sobre Ubuntu. Tras corregir los dos puntos, los nueve servicios quedaron en *Up* y las cuatro comprobaciones de la diapositiva 31 pasan.

## 1. Los puertos publicados de Conpot no apuntan a ningún servicio

Los tres compose (`docker-compose.yml`, `docker-compose.windows.yml` y `docker-compose.linux.yml.bak`) publican `"10502:502", "10102:102", "10080:80", "10161:161/udp"`. Pero la imagen `honeynet/conpot` (plantilla `default`) escucha en puertos altos. Así lo muestra `docker logs conpot`:

```
Modbus server started on: ('0.0.0.0', 5020)
S7Comm server started on: ('0.0.0.0', 10201)
HTTP server started on:   ('0.0.0.0', 8800)
SNMP server started on:   ('0.0.0.0', 16100)
```

Por eso `http://localhost:10080` (la URL de la tabla de la diapositiva 29) no responde desde el anfitrión. La comprobación 4 sí pasa porque consulta directamente `172.28.0.90:8800` dentro de la red. Propongo este cambio:

```yaml
ports: ["10502:5020", "10102:10201", "10080:8800", "10161:16100/udp"]
```

Con ese cambio, `http://localhost:10080` devuelve la página "Overview - Siemens, SIMATIC, S7-200".

## 2. La red se llama `ot-lab_ot-lab`, no `ot-lab`

Los compose declaran `name: ot-lab` y una red `ot-lab`. Docker Compose le antepone el nombre del proyecto, así que la red real queda como `ot-lab_ot-lab`. Por eso los comandos de la diapositiva 31 y los de `docs/guia-lab-redes-industriales.md` (líneas 139, 152, 239, 357 y 361), que usan `--network ot-lab`, fallan con:

```
docker: Error response from daemon: failed to set up container networking: network ot-lab not found
```

Hay dos formas de corregirlo: fijar el nombre en el compose, o cambiar los comandos a `--network ot-lab_ot-lab`. La primera no obliga a tocar la guía:

```yaml
networks:
  ot-lab:
    name: ot-lab
    driver: bridge
    ...
```

## 3. Puerto 50000 en Windows (ya lo prevé la guía)

Confirmo el caso de la diapositiva 27: en mi equipo, `netsh interface ipv4 show excludedportrange protocol=tcp` muestra reservado el rango 50000–50059. Con el mapeo `"4850:50000"`, OPC PLC funciona sin problemas.

Adjunto el diff con los cambios que apliqué en mi copia (`ot-lab_cambios_windows.diff`).

Saludos cordiales,
Efraín Alvarado

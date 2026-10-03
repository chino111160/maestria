# synchrocity-lab: prototipo de fusión con MQTT, fuentes simuladas y pasarela Node-RED

Prototipo de laboratorio para la tesis SynchroCity. Siete contenedores: un bróker MQTT, dos cámaras simuladas y un histórico que publican directo por MQTT, una API externa simulada con su pasarela Node-RED, y un módulo de fusión ponderada por inversa de varianza con degradación controlada.

No tiene autenticación ni TLS: es solo para pruebas locales.

## Uso

Desde esta carpeta:

```bash
docker compose up -d --build
```

Ver la fusión en vivo:

```bash
docker compose logs -f --no-log-prefix fusion
```

Ver todos los mensajes MQTT (el bróker queda en el puerto 1884 del equipo):

```bash
docker compose exec mosquitto mosquitto_sub -v -t 'synchrocity/#'
```

Apagar y borrar todo:

```bash
docker compose down -v
```

## Puertos en el equipo

| Servicio | Dirección | Para qué |
|---|---|---|
| Bróker MQTT | `localhost:1884` | Conectar cualquier cliente MQTT |
| Editor de Node-RED | `http://localhost:1885` | Ver el flujo de la pasarela |
| API externa simulada | `http://localhost:8085/v1/segmentos` | Ver la respuesta cruda del proveedor |

Usan 1884, 1885 y 8085 para no chocar con `ot-lab` (1883, 1880).

## Arquitectura

| Fuente | Cómo llega a MQTT |
|---|---|
| `vision-americas-ordonez`, `vision-huayna-capac` | Publican directo (simulan una cámara con YOLO en el borde) |
| `historico-emov` | Publica directo (promedio histórico, `sigma` alta) |
| `capa-trafico` | La API externa devuelve su propio formato y la pasarela Node-RED la consulta cada 10 s, la traduce y la publica |

La pasarela traduce: vehículos por hora a veh/min, `AMERICAS/ORDONEZ` a `americas-ordonez`, y añade `sigma`, `periodo_s` y `fuente_id`.

## Simular fallos

Cámara que se cae de golpe (el bróker publica su testamento):

```bash
docker kill synchrocity-lab-vision-americas-ordonez-1
```

Recuperarla:

```bash
docker compose start vision-americas-ordonez
```

API externa apagada (la pasarela lo detecta y marca la fuente como caída):

```bash
docker compose stop api-externa
```

API externa que responde con error 503:

```bash
curl -X POST http://localhost:8085/admin/modo -d 503
```

Volver a la normalidad:

```bash
curl -X POST http://localhost:8085/admin/modo -d ok
```

API externa congelada (no responde; la pasarela corta a los 3 s):

```bash
docker pause synchrocity-lab-api-externa-1
```

Descongelarla:

```bash
docker unpause synchrocity-lab-api-externa-1
```

La pasarela misma muere de golpe (actúa el testamento configurado en su conexión MQTT):

```bash
docker kill synchrocity-lab-pasarela-1
```

## Tópicos

| Tópico | Contenido |
|---|---|
| `synchrocity/v1/<interseccion>/<tipo>/conteo` | Medición de una fuente: flujo en veh/min, su `sigma` y su periodo |
| `synchrocity/v1/estado/<fuente_id>` | `online` / `offline`, retenido. Lo publica el bróker (testamento) o la pasarela si la fuente falla |
| `synchrocity/v1/<interseccion>/fusion/estimado` | Estimado fusionado, pesos, fuentes activas y caídas, y error frente a la verdad simulada (retenido) |

## Fuentes simuladas

| Fuente | Intersecciones | Periodo | `sigma` declarada |
|---|---|---|---|
| `vision-americas-ordonez` | americas-ordonez | 5 s | 1,0 |
| `vision-huayna-capac` | huayna-capac | 5 s | 1,2 |
| `capa-trafico` (vía pasarela) | ambas | 10 s | 3,0 |
| `historico-emov` | ambas | 15 s | 7,0 |

La verdad simulada (`app/modelo.py`) es una onda con "día" de 120 s. Solo existe en el prototipo: en la tesis real la verdad de referencia sería el aforo manual.

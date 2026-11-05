# Referencia del driver genérico original

Este documento conserva el contrato original `Ready/Request/CompletedId`.
**No describe los ocho nodos del multitanque.** Para esa integración, seguir el
[README actual](../README.md). El driver genérico solo se activa deliberadamente
con `OPCUA_DRIVER=generic`, un servidor que implemente ese contrato y su endpoint
correspondiente. No ejecutarlo contra el servidor del multitanque.

# MES básico con FastAPI y OPC UA

Proyecto ejecutable de una **única celda**: API independiente, persistencia SQLite,
Redis como broker y un worker Celery separado. Incluye simulador OPC UA real, API
OpenAPI, historial de estados, idempotencia HTTP y recuperación manual de órdenes
con resultado incierto. Python 3.12 o 3.13; Docker usa Python 3.13.

## Arranque con Docker Compose

Requisitos: Docker Engine/Desktop con Compose v2. Desde esta carpeta:

```powershell
Copy-Item .env.example .env
docker compose --profile demo up --build -d --wait
docker compose ps
```

En Linux/macOS, usar `cp .env.example .env` para el primer paso. La clave de
demostración es `demo-change-me`; se cambia en `.env` mediante `API_KEY`.
La primera construcción descarga las dependencias. `--wait` espera la salud de
API, Redis y simulador antes de devolver el control. Si se inicia sin esa opción,
espere a que el simulador responda antes de crear órdenes. Si una conexión falla antes del arranque, el
trabajo terminará `FAILED` y deberá crearse otro explícitamente.

- Swagger UI: <http://127.0.0.1:8000/docs>. Pulsar **Authorize** e introducir la clave.
- API: <http://127.0.0.1:8000>.
- Ver actividad: `docker compose --profile demo logs -f worker beat opcua-demo`.
- Parar conservando datos: `docker compose --profile demo down`.
- Los volúmenes `mes-data` y `redis-data` conservan SQLite y Redis. No eliminarlos
  para recuperar un trabajo interrumpido.

Solo se publica la API, en la interfaz local. Redis y el servidor OPC UA de demo
están en la red de Compose. El directorio `certs/` se monta como solo lectura.

## Crear y consultar trabajos

Ejemplo PowerShell, después del arranque:

```powershell
$mesHeaders = @{ 'X-API-Key' = 'demo-change-me'; 'Idempotency-Key' = 'orden-0001' }
$mesBody = @{ recipe = 'PRODUCTO-A'; quantity = 10 } | ConvertTo-Json
$mesJob = Invoke-RestMethod http://127.0.0.1:8000/jobs -Method Post -Headers $mesHeaders -ContentType 'application/json' -Body $mesBody
$mesJob
Invoke-RestMethod "http://127.0.0.1:8000/jobs/$($mesJob.id)" -Headers $mesHeaders
Invoke-RestMethod "http://127.0.0.1:8000/jobs/$($mesJob.id)/events" -Headers $mesHeaders
```

Ejemplo curl (shell POSIX):

```bash
curl -X POST http://127.0.0.1:8000/jobs \
  -H 'X-API-Key: demo-change-me' \
  -H 'Idempotency-Key: orden-0002' \
  -H 'Content-Type: application/json' \
  -d '{"recipe":"PRODUCTO-A","quantity":10}'
```

El alta devuelve `201`, `Location` y un UUID. `Idempotency-Key` es opcional pero
recomendado: repetir la misma clave y contenido devuelve `200` con el mismo
trabajo; cambiar el contenido con esa clave devuelve `409`. Repetir una clave
de un trabajo finalizado tampoco lo ejecuta de nuevo. Para una nueva ejecución,
usar una nueva clave. La idempotencia está limitada a esta base SQLite.

| Método | Ruta | Uso |
|---|---|---|
| POST | `/jobs` | Crear `{recipe, quantity}`; estado inicial `QUEUED` |
| GET | `/jobs` | Listar por `state`, cursor `after` y `limit` (máximo 200) |
| GET | `/jobs/{id}` | Consultar estado y fechas UTC |
| GET | `/jobs/{id}/events` | Historial; admite `after` y `limit` |
| POST | `/jobs/{id}/cancel` | Cancelar exclusivamente un trabajo `QUEUED` |
| POST | `/jobs/{id}/resolve` | Resolver manualmente un trabajo `UNCERTAIN` |
| GET | `/cell` | Propietario y estado persistido de la celda |
| GET | `/health/live` | Vida del proceso API, sin autenticación |
| GET | `/health/ready` | SQLite + Redis; `503` si alguno no responde |

Todas las rutas de negocio requieren `X-API-Key`. `401`: clave incorrecta;
`404`: trabajo inexistente; `409`: conflicto de estado/idempotencia;
`422`: datos inválidos; `503`: SQLite no disponible. `quantity` es un entero
estricto entre 1 y 1 000 000. No se aceptan NodeIds ni direcciones OPC UA en
las solicitudes: se configuran en el despliegue.

El cursor `after` es el número `sequence` del último elemento recibido. Las
listas se ordenan por inserción ascendente. `/cell` muestra información SQLite,
no una lectura en vivo del PLC. `/health/ready` no certifica que Beat, el worker
o el PLC estén operativos; comprobar también logs y avance de los trabajos.

## Arquitectura y garantías

```text
Cliente HTTP ---> FastAPI ---> SQLite (jobs, events, propietario de celda)
                                  ^
Beat ---> Redis ---> Celery worker-+---> Cliente OPC UA ---> PLC / simulador
```

1. La API confirma el alta solo después de guardar trabajo y evento en SQLite.
2. Beat publica un tick cada `DISPATCH_INTERVAL` segundos. El tick no contiene
   una orden de máquina; pide al worker consultar la cola persistente.
3. El worker toma el primer `QUEUED` por `sequence`. Una transacción
   `BEGIN IMMEDIATE` reclama el trabajo y la celda de forma indivisible.
4. El cliente verifica disponibilidad, escribe parámetros y emite `Request=true`
   una sola vez. Espera aceptación/finalización correlacionadas con el UUID.
5. Solo una finalización confirmada libera automáticamente la celda. Una orden
   incierta mantiene su propiedad hasta que un operador la resuelva.

SQLite usa WAL, `synchronous=FULL`, claves foráneas y espera de bloqueo de
10 segundos. Las transacciones son cortas: nunca contienen llamadas OPC UA.
El alta y los eventos de transición se guardan en la misma transacción.
El bloqueo de celda está en SQLite y **no expira**. Permanece incluso si muere
el proceso, se reinicia Redis o llega un tick duplicado. El perfil recomendado
es un worker, pool `solo`, concurrencia 1, cola `mes.cell` y un solo Beat.
El bloqueo SQLite también evita reclamar otra orden si se arrancan workers
adicionales por error, siempre que compartan el mismo archivo y configuración.

Redis transporta los ticks; **SQLite es la fuente de verdad de los trabajos**.
Si Redis cae, la API sigue aceptando órdenes y Beat vuelve a generar ticks
cuando el broker se recupera. Los ticks antiguos caducan. No hay transacción
distribuida ni ventana de pérdida entre guardar un trabajo y publicarlo: las
filas pendientes se vuelven a buscar periódicamente. No hay reintentos
automáticos de órdenes físicas ni backend Celery de resultados.

La secuencia se refiere al orden efectivo de inserción/commit en SQLite, no al
instante de llegada de peticiones HTTP concurrentes. Se necesita el mismo volumen
**local** en API y worker; no usar SQLite sobre NFS/SMB ni desplegar réplicas con
bases distintas para la misma celda.

## Estados y recuperación

```text
QUEUED ---> RUNNING ---> SUCCEEDED
   |           |------> FAILED       (sin arranque enviado)
   |           `------> UNCERTAIN --- revisión ---> SUCCEEDED / FAILED
   `------> CANCELLED
```

- `FAILED`: error anterior a intentar `Request`, por ejemplo NodeId incorrecto
  o conexión inicial rechazada. No se reintenta; la siguiente orden puede avanzar.
- `UNCERTAIN`: timeout o desconexión después de intentar `Request`, error del PLC,
  celda no disponible en la verificación inicial o fallo inesperado de ejecución.
  La celda queda bloqueada. No se escribe un reset ni un stop de forma automática.
- Si el worker muere abruptamente, el trabajo conserva `RUNNING` y bloquea la
  celda. No se interpreta una antigüedad o un timeout de Redis como permiso para
  liberar una máquina. El registro puede ser conservador aunque la máquina ya
  haya terminado.
- `/cancel` solo afecta la cola; no detiene físicamente una orden en ejecución.

### Worker muerto con un trabajo RUNNING

1. Detener **todos** los workers de esta celda. La opción de CLI es una declaración
   del operador; no puede detectar workers en otros hosts. Beat puede detenerse
   también para simplificar la intervención.
2. Marcar el trabajo interrumpido, manteniendo el bloqueo:

```bash
docker compose stop worker beat
docker compose run --rm --no-deps worker python -m mes.admin mark-interrupted UUID_DEL_TRABAJO --workers-stopped --note "Worker detenido tras corte de alimentación"
```

3. Inspeccionar en el PLC el UUID, el resultado físico, las alarmas y los parámetros
   pendientes. Asegurar que la celda está inactiva y que `Ready=true`, `Busy=false`,
   `Request=false`, `Error=false`. Resolver alarmas mediante los procedimientos
   propios del PLC. El MES no hace esa maniobra.
4. Resolver el `UNCERTAIN` con la API, dejando una nota verificable:

```powershell
$mesResolution = @{ outcome = 'FAILED'; operator = 'operador-01'; note = 'Celda inspeccionada, sin pieza terminada y alarmas despejadas'; cell_verified_idle = $true } | ConvertTo-Json
Invoke-RestMethod 'http://127.0.0.1:8000/jobs/UUID_DEL_TRABAJO/resolve' -Method Post -Headers @{ 'X-API-Key' = 'demo-change-me' } -ContentType 'application/json' -Body $mesResolution
docker compose up -d worker beat
```

Usar `SUCCEEDED` si la inspección confirmó la fabricación. Una resolución libera
la celda y conserva el historial. No genera una nueva orden. Si corresponde
repetirla, crear otro trabajo con otra clave. Para `UNCERTAIN` producido por
timeout/error del PLC, efectuar la misma inspección y resolución; no hace falta
`mark-interrupted`. Detener el worker durante la intervención evita que las
órdenes pendientes arranquen inmediatamente después de resolver.

## Contrato OPC UA

El adaptador requiere este protocolo en el PLC. No basta con apuntarlo a un
servidor OPC UA arbitrario. Por defecto resuelve el índice de namespace por URI
`urn:mes:demo` y usa NodeIds de texto `Cell.<campo>`. Ejemplo:
`ns=2;s=Cell.Ready`, siendo `2` el índice resuelto, no un valor fijo del cliente.

| Campo | Tipo OPC UA | Escritura remota MES | Significado |
|---|---|---|---|
| Ready | Boolean | No | Celda disponible para un nuevo trabajo |
| Busy | Boolean | No | Ciclo en curso |
| Request | Boolean | Sí | Solicitud de arranque; PLC la consume y baja a false |
| CommandId | String | Sí | UUID del trabajo |
| Recipe | String | Sí | Receta |
| Quantity | UInt32 | Sí | Cantidad |
| AcceptedId | String | No | UUID capturado al aceptar el trabajo |
| CompletedId | String | No | UUID finalizado |
| Error | Boolean | No | Resultado/alarma del PLC |
| ErrorMessage | String | No | Descripción de la alarma |

El MES verifica los diez tipos antes de escribir. Requiere `Ready=true`,
`Busy=false`, `Request=false` y `Error=false`. Escribe `Recipe`, `Quantity`,
`CommandId` y, al final, `Request=true`. El PLC debe capturar esos parámetros
como una unidad al aceptar la solicitud, conservar los UUID y no aceptar otra
orden durante el ciclo. Debe publicar los resultados, bajar `Busy` y `Request`,
subir `Ready` y **publicar `CompletedId` al final**. La finalización se acepta
solo con ambos UUID coincidentes, celda inactiva y `Error=false`.

`JOB_TIMEOUT` limita preparación y espera de ciclo; las llamadas/conexión OPC UA
tienen su propio `OPCUA_TIMEOUT`. El tiempo total incluye además conexión y cierre.
Una respuesta perdida al escribir `Request` se considera incierta incluso si el
PLC recibió la orden. El UUID correlaciona respuestas, pero esto **no garantiza
exactly-once** en una máquina real. El PLC debe implementar deduplicación durable
si necesita esa garantía frente a reinicios. El simulador solo recuerda su último
UUID completado en memoria. Se asume un único escritor MES autorizado del PLC;
otros clientes que alteren parámetros invalidan el protocolo.

La receta `FAIL` del simulador produce una alarma y `UNCERTAIN`. El resto de
recetas completa un ciclo de `DEMO_DURATION` segundos; el simulador no modela
producción unitaria, inventario ni rendimiento físico de `quantity`.

### Conectar un PLC real

1. Parar la demo y el worker; verificar la celda y las órdenes existentes.
2. Cambiar `OPCUA_ENDPOINT`, `OPCUA_NAMESPACE_URI` y `OPCUA_NODE_PREFIX` en `.env`.
   Para IDs numéricos o nombres distintos, usar `OPCUA_NODE_IDS` con el mapeo JSON
   completo de diez campos indicado en `.env.example`.
3. Ajustar `JOB_TIMEOUT`, `OPCUA_TIMEOUT` y `POLL_INTERVAL` a la celda.
   Si aumenta `JOB_TIMEOUT` por encima de 120 segundos, ampliar también
   `stop_grace_period` del worker para permitir un cierre ordenado del ciclo.
4. Para `Basic256Sha256` + `SignAndEncrypt`, establecer `OPCUA_SECURITY=true` y
   las tres rutas de certificado/clave. El certificado del servidor se proporciona
   explícitamente; no se descarga para confiar automáticamente en él. Registrar
   el certificado y `OPCUA_APPLICATION_URI` del cliente en el trust store del PLC.
   Si el PLC requiere usuario, configurar `OPCUA_USERNAME` y `OPCUA_PASSWORD`.
   El proyecto rechaza credenciales OPC UA sin cifrado.
5. Iniciar sin el perfil demo: `docker compose up --build -d api worker beat redis`.
   Si la demo estaba activa, detenerla primero: `docker compose --profile demo stop opcua-demo`.

Ejemplo de rutas dentro de los contenedores:

```dotenv
OPCUA_SECURITY=true
OPCUA_CLIENT_CERTIFICATE=/certs/client.der
OPCUA_CLIENT_PRIVATE_KEY=/certs/client-key.pem
OPCUA_SERVER_CERTIFICATE=/certs/server.der
```

Los archivos se colocan en `certs/` y deben ser legibles por el usuario del
contenedor (UID 10001). No incluir claves privadas en control de versiones.
Para un PLC servido desde el host de Docker Desktop, usar
`host.docker.internal` en lugar de `localhost`.

## Ejecución local sin Docker

Requiere Redis ya instalado y ejecutándose. Usar Linux/WSL para el worker:
Celery no ofrece soporte oficial de Windows; la entrega recomienda Docker.
Para desarrollar API/pruebas, Windows con Python 3.13 es suficiente.

```bash
python -m venv .venv
# Linux/WSL:
source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install --require-hashes -r requirements.lock
cp .env.example .env
```

En `.env`, cambiar `OPCUA_ENDPOINT=opc.tcp://localhost:4840/mes/` y comprobar
`REDIS_URL=redis://localhost:6379/0`. Todas las terminales deben abrirse en esta
misma carpeta y usar el mismo entorno y archivo SQLite. Ejecutar en terminales
separadas:

```bash
python -m mes.demo_server
python -m uvicorn mes.api:app --host 127.0.0.1 --port 8000
python -m celery -A mes.celery_app:app worker --loglevel=INFO --pool=solo --concurrency=1 --queues=mes.cell
python -m celery -A mes.celery_app:app beat --loglevel=INFO
```

Las cuatro líneas representan cuatro procesos; Beat es necesario para despachar
los trabajos. `python -m mes.admin init-db` inicializa SQLite sin borrar datos.

## Pruebas

Pruebas enfocadas, sin Redis ni Docker: API, idempotencia concurrente, orden FIFO,
exclusión entre workers, cancelación frente a reclamación, recuperación, cliente
OPC UA sobre sockets reales contra el simulador, timeout y respuesta de escritura
perdida. Usan SQLite temporal y puertos locales efímeros; no conectan equipos reales.

```bash
python -m pip install --require-hashes -r requirements-test.lock
python -m pytest -q
```

Prueba de extremo a extremo con **Redis, Beat, API, worker y OPC UA** ya iniciados
mediante Compose. Hacerla solo contra la demo, con celda inactiva y cola vacía:

```bash
python scripts/smoke.py
```

El script usa solo la biblioteca estándar, crea dos órdenes, comprueba
idempotencia, eventos y que la segunda arranca después de finalizar la primera.
Si cambió la clave, exportar `API_KEY` en la terminal del script (no lee `.env`).
En PowerShell: `$env:API_KEY = 'su-clave'`. No ejecutar este script contra un PLC
real sin planificar las dos órdenes de fabricación.

Las versiones exactas y hashes están en `requirements.lock`; las de pruebas,
en `requirements-test.lock`. Para actualizarlas deliberadamente con `uv`:

```bash
uv pip compile pyproject.toml --python 3.13 --universal --generate-hashes -o requirements.lock
uv pip compile pyproject.toml --python 3.13 --universal --extra test -c requirements.lock --generate-hashes -o requirements-test.lock
```

## Archivos

```text
mes-opcua/
├── mes/
│   ├── api.py            # Endpoints, validación y autenticación
│   ├── config.py         # Configuración por entorno / .env
│   ├── db.py             # SQLite, estados y bloqueo persistente
│   ├── models.py         # Esquemas HTTP y estados
│   ├── celery_app.py     # Broker, cola y programación periódica
│   ├── tasks.py          # Entrada del worker
│   ├── runner.py         # Reclamar, ejecutar y persistir resultado
│   ├── opcua.py          # Adaptador OPC UA configurable
│   ├── demo_server.py    # Simulador OPC UA
│   └── admin.py          # Recuperación offline
├── tests/                # Pruebas enfocadas
├── scripts/smoke.py      # Verificación de la pila en ejecución
├── certs/                # Certificados locales (no incluidos)
├── .env.example
├── Dockerfile
├── compose.yaml
├── pyproject.toml
├── requirements.lock
├── requirements-test.lock
└── VALIDATION.md
```

## Alcance operativo

Base MES para registrar y ejecutar órdenes de una celda, sin UI propia, usuarios
por rol, inventario, trazabilidad de piezas, OEE ni planificación avanzada. La
clave API es compartida: `operator` es una declaración auditable, no una identidad
autenticada individualmente. Al exponer la API fuera del host, añadir TLS,
autenticación por operador y control de acceso a recuperación/cancelación.

Los interlocks, permisos de movimiento y paradas seguras permanecen en el PLC y
los sistemas de seguridad de la máquina. El bloqueo MES coordina software, no
implementa seguridad funcional. Para múltiples hosts/celdas o alta disponibilidad,
adaptar persistencia y coordinación antes de ampliar el despliegue. Las imágenes
base de Docker usan etiquetas de versión; fijarlas por digest en un despliegue
controlado. Para copia de seguridad, usar la API backup de SQLite o detener todos
los escritores antes de copiar sus archivos, incluyendo el estado WAL si existe.

Referencias de implementación: [configuración Celery](https://docs.celeryq.dev/en/stable/userguide/configuration.html),
[cliente asyncua](https://opcua-asyncio.readthedocs.io/en/latest/api/asyncua.client.html).


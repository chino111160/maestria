# MES para MultiTanque

FastAPI como API independiente, SQLite para trabajos e historial, Redis como
broker y Celery como worker separado. El multitanque se controla mediante
**pasos explícitos de mandos y condiciones por nivel**.

El MES se conecta al servidor OPC UA externo configurado en `OPCUA_ENDPOINT`:

```text
opc.tcp://LABCONTROL-GGG:53530/OPCUA/SimulationServer
```

## Variables integradas

| Variable | NodeId | Rango / significado | Tratamiento MES |
|---|---|---|---|
| CtrlBValve | `ns=3;i=1014` | 0 a 1 | Actuador |
| CtrlBomba | `ns=3;i=1011` | 0 a 1 | Actuador |
| CtrlPValve | `ns=3;i=1012` | 0 a 1 | Actuador |
| CtrlSValve | `ns=3;i=1013` | 0 a 1 | Actuador |
| NivelTanque1 | `ns=3;i=1015` | 0 a 100 | Solo lectura |
| NivelTanque2 | `ns=3;i=1016` | 0 a 100 | Solo lectura |
| Remote | `ns=3;i=1010` | Boolean, true habilita remoto | Solo lectura |
| State | `ns=3;i=1017` | String: IDLE, BUSY, FAIL, MAINTENANCE | Solo lectura |

Los caminos de referencia son `MultiTanque/<variable>`. Se usan NodeIds
numéricos y se comprueba que el nombre de cada nodo coincida con el esperado.
Los niveles se expresan en las
unidades originales del servidor; no se presuponen litros ni centímetros.
Para cambiar índices/IDs, configurar el mapa completo `MULTITANK_NODE_IDS`.

Los actuadores y niveles deben ser `Float` o `Double`; `Remote`, `Boolean`;
y `State`, `String`. Los actuadores del servidor del laboratorio son `Double`.
Un valor `null`, un tipo incompatible o una lectura fuera del contrato bloquean
la ejecución. Calidad `Good` por sí sola no convierte un valor `null` en válido.

El proyecto contiene únicamente el cliente OPC UA. El servidor y la dinámica
del proceso pertenecen al sistema externo. El MES gestiona la cola de trabajos,
envía los mandos solicitados y verifica las condiciones mediante lecturas.

## Arranque contra el laboratorio

Con Docker Engine/Desktop y Compose v2, desde esta carpeta:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
docker compose up --build -d api worker beat redis
```

Conservar los ajustes de `.env` si el archivo ya existe. API y worker deben usar
el mismo servidor y el mismo archivo SQLite.

- Swagger UI: <http://127.0.0.1:8000/docs>. **Authorize** utiliza `X-API-Key`.
- Clave de desarrollo: `demo-change-me`, configurable mediante `API_KEY`.
- Logs: `docker compose logs -f worker beat`.
- Tras cambiar código, reconstruir/recrear API, worker y Beat. Con Uvicorn local,
  reiniciar el proceso o usar `--reload` durante desarrollo.
- Solo se publica la API, en `127.0.0.1:8000`. Redis permanece en la red de Compose.

Compose inicia cuatro servicios: `api`, `worker`, `beat` y `redis`. El servidor
OPC UA debe estar ejecutándose por separado. Para detener el MES conservando
los datos: `docker compose down`. Los volúmenes `mes-data` y `redis-data`
mantienen la persistencia; no eliminarlos para recuperar trabajos interrumpidos.

`LABCONTROL-GGG` debe resolver desde los contenedores; si no resuelve, usar la IP
accesible del servidor en `OPCUA_ENDPOINT`. Iniciar la API no manda actuadores:
el worker solo ejecuta trabajos persistidos.

### Consultar antes de ejecutar

```powershell
$mesHeaders = @{ 'X-API-Key' = 'demo-change-me' }
Invoke-RestMethod http://127.0.0.1:8000/multitank/variables -Headers $mesHeaders
Invoke-RestMethod http://127.0.0.1:8000/multitank/snapshot -Headers $mesHeaders | ConvertTo-Json -Depth 8
```

La consulta devuelve valor, NodeId, tipo declarado, tipo del valor, calidad,
validez, permiso de escritura y timestamps si el servidor los proporciona.
`null` permanece `null`, nunca se sustituye por cero. Mala calidad o valor fuera
de contrato produce `valid=false`; un fallo de conexión/lectura responde `503`.
La lectura agrupada no garantiza un muestreo atómico del proceso.

El proceso del laboratorio debe publicar valores válidos, `Remote=true`,
`State=IDLE` y actuadores dentro de sus rangos antes de iniciar un trabajo.
No se exige que los mandos iniciales sean cero. El MES **no escribe
Remote, State ni los niveles**, aunque el servidor los anuncie escribibles.

También puede inspeccionarse el servidor desde la terminal, sin iniciar la API
ni enviar comandos:

```powershell
python scripts/inspect_opcua.py
```

## Trabajos por pasos

Usar `POST /multitank/jobs`. Consulta, cancelación y resolución conservan las
rutas `/jobs/{id}`. Hay un ejemplo completo en
[examples/multitank-job.json](examples/multitank-job.json).

Cada paso especifica los cuatro mandos, sin heredar posiciones:

```json
{
  "recipe": "niveles-t1",
  "steps": [
    {
      "name": "Paso 1",
      "commands": {
        "CtrlBomba": 0.5,
        "CtrlBValve": 0.0,
        "CtrlPValve": 0.0,
        "CtrlSValve": 0.0
      },
      "until": {
        "variable": "NivelTanque1",
        "operator": "gte",
        "value": 50.0,
        "stable_seconds": 0.25
      },
      "timeout_seconds": 30.0
    }
  ],
  "final_commands": {
    "CtrlBomba": 0.0,
    "CtrlBValve": 0.0,
    "CtrlPValve": 0.0,
    "CtrlSValve": 0.0
  }
}
```

`gte` significa mayor o igual; `lte`, menor o igual. Se admite cualquiera de los
dos niveles. La condición debe mantenerse durante `stable_seconds`; si deja de
cumplirse, se reinicia el contador. Cada paso aplica primero sus mandos y luego
espera la condición. No es un regulador PID ni mantiene el nivel al finalizar.
Su timeout incluye escrituras y espera, con la granularidad de las operaciones
OPC UA. Se admiten entre 1 y 30 pasos. Cada paso exige los cuatro mandos en
`[0,1]`, una condición con objetivo en `[0,100]` y un timeout positivo.
`stable_seconds` debe ser menor que el timeout del paso. La suma de los timeouts
no puede exceder `JOB_TIMEOUT`.

Cada paso escribe una vez el valor solicitado de cada actuador, en el orden
`CtrlBomba`, `CtrlBValve`, `CtrlPValve`, `CtrlSValve`. Las escrituras son sucesivas,
no atómicas. Antes de cada una se verifican modo, estado y lecturas; después
se comprueba que los mandos leídos coincidan con los solicitados. Durante la
espera de nivel se admiten los estados `IDLE` y `BUSY`; `FAIL` y `MAINTENANCE`
interrumpen la ejecución.

`final_commands` es opcional. Si se incluye, sus cuatro valores se envían
después del último paso y se verifica su lectura. Si se omite o es `null`,
**no se envía ningún comando final**: los últimos mandos permanecen según el
proceso externo. La puesta a cero del ejemplo ocurre porque el trabajo la pide
explícitamente. No se insertan paradas ni cambios intermedios de bomba.

`SUCCEEDED` significa que se verificaron los mandos y las condiciones del
trabajo, incluidos los comandos finales si existen. No exige `State=IDLE` al
terminar ni confirma por sí solo que el proceso esté detenido. El siguiente
trabajo sí necesita `State=IDLE` para comenzar.

Ejecutar un JSON revisado contra el equipo elegido:

```powershell
$mesHeaders = @{ 'X-API-Key' = 'demo-change-me'; 'Idempotency-Key' = 'multitank-0001' }
$mesBody = Get-Content -Raw examples/multitank-job.json
$mesJob = Invoke-RestMethod http://127.0.0.1:8000/multitank/jobs -Method Post -Headers $mesHeaders -ContentType 'application/json' -Body $mesBody
Invoke-RestMethod "http://127.0.0.1:8000/jobs/$($mesJob.id)" -Headers $mesHeaders
Invoke-RestMethod "http://127.0.0.1:8000/jobs/$($mesJob.id)/events" -Headers $mesHeaders
```

El ejemplo es una solicitud de mandos y niveles; el MES no calcula qué válvula
produce cada cambio de nivel. Ajustar el programa a las conexiones y al
comportamiento del sistema externo antes de ejecutarlo.
`201` confirma persistencia en cola, no el resultado físico.

Repetir `Idempotency-Key` con receta, pasos y comandos finales idénticos devuelve el mismo trabajo
(`200`); cambiar contenido con esa clave devuelve `409`. Para otra ejecución,
usar otra clave. Los pasos se ejecutan una vez, sin repetirlos por `quantity`.
`POST /jobs` admite el sobre `{recipe, quantity: 1, program: {steps: [...],
final_commands: {...}}}`. `program` es obligatorio para ejecutar trabajos;
`final_commands` sigue siendo opcional dentro de él.

## API y arquitectura

| Método | Ruta | Uso |
|---|---|---|
| GET | `/multitank/variables` | Mapa de nodos y roles |
| GET | `/multitank/snapshot` | Diagnóstico OPC UA en vivo |
| POST | `/multitank/jobs` | Encolar programa de pasos |
| GET / POST | `/jobs` | Lista común / alta con programa explícito |
| GET | `/jobs/{id}` | Estado, fechas y programa |
| GET | `/jobs/{id}/events` | Transiciones y progreso de pasos |
| POST | `/jobs/{id}/cancel` | Cancelar solo QUEUED |
| POST | `/jobs/{id}/resolve` | Resolver UNCERTAIN tras inspección |
| GET | `/cell` | Propietario persistido, no lectura del PLC |
| GET | `/health/live` | Vida API sin autenticación |
| GET | `/health/ready` | SQLite + Redis |

Las rutas de negocio requieren `X-API-Key`. Los listados admiten cursor `after`
(sequence), `limit` y, en trabajos, `state`. `/health/ready` no comprueba worker,
Beat ni multitanque.

```text
HTTP ---> FastAPI ---> SQLite: trabajos, programa, eventos, dueño de celda
                          ^
Beat ---> Redis ---> worker+---> OPC UA ---> MultiTanque
```

La API solo persiste órdenes. Beat publica ticks y el worker toma el primer
`QUEUED` por inserción. SQLite reclama trabajo y celda en una transacción
`BEGIN IMMEDIATE`, fuera de la comunicación OPC UA. El propietario no expira:
impide solapamientos con ticks duplicados o tras reinicios. Se recomienda un
Beat y un worker, pool `solo`, concurrencia 1.

Redis transporta ticks; SQLite es la fuente de verdad. Si Redis cae, la API puede
seguir encolando y Beat volverá a consultar al recuperarse. SQLite usa WAL y
sincronización FULL en un volumen local compartido por API y worker. No usar
bases diferentes para una celda ni SQLite sobre SMB/NFS. En Compose, SQLite está
en el volumen local `mes-data`, aunque el código esté en OneDrive. En ejecución
local, excluir la base activa y el WAL de sincronización con OneDrive.

Los programas, sus eventos y el propietario de la celda se persisten en SQLite.
Las transacciones de actualización no incluyen operaciones de red.

## Estados y recuperación

`QUEUED -> RUNNING -> SUCCEEDED / FAILED / UNCERTAIN`. Solo un QUEUED puede pasar
a CANCELLED. Cada paso añade un evento de progreso RUNNING.

- Error de conexión antes de mandar: FAILED, sin reintento automático.
- Lecturas inválidas, Remote=false, FAIL, MAINTENANCE o State distinto de IDLE
  al iniciar: UNCERTAIN, bloqueando la cola. Los tipos incompatibles también
  bloquean la ejecución.
- Respuesta perdida o desconexión tras intentar un mando: UNCERTAIN. No se
  reconecta para repetirlo.
- Timeout, pérdida de modo remoto o cambio inesperado de un mando durante el
  trabajo: UNCERTAIN. Se interrumpe el envío de comandos, sin escribir ceros,
  ejecutar comandos finales ni tomar el control del proceso.
- Si muere el worker abruptamente, permanece RUNNING y bloquea la celda. La edad
  del trabajo no implica que el proceso esté detenido.

Los valores enviados pueden permanecer activos si se interrumpe un trabajo.
Los interlocks, límites y parada segura corresponden al PLC o controlador
externo. Se asume un único escritor autorizado de actuadores durante el trabajo.
Los UUID identifican trabajos en SQLite; no se transmiten como una señal de
reconocimiento al servidor OPC UA.

Para un RUNNING abandonado, detener todos los workers y mantener el bloqueo:

```powershell
docker compose stop worker beat
docker compose run --rm --no-deps worker python -m mes.admin mark-interrupted UUID_DEL_TRABAJO --workers-stopped --note "Worker detenido tras interrupción del proceso"
```

La marca pasa a UNCERTAIN. `--workers-stopped` es una confirmación del operador,
no detecta otros hosts. Inspeccionar el proceso y confirmar mandos cero, niveles
válidos y State=IDLE antes de resolver:

```powershell
$mesResolution = @{ outcome = 'FAILED'; operator = 'operador-01'; note = 'Proceso inspeccionado, mandos cero y estado IDLE'; cell_verified_idle = $true } | ConvertTo-Json
Invoke-RestMethod 'http://127.0.0.1:8000/jobs/UUID_DEL_TRABAJO/resolve' -Method Post -Headers @{ 'X-API-Key' = 'demo-change-me' } -ContentType 'application/json' -Body $mesResolution
docker compose up -d worker beat
```

Usar SUCCEEDED si la inspección confirmó el resultado. Resolver libera la cola;
no escribe al multitanque ni repite el trabajo. Detener el worker durante la
intervención evita que arranque otra orden justo después. Cancelar por HTTP no
detiene físicamente un trabajo en curso.

## Configuración y ejecución local

Requisitos: Python 3.12/3.13 y Redis. Usar Docker o Linux/WSL para Celery, que no
ofrece soporte oficial de Windows. API y pruebas funcionan en Windows.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --require-hashes -r requirements.lock
```

Desde esta misma carpeta, en terminales separadas con el mismo entorno:

```text
python -m uvicorn mes.api:app --host 127.0.0.1 --port 8000
python -m celery -A mes.celery_app:app worker --loglevel=INFO --pool=solo --concurrency=1 --queues=mes.cell
python -m celery -A mes.celery_app:app beat --loglevel=INFO
```

Redis debe responder según `REDIS_URL`, y el servidor OPC UA externo debe estar
disponible según `OPCUA_ENDPOINT`. Las tres terminales deben usar el mismo `.env`
y archivo SQLite. En Linux/WSL, activar el entorno con `source .venv/bin/activate`.
`python -m mes.admin init-db` inicializa la base sin borrar registros.

| Configuración | Uso |
|---|---|
| OPCUA_ENDPOINT | Servidor |
| MULTITANK_NODE_IDS | Mapa JSON completo de ocho nodos |
| MULTITANK_READBACK_TOLERANCE | Tolerancia absoluta de mandos; 0.00001 |
| JOB_TIMEOUT | Límite global; 120 s |
| OPCUA_TIMEOUT | Timeout OPC UA por operación; 5 s |
| POLL_INTERVAL | Comprobación de niveles; 0.25 s |
| DISPATCH_INTERVAL | Despacho Beat; 2 s |
| DATABASE_PATH | SQLite compartido |
| REDIS_URL | Broker Redis; por defecto redis://localhost:6379/0 |
| API_KEY | Clave HTTP; mínimo 12 caracteres |
| CELL_NAME | Nombre de la celda |

Si se amplía JOB_TIMEOUT, ajustar también stop_grace_period del worker.
Para OPC UA cifrado se usa Basic256Sha256 + SignAndEncrypt con
OPCUA_SECURITY=true y las rutas OPCUA_CLIENT_CERTIFICATE,
OPCUA_CLIENT_PRIVATE_KEY y OPCUA_SERVER_CERTIFICATE. En Compose, los archivos de
certs/ se montan como solo lectura en /certs. La URI OPCUA_APPLICATION_URI debe
coincidir con el certificado del cliente. OPCUA_USERNAME y OPCUA_PASSWORD son
opcionales y requieren cifrado; no incluir credenciales en la URL del servidor.
La API usa una clave compartida; operator es una declaración, no una identidad
individual autenticada. Para acceso externo incorporar TLS y roles por operador.

## Pruebas y archivos

Los archivos requirements.lock y requirements-test.lock fijan versiones y hashes.

```powershell
python -m pip install --require-hashes -r requirements-test.lock
python -m pytest -q tests/test_multitank_client.py tests/test_api.py tests/test_execution.py
```

Las pruebas usan respuestas de cliente preparadas y SQLite temporal. Verifican
comandos exactos, comandos finales opcionales, condiciones de nivel, bloqueo,
idempotencia y cola. No levantan servidores OPC UA, no implementan dinámica
de proceso ni envían mandos al laboratorio. No sustituyen una comprobación de
conectividad y comportamiento contra el sistema externo.

```text
mes/
  api.py                 API y autenticación
  config.py              Configuración por entorno y .env
  db.py                  SQLite, cola, eventos y bloqueo
  models.py              Modelos de trabajos y estados
  multitank_contract.py  Mapa de nodos y canales
  multitank_models.py    Pasos, condiciones y comandos finales
  multitank.py           Lectura y ejecución OPC UA
  opcua.py               Configuración del cliente OPC UA
  runner.py              Reclamo y ejecución de un trabajo
  celery_app.py          Broker y programación de Beat
  tasks.py               Tarea del worker
  admin.py               Inicialización y recuperación offline
scripts/inspect_opcua.py  Inspección en lectura
examples/multitank-job.json
tests/
compose.yaml
Dockerfile
.env.example
```

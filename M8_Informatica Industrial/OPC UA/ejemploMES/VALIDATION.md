# Validación de la adaptación MultiTanque

Fecha: 29 de octubre de 2026. Versión de aplicación: 0.2.0.

## Resultados actuales

**32 casos aprobados en ejecuciones enfocadas:** 17 del adaptador multitanque,
9 de la API y 6 de persistencia/ejecución. No se ejecutó una batería amplia ni se
añadieron dependencias. Los casos de multitanque se comprobaron con servidores
OPC UA reales sobre sockets locales y SQLite temporal.

- Mapa exacto de los ocho NodeIds numéricos del usuario.
- Consulta de valores, tipos, permisos, calidad y valores sin inicializar.
- Mandos fuera de [0,1], booleanos como mandos, niveles fuera de [0,100],
  variables de condición no permitidas y presupuestos de tiempo inválidos.
- Creación y consulta de programas, idempotencia y conflicto si cambian los pasos.
- Dos trabajos FIFO y ejecución de un programa de dos pasos: subir y bajar nivel.
- CtrlPValve declarado Variant con escritura Double explícita.
- Rechazo de control con Remote=false, FAIL, MAINTENANCE, niveles inválidos o null.
- Pérdida de Remote y fallo del proceso durante un paso; conserva UNCERTAIN.
- Timeout de nivel: puesta a cero en la sesión existente y bloqueo de la cola.
- Respuesta de escritura perdida: una sola orden de arranque, sin reenvío.
- Migración SQLite v1 -> v2 que conserva trabajos y añade program.
- Conservación de validación, autenticación, cancelación, exclusión e idempotencia
  concurrente de la API y el worker originales.

## Servidor del laboratorio

Se consultó exclusivamente en lectura:
`opc.tcp://LABCONTROL-GGG:53530/OPCUA/SimulationServer`.

| Campo | Tipo declarado | Valor observado | Calidad |
|---|---|---|---|
| CtrlBValve | Double | null | Good |
| CtrlBomba | Double | null | Good |
| CtrlPValve | Variant | null | Good |
| CtrlSValve | Double | null | Good |
| NivelTanque1 | Double | null | Good |
| NivelTanque2 | Double | null | Good |
| Remote | Boolean | null | Good |
| State | String | null | Good |

El adaptador final produjo correctamente el diagnóstico con `valid=false` para
los ocho canales. Estos datos no cumplen el preflight de ejecución. El proceso
del laboratorio debe publicar valores válidos antes de utilizar trabajos.
No se enviaron mandos al servidor del laboratorio.

## Límites de esta adaptación

- Docker no está disponible en este equipo; no se levantó Compose ni una pila
  Redis/Beat/worker como procesos separados. Se leyeron correctamente los dos
  YAML de Compose, pero eso no sustituye `docker compose config` ni un despliegue.
- Se validó la sintaxis de Python, TOML y el ejemplo JSON. El script smoke se
  adaptó al nuevo endpoint y eventos de progreso, pero queda para ejecución
  contra la demo completa cuando Docker esté disponible.
- Las pruebas usan el mismo runner del worker. No validan la hidráulica real,
  una pérdida de alimentación física ni los interlocks del equipo.
- La seguridad OPC UA con certificados se conserva sin cambios, pero no se
  ensayó un endpoint cifrado.
- Persiste una advertencia de deprecación de Starlette sobre httpx en el cliente
  de pruebas; no afecta al resultado de los casos ni a la ejecución del MES.

## Registro histórico: entrega genérica original

Los resultados siguientes corresponden a la versión inicial y su protocolo
Ready/Request/CompletedId, no a una prueba adicional de esta adaptación.

Fecha: 29 de octubre de 2026.

## Ejecutado

- Entorno aislado Windows, CPython 3.13.11.
- Instalación de 50 dependencias de ejecución y pruebas desde
  `requirements-test.lock`, con verificación de hashes.
- **22 pruebas aprobadas**. Se utilizaron SQLite temporal y servidores OPC UA
  `asyncua` reales en puertos locales efímeros.
- Importación de la aplicación Celery, registro de la tarea `mes.run_next`,
  configuración de la cola `mes.cell` y programación periódica de Beat.
- Generación del esquema OpenAPI: 8 rutas, con los métodos y modelos declarados.
- Análisis de sintaxis de los 16 archivos Python y lectura correcta del YAML de
  Compose (incluidos anchors) y de `pyproject.toml`. Esto no sustituye a
  `docker compose config` ni a la construcción de la imagen.
- Comprobación adicional del chequeo de arranque OPC UA utilizado por Compose:
  prueba enfocada aprobada contra el simulador.

Cobertura funcional:

| Caso | Resultado |
|---|---|
| Crear/consultar, historial, paginación | Aprobado |
| Validación de datos y autenticación | Aprobado |
| Idempotencia HTTP y conflicto de contenido | Aprobado |
| Altas concurrentes con la misma clave | Aprobado |
| API persiste trabajos sin broker disponible | Aprobado |
| Reclamo concurrente: un solo propietario de celda | Aprobado |
| Ejecución FIFO de dos trabajos contra OPC UA | Aprobado |
| Carrera cancelar/reclamar | Aprobado |
| Bloqueo conserva propietario tras reinicializar Store | Aprobado |
| Resolución manual y rechazo de resolución de RUNNING | Aprobado |
| Timeout después del arranque | UNCERTAIN, sin repetición |
| Respuesta de escritura perdida después de entregar Request | UNCERTAIN, una sola escritura |
| Error PLC y preflight de celda no disponible | UNCERTAIN, sin nuevo arranque |
| Conexión rechazada / NodeIds inexistentes antes de arrancar | FAILED |
| Mapeo explícito de NodeIds | Aprobado |

Comando (desde la carpeta del proyecto, con su entorno Python):

```bash
python -m pytest -q
```

Se observó una advertencia de deprecación de Starlette por el uso de `httpx`
en su cliente de pruebas. No afectó los resultados ni el código de ejecución.
En este equipo se indicó una carpeta temporal dentro del espacio de trabajo
porque la carpeta temporal predeterminada no permitía escritura.

## Límites de lo comprobado

**Docker no está instalado en el equipo de validación.** No se construyó la imagen
ni se levantó Compose, y no se ejecutó una pila completa con Redis/Beat/worker
como procesos separados. No se afirma haber validado ese despliegue.

La prueba OPC UA ejecuta el mismo `runner.run_next` usado por la tarea Celery,
pero no atraviesa un broker. Se entrega `scripts/smoke.py` para verificar la pila
real cuando Docker esté disponible; las instrucciones están en el README.

No se conectó un PLC industrial. La configuración cifrada/certificados está
implementada, pero no se ensayó contra un servidor OPC UA con certificados.
Las pruebas de OPC UA usan el modo de demostración sin cifrado.
Tampoco se simuló un corte eléctrico del sistema de archivos: la recuperación
prueba la persistencia lógica del propietario al abrir de nuevo la misma base.


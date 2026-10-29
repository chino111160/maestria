# Taller 3 · Práctica 2 · Tarea 5 — UaExpert (y lectura de `Presion` de la tarea 7)

Hecho por el estudiante el 14-oct-2026 (≈20:20–21:55, hora local) con UaExpert 2.0.2 sobre Windows. Los resultados salen de las
pantallas de UaExpert y se contrastaron con una lectura independiente del servidor (cliente `asyncua` en un contenedor).

## 1. Instalación

- Descarga: `uaexpert-bin-win64-x86_64-ucrt-v2.0.2-665.zip` (22,2 MB), con la cuenta gratuita de Unified Automation.
- Antes de instalar se comprobó el `.msi` (24 304 KB) en una copia aparte: firma Authenticode **válida**, firmante
  **Unified Automation GmbH** (Bayern, DE; certificado EV de Sectigo, vigente hasta 13-abr-2027).
  SHA256 `9FCA250B84D330DADC3ED7582B39EFA71EC745385F43CC4F4F5FDFF866FDEC0A`.
- En el primer arranque UaExpert creó su certificado de aplicación (Common Name `UaExpert@chino111160`, RSA 2048, Sha256, 5 años,
  clave privada sin contraseña). Con la política None del ejercicio ese certificado no interviene.

## 2. Conexión

Servidor `Lab OPC UA Python` en `opc.tcp://localhost:4840/lab/` (desde el portátil se usa `localhost`, no `172.28.0.21`),
política None, anónimo. El Log mostró `CreateMonitoredItems succeeded [ret = Good]` y `RevisedSamplingInterval=500` (se pidieron
250 ms; el servidor concedió 500).

## 3. Data Access View

Cuatro variables arrastradas desde *Address Space*, todas con `StatusCode Good`:

| Variable | NodeId | Tipo | Valor observado |
|---|---|---|---|
| Nivel | `ns=2;s=Tanque1.Nivel` | Double | cambia cada segundo (26,5; 73,5; 78,4…) |
| Temperatura | `ns=2;s=Tanque1.Temperatura` | Double | 19,5 – 24,3 |
| Valvula | `ns=2;s=Tanque1.Valvula` | Boolean | `true` tras la escritura |
| Presion (tarea 7) | `ns=2;s=PLC1.Presion` | Double | 0,9999…; 1,10; 1,29 (senoide 1 ± 0,5) |

## 4. Escritura

| Intento | Resultado en UaExpert | Comprobación en el servidor |
|---|---|---|
| `Tanque1.Valvula` ← `true` | `Write to node ... succeeded [ret = Good]` (tres escrituras seguidas) | `Valvula = True`, `SourceTimestamp None` (UaExpert escribe sin marca de tiempo: la celda mostraba `Null`) |
| `Tanque1.Nivel` ← 10 | `Write to node ... failed [ret = BadUserAccessDenied]` (09:44 y 09:45 p. m.) | `Nivel = 60,26`, con su marca de tiempo actual: el servidor **no** aceptó la escritura |

La celda de Nivel llegó a mostrar `10`: es el texto tecleado, que UaExpert deja hasta la siguiente notificación; no es un valor del
servidor. El Explorador OPC UA (`localhost:8600`), suscrito al mismo servidor, mostró la Válvula en **ON** tras la escritura de UaExpert.

## 5. Propiedades de `PLC1.Presion` (tarea 7)

| Propiedad | NodeId | Valor leído | DataType |
|---|---|---|---|
| `EURange` | `ns=2;s=PLC1.Presion.EURange` | `Range` con **Low = 0**, **High = 2** | Range |
| `EngineeringUnits` | `ns=2;s=PLC1.Presion.EngineeringUnits` | **`bar`** | String |

Observación: en la norma OPC UA, `EngineeringUnits` de una `AnalogItemType` es una estructura `EUInformation`; aquí `opcua-py` la crea
como una propiedad de texto simple (según la memoria del autor, no se contrastó con la especificación). Sirve para que UaExpert e
Ignition muestren la unidad, pero no es una unidad normalizada.

## 6. Método `Reiniciar()` en UaExpert

Clic derecho sobre `PLC1 → Reiniciar → Call...`: argumentos de salida `Int32 = 1`, resultado
*«Succeeded at 2026-10-14 21:54:44»*; el Log: «The method has only output arguments» y «Call succeeded». Coincide con la llamada
hecha antes desde el Explorador (`CallResponse Good`, «reiniciadas 1»).

## 7. Pendiente

Capturas de pantalla: Data Access View con las tres variables originales (captura 3), el Explorador con la Válvula en ON (4),
y las propiedades `EngineeringUnits`/`EURange` (5) — el estudiante las tiene en pantalla; falta guardarlas como imágenes.

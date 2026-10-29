# Taller 3 · Práctica 2 · Tarea 3 — Endpoints y apertura de sesión

Hecho el 14-oct-2026 con el Explorador OPC UA (`localhost:8600`, pestaña «Cliente asyncua»),
política None, modo None, usuario anónimo, contra `opcua-py` (`opc.tcp://172.28.0.21:4840/lab/`)
y `opc-plc` (`opc.tcp://172.28.0.20:50000`). Los datos salen de la pantalla del Explorador
(diagrama de secuencia y tabla de endpoints), no de una captura de Wireshark.

## 1. Los 8 mensajes de la apertura de sesión (opcua-py)

| # | Sentido | Tipo | Servicio | Resumen | Bytes | Retardo |
|---|---|---|---|---|---|---|
| 1 | cliente → servidor | HEL | Hello | `opc.tcp://172.28.0.21:4840/lab/` | 63 | — |
| 2 | servidor → cliente | ACK | Acknowledge | buffers 65535/65535 | 28 | +1 ms |
| 3 | cliente → servidor | OPN | OpenSecureChannelRequest | Issue · SecurityMode None | 132 | +0 ms |
| 4 | servidor → cliente | OPN | OpenSecureChannelResponse | Good | 135 | +1 ms |
| 5 | cliente → servidor | MSG | CreateSessionRequest | endpoint `opc.tcp://172.28.0.21:4840/lab/` | 293 | +1 ms |
| 6 | servidor → cliente | MSG | CreateSessionResponse | Good | 678 | +2 ms |
| 7 | cliente → servidor | MSG | ActivateSessionRequest | AnonymousIdentityToken | 160 | +1 ms |
| 8 | servidor → cliente | MSG | ActivateSessionResponse | Good | 96 | +1 ms |

Total: 8 mensajes, 1 585 B, unos 7 ms de principio a fin. El retardo de cada fila es el
tiempo desde el mensaje anterior, como lo muestra el diagrama. El orden es el de la lámina 12
de la guía (HEL/ACK → OPN → CreateSession → ActivateSession) y lo fija la norma, no el cliente.

## 2. GetEndpoints (sin abrir sesión)

Tras Hello, Acknowledge y OpenSecureChannel con None, el cliente envía `GetEndpointsRequest`
y cierra el canal con `CloseSecureChannelRequest` (57 B).

| Servidor | Request | Response | Endpoints |
|---|---|---|---|
| opcua-py | 100 B | 608 B | **1** |
| opc-plc | 96 B | 9 043 B | **7** |

Endpoints de opcua-py:

| Política | Modo | Nivel | Tokens de usuario |
|---|---|---|---|
| None | None | 0 | Anonymous · Certificate · UserName |

Endpoints de opc-plc:

| Política | Modo | Nivel | Tokens de usuario |
|---|---|---|---|
| Basic256Sha256 | SignAndEncrypt | 106 | Anonymous · UserName |
| Aes128_Sha256_RsaOaep | SignAndEncrypt | 108 | Anonymous · UserName |
| Aes256_Sha256_RsaPss | SignAndEncrypt | 110 | Anonymous · UserName |
| Basic256Sha256 | Sign | 6 | Anonymous · UserName |
| Aes128_Sha256_RsaOaep | Sign | 8 | Anonymous · UserName |
| Aes256_Sha256_RsaPss | Sign | 10 | Anonymous · UserName |
| None | None | 0 | Anonymous · UserName |

## 3. ¿Por qué opc-plc ofrece 7 endpoints y opcua-py solo 1?

Cada endpoint es una pareja política de seguridad + modo. opc-plc (simulador de Microsoft)
habilita tres políticas cifradas (Basic256Sha256, Aes128_Sha256_RsaOaep y Aes256_Sha256_RsaPss)
y cada una se ofrece en dos modos (Sign y SignAndEncrypt): 3 × 2 = 6, más el endpoint
None/None, que da 7. El nivel de seguridad que anuncia crece con la protección
(0 = ninguna, 6–10 = firma, 106–110 = firma y cifrado).

opcua-py es el servidor propio de 23 líneas del laboratorio: su `server.py` generado fija
el endpoint, el nombre, el URI de aplicación y el namespace, pero no configura ninguna
política de seguridad ni certificado, así que solo anuncia None/None. Esto se dedujo
del código generado visible en el Explorador y quedó **confirmado** después por el registro del propio
contenedor `opcua-py`, que al recibir una petición con seguridad escribe: «Endpoints other than open
requested but private key and certificate are not set» (no hay clave privada ni certificado, por eso
solo ofrece None). No se probó añadiendo una política.

La diferencia de tamaño de GetEndpointsResponse (608 B frente a 9 043 B) es coherente con
esa lectura: cada endpoint cifrado lleva el certificado del servidor, y opc-plc lleva
seis, además del None.

## 4. Lo que se ve para el informe

- Con None/None y acceso anónimo, todo el tráfico de esta tarea viaja en claro: es el
  escenario que se captura en el bloque 4 y se ataca en el bloque 5 de la guía.
- opc-plc sí permite cifrar (Sign y SignAndEncrypt); opcua-py, tal como está, no.
- Avance del bloque 4 (no hecho aquí): conectar a opc-plc con Basic256Sha256 + SignAndEncrypt
  y comparar la pestaña Mensajes (solo cabeceras visibles).

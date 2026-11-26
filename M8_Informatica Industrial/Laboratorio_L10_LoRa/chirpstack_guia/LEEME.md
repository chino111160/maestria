# ChirpStack v4 propio, según la guía «Lab LoRaWAN ChirpStack» (manual, cap. 11)

Despliegue de la **Parte II** de `../Guia_Lab_LoRaWAN_ChirpStack.pdf`, págs. 153–156: cinco contenedores con `docker run` en la red `iot_net`, con los mismos nombres y puertos que la Tabla 11.8 y el gateway en modo **Packet Forwarder** (Semtech UDP 1700). En PowerShell:

```powershell
.\desplegar.ps1              # us915_0 = sub-banda 1, como la guía
.\desplegar.ps1 -Estado      # docker ps + logs  (Tabla 11.8)
.\desplegar.ps1 -Parar       # borra los 5 contenedores; los volúmenes postgresqldata y redisdata se conservan
.\desplegar.ps1 -Region us915_1   # sub-banda 2, si gateway y nodos se quedan en la 2
```

Si PowerShell responde que «la ejecución de scripts está deshabilitada», lánzalo así: `powershell -ExecutionPolicy Bypass -File .\desplegar.ps1 -Estado`. La directiva de ejecución solo cambia para ese comando.

**Tramas de «LoRaWAN frames» a CSV**, con hora, frecuencia, SF/BW, RSSI, SNR, FCnt y PHYPayload: `..\.venv\Scripts\python.exe tramas_redis.py ..\resultados\tramas_<fecha>.csv`. Redis solo guarda las últimas, así que hay que exportarlas al acabar cada sesión.

| Contenedor | Imagen | Puerto en el PC |
|---|---|---|
| `postgres` | postgres:14-alpine | — |
| `redis` | redis:7-alpine | — |
| `mi_mqtt` | eclipse-mosquitto:2 | 1883 |
| `chirpstack-gateway-bridge` | chirpstack/chirpstack-gateway-bridge:4 | 1700/udp |
| `chirpstack` | chirpstack/chirpstack:4 | 8080 (web, admin/admin) |

## Desplegado y probado el 25-nov-2026
- Los cinco contenedores están *Up* y sin errores en el log.
- ChirpStack se suscribe a `us915_0/gateway/+/event/+`.
- Un PUSH_DATA falso a `192.168.8.240:1700` (`../pasarela_real/prueba_udp1700.py`) llega a ChirpStack. Lo rechaza con «Object does not exist» porque esa pasarela no está registrada, que es lo esperado.
- La web responde en el puerto 8080.
- **En el laboratorio, 25-nov, de 19:40 a 20:45:**
  - Quedaron registrados la pasarela `40d63cfffe8411db`, el perfil `Heltec V3 us915_0`, la aplicación «Heltec reales» y `nodo2`, con la AppKey verificada.
  - Tramas reales de radio llegaron a ChirpStack: un *uplink* de `nodo2` y JoinRequest de nodos de otros grupos.
  - **No hubo join propio.** La pasarela es compartida y otros grupos la devolvían a `192.168.8.101` a los 3–5 minutos. Hace falta **un turno pactado de unos 10 minutos** (pasos 2.3, 3 y 5 de abajo).

## Diferencias con la guía (erratas y ajustes)
| Guía | Aquí | Por qué |
|---|---|---|
| Comandos de bash (`$(pwd)`, `\`, `cat << EOF`) | `desplegar.ps1` | Son los mismos `docker run`, escritos para PowerShell en Windows |
| `-p 1700:1700/udp` sin `\` al final | corregido | Así, el comando de la guía se corta en esa línea |
| `bind="0.0.0.0:1700"` | `udp_bind=` | Nombre correcto de la clave; el valor por defecto ya era ese |
| Tabla 11.8 y Listado 11.6: «3001» en modo UDP | 1700 | 3001 es el de Basic Station |
| `init.sql` solo con `pg_trgm` | `pg_trgm` + `hstore` | Igual que la inicialización del repositorio oficial |
| `secret` de la plantilla | aleatorio en `.secreto_api` (fuera de git) | La plantilla dice «you-must-replace-this» |
| `eclipse-mosquitto` (última) | `eclipse-mosquitto:2` | Ya estaba descargada; versión fija |
| — | espera a PostgreSQL | Si no, ChirpStack falla una vez al arrancar y se reinicia |

La plantilla viene del repositorio oficial clonado en `chirpstack-docker/` (commit 91a7826, fuera de git). La copia adaptada está en `configuration/`.

## En el laboratorio (con la pasarela HT)
> **La pasarela es común.** Redirigirla deja sin red a los demás grupos, que la recuperan en minutos. **Pacta un turno** con el docente o con los grupos. Si deja de llegar tráfico, mira primero en `192.168.8.1` a qué servidor apunta.

1. **PC en la red de la pasarela.** Conéctate a su Wi-Fi (`HT-M7603-11DB`, la común) y anota tu IP con `ipconfig`. El 25-nov era `192.168.8.240`.
2. **Web de la pasarela, `http://192.168.8.1`.** **Antes de tocar nada, haz una foto de la configuración**: hoy apunta al servidor del docente, `192.168.8.101`, en la sub-banda 2. Después:
   - modo **Packet Forwarder**;
   - servidor = IP del PC, puertos *up* y *down* = **1700**;
   - región **US915, Channels 0-7,64** (sub-banda 1, la de la guía).
3. **Nodos:** con el registrador abierto, escribe `sb 1`. El nodo la guarda y se reinicia.
4. **ChirpStack, `http://localhost:8080`:**
   1. Tenants → Add.
   2. Regions: comprueba que aparece `us915_0`.
   3. Gateways → Add → ID `40d63cfffe8411db`, y espera a verlo *Online*.
   4. Device profile: US915, *Region configuration* `us915_0`, **MAC 1.0.4** y OTAA. La guía dice 1.0.3 para su sketch; el firmware de los nodos (RadioLib) es 1.0.4.
   5. Códec: el de la trama de 9 B del L10, en `../Practicas-Banco-Deet/tablero/run/pc/l10/decodificador.js`.
   6. Application → nodos `nodo2` (`1051DBFFFE51B28C`) y `nodo1` (`9C139EFFFEA07124`) con su AppKey (ver `../nodos_pio/credenciales/`). JoinEUI `70B3D57ED0000010`.
5. **Verificación de la guía:** Devices → nodo → **LoRaWAN frames**. Deben salir el JoinRequest, el JoinAccept y los *uplinks* con FCnt creciente; de ahí sale la Tabla 11.9. Para la prueba de ADR, el nodo arranca con ADR encendido (`adr` lo reactiva): aléjalo, mira cómo cambia «Device data-rate usage» y avisa al docente.
6. **Registro automático:** `..\.venv\Scripts\python.exe ..\reto2_registro.py --host 127.0.0.1 --punto "..." --a 1051DBFFFE51B28C --gw 40d63cfffe8411db`. Usa el broker `mi_mqtt`, publicado en el 1883 del PC.

## Al terminar (si usaste la pasarela común)
1. Devuelve la pasarela a la configuración **que use el curso ese día**. El 25-nov ya era `192.168.8.101` con **Channels 0-7,64** (sub-banda 1); el 19-nov era 8-15,65. Mírala antes de cambiarla.
2. Deja los nodos en esa misma sub-banda (`sb 1` o `sb 2`).
3. Comprueba con el docente que la pasarela vuelve a estar *online* en su servidor.
4. Para usar otra vez el puerto 1700 con la pila `l10` del banco: `.\desplegar.ps1 -Parar` y luego el comando de `../pasarela_real/LEEME.md`.

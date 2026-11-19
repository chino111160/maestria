# Reto 2 — Dos Heltec V3 y una pasarela HT reales en tu ChirpStack

Reto **presencial** de la práctica L10 (láminas 50–54 del PDF del banco 3D). Aquí queda lo que se puede dejar listo antes: el firmware de los nodos y el registrador de medidas. **Lo que NO se ha hecho** (necesita el hardware): subir el firmware a las placas, configurar la pasarela HT, medir los cuatro puntos y rellenar la tabla.

> Según la lámina 54, quien solo tiene la pasarela virtual no hace el Reto 2. Se hace con: 1 pasarela Heltec HT, 2 Heltec V3 de 915 MHz con antena y el PC con Docker en la LAN del laboratorio.

## Qué hay en esta carpeta
| Archivo | Para qué |
|---|---|
| `platformio.ini`, `src/main.cpp` | Firmware del nodo: OTAA, US915 sub-banda 2, DR0 (SF10), ADR apagado, FPort 1, la misma trama de 9 B del banco virtual. **Compila** (RadioLib 7.8.1, 13 % de flash); **no se ha probado en una placa**. |
| `src/claves.ejemplo.h` | Plantilla de claves. Cópiala a `src/claves.h` (en `.gitignore`) y pon el DevEUI y la AppKey de **cada** placa. |
| `PLAN_laboratorio.md` | Plan del día del reto: preparación en casa, pasarela, unión, cuatro puntos, evidencia y qué hacer al volver |
| `../reto2_registro.py` | Escucha el MQTT del ChirpStack y escribe una fila por nodo y punto en `tabla_reto2.csv`. Probado solo con el banco virtual (formato de los eventos). |

## Antes de energizar (lámina 51)
Antena de 915 MHz en la pasarela **y** en cada Heltec: un SX1262 sin antena se daña.

## 1. Abrir el puente de pasarelas a la LAN
El servicio `chirpstack-gateway-bridge` de la pila `l10` hoy vive solo en la red interna. En `tablero/run/pc/l10/docker-compose.yml` añade, dentro de ese servicio (por ejemplo debajo de `restart: unless-stopped`):

```yaml
    ports: ["1700:1700/udp"]
```

y relánzalo (el bridge ya escucha en `0.0.0.0:1700`):

```bash
docker compose -p l10 up -d chirpstack-gateway-bridge
```

Firewall de Windows (PowerShell **como administrador**):

```powershell
New-NetFirewallRule -DisplayName "LoRa UDP 1700" -Direction Inbound -Protocol UDP -LocalPort 1700 -Action Allow
```

## 2. Pasarela HT
En su web: región **US915**, sub-banda **2** (canales 8–15 y 65), servidor = **IP del PC en la LAN**, puertos up/down **1700**. En ChirpStack (`http://localhost:8089`) → Gateways → Add gateway con su Gateway EUI (etiqueta o web de la HT). En menos de 1 min debe salir **online**.
Si no sale: `docker compose -p l10 logs -f chirpstack-gateway-bridge`. Sin `PUSH_DATA` de su EUI es red o firewall; con `PUSH_DATA` revisa la región `us915_1`.

## 3. Registrar los dos nodos
En ChirpStack, aplicación `banco-l10`, crea `nodo-a` y `nodo-b` con el **perfil de dispositivo copia del del banco** (MAC 1.0.4 y el mismo códec). Anota el DevEUI de cada uno y genera su AppKey. **No pegues la AppKey en chats, informes ni capturas** (como mucho, los últimos 4 dígitos).

## 4. Firmware
```bash
cd reto2_nodo
cp src/claves.ejemplo.h src/claves.h      # edita DEV_EUI y APP_KEY de CADA placa
..\.venv\Scripts\python.exe -m platformio run -t upload      # una placa a la vez
..\.venv\Scripts\python.exe -m platformio device monitor
```
- Con un solo nodo enchufado a la vez, para no subir el programa a la placa equivocada.
- `INTERVALO_S` es 60 s por defecto (para medir un punto en 5 min); en uso normal serían 600 s. A 60 s el ciclo de trabajo es 0,62 % (cumple el 1 %), pero **supera los 30 s/día de uso justo** de una red pública (no aplica a tu ChirpStack propio).
- `POTENCIOMETROS 1` lee GPIO2 («A0», temperatura) y GPIO3 («A1», nivel). **No sé si las placas los tienen conectados.** Si no, compila con `-DPOTENCIOMETROS=0`: manda 350 y 550 cuentas fijas (34,2 °C y 53,7 %), que **no son medidas** y hay que decirlo en el informe.
- Sin reloj: la marca de tiempo es `millis()/1000` desde el arranque, no hora real. Dilo en el informe.
- **DevNonce:** el firmware guarda nonces y sesión en la memoria no volátil, así que un reinicio recupera la sesión. Si aun así ChirpStack rechaza el join, usa «Flush OTAA device nonces» en el dispositivo. La recuperación de sesión **no se ha probado**.
- Los nodos P2P de las Partes 0 (`p2p_nodo`) y estos usan los mismos pines de la Heltec V3 (NSS 8, DIO1 14, RST 12, BUSY 13); al volver a P2P hay que subir de nuevo ese programa.

## 5. Medir los cuatro puntos (lámina 54)
Para cada punto, con los dos nodos en su sitio y la pasarela HT puesta:

```bash
..\.venv\Scripts\python.exe ..\reto2_registro.py --punto "P1 junto a la pasarela (3 m)" --duracion 300 ^
   --a <DevEUI nodo-a> --b <DevEUI nodo-b> --gw <Gateway EUI de la HT>
```
Puntos: junto a la pasarela (3 m) · mismo laboratorio (10 m) · pasillo, tras una pared · otro piso o exterior. Anota la distancia real con una cinta. `--gw` filtra para quedarte con lo que oyó la pasarela real y no la virtual. El script avisa si el RSSI llega a −30 dBm o más: **no pegues el nodo a la antena** (a menos de 1 m satura).

Las pérdidas salen de los huecos de FCnt (no cuentan lo perdido antes del primero ni después del último). Con 5 envíos por punto la incertidumbre es enorme: sube `--duracion` si hay tiempo.

## 6. Qué entregar y qué comparar
Lo revisa el docente (el autocorrector solo mira el banco virtual): pasarela HT online, `nodo-a` y `nodo-b` unidos por OTAA en la sub-banda 2, ascendentes decodificados (temperatura y nivel), tabla de los cuatro puntos y capturas con la AppKey oculta.

**Compara** lo que predijo el banco virtual en P1–P3 (RSSI −22, −85 y −116 dBm; modelo de pérdidas propio del banco) con lo medido en el aire real, y explica la diferencia (propagación real: multitrayecto, paredes, antenas y potencia reales, frente al modelo del banco). Al tener los datos, mételos en la sección «Medidas de campo y retos» del informe (`informe_ieee/Informe_L10_LoRa_IEEE.tex`, `\pend` del Reto 2).

## Pendiente de confirmar
- Que las placas son Heltec V3 (el firmware de fábrica lo hizo otra persona; la tarjeta de pines coincide con la del proyecto P2P, que sí funciona).
- Que la HT, su IP y el Gateway EUI estén disponibles el día del reto, y qué IP del PC en la LAN usará.
- Valores del informe marcados `[verificar]`.

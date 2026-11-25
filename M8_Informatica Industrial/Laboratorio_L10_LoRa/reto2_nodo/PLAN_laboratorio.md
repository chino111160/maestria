# Plan para el laboratorio: Reto 2 de la L10 (dos Heltec V3 y la pasarela HT reales)

Reto presencial de la práctica L10 (láminas 50–54 del PDF del banco 3D). Lo que pide la lámina 54, y lo que revisa el docente: pasarela HT *online* en ChirpStack, `nodo-a` y `nodo-b` unidos por OTAA en la sub-banda 2, ascendentes decodificados (temperatura y nivel), **tabla de los cuatro puntos** (RSSI, SNR y pérdidas por FCnt de cada nodo) y capturas con la AppKey oculta (como mucho, los últimos 4 dígitos). Además hay que **comparar con lo que predijo el banco virtual** en P1–P3 (−22, −85 y −116 dBm) y explicar la diferencia.

Marca de confianza: lo que viene de la guía o de este `LEEME.md` no lleva marca. Lo que es **deducción mía** lleva *(mío, sin probar)*. El firmware de `src/main.cpp` **compila pero nunca se ha probado en una placa**, y la recuperación de sesión tampoco.

> Si no hay pasarela HT disponible el día del reto, la lámina 54 dice que quien solo tiene la virtual no lo hace. Confirma antes con el docente que la HT, su IP y su Gateway EUI estarán ahí.

> **Actualización 25-nov-2026: este plan quedó superado en parte.** En el laboratorio real (19-nov) el docente usa **una sola pasarela común**, ya registrada en su ChirpStack (`192.168.8.101:8089`), y **su firmware** (`../NodoHeltecL10/NodoHeltecL10.ino`). Cada estudiante trabaja en su propio tenant y **no registra la pasarela**. Así que sobran los pasos 0 (puente 1700, cortafuegos, `reto2_nodo/src/main.cpp`), 2 y 3 de este plan. Siguen valiendo los puntos, la evidencia y la comparación con el banco. Las herramientas para ese día están en `../LEEME.md`, sección «Laboratorio del 25-nov-2026».

## 0. En casa, antes de salir (nada de esto necesita el hardware)

- [ ] **Abrir el puente a la LAN.** En `Practicas-Banco-Deet/tablero/run/pc/l10/docker-compose.yml`, dentro del servicio `chirpstack-gateway-bridge`, añadir `ports: ["1700:1700/udp"]`, y relanzar: `docker compose -p l10 up -d chirpstack-gateway-bridge`.
- [ ] **Regla del cortafuegos** (PowerShell como administrador): `New-NetFirewallRule -DisplayName "LoRa UDP 1700" -Direction Inbound -Protocol UDP -LocalPort 1700 -Action Allow`.
- [ ] **Registrar `nodo-a` y `nodo-b`** en ChirpStack (`http://localhost:8089`, aplicación `banco-l10`) con el perfil de dispositivo copia del del banco (MAC 1.0.4, mismo códec). Anotar el DevEUI de cada uno y **generar su AppKey** (no pegarla en chats ni informes).
- [ ] **Preparar las claves de cada placa:** copiar `src/claves.ejemplo.h` a `src/claves.h` (ya está en `.gitignore`) y poner DevEUI y AppKey. Es un par **distinto por placa**: compilar y subir una placa a la vez *(mío)* y rotular cada placa con A o B.
- [ ] **Compilar** en casa: `..\.venv\Scripts\python.exe -m platformio run` dentro de `reto2_nodo/`.
- [ ] **Elegir la carga:** si las placas no tienen los potenciómetros conectados, compilar con `-DPOTENCIOMETROS=0` (manda 350 y 550 cuentas fijas = 34,2 °C y 53,7 %, que **no son medidas**; hay que decirlo en el informe).
- [ ] **Escribir antes de medir tus predicciones** para P1–P4 (RSSI esperado en cada punto). Sin esto la comparación con el banco pierde valor.
- [ ] **Llevar:** las dos Heltec V3 con antena de 915 MHz, la pasarela HT con su antena y su fuente, cables USB, un adaptador de red o cable para la LAN, **cinta métrica**, y cuaderno para anotar distancia, altura y orientación de cada punto.
- [ ] Docker en marcha: `docker compose -p l10 ps` con ChirpStack y el bridge *Up*. (Cuesta memoria: al terminar, `iniciar.cmd parar`.)

**Aviso de las placas** *(mío, a partir de lo que ya hay en el vault)*: las dos Heltec hoy llevan el firmware P2P propio (`p2p_nodo`). Al subir este firmware lo sobrescribes; para volver a P2P hay que subir de nuevo ese programa. Del nodo 1 hay copia de seguridad de su firmware LoRaWAN original en `backup_firmware/` (no versionada).

## 1. Seguridad antes de energizar (lámina 51)

**Antena en la pasarela y en cada Heltec antes de darles corriente.** Un SX1262 sin antena se daña.

## 2. Pasarela HT online (≈15 min)

1. En la web de la HT: región **US915**, sub-banda **2** (canales 8–15 y 65), servidor = **IP del PC en la LAN del laboratorio** (`ipconfig`), puertos *up* y *down* **1700**.
2. En ChirpStack → Gateways → *Add gateway* con el **Gateway EUI** de la HT (etiqueta o su web). En menos de 1 min debe salir **online**.
3. Si no sale: `docker compose -p l10 logs -f chirpstack-gateway-bridge`. Sin `PUSH_DATA` de su EUI es red o cortafuegos; con `PUSH_DATA` revisa que la región sea `us915_1`.
4. **Anota el Gateway EUI**: lo necesitas para `--gw` al medir.

## 3. Subir el firmware y unir los nodos (≈20 min)

1. **Un nodo enchufado a la vez**, para no subir las claves de A a la placa B.
2. Desde `reto2_nodo/`: `..\.venv\Scripts\python.exe -m platformio run -t upload`, y luego `... platformio device monitor` (115200).
3. Éxito: el nodo se une por OTAA y el monitor muestra los envíos; en ChirpStack, el dispositivo aparece con su ascendente decodificado (temperatura y nivel).
4. Si el *join* es rechazado: `Flush OTAA device nonces` en el dispositivo (RadioLib reinicia el contador tras un reset), y revisa DevEUI y AppKey. **Un nodo, un par de claves**.
5. Repetir con la placa B. **Evidencia:** captura de ambos dispositivos unidos y de un ascendente decodificado, con la AppKey oculta.
6. *(mío, sin probar)* Después de unirse, **reiniciar una placa** y ver si recupera la sesión sin nuevo *join*: el firmware dice que lo hace, pero nunca se probó. Si falla, anótalo en el informe y usa el *flush*.

## 4. Medir los cuatro puntos (≈10 min por punto: 5 de medida más desplazamiento)

Hay que mantener los nodos **encendidos** al moverlos *(mío)*: así conservan la sesión y no repiten el *join*. La pasarela y el PC se quedan fijos en el laboratorio; los nodos son los que se mueven y la tabla se arma en el servidor.

Puntos de la lámina 54:

| Punto | Dónde | Dato que no hay que olvidar |
|---|---|---|
| P1 | Junto a la pasarela (3 m) | **No pegar el nodo a la antena**: a menos de 1 m el RSSI satura (≥ −30 dBm) |
| P2 | Mismo laboratorio (10 m) | Distancia real con cinta |
| P3 | Pasillo, tras una pared | Material y número de paredes |
| P4 | Otro piso o exterior | Distancia, y qué hay en medio |

En cada punto, con los dos nodos en su sitio:

```powershell
..\.venv\Scripts\python.exe ..\reto2_registro.py --punto "P1 junto a la pasarela (3 m)" --duracion 300 `
   --a <DevEUI nodo-a> --b <DevEUI nodo-b> --gw <Gateway EUI de la HT>
```

- `--gw` filtra para quedarte con lo que oyó **la pasarela real** y no la virtual del banco.
- El script avisa si el RSSI llega a −30 dBm o más.
- El intervalo de envío es de 60 s, así que 300 s dan **unos 5 envíos por nodo**: la incertidumbre es enorme. Si hay tiempo, `--duracion 600` (≈10 envíos) *(mío)*.
- Las pérdidas salen de los huecos de FCnt (no cuentan lo perdido antes del primero ni después del último).
- Para cada punto anota **a mano**: distancia con cinta, altura de las antenas, orientación y quién estaba cerca.

El resultado de cada punto se agrega a `tabla_reto2.csv`.

## 5. Evidencia a dejar antes de irte

| Qué | Para qué |
|---|---|
| Foto del montaje (pasarela, nodos y antenas) | Entregable de campo |
| Captura de la HT *online* en ChirpStack | Lo que revisa el docente |
| Captura de `nodo-a` y `nodo-b` unidos y con un ascendente decodificado | Ídem. **AppKey oculta** (solo los últimos 4 dígitos) |
| `tabla_reto2.csv` con los cuatro puntos | La tabla de la lámina 54 |
| Cuaderno: distancia, altura y orientación por punto | Sin esto no se puede defender la comparación |
| Tus predicciones escritas **antes** de medir | Base de la comparación con el banco |

## 6. Cuando pase algo imprevisto

- **La HT no sale online:** red o cortafuegos (¿entra el UDP 1700 en el adaptador del laboratorio?) o región distinta de `us915_1`.
- **El *join* no ocurre:** DevEUI o AppKey de otra placa, *Flush OTAA device nonces*, o la pasarela en otra sub-banda.
- **El `.ino` de una placa se subió a la otra:** cada una debe tener sus propias claves; vuelve a subir con las claves correctas.
- **RSSI ≥ −30 dBm:** el nodo está demasiado cerca de la antena; aléjalo.
- **Sin ascendentes en el punto:** revisa que el nodo siga encendido y que `--gw` sea el EUI de la HT, no el de la virtual.
- **Potenciómetros sin conexión:** compila con `-DPOTENCIOMETROS=0` y dilo en el informe.

## 7. Al volver

1. Pasar `tabla_reto2.csv`, capturas y fotos a una carpeta de evidencias.
2. **Comparar con el banco virtual:** el banco predijo RSSI de −22, −85 y −116 dBm en P1–P3 con su modelo de pérdidas. Explica la diferencia con lo medido: multitrayecto, paredes, antenas y potencia reales frente al modelo.
3. Meter los datos en la sección «Medidas de campo y retos» del informe (`informe_ieee/Informe_L10_LoRa_IEEE.tex`, marcas `\pend` del Reto 2). **Lo que no se hizo, dilo con el motivo**; no rellenes con lo que «debería salir».
4. Si el informe se reemplaza en la web, **solo cuando lo pidas y tras confirmarlo**: la tarjeta no permite quitar una entrega, solo reemplazarla. Recuerda que la tarjeta cierra el sábado 21-nov a las 09:00.
5. Volver a subir el firmware P2P a las placas si vas a retomar el taller P2P, y apagar el banco virtual (`iniciar.cmd parar`).

## Preguntas abiertas (a resolver antes o durante)

- ¿La HT, su IP y su Gateway EUI estarán disponibles ese día?
- ¿Las placas son Heltec V3? (el firmware de fábrica lo hizo otra persona; la tarjeta de pines coincide con la del proyecto P2P, que sí funciona).
- ¿Tienen los potenciómetros conectados?
- ¿Qué IP del PC se usará en la LAN del laboratorio?

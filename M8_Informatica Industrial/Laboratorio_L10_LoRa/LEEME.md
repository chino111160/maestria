# Laboratorio L10 (LoRa / LoRaWAN) — nodos y herramientas

## Qué hay aquí
| Elemento | Para qué |
|---|---|
| `ii-l10-guia-v2.pdf` | Guía oficial de la práctica L10 (29 págs.); resumen en `wiki/entidades/guia-l10-lorawan-oficial.md` |
| `.venv/` | Entorno de Python con `meshtastic`, `pyserial` y `esptool` (no se versiona) |
| `leer_nodo_at.py` | Lee el mensaje de arranque del nodo por el puerto serie y hace consultas de solo lectura; **oculta las claves** (AppKey, NwkSKey, AppSKey). Opción `--reset` = reinicio normal |
| `backup_firmware/` | **Copia completa de la memoria flash (8 MB) del nodo 1** — NO se versiona (`.gitignore`) |

## El nodo 1 (4-nov-2026)
- Chip **ESP32-S3** (QFN56, rev v0.2), **8 MB de flash**, MAC `9c:13:9e:a0:71:24`, puente USB **CP2102** → puerto COM3.
- Firmware: **LoRaWAN US915 Clase A, OTAA**, compilado con Arduino-ESP32 (IDF 5.5.4, 31-mar-2026) y la biblioteca LoRaWAN de **Heltec** (las cadenas del binario la nombran). Mensajes de arranque en español: lo preparó alguien del curso o del laboratorio.
- Particiones: `nvs`, `otadata`, `app0`, `app1`, `spiffs`, `coredump` (disposición estándar de 8 MB).
- Máscara de canales `…00FF` (parece sub-banda 1); el laboratorio usa la sub-banda 2 (canales 8–15). **Sin confirmar** cómo se interpreta el formato.

## El nodo 2 (4-nov-2026)
- Mismo chip (**ESP32-S3** QFN56 rev v0.2, 8 MB de flash) y mismo puente CP2102 (COM3; los dos puentes comparten el número de serie USB `0001`, por eso Windows los ve como el mismo dispositivo: se distinguen por la **MAC `10:51:db:51:b2:8c`**; la del nodo 1 es `9c:13:9e:a0:71:24`).
- Firmware **distinto**: no hace LoRaWAN. Al arrancar emite `TX #1 -> 21.4,1`, `TX #2 -> 31.8,2`… (un valor y un contador) cada pocos segundos: parece un programa de **transmisión periódica** (compilado el 30-sep-2025 con Arduino-ESP32, IDF 5.5.1; también usa la biblioteca de Heltec). No respondió a comandos AT.
- Misma disposición de particiones que el nodo 1.

### Observación del nodo 2 por el puerto serie (180 s, `observacion_nodo2.csv`, script `observar_nodo.py`)
- 87 líneas `TX #n -> valor,contador` sin ningún salto de numeración (1 a 87). **Intervalo ≈ 2,05 s** (mín. 2,017, máx. 2,237, desv. 0,058).
- El valor oscila entre **18,0 y 34,5** (70 valores distintos de 87; parece un número aleatorio que simula una temperatura) y el segundo campo es el mismo contador.
- **No imprime nada más**: ni RSSI, ni confirmaciones, ni errores, ni la frecuencia o el SF que usa.
- En el binario del nodo 2 aparece la constante **915 000 000** (915 MHz) y en el del nodo 1 las frecuencias estándar de LoRaWAN US915 (902,3 y 923,3 MHz). Es una pista, no una prueba, de que el nodo 2 está pensado para 915 MHz.
- El intervalo de ≈2,05 s es compatible con una espera de 2 s más un tiempo de transmisión de unos 50 ms, lo que corresponde a SF7 con paquetes cortos (la clase da 62 ms para 11 B). Es una inferencia sin comprobar.
- **Sin confirmar**: que el nodo 2 transmita realmente por radio (podría solo imprimir).

## Firmware P2P propio (`p2p_nodo/`, PlatformIO)
Un solo programa (`src/main.cpp`) para los dos nodos, con dos versiones: `rx` (receptor; escanea SF 7–12 × BW 125/250/500 × sync 0x12/0x34 a 915 MHz hasta oír un paquete con CRC correcto, luego fija los parámetros y registra RSSI, SNR y paquetes perdidos) y `tx` (transmite `n,valor` cada 2 s). Parámetros ajustables por serie: `SET FREQ|SF|BW|SYNC|PWR`, `SCAN`, `STATUS`, `RESET`, `ROLE TX|RX`. Usa RadioLib (SX1262) y los pines de la Heltec WiFi LoRa 32 V3.
- Compilar: `..\.venv\Scripts\pio.exe run -e rx -e tx` (la primera vez descarga ~1 GB). Cargar: `pio run -e tx -t upload --upload-port COM3`. **Confirmar la MAC del nodo antes de cargar.**
- **Compilado: las dos versiones, sin errores** (451 KB, 13,5 % de la flash).
- **Cargado en el nodo 2 (versión `tx`) el 4-nov-2026**: el radio SX1262 arrancó a la primera con esos pines (confirma que la placa es de la familia Heltec V3); transmite `n,valor` cada ≈2,05 s con **43–44 ms en el aire** a SF7 / BW125 / 915 MHz. **El firmware original del nodo 2 está en `backup_firmware/nodo2_flash_completa_8MB.bin`** (restaurar con el comando de abajo).
- **Cargado en el nodo 1 (versión `rx`) el 4-nov-2026**, tras confirmar su MAC. Su firmware LoRaWAN original está en `backup_firmware/nodo1_flash_completa_8MB.bin`.
- **Enlace comprobado entre los dos nodos (nodo 2 TX → nodo 1 RX)**: el receptor fijó SF7 / 125 kHz / 915 MHz / sync 0x12 en el primer intento y recibió todos los paquetes seguidos (0 perdidos, 0 CRC malos en las pruebas). Con los nodos muy cerca: RSSI de −36 a −56 dBm, SNR 12–13,5 dB, error de frecuencia −116 a −178 Hz.
- Formato de salida del receptor: `RX,ms,seq,carga,largo,rssi_dBm,snr_dB,error_frec_Hz,freq_MHz,SF,BW_kHz` (11 columnas; la coma de la carga se cambia por `;`). El comando `STATUS` responde.
- **Ajustes guardados (4-nov-2026)**: cada `SET ...` y cada `ROLE ...` se guardan solos en la memoria del nodo (NVS, espacio de nombres `l10`) y se cargan al arrancar. Con ajustes guardados el receptor **no escanea**: usa los guardados. Comandos nuevos: `SAVE` (guardar lo actual, p. ej. tras un `SCAN`) y `DEFAULTS` (borra lo guardado y vuelve a 915 MHz / SF7 / 125 kHz / sync 0x12 / 10 dBm). `STATUS` muestra `ajustes_guardados=SI/NO`. Probado en el nodo 1 (rx): `SET SF 9` → reinicio → sigue en SF9 sin escanear → `DEFAULTS` → reinicio → vuelve a SF7 y escanea. Se comprobó contra la copia de seguridad que la memoria NVS conserva idénticos 3 685 de los 3 686 bytes originales. **Cargado también en el nodo 2 (versión `tx`) tras confirmar su MAC; probado con reinicios reales: `SET SF 9` → reinicio → sigue transmitiendo en SF9 (131–132 ms en el aire, frente a 123,9 ms calculados) → `DEFAULTS` → vuelve a SF7 (43–44 ms).** Los dos nodos quedaron en valores de fábrica (915 MHz, SF7, 125 kHz).
- **Límites**: **la pantalla OLED funciona** (foto del usuario del 4-nov: el nodo TX muestra `TX SF7 BW125 / 915.0 MHz sync 12 / enviados: 172` y el RX `RX SF7 BW125 / rx:263 perd:0 / RSSI -5 SNR 13.0`, con los nodos pegados); los nodos **siguen encendidos con USB desconectado, así que tienen batería interna** y el programa no tiene función de apagado; solo se probó a muy corta distancia y con SF7; el receptor solo escanea con SF 7–12, BW 125/250/500 y sync 0x12/0x34 a 915 MHz.

## Registro y análisis de las medidas de la Parte 0
| Script | Qué hace |
|---|---|
| `registrar_enlace.py` | Con el **receptor** conectado, mide UN punto: guarda cada paquete en `mediciones_raw.csv` y una fila-resumen (RSSI medio/mín/máx/desv., SNR, **PDR por numeración y por tiempo**, SF, BW…) en `tabla_medidas.csv`. Ejemplo: `python registrar_enlace.py --puerto COM3 --punto 3 --distancia 400 --sf 9 --obstaculo no --duracion 90 [--azimut 95]`. `--tipo prueba` para medidas que no deben entrar en el informe; `--ajustar-rx --sf N` configura solo el receptor |
| `analizar_medidas.py` | Lee `tabla_medidas.csv` y escribe en `resultados/`: tabla (`.md` y `.tex`), `fig_rssi_snr_distancia.png`, `fig_pdr_distancia.png`, `mapa_cobertura.png`, `presupuesto_enlace.csv` y `resumen.txt` (ajuste log-distancia, perdida por obstáculo, margen de desvanecimiento y alcance estimado por SF) |
| `generar_demo_simulado.py` | Genera `demo_SIMULADO/` con datos **inventados** para probar el analizador. **No son medidas.** |

Probado: el registrador con el enlace real (12 paquetes, PDR 100 %, RSSI −42 dBm, nodos juntos) y el analizador con los datos simulados. El analizador se probó con las medidas reales del 8-nov-2026 (100–335 m); hubo que corregirle un fallo con las filas sin recepción. Con pocos puntos usa `--pl1-fijo 31.7` (el ajuste libre da un PL(1 m) sin sentido físico). Unifica solo la etiqueta de obstáculo de un mismo punto físico y avisa en `resumen.txt`.

**Supuestos del presupuesto de enlace (revisar antes de entregar):** ganancias de antena de 2 dBi cada una (no medidas, se ajustan con `--g-tx/--g-rx`); sensibilidades del SX1262 y umbrales de SNR **de memoria** (verificar en la hoja de datos); potencia del transmisor 10 dBm; el RSSI es el del paquete que informa el SX1262; el alcance es una extrapolación del modelo ajustado y es solo orientativo. El PDR por numeración no cuenta los paquetes perdidos antes del primero y después del último recibidos (es optimista si el enlace es marginal); el PDR por tiempo usa el intervalo real del transmisor, que NO es fijo: 2 s de espera + el tiempo en el aire (≈2,04 s en SF7, ≈2,13 s en SF9, ≈3,0 s en SF12; se calcula solo y se puede forzar con `--intervalo`).

## Guía de estudio (`guia_estudio/Guia_estudio_LoRa.pdf`, 2 págs.)
Resumen para principiantes: parámetros de LoRa (SF, BW, CR) con tabla de duración de símbolo, velocidad, tiempo en el aire, SNR mínimo y sensibilidad; RSSI, SNR y PDR; esquema de LoRaWAN, ADR, OTAA y clases A/B/C; fórmulas clave; **seis ejemplos resueltos de presupuesto de enlace** (sensibilidad, espacio libre, entorno real con n=3, tras una nave, alcance y la medida a 1 m del laboratorio) y cuatro ejercicios con respuestas. Las sensibilidades y los SNR mínimos están de memoria; las ganancias (2 dBi), la pérdida de la nave (+18 dB) y n=3 son supuestos de los ejemplos, no medidas.

## Informe L10 (borrador, `informe_ieee/`)
`informe_ieee/Informe_L10_LoRa_IEEE.tex` (IEEEtran, 6 págs.; PDF compilado en la carpeta). Solo L10 (el borrador conjunto L9-L10 se sustituyó el 2026-11-18). Cubre: fundamentos con ecuaciones (tiempo en el aire, sensibilidad, FSPL, trama LoRaWAN, OTAA), enlace P2P real a 1 m (29 paquetes, PDR 100 %, RSSI −41,6 dBm, SNR 12,7 dB), banco virtual LoRaWAN (arquitectura, trama de 9 B, Node-RED, 7/7), unión OTAA observada y los tres fallos provocados. Separa lo **real** (P2P) de lo **simulado** (RSSI, SNR, canales del banco). En rojo `[PENDIENTE: ...]` (medidas de campo, retos) y en azul `[verificar]` (valores escritos de memoria que hay que contrastar con TS001, RP002 y la hoja de datos del SX1262 antes de entregar).
Para completarlo tras las medidas de campo: `python analizar_medidas.py`, copiar `resultados/tabla_medidas.tex` a `informe_ieee/` y `resultados/fig_rssi_snr_distancia.png` y `mapa_cobertura.png` a `informe_ieee/img/`, y recompilar (`latexmk -pdf`): aparecen solos (usan `\IfFileExists`). El presupuesto de enlace se rellena a mano desde `resumen.txt`.

## Reto 1 en el banco virtual (envío por excepción)
`programas_banco/esp32plc_l10_excepcion.ino` (claves como marcadores `__JOIN_EUI__`/`__APP_KEY__`: no se versionan). `resultados_banco/reto1.py` graba 30 min con un escenario **sintético** de temperatura y nivel (necesita el banco levantado y una copia del sketch con claves); `analizar_reto1.py` compara el nodo con la regla ideal y calcula envíos, tiempo en el aire y autonomía por política (supuestos de corriente y pila, no medidos). Resultado: 12 envíos, 12 recibidos; ver el informe (sección IV-I). Aviso: en DR0 una respuesta MAC pendiente (3 B) más la trama de 9 B supera los 11 B; el sketch reintenta en DR1.

## Reto 2 (presencial): preparación
`reto2_nodo/` (firmware RadioLib para las dos Heltec V3, compila, sin probar en placa; claves en `src/claves.h`, no versionado), `reto2_registro.py` (tabla de RSSI/SNR/pérdidas por punto desde el MQTT de ChirpStack) y la guía del día en `reto2_nodo/LEEME.md`. Necesita la pasarela HT, las dos placas con antena y el UDP 1700 abierto.

## Copia de seguridad
`backup_firmware/nodo1_flash_completa_8MB.bin` y `backup_firmware/nodo2_flash_completa_8MB.bin` (8 388 608 bytes cada una). Cada una se leyó **dos veces y las lecturas son idénticas** (mismo sha256, 0 bloques distintos). **Contiene las claves de la red (en la partición `nvs`): no la compartas ni la subas a ningún sitio.**

Para restaurar un nodo exactamente como estaba (cambia COM3 si es otro puerto y el nombre del archivo según el nodo; **con un solo nodo enchufado a la vez**, y comprueba su MAC con `esptool flash-id` antes de escribir):

```bash
.venv\Scripts\esptool.exe --port COM3 --baud 460800 write-flash 0x0 backup_firmware\nodo1_flash_completa_8MB.bin
```

## Aviso: servicio Odoo IoT
El servicio de Windows `odoo-iot` sondeaba los puertos serie y dejaba el COM ocupado ("Acceso denegado"). Se detuvo para trabajar con el nodo; después dejó de existir en el PC (el usuario no lo mencionó: probablemente se desinstaló). Si vuelve a instalarse, puede volver a ocupar el puerto.

## Pendiente
Averiguar si el programa de transmisión del nodo 2 envía por radio y con qué parámetros (frecuencia, SF, ancho de banda) y si hay un programa receptor para el nodo 1, firmware P2P para la Parte 0 de la práctica (RSSI / SNR / PDR), entorno de programación (Arduino IDE o PlatformIO) y las partes de software de la Parte 1.

## Apagado: resultado de la prueba real (5-nov-2026)
- Cargado el firmware con apagado por pulsación larga en el **nodo 2** (tx); **el nodo 1 no lo tiene**.
- Prueba con el usuario (2 min): **ninguna pulsación llegó como `# boton`**, no apareció la cuenta atrás en pantalla, y el nodo **se reinició** (`rst:0x1 (POWERON)`) en cada pulsación; al mantenerla ≈8 s dejó de transmitir (9,3 s de hueco) y arrancó al soltarla. **Conclusión: el botón de la caja es el RESET (EN), no el PRG (GPIO0)**: una pulsación larga no se puede detectar (mientras se pulsa el chip está en reset).
- Sí funciona el apagado por serie: `OFF` → `# APAGANDO`, el nodo queda mudo (sueño profundo) y un reset (botón RESET o pulso RTS) lo reinicia con normalidad. La parte de despertar con el botón de la caja funciona porque ese botón reinicia el chip.
- Pendiente de decidir: apagado por **doble pulsación de RESET**, otro botón de la caja (¿PRG en un lateral?), o solo `OFF` por serie.

**5-nov-2026:** el nodo 1 (rx) también tiene ya el firmware actual (persistencia + `OFF` por serie), cargado tras confirmar su MAC. Probado: arranca, el receptor se fija en SF7 al oír al nodo 2, `OFF` lo deja mudo y un reset lo despierta. Los dos nodos tienen ahora el mismo firmware (salvo el rol).

## Lista de comprobación para el campo (5-nov-2026)
`lista_campo/Lista_comprobacion_campo.pdf` (2 págs., copia en esta carpeta): qué llevar, ensayo previo en casa, plan de tres rondas (SF7, SF9, SF12; el SF del transmisor solo se cambia conectándolo al portátil), procedimiento en cada punto con el comando exacto, comandos de referencia, hoja de registro (6 puntos × 3 SF), qué hacer si falla algo y pasos al volver.
Al prepararla se corrigieron dos cosas: (1) el registrador calculaba el PDR por tiempo con un intervalo fijo de 2,05 s, que habría falseado SF9 y sobre todo SF12; ahora lo calcula según SF y BW (comprobado el SF7: 2,04 s calculados frente a 2,05 s medidos; SF9 y SF12 son cálculo, no medida); (2) `enviar_comando.py` (nuevo) manda comandos al nodo sin reiniciarlo al abrir el puerto (comprobado). Los comandos del PDF se verificaron como texto copiable (`--opcion` con dos guiones).

## Banco virtual: resultados y programas (2026-11)
`programas_banco/`: esclavo del Controllino, nodo OTAA (Parte III), flujo de Node-RED, programa del barrido (Parte IV) y emisor/receptor SF12 en modo radio; todos con marcadores en lugar de claves. `resultados_banco/`: tabla y datos crudos del barrido, resultados del SF12 y los scripts que los generan (`barrido.py` necesita copias de `esp32plc_l10_barrido.ino` con las claves y el DR, que no se versionan). Los datos de RSSI/SNR del banco son **simulados**.

## Laboratorio del 25-nov-2026: firmware del docente y ChirpStack compartido
Para cambiar los datos simulados del informe por medidas reales, con `NodoHeltecL10/NodoHeltecL10.ino` y el servidor del docente (`192.168.8.101:8089`). Las dos herramientas se probaron **sin placa**: el registrador serie con el puerto de bucle `loop://` de pyserial y el registro MQTT con un broker falso local. **No se han probado con el nodo ni con el broker del docente.**

| Script | Qué hace |
|---|---|
| `registro_serie.py` | Monitor serie con registro. Guarda todo en `resultados/serie/<etiqueta>_<fecha>.log` con la hora del PC (los `.log` no se versionan) y las líneas `TX,...` en un `.csv` con la hora del PC y el punto. Deja escribir los comandos del firmware (`?`, `dr 3`, `adr`, `periodo 30`, `modo exc`, `sb 1`). Comandos propios: `#punto ...` (marca el punto), `#nota ...` (apunte en el `.log`) y `#salir`. Cuando ve `JoinAccept OK` imprime el tiempo de unión (Parte II). Abre el puerto sin mover DTR/RTS para no reiniciar la placa; si aun así se reinicia, la placa vuelve a DR3 con ADR encendido. |
| `reto2_registro.py` | Igual que antes con el banco (`docker exec`), y además lee el **broker MQTT remoto** con `--host 192.168.8.101 [--port 1883] [--usuario U]`. Se suscribe **solo a tus DevEUI** (`up` y `join`). Imprime cada ascendente en vivo y guarda los eventos crudos en `resultados/eventos/<fecha>_<punto>.jsonl`. `--b` es opcional. Avisa si el RSSI satura y si el DR cambió durante la medida (ADR). Con `--entrada archivo.jsonl` vuelve a resumir esos eventos crudos. Necesita `paho-mqtt` (instalado en `.venv` el 25-nov). |

Uso (PowerShell, desde esta carpeta):

```powershell
.\.venv\Scripts\python.exe registro_serie.py --listar
.\.venv\Scripts\python.exe registro_serie.py --com COM3 --etiqueta nodoA
.\.venv\Scripts\python.exe reto2_registro.py --punto "P1 3 m SF7" --duracion 420 --host 192.168.8.101 --a <DevEUI>
```

- **El registrador serie solo sirve con el nodo conectado al portátil**: unión, fallo con `sb 1`, fijar el DR, Reto 1 con `modo exc` y los puntos cercanos. Cuando el nodo se aleja con su batería, los datos salen del servidor: Events en la web o `reto2_registro.py`, si el broker es accesible.
- **Que el broker del docente acepte conexiones en el 1883 es una suposición.** Hay que preguntarlo. Si no lo acepta, quedan las capturas o el JSON de la pestaña Events.
- No mezclar `registro_serie.py` con el monitor de Arduino a la vez: un puerto COM solo lo puede abrir un programa.

**Prueba en casa del 25-nov:** la placa con el firmware del docente es la de MAC `10:51:db:51:b2:8c` (DevEUI `1051DBFFFE51B28C`), el antiguo «nodo 2» que tenía el P2P TX. El nodo 1 (`9c:13:9e:a0:71:24`) tenía el P2P RX; **el 25-nov se le cargó el firmware del docente** con credenciales propias (DevEUI `9C139EFFFEA07124`, AppKey nueva y aleatoria) desde `nodos_pio/`, para usarlo como segundo nodo. Arranca bien y pide el *join*. **Falta registrarlo en ChirpStack**: aplicación «Heltec Efrain», mismo perfil; los datos están en `nodos_pio/credenciales/nodo1/para_chirpstack.txt`, que no se versiona. Ninguna de las dos placas tiene ya el P2P; para la Parte 0 hay que volver a cargar `p2p_nodo`. Sin pasarela al alcance, la placa lleva 172 intentos de *join* fallidos con `-1116`, que es lo esperado. `registro_serie.py` lee la placa y el comando `?` responde. La primera apertura del puerto no recibió nada en 10 minutos, y no se sabe por qué. El laboratorio pasa al jueves 26-nov.

## `nodos_pio/`: el firmware del docente con PlatformIO, una clave por placa
`src/NodoHeltecL10.ino` es una copia del `.ino` del docente, sin `credenciales.h` al lado. Cada entorno toma sus credenciales de `credenciales/<nodo>/` con `-I`; esa carpeta está fuera de git.

| Entorno | Placa |
|---|---|
| `nodo1` | MAC `9c:13:9e:a0:71:24` |
| `nodo2` | MAC `10:51:db:51:b2:8c`, con una copia de su `credenciales.h` |

Las dos placas aparecen como COM3, así que antes de cargar hay que confirmar la MAC:

```powershell
..\.venv\Scripts\python.exe -m esptool --port COM3 read-mac
..\.venv\Scripts\pio.exe run -e nodo1 -t upload --upload-port COM3
```

Se compila con RadioLib 8 y el núcleo Arduino de la plataforma `espressif32` instalada; el docente indica el núcleo 3.x. Ocupa el 14,6 % de la flash. Si el docente cambia su `.ino`, hay que volver a copiarlo a `src/`.

## `pasarela_real/`: tus Heltec en tu propio ChirpStack
`docker-compose.puerto1700.yml` publica el UDP 1700 de la pila `l10` sin tocar el repositorio del banco. `prueba_udp1700.py` comprueba con un PUSH_DATA falso que el puente responde. El `LEEME.md` de esa carpeta tiene el registro en `localhost:8089` y los pasos del laboratorio. Hace falta una pasarela física que apunte al PC; la común solo con permiso del docente, y hay que devolverla a `192.168.8.101` al terminar. El 25-nov se probó en local, sin la pasarela.

---
tipo: entidad
modulo: [M8]
tags: [lora, lorawan, esp32, laboratorio, l10, hardware]
fecha_creacion: 2026-11-04
fecha_actualizacion: 2026-11-25
fuentes: 5
estado: activo
---

# Laboratorio L10 — LoRa / LoRaWAN (sesión 14)

Fuentes: `M8_Informatica Industrial/Clase13_LoRaWAN_INI (1) (1).pdf` (49 págs.; copia en `lora_lorawan.pdf`) y dos fotos de los nodos del usuario. Las págs. 25–27 son **teoría** (estrella de estrellas, deduplicación y ADR, clases A/B/C); la práctica está en las **págs. 46–47**.

## Qué pide la práctica
- **Parte 0 (pág. 46):** dos nodos LoRa en P2P; medir RSSI, SNR y PDR a 100, 200, 400 y 600 m (y 400/600 m tras una nave) con SF 7, 9 y 12. Entrega: tabla, mapa de cobertura y presupuesto de enlace con margen de desvanecimiento.
- **Parte 1 (pág. 47):** ESP32 PLC 14 → RN2903 → gateway (sub-banda 2) → The Things Stack local → `broker_decoder.py` → ThingsBoard CE; TTN_US canales 8–15 y 64–71, OTAA, tópico `v3/tableros/devices/eui-.../up`; reto: trama binaria compacta (temperatura, nivel, marca de tiempo, bits de estado). Necesita el tablero del laboratorio.
- Entrega: informe L9-L10 (IEEE) + Taller U6. No están en el vault el manual del tablero, el enunciado de L9, el Taller U6 ni `broker_decoder.py`.

## Hardware del usuario (nodo 1, 2026-11-04)
ESP32-S3 con 8 MB de flash y radio LoRa, puente CP2102 (COM3). Firmware **LoRaWAN US915 Clase A / OTAA** hecho con Arduino-ESP32 y la biblioteca de Heltec, con mensajes en español (no es Meshtastic, por lo que el CLI `meshtastic` no sirve con él). Hizo falta instalar el driver CP210x (por Windows Update, con permiso de administrador) y detener el servicio `odoo-iot`, que ocupaba el puerto. Se hizo una **copia verificada de su flash** (dos lecturas idénticas) fuera de git. Detalles y restauración en `Laboratorio_L10_LoRa/LEEME.md`. **Nodo 2** (MAC `10:51:db:51:b2:8c`, mismo chip y 8 MB): firmware **distinto**, un programa de transmisión periódica que imprime `TX #n -> valor,contador` (compilado en sept-2025, también con la biblioteca de Heltec); no es LoRaWAN ni responde a AT. También tiene copia verificada de su flash. Los dos puentes USB comparten el número de serie `0001`, así que Windows los ve como el mismo dispositivo y se distinguen por la MAC. El servicio `odoo-iot` ya no existe en el PC (no lo desinstaló este trabajo).

### Observación del nodo 2 (180 s por el puerto serie)
87 transmisiones `TX #n -> valor,contador`, sin saltos, cada ≈2,05 s (desv. 0,06 s); el valor va de 18,0 a 34,5 (aleatorio, simula una temperatura). No imprime RSSI, SF ni frecuencia. En su binario aparece 915 000 000 (915 MHz); el intervalo es compatible con SF7. Sin confirmar que transmita por radio. Datos en `Laboratorio_L10_LoRa/observacion_nodo2.csv`.

### Firmware P2P propio (2026-11-04)
Proyecto PlatformIO `Laboratorio_L10_LoRa/p2p_nodo/`: un programa con RadioLib para los dos nodos (versión `rx` que escanea parámetros y registra RSSI/SNR/pérdidas, y versión `tx`), con ajustes por serie (SF, BW, frecuencia, sync, potencia). Las dos versiones compilan sin errores. **Se cargó la versión `tx` en el nodo 2** (con su copia de seguridad verificada): el SX1262 arrancó a la primera con los pines de la Heltec WiFi LoRa 32 V3 (la placa es de esa familia) y transmite cada ≈2,05 s con 43–44 ms en el aire a SF7/BW125/915 MHz. **Se cargó `rx` en el nodo 1** (copia de su firmware LoRaWAN en `backup_firmware`, fuera de git) y **el enlace funciona**: el receptor fijó SF7/125 kHz/915 MHz en el primer intento y recibió los paquetes del nodo 2 sin pérdidas ni CRC malos, con RSSI de −36 a −56 dBm y SNR 12–13,5 dB a muy corta distancia. Salida CSV de 11 columnas (`RX,ms,seq,carga,largo,rssi,snr,error_frec,freq,SF,BW`). Límites: los parámetros por serie no se guardan al reiniciar; OLED verificada por foto (el TX muestra el rol, parámetros y enviados; el RX, recibidos, perdidos, RSSI y SNR); solo SF7 y distancia mínima.

### Registrador y analizador de medidas (2026-11-04)
`Laboratorio_L10_LoRa/registrar_enlace.py` (adquisición con el receptor conectado: RSSI, SNR y PDR por punto, a CSV) y `analizar_medidas.py` (tabla, gráficas de RSSI/SNR/PDR frente a distancia, mapa de cobertura, ajuste log-distancia, pérdida por obstáculo, margen de desvanecimiento y alcance estimado por SF). El registrador se probó con el enlace real a corta distancia (PDR 100 %, RSSI −42 dBm); el analizador solo con datos **simulados** (carpeta `demo_SIMULADO/`, etiquetada), no con medidas de campo. Supuestos a verificar: ganancias de antena de 2 dBi, sensibilidades y umbrales de SNR del SX1262 escritos de memoria.

### Informe L10 (borrador, reescrito 2026-11-18)
`Laboratorio_L10_LoRa/informe_ieee/Informe_L10_LoRa_IEEE.tex` (IEEE, 5 págs., PDF en la carpeta). Sustituye al borrador conjunto L9-L10 del 2026-11-04 (3 págs.), que se consideró poco técnico y desfasado: no incluía el banco virtual y describía la Parte 1 como no realizada. El nuevo es **solo de L10** (la L9 queda fuera: sigue sin enunciado ni datos). Añade fundamentos con ecuaciones (símbolo, tasa de bits, tiempo en el aire, sensibilidad, FSPL, log-distancia, formato de trama y MIC de OTAA), arquitectura y trama de 9 B en figuras TikZ, secuencia de unión, tiempos en el aire de SF7–SF12 para 8 B y 22 B con el periodo mínimo al 1 %, y los resultados del banco (unión, trama, fallos por capas, 7/7). Los tiempos calculados coinciden con los de la pasarela del banco (56,6; 205,8; 370,7; 28,3; 113,2 y 72,2 ms). Una tabla de procedencia separa lo **real** (P2P a 1 m: 29 paquetes, PDR 100 %, RSSI −41,6 dBm, SNR 12,7 dB; con el RSSI unos 24 dB bajo el espacio libre, causa sin investigar) de lo **simulado** (RSSI, SNR y canales del banco). Marcados `[verificar]` en azul los datos escritos de memoria (SNR mínimo y sensibilidades, plan de canales US915 y DR, 11 B de carga en DR0, derivación de claves, límite por tiempo de permanencia en US915); en rojo lo pendiente (campo, Parte IV, retos). Sin la AppKey.

### Ajustes que sobreviven al reinicio (2026-11-04)
El firmware P2P guarda sus ajustes (frecuencia, SF, BW, sync, potencia y rol) en la memoria NVS del nodo, con espacio de nombres propio, y los carga al arrancar; con ajustes guardados el receptor no escanea. Comandos nuevos `SAVE` y `DEFAULTS`. Probado en el nodo 1 (SF9 → reinicio → sigue en SF9; `DEFAULTS` → vuelve a SF7) y comprobado contra la copia de seguridad que la NVS original queda intacta (3 685 de 3 686 bytes idénticos). **También se cargó `tx` en el nodo 2** (MAC confirmada, copia de seguridad previa) y se probó con reinicios reales: SF9 se conserva y transmite con 131–132 ms en el aire (calculado 123,9 ms; en SF7, 43–44 ms frente a 36,1: la diferencia de unos 7–8 ms es constante). Los dos nodos quedaron con valores de fábrica.

### Nota del 2026-11-04 (noche)
Con el USB desconectado, los dos nodos seguían encendidos (pantallas activas, el TX transmitiendo): **tienen batería interna** y el firmware propio no tiene función de apagado; hay que apagarlos con su interruptor físico (no identificado) o dejar que se descarguen. Posible mejora: apagado por pulsación larga del botón (deep sleep).

### Guía de estudio (2026-11-05)
`Laboratorio_L10_LoRa/guia_estudio/Guia_estudio_LoRa.pdf` (2 págs.): teoría de LoRa/LoRaWAN, fórmulas y seis ejemplos numéricos de presupuesto de enlace con ejercicios resueltos. Cifras comprobadas con un cálculo propio (p. ej. espacio libre a 600 m: 87,2 dB; con n=3: 115,0 dB; margen en SF7 de 23,0 dB; tras una nave supuesta de +18 dB el margen en SF7 baja a 5,0 dB). La sensibilidad derivada del piso de ruido (−117 dBm con NF 6 dB) más el SNR mínimo cuadra a ±1 dB con la tabla del fabricante escrita de memoria.

### Apagado por pulsación larga: no funciona con el botón de la caja (2026-11-05)
El botón bajo la pantalla es el **RESET (EN)**, no el PRG/GPIO0: en la prueba real no llegó ninguna pulsación al firmware, no salió la cuenta atrás y cada pulsación reinició el nodo. Sí funciona el apagado por serie (`OFF`, sueño profundo) y reiniciar con RESET. Opciones: doble pulsación de RESET, buscar otro botón o usar solo `OFF`. El nodo 1 sigue sin el apagado.

**Decisión del usuario (2026-11-05): no se implementa la doble pulsación de RESET.** El apagado queda solo por el comando `OFF` por serie (nodo 2) o físico. Se cargó también el firmware actual en el nodo 1 (`OFF` por serie probado, receptor operativo): los dos nodos tienen el mismo firmware salvo el rol; el código de pulsación larga queda inactivo en ambos.

### Lista de comprobación de campo (2026-11-05)
`Laboratorio_L10_LoRa/lista_campo/Lista_comprobacion_campo.pdf` (2 págs.): preparación, plan de tres rondas (SF7, SF9, SF12), procedimiento por punto con el comando exacto, hoja de registro, solución de problemas y pasos al volver. Hallazgos al prepararla: el PDR por tiempo del registrador usaba un intervalo fijo (2,05 s) que falseaba SF altos; el transmisor espera 2 s *después* de cada envío, así que el intervalo real es 2 s + tiempo en el aire (SF7 ≈2,04 s medido 2,05; SF12 ≈3,0 s calculado). Corregido. También se creó `enviar_comando.py`. Observación: con los nodos aún más juntos el RSSI fue de −21 dBm (cerca del espacio libre a 1 m), lo que sugiere que los −41,6 dBm anteriores se debían a una separación mayor de la supuesta; por eso la lista insiste en medir y fijar distancia, altura y orientación.

### Banco virtual del docente: Partes I, III y V de la práctica LoRaWAN (2026-11-11)
**Fuentes nuevas** (en la carpeta del laboratorio, solo locales): `TallerLoRa_P2P_INI.pdf` (taller P2P: canal del grupo 915,9–927,1 MHz, SF10 añadido al barrido, mensaje «Hola LoRa #n» de 12 B, reto de fragmentar una página de ≈2000 caracteres) y `Banco3D_L10_LoRaWAN_INI.pdf` (guía del banco virtual). `TallerLoRa_P2P_INI.pdf` ya está ingerido (2026-11-18, ver [[taller-lora-p2p]]); falta adaptar la lista de campo a esos cambios.

**Instalación.** Clon de `jeanaucapina/Practicas-Banco-Deet` en `Laboratorio_L10_LoRa/Practicas-Banco-Deet/` (material de terceros, 72 MB: **ignorado en git**). Corre en Docker Desktop: 13 contenedores `tab-*` (portal :8090, 3D :8091) más ChirpStack v4 (:8089, con PostgreSQL, Redis y gateway bridge UDP 1700) en el proyecto L10. Cuesta memoria: se apaga con `iniciar.cmd parar`.

**Dos tropiezos útiles.** (1) Docker Desktop se actualizó solo a mitad de la primera construcción y el motor se reinició; bastó esperar y relanzar. (2) Con `core.autocrlf=true` git convirtió los `.sh` a CRLF y el script de inicio de PostgreSQL falló; ChirpStack entraba en bucle de reinicios por «relation gateway does not exist». Solución: `core.autocrlf=false` en el clon, restaurar los 9 `.sh` con LF y recrear los volúmenes (`down -v`, `up -d`).

**Configuración de ChirpStack (hecha con el navegador, el usuario puso su contraseña).** Región US915 con la sub-banda 2 (canales 8–15 + 65, `us915_1`), perfil de dispositivo LoRaWAN 1.0.x clase A con ADR apagado y el decodificador JS del Listado L10.4, aplicación y dispositivo. En 1.0.x ChirpStack guarda la «Application key» en `device_keys.nwk_key` (el campo `app_key` queda en ceros: no es un fallo). La AppKey no se escribe en el wiki ni en los informes; vive solo en el `.ino` local con claves.

**Cableado y programas.** Cables RS-485 Controllino↔ESP32 PLC, USB, antena de 915 MHz (hay que atornillarla o el módulo se «daña» en la simulación) y pasarela por el switch. Los potenciómetros son módulos del 3D: por API solo se les fija el valor (la misma orden que el deslizador del portal), no hay cable físico; se pusieron A0 = 350 y A1 = 550. Programas en `Laboratorio_L10_LoRa/programas_banco/`:
- `controllino_esclavo_l10.ino` — esclavo Modbus RTU (id 1, 19200 8N1): [0] = A0, [8] = A1, [9] = estado (b0 alarma T fuera de 5–30 °C, b1 alarma de nivel fuera de 20–90 %).
- `esp32plc_l10_nodo.ino` — maestro Modbus y nodo OTAA clase A (US915 sub-banda 2, DR0 = SF10/125 kHz); trama de 9 B (byte 0 = VER 1 | alarma T | alarma N; TEMP y NIV en décimas, 2 B cada una; marca de tiempo Unix de 4 B; big-endian); un envío al arrancar y luego cada 10 min. Las claves van como marcadores `__JOIN_EUI__` y `__APP_KEY__`.
- `nodered_flujo_l10.json` — flujo de la Parte V: `mqtt in` (`application/+/device/+/event/up`, broker 192.168.1.50) → *function* del Listado L10.6 → `mqtt out` hacia `planta/lorawan/{temperatura,nivel,alarma,calidad}`.

**Resultado.** Con A0 = 350 y A1 = 550 el uplink sale decodificado: 34,2 °C, 53,7 %, alarma de temperatura activa (34,2 > 30) y de nivel inactiva; coincide con el ejemplo de la guía (la conversión es `c·1000/1023`, así 550 → 53,7 %). **«Comprobar mi solución»: 7/7** (antena y módulo sano, ChirpStack, pasarela con backhaul, unión OTAA solo en la sub-banda 2, trama de 9 B igual a A0/A1, decodificación, y `planta/lorawan/temperatura` publicado). El autocorrector exige un ascendente de menos de 25 min y potenciómetros sin tocar tras el último envío.

**Honestidad de los datos.** Todo esto es **simulado**: el RSSI de −18 dBm y el SNR de 9,8 dB del evento los fabrica el banco, no una radio. No sirven como medida de campo; en un informe hay que decir que vienen del banco virtual. Las medidas reales (Parte 0 y Reto 2 con la Heltec V3 y la pasarela del laboratorio) siguen pendientes.

### Banco virtual, Parte II: unión OTAA y fallos provocados (2026-11-11)
Todo en el banco simulado (la pasarela virtual HT-M7603 de 8 canales); los números de RSSI/SNR/tiempo en el aire los genera el banco.

**Pasos 5 y 6: la unión sana.** En la web de la pasarela (`/lora` del portal) y en ChirpStack se ve siempre la misma secuencia: JoinRequest de 23 B en un canal de 125 kHz de 8 a 15, SF10, 370,7 ms en el aire; el **JoinAccept sale 5 s después** (RX1, 33 B, SF10/500 kHz, 113,2 ms); y el primer ascendente (22 B, FCnt 0) llega ~1 s después, con su bajada (13 B, 72,2 ms). Al reiniciar el nodo repite la unión y **la DevAddr cambia cada vez** (00595C74 → 003D59DA → 016BA25C → 01875D8C → 00F1CE00 → 0070570D en esta sesión). Se vieron también JoinRequest en el canal 65 (SF8/500 kHz, 28,3 ms), que es el canal de 500 kHz que ChirpStack deja activo en esta sub-banda.

**Paso 7: tres fallos provocados**, cada uno con su síntoma distinto:

| Fallo | Qué se ve en la pasarela | Qué se ve en ChirpStack | Nodo | Recuperación |
|---|---|---|---|---|
| Pasarela en **FSB 1** (canales 0–7 y 64), nodo en sub-banda 2 | **Nada**: ninguna trama nueva (la pasarela no oye los canales 8–15) | Nada | «Join rechazado; reintento en 30 s» | Volver a FSB 2: unido a los ~45 s |
| Bridge con `REGION=us915_0` | JoinRequest «reenviada al servidor», **sin JoinAccept** | Recibe y **aborta**: «region config ID does not match with device-profile» | Igual | `REGION=us915_1`: unido a los ~15 s |
| **AppKey equivocada** (clave aleatoria distinta) | JoinRequest reenviada, sin JoinAccept | Recibe y responde **`Invalid MIC`** | Igual | Subir de nuevo el programa correcto: unido a los ~15 s |

Lecciones: (1) el mensaje del nodo «Join rechazado» es genérico de la biblioteca: sale tanto si el servidor rechaza como si nadie contesta, así que **hay que mirar la pasarela y el servidor para saber dónde se cortó el camino**; (2) la pasarela sola ya distingue «no oye» (FSB mal) de «oye pero no hay respuesta» (servidor); (3) el MIC inválido es la forma de ChirpStack de decir «la clave no coincide», sin revelar cuál es la buena. Con el plan de frecuencias del nodo sin fijar (sin `setFrequencyPlan(TTN_US)`) solo ≈1 de cada 8 JoinRequest caería en los canales 8–15 (afirmación de la guía, sin medir aquí). Tras restaurar, «Comprobar mi solución» volvió a dar 7/7.

### Banco virtual, Parte IV: barrido de SF y posición, y SF12 en modo radio (2026-11-18)
Datos del banco (RSSI/SNR/canales simulados). Archivos en `Laboratorio_L10_LoRa/resultados_banco/` (`barrido_sf_posicion.csv`, `barrido_crudo.json`, `sf12_modo_radio.csv`, `barrido.py`, `analizar_barrido.py`) y programas en `programas_banco/` (`esp32plc_l10_barrido.ino`, `esp32plc_l10_sf12_tx.ino`, `esp32plc_l10_sf12_rx.ino`).

**Barrido (20 envíos por celda, DR fijado con `setDR`, ADR apagado, intervalos 6 s en SF7 y 21 s en SF9, por encima de los mínimos del 1 %):**

| SF | Pos. | Recibidos | PDR | RSSI medio (rango) | SNR medio |
|---|---|---|---|---|---|
| 7 | P1 | 20 | 100 % | −21,9 (−26 a −17) | 9,6 |
| 7 | P2 | 20 | 100 % | −85,0 (−91 a −81) | 9,6 |
| 7 | P3 | 12 | 60 % | −115,8 (−116 a −115) | −5,0 |
| 9 | P1 | 20 | 100 % | −23,3 (−28 a −18) | 9,5 |
| 9 | P2 | 20 | 100 % | −85,4 (−90 a −78) | 9,5 |
| 9 | P3 | 19 | 95 % | −116,2 (−117 a −115) | −7,2 |

Lecturas: (1) el SNR informado satura cerca de 9,5 dB (lo limita el código del banco), así que P1 y P2 solo se distinguen por el RSSI (−63 dB); (2) en P3 el RSSI se aplana en el piso de ruido (−117 dBm) y no discrimina, lo que discrimina es el SNR; (3) el SNR medio de SF7 en P3 está sesgado al alza (las tramas bajo −7,5 dB no llegan); (4) con los parámetros del banco (pérdidas 45,7 / 107,7 / 147,2 dB, 18,5 dBm, 2 dBi, ruido −117 dBm, sombra σ = 3 dB, umbrales −7,5 y −12,5 dB) el presupuesto da señal −23,2 / −85,2 / −124,7 dBm y márgenes −0,2 dB (SF7) y +4,8 dB (SF9), es decir PDR ≈ 47 % y ≈ 95 % frente a 60 % y 95 % medidos: valida el método **dentro del banco**, no la propagación real. El banco usa la misma tabla de SNR mínimo que escribí de memoria (SF7 −7,5, SF9 −12,5, SF12 −20 dB), pero eso no sustituye a la hoja de datos.

**Error de método corregido:** asignar los recibidos a cada celda por la hora daba «21 de 20» porque el nodo sigue enviando durante el cambio de posición; se asignan por FCnt (el envío n lleva FCnt n−1).

**SF12 en modo radio** (US915 no admite SF11–SF12 en la subida): `mac pause` + `radio tx` con 8 B (`SF12` + contador de 4 cifras). Emisor en el tablero 1, receptor (`radio rx 0` con `radio set wdt 0`) en el ESP32 del tablero 2 con antena. 21 enviados, 21 recibidos (100 %, contador completo), SNR 9–10 dB; cronómetro del emisor 1018–1055 ms (media 1027,3) frente a 991,2 ms calculados (la diferencia, ≈ 36 ms, incluye el puerto serie). La pasarela no demoduló ninguna (contadores 138/129 sin cambio). Trampa de programación: `readStringUntil` se rinde a 1 s, así que el receptor imprimía líneas vacías y el emisor no veía `radio_tx_ok`; hay que esperar con `while (!available())`. Los ejemplos `esp32plc_lora_sf12` y `esp32plc_lora_rx` de la guía **no vienen en el clon del banco**: se escribieron desde cero siguiendo el Listado L10.5.

**Otras notas del día:** el motor de Docker estaba apagado (varios días sin usar el banco): hubo que abrir Docker Desktop y ejecutar `docker compose -f tablero/docker-compose.yml --profile pasarela up -d`; Node-RED no vuelve solo (se enciende con `POST /api/openplc?que=nodered&accion=start`) y los potenciómetros se reponen a 0 al reiniciar el Controllino. Al terminar se restauró el montaje de la Parte III (cables, A0 = 350 y A1 = 550, programa del nodo) y el autocorrector volvió a **7/7**. El PC solo tiene dos puertos USB: para el receptor del tablero 2 hubo que quitar el USB del Controllino 1 (`limpiar` + nuevos cables) y luego volver a cablear.

### Banco virtual, Reto 1: envío por excepción (2026-11-18)
Escenario **sintético** (no es dato de planta): durante 30 min (31 de grabación) se impusieron al Controllino, cada 5 s por la API, una temperatura y un nivel con rampas (+4, −3, +10, −5 °C; nivel −35 y +30). Programa `programas_banco/esp32plc_l10_excepcion.ino`; archivos en `resultados_banco/` (`reto1.py`, `analizar_reto1.py`, `reto1_crudo.json`, `reto1_politicas.csv`, `reto1_analisis.json`). Regla: primera lectura, cambio de alarma, |ΔT| o |ΔN| ≥ 2,0 respecto a lo **último enviado**, o latido de 30 min; separación mínima de 40 s (periodo mínimo al 1 % en DR0 = 37,1 s).

- **Resultado:** 12 envíos, 12 recibidos por ChirpStack (FCnt 0–11), 0 fallos. La regla ideal con los 40 s da 13 eventos; el nodo coincide en los 10 primeros motivos (`ITTTNNATAA`) y desplaza los últimos 16–43 s (muestreo Modbus + separación). Sin la separación la regla pediría 34 envíos.
- **Retraso de los 4 cambios de alarma:** 5, 22, 33 y 42 s (medidos), frente a 60 s y 600 s de peor caso en envío cada 1 y 10 min (cotas teóricas).
- **Comparación (30 min):** 1 min → 30 envíos / 11,1 s de aire; 10 min → 3 / 1,1 s; excepción → 12 / 4,3 s (11 en DR0 de 370,7 ms y 1 en DR1 de 205,8 ms). Autonomía con 124 mA TX, 14 mA RX, 10 µA reposo y 2400 mAh (**supuestos, no medidos**): 0,33 años, 3,0 años y ≈0,8 años; la extrapolación a un día solo da el orden de magnitud porque el escenario es denso. Cumple el 1 % diario (≈0,25 %) pero supera los 30 s/día de uso justo de TTN. La guía dice que 1 mensaje/min «no cabe ni con 1 %», pero el cálculo da 0,62 %: solo se excede el límite de 30 s/día.
- **Hallazgo (primer intento, descartado pero guardado):** solo llegó el primer envío y los otros 12 fallaron en el nodo. Tras el primer ascendente ChirpStack contestó con 1 B de opciones (`DevStatusReq`); la respuesta `DevStatusAns` (3 B) debe ir en el siguiente ascendente: 9 + 3 = 12 B > 11 B del DR0, el RN2903 emulado responde `invalid_data_len` y la respuesta pendiente nunca sale, así que **todos los envíos siguientes fallan**. Efecto real de que los comandos MAC compartan espacio con la carga; que un módulo real actúe igual **no se verificó** `[verificar]`. Arreglo: si falla el envío en DR0, reintento único en DR1 (53 B) y vuelta a DR0 (`ok_dr1` en el log). En la grabación repetida el segundo envío (FCnt 1) salió en DR1.
- Al terminar se restauró la Parte III (programa del nodo, A0 = 350, A1 = 550, Node-RED) y el autocorrector dio **7/7**. Informe: nueva sección IV-I (`Informe_L10_LoRa_IEEE.tex`, 6 págs.).

### Reto 2: preparación del campo (2026-11-18)
El Reto 2 es **presencial** (2 Heltec V3 reales + pasarela Heltec HT en tu ChirpStack; la lámina 54 dice que quien solo tiene la pasarela virtual no lo hace). **No se hizo nada con hardware**; se dejó listo lo que sí se podía:
- `reto2_nodo/` (proyecto PlatformIO): nodo LoRaWAN con RadioLib 7.8.1 (OTAA 1.0.x, US915 sub-banda 2, DR0, ADR apagado, FPort 1, la misma trama de 9 B, potenciómetros en GPIO2/GPIO3 o valores fijos con `-DPOTENCIOMETROS=0`, marca de tiempo `millis()/1000` por falta de RTC, nonces y sesión guardados en NVS). **Compila** (13 % de flash); **no probado en placa**. Las claves van en `src/claves.h`, que está en `.gitignore` (plantilla `claves.ejemplo.h`).
- `reto2_registro.py`: escucha los eventos MQTT del ChirpStack, agrupa por DevEUI y escribe por punto y nodo recibidos, pérdidas por huecos de FCnt, RSSI y SNR **medidos por la pasarela** (filtro `--gw` para la HT real); avisa si RSSI ≥ −30 dBm (saturación). Probado solo con un evento real del banco virtual (formato). **Ampliado el 25-nov-2026** para leer también el broker MQTT remoto del ChirpStack compartido (`--host 192.168.8.101`): se suscribe solo a tus DevEUI, imprime cada ascendente en vivo y guarda los eventos crudos en `resultados/eventos/`. Probado con un broker falso local, no con el del docente.
- `registro_serie.py` (25-nov-2026): monitor serie para el firmware del docente. Guarda las líneas `TX,...` con la hora del PC y el punto, deja escribir `dr`, `modo`, `periodo` y `sb`, y mide el tiempo de unión. Probado con el puerto de bucle de pyserial, no con la placa.
- `reto2_nodo/LEEME.md`: guía del día: abrir `1700/udp` en el bridge y el firewall, configurar la HT (US915, sub-banda 2, servidor = IP del PC), crear `nodo-a`/`nodo-b`, subir el firmware y medir los 4 puntos (3 m, 10 m, tras pared, otro piso/exterior).
- **Plan del día (2026-11-18):** `reto2_nodo/PLAN_laboratorio.md` con lo que se hace en casa (puente UDP 1700, firewall, alta de `nodo-a`/`nodo-b`, claves por placa, predicciones antes de medir), la pasarela HT, el *join*, los cuatro puntos, la evidencia y la comparación con el banco. Sigue sin probarse nada en hardware.
- Pendiente de confirmar en persona: modelo de las placas, si los potenciómetros están conectados, la HT y su Gateway EUI, la recuperación de sesión (nunca se probó), y la comparación con el modelo del banco (P1–P3: −22, −85, −116 dBm).

### Valores `[verificar]` contrastados (2026-11-18)
**No se pudo leer ninguna fuente primaria** (TS001, RP002 y la hoja de datos del SX1262 devolvieron 404, tiempo agotado o una página vacía de Salesforce); se contrastó con fuentes secundarias y con implementaciones de referencia (RadioLib 7.8.1 del propio proyecto, LoRaMac-node de Semtech, documentación de TTN, FAQ de Semtech).
| Valor | Resultado | Fuente |
|---|---|---|
| DR0 US915: 11 B de carga útil (M = 19) | **Confirmado** | TTN (US902-928) y la tabla `payloadLenMax` de RadioLib (11, 53, 125, 242, 242). Discrepancia no usada en el informe: TTN da N = 222 en DR3/DR4 y RadioLib/el emulador 242 |
| Permanencia de 400 ms por canal (canales de 125 kHz) y no ciclo de trabajo en US915 | **Confirmado** (aplicabilidad exacta a TS001/RP002 1.0.4: sin leer el texto original) | TTN, y `dwellTimeUp = 400` para US915 en RadioLib |
| Claves de sesión 1.0.x: AES con la AppKey de un bloque `0x01/0x02 \| AppNonce \| NetID \| DevNonce`; MIC del JoinRequest con la AppKey (CMAC sobre los 19 B) | **Confirmado el esquema**; el nombre AppNonce pasa a JoinNonce en la 1.0.4 | LoRaMac-node (`LoRaMacCrypto.c`) y RadioLib (`encryptECB` con `appKey`); TTN solo dice «con la AppKey» |
| SNR mínimo por SF (−7,5 SF7 … −20 SF12) | **Confirmado** en fuentes secundarias | FAQ de Semtech (−20 dB en SF12, ≈2,5 dB por SF) y una revisión en arXiv; no la hoja de datos |
| Sensibilidad SF7 ≈ −124,5 y SF12 ≈ −137 dBm (derivadas de −174 + 10 log BW + NF + SNR) | **Sin confirmar** con la hoja de datos; una página secundaria cita −137 dBm del SX1262 en SF12, y un extracto parcial en Scribd daba −133 dBm (sin condiciones) | pendiente: bajar el PDF del SX1261/2 (página del producto de Semtech) y leer la tabla de sensibilidad |
| Corrientes y pila del cálculo de autonomía (124 mA, 14 mA, 10 µA, 2400 mAh) | No eran míos: **vienen de la lámina del reto 1 de la guía del banco** | guía del banco 3D |
| Respuesta MAC pendiente que bloquea el DR0 en un RN2903 **real** | Sin verificar (solo el emulador del banco lo reproduce) | pendiente: probar en hardware o leer el manual del RN2903 |
Informe L10: las cifras confirmadas se citan con TTN, Semtech y las implementaciones de referencia; quedan marcados `[verificar]` solo la tabla de sensibilidad del SX1262 y el comportamiento del RN2903 real. La guía de estudio (`Guia_estudio_LoRa.pdf`) sigue diciendo que sus SNR y sensibilidades están de memoria.

### Medidas de campo de la Parte 0 (hechas el 2026-11-08, analizadas el 2026-11-18)
Ya existían: `tabla_medidas.csv` y `mediciones_raw.csv` (573 paquetes) del domingo 8-nov-2026, con los dos nodos reales (TX fijo, RX con el portátil), 915 MHz, BW 125, CR 4/5, 10 dBm. Puntos: P1–P3 a 100, 200 y 300 m (azimut 90°, sin obstáculo) y P4 (335 m, 63°) y P5 (269 m, 65°) con la nave; SF7, SF9 y SF12; 15 medidas válidas. **No se llegó a los 400–600 m** de la guía. (`tabla_medidas_domingo.csv` es una copia del mismo CSV con formato de Excel.)
- **Error del analizador corregido:** `analizar_medidas.py` nunca se había probado con datos reales y se caía con las filas «SIN RECEPCION» (sin BW). Ahora descarta los reintentos fallidos que se repitieron con éxito (P1 SF9 y SF12), usa un BW por defecto y admite `--pl1-fijo 31.7`. Además **unifica la etiqueta de obstáculo** de un mismo punto físico: las filas de SF9 de P4 y P5 decían «no» pero son los mismos puntos de la nave (SF7 y SF12 dicen «nave»); se tomaron como «nave» y queda un aviso en `resumen.txt`: **confirmar con la libreta de campo**.
- **Resultados** (`resultados/`: tabla, figuras, presupuesto, resumen): RSSI depende de la distancia, no del SF (P1 ≈ −70/−71 dBm en SF7/SF12; SF9 atípico −84,6); pérdida +6 dB de 100 a 200 m y +19 dB de 200 a 300 m (salto que un solo exponente no describe; causa no registrada). Ajuste con PL(1 m) fijo en 31,7 dB: **n = 2,88**, residuos 7,7 dB (son 3 distancias × 3 SF, no 9 puntos independientes); el ajuste libre da n = 3,91 y PL(1 m) = 8,2 dB, imposible. La **nave añade 16–28 dB** (media 21,5). PDR 100 % sin obstáculo; con nave 30/91 % (SF7 P4/P5), 64/74 % (SF9), 100/100 % (SF12).
- **Hallazgo:** con los 206 paquetes de SNR negativo, RSSI − SNR da un **ruido implícito de −103,5 dBm** (σ 1,8 dB; igual en SF7, SF9 y SF12), ≈13,5 dB sobre los −117 dBm de la fórmula con NF = 6 dB. La sensibilidad efectiva sería −103,5 + SNRmín: −111,0 (SF7), −116,0 (SF9) y −123,5 dBm (SF12), no −124/−130/−137. Explica el PDR del 30 % en P4 SF7 con un «margen» de 11 dB según la fórmula. Es una **inferencia** (no se midió el ruido sin señal) y no explica todos los puntos. El SNR informado satura cerca del transmisor (12,4 dB en SF7 y 4,7 dB en SF12 con el mismo RSSI), así que solo sirve por debajo de 0.
- No se estima alcance (3 distancias, 100–300 m); el modelo extrapolado daría varios km y no es creíble. Informe: sección IV-J nueva (tabla, figura, texto), límites y conclusiones actualizados; ahora 8 págs.
- **Para completar:** puntos de 400–600 m, y medir el ruido sin señal (RSSI instantáneo con el TX apagado) para confirmar o descartar el −103,5 dBm.

## Pendiente
Guía oficial de esta práctica y su lista de entregables: [[guia-l10-lorawan-oficial]]. El informe cubre ahora también los ítems 2, 4, 6, 7 y 8 del §i y las preguntas del §j (cálculos, 2026-11-18); falta el ítem 5 (latencia de tres medios) y el informe conjunto L9–L10 que pide la guía.

Completar las medidas de la Parte 0 (puntos de 400–600 m y ruido sin señal; las de 100–335 m están hechas), el mapa de cobertura con más puntos y el presupuesto de enlace; confirmar el modelo de las placas y quién las configuró; confirmar con la libreta el obstáculo de P4/P5 en SF9. Relacionadas: [[entidades/banco-de-control-ot-lab]] (tablero con ESP32 PLC 14 y RN2903), [[entidades/pablo-barbecho]] (sesión 14 / L10).

**Banco virtual (2026-11-11):** (Partes II y IV y Reto 1 hechos) queda el Reto 2 en campo (firmware y guía listos, ver arriba), la serie WiFi superpuesta y el indicador de `ts_nodo` en el tablero de L9, y leer la tabla de sensibilidad de la hoja de datos del SX1262 (SF7 ≈ −124, SF12 ≈ −137 dBm; ver arriba).

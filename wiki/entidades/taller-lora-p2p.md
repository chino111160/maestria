---
tipo: entidad
modulo: [M8]
tags: [lora, p2p, sx1262, heltec, rssi, snr, tiempo-en-el-aire, fragmentacion, taller]
fecha_creacion: 2026-11-18
fecha_actualizacion: 2026-11-18
fuentes: 1
estado: pendiente
---

# Taller LoRa P2P — un mensaje entre dos nodos (M8)

Guía del docente ([[pablo-barbecho]]) de una práctica de laboratorio con **dos Heltec WiFi LoRa 32 V3** (ESP32-S3 + SX1262, 915 MHz): instalar el IDE y la librería, cargar un emisor y un receptor, elegir el SF y ver llegar «Hola LoRa #n» con su RSSI y SNR. Fuente cruda: `M8_Informatica Industrial/Laboratorio_L10_LoRa/TallerLoRa_P2P_INI.pdf` (32 láminas, solo local). Es la parte P2P de [[laboratorio-l10-lora]]; internamente se llama «Taller 9A — LoRa P2P (Parte I)» y remite a una guía posterior (Parte 0 del L10: RSSI, SNR y PDR a 100–600 m con SF7, SF9 y SF12).

**Estado:** el usuario hizo la Parte 0 con firmware propio (RadioLib, no la librería de Heltec) y tiene medidas reales de 100 a 335 m; **los entregables de este taller y el reto no están hechos** (ver abajo).

## Contenido

- **Teoría breve:** CSS frente a FSK (la energía se reparte en 125 kHz y se recupera por debajo del ruido, hasta −20 dB en SF12), historia (CSS sin dueño; LoRa lo patentó Cycleo/Semtech; LoRaWAN es abierta), un chirp lleva SF bits (con SF7, 128 posiciones; con SF12, 4096), separación de inicios BW/2^SF.
- **Tiempo en el aire** con la fórmula de Semtech y `n_pre = 8`, CRC, cabecera explícita y DE para SF11/SF12. Para «Hola LoRa #1» (12 B, CR 4/5): SF7 41 ms, SF9 144 ms, SF10 289 ms, SF12 1,16 s. **Recalculados y coinciden** (41,2 / 144,4 / 288,8 / 1155,1 ms). El «alcance relativo» ×1,0 / ×2,4 / ×4,2 (SF7/SF10/SF12) sale de la diferencia de SNR mínimo (7,5, 15 y 20 dB) con espacio libre (n = 2): ver la nota de abajo.
- **Parámetros:** frecuencia, SF, BW (0 = 125 kHz), CR (1 = 4/5), potencia (10 dBm), preámbulo 8; deben ser **iguales en TX y RX** (un solo parámetro distinto y el receptor no oye). Un canal por grupo: 915,9 / 917,5 / 919,1 / 920,7 / 922,3 / 923,9 / 925,5 / 927,1 MHz (separados 1,6 MHz).
- **Sketches** `lora_tx.ino` y `lora_rx.ino` con `LoRaWan_APP.h` de Heltec (`Radio.SetTxConfig/SetRxConfig`, `Radio.Send`, `OnTxDone`, `OnRxDone` con RSSI y SNR, `Radio.IrqProcess`); el TX envía «Hola LoRa #n» cada 2 s; los buffers son de 64 B (el RX recorta a 63). Paquete de entrada: IDE con la URL de paquetes de Heltec, librería «Heltec ESP32 Dev-Boards» (más la auxiliar de OLED, opcional), placa «WiFi LoRa 32(V3)», driver CP210x. **Nunca transmitir sin antena.** Si falla `Mcu.begin(...)`, la librería es antigua.
- **Lectura de RSSI y SNR:** RSSI −30 dBm es muchísimo y −120 casi nada; «ruido de fondo a 125 kHz −117 dBm, así que SNR ≈ RSSI + 117». Valores esperados: mesa −40 dBm y SNR ≈ 10 (se satura); misma sala −30…−55; 100–300 m con vista −55…−80; 300–600 m con obstáculos −80…−100; límite (hoja de datos Heltec WiFi LoRa 32 V3.2, tabla 3.5.2) **SF7 −124, SF10 −130, SF12 −137 dBm** con SNR −7,5 / −15 / −20 dB; potencia máxima 21 ± 1 dBm.
- **Cinco comprobaciones** si no llega nada: antena, parámetros iguales, monitor serie a 115200, placa y puerto, compilación.
- **P2P frente a LoRaWAN:** P2P es nodo↔nodo sin seguridad (quien escucha el canal lee el texto), sin ACK ni reintentos, hasta 255 B en el radio (63 B en el sketch); LoRaWAN añade AES-128, MIC, contador, ADR y de 11 a 242 B según el DR. **En P2P hay que cuidar el buffer interno:** un paquete a la vez (esperar `OnTxDone`), fragmentos que quepan, receptor ágil (copiar en `OnRxDone` y volver a escuchar, sin `Serial` ni `delay`) y ensamblar en RAM.

## Entregables y reto

1. **Entregable 1** (SF7, SF10 y SF12): tiempo en el aire calculado, alcance relativo, tiempo en el aire **medido** (promedio de 10 mensajes con `millis()` entre `Radio.Send` y `OnTxDone`), alcance máximo medido (último punto con recepción, en vista directa y con el TX elevado), RSSI y SNR en ese punto y PDR (20 paquetes por SF); el RX muestra en la OLED el contador, el RSSI y el SNR (ejemplo `LoRaReceiverShow`, `HT_SSD1306Wire.h`, Vext). Guardar foto de la OLED, captura de la geoposición de TX y RX, la tabla, los registros del monitor serie y los dos sketches modificados. **«Todos transmiten a la vez»:** usar el canal del grupo, porque con la misma frecuencia y SF los grupos se oyen entre sí y las cuentas no sirven.
2. **Reto (competencia entre equipos):** enviar una página de ≈2000 caracteres del TX al RX, completa y en orden, con el SF que se elija: fragmentar, numerar (`n/total`), prever pérdidas (reenvío, ronda extra o confirmación). Gana quien la entregue completa y sin errores primero. **No hay código de referencia**: se diseña el protocolo y se justifica en el informe.
3. **Entregable 2:** tiempo teórico frente a real con la página del reto (no con «Hola LoRa»), para SF7, SF10 y SF12: bytes por paquete, N, tiempo en el aire por paquete, T teórico = N·Taire + pausas, T real medido (con reenvíos), diferencia en % y paquetes perdidos/reenviados; gráfica de T teórico y real frente al SF, captura del monitor serie del receptor y un párrafo que explique la diferencia (pausas, espera de `OnTxDone`, impresión por serie, pérdidas y reenvíos). Fecha de entrega: **no figura en el material**.

**Cálculo previo propio** (no medido): con 60 B de texto y 2 B de cabecera por paquete (62 B), una página de 2000 caracteres son N = 34 paquetes y, con CR 4/5 y CRC, el tiempo en el aire por paquete es 118 ms (SF7), 698 ms (SF10) y 2,79 s (SF12), es decir un mínimo de 4,0 s, 23,7 s y 95 s sin pausas ni pérdidas. Con paquetes de 253 B de texto (N = 8) saldría 3,2 s, 18,4 s y 72,2 s, pero cada paquete grande dura más y una pérdida cuesta más. En FCC la permanencia de 400 ms por canal aplica a LoRaWAN; en P2P no hay stack que la imponga (no se comprobó la norma).

## Contraste con lo ya medido (Parte 0 del 8-nov-2026)

- Las **sensibilidades de la hoja de datos de Heltec** (SF7 −124, SF12 −137 dBm) coinciden con las derivadas por fórmula del informe (−124,5 y −137,0): una fuente más para esos valores, aún secundaria (viene de la guía). Para SF10 la guía da −130 dBm frente a −132 de la fórmula con el mismo SNR mínimo.
- La guía dice «SNR ≈ RSSI + 117» (ruido de −117 dBm). Lo medido da un **ruido implícito de −103,5 dBm**: con RSSI de −95 dBm la guía espera SNR ≈ +22 y se midió +2,6 a +3,6 dB. Refuerza que el ruido efectivo del receptor es mayor que el teórico (ver [[laboratorio-l10-lora]]). También concuerda que el SNR «se satura cerca de +10» cerca del transmisor.
- Rango esperado a 100–300 m con vista (−55…−80 dBm) frente a lo medido a 100–200 m (−70…−76): dentro; a 300 m (−95) cae en el rango de «300–600 m con obstáculos».
- **El alcance relativo ×4,2 de SF12 frente a SF7 supone n = 2.** Con el exponente medido (n = 2,88, 3 distancias) saldría ×2,7 (SF12) y ×1,8 (SF10). Es una extrapolación del ajuste, no una medida.
- Las medidas se hicieron a **915,0 MHz** (por defecto del firmware P2P propio), no en el canal del grupo, y con SF7/9/12 (el taller usa SF7/10/12): el SF10 y los tiempos medidos con `millis()` faltan para el Entregable 1.

## Pendiente

- Entregable 1 con SF10 (tiempo en el aire medido, alcance máximo, PDR de 20 paquetes por SF) y la pantalla OLED del receptor.
- El reto y el Entregable 2 (protocolo de fragmentación propio con confirmación y reenvío; tablas y gráfica).
- Adaptar la lista de comprobación de campo (`lista_campo/Lista_comprobacion_campo.pdf`) al canal del grupo y al SF10.
- Confirmar con el docente la fecha de entrega y si el firmware con RadioLib vale en lugar de `LoRaWan_APP.h`.

Ver también [[laboratorio-l10-lora]], [[banco-de-control-ot-lab]] (el tablero con LoRaWAN) y [[pablo-barbecho]].

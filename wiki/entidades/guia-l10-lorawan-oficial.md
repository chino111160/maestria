---
tipo: entidad
modulo: [M8]
tags: [lora, lorawan, rn2903, esp32-plc, guia, rubrica, l10, taller]
fecha_creacion: 2026-11-18
fecha_actualizacion: 2026-12-02
fuentes: 1
estado: activo
---

# Guía oficial de la práctica L10 — IIoT de largo alcance con LoRaWAN (M8)

Fuente cruda: `M8_Informatica Industrial/Laboratorio_L10_LoRa/ii-l10-guia-v2.pdf` (29 págs., numeradas 500–528 en la *Guía de laboratorios*; «versión 1.0 — agosto 2026»; docente [[pablo-barbecho]]). Es el enunciado oficial de la última práctica de la guía (L10, 11.ª de 11, cierra la Unidad 6 junto con la sesión S14). Modalidad: presencial, **en parejas**, 2 h (100 min de banco + 20 de informe). Prerrequisitos: L6 (Modbus RTU) y L9 (MQTT y Node-RED). No incluye los anexos (versiones de bibliotecas, ChirpStack en Docker). Es la guía a la que corresponde el trabajo hecho en [[laboratorio-l10-lora]] (banco virtual con ChirpStack); la teoría de apoyo es la de [[taller-lora-p2p]] y la guía de estudio propia.

## Qué pide
- **Idea:** el ESP32 PLC 14 es a la vez **maestro Modbus RTU** del Controllino (por RS-485) y **nodo LoRaWAN clase A** (módulo RN2903, US915, sub-banda 2); lleva dos variables y dos alarmas hasta el tablero de Node-RED de L9 por pasarela → servidor de red (The Things Stack o ChirpStack) → MQTT. Mensaje de fondo: LoRaWAN paga el alcance y la autonomía con tasa, latencia e imposibilidad de mandar un actuador cuando uno quiera.
- **Teoría (c.1–c.6):** triángulo alcance–tasa–consumo; LPWAN **no sirve para control** (latencia, sin determinismo por ALOHA, bajada racionada); tabla frente a NB-IoT, WirelessHART y WiFi; Ts = 2^SF/B y tiempo en el aire de Semtech (tabla SF7–SF12 con 12 B: 41,2 / 82,4 / 144,4 / 288,8 / 577,5 / 1155,1 ms, **recalculada y coincide**); arquitectura de cuatro piezas, clases A/B/C, OTAA frente a ABP (NwkSKey y AppSKey derivadas de la AppKey), FCnt y repetición; plan US915 y **400 ms de permanencia** (el 1 % es europeo), DR0 = SF10 con 11 B, política de uso justo de TTN (30 s/día y 10 bajadas); N_max = d·T/T_aire (con 22 B: 636 mensajes/h en SF7 y 97 en SF10).
- **Cinco partes:** I puesta en marcha (antena antes de energizar, `setFrequencyPlan(TTN_US)`, registro OTAA con nombre `nombre-apellido`); II el *join* y su diagnóstico (Tablas L10.5–L10.6, fallo provocado con la sub-banda); III carga útil de 9 B (VER + alarmas, TEMP, NIV, TS) y decodificador; IV barrido de SF7/SF9 con 3 posiciones (laboratorio ≈5 m, otro piso ≈40 m, exterior ≈300 m) y **SF12 en modo radio directo** (no existe en la subida de US915); V MQTT hacia el tablero de L9 con la serie LoRaWAN junto a la WiFi.
- **Reto:** transmitir solo por excepción (±2 °C, ±2 %, cambio de alarma, latido de 30 min), Tabla L10.9 y autonomía (C = 2400 mAh, 124 mA, 14 mA, 10 µA).

## Entregables y rúbrica (100 + hasta 10 de reto)
Informe IEEE en `L10_Apellido1_Apellido2.pdf` por el aula virtual (fecha: `[FECHA]`, **sin definir en el PDF**), calificado junto con el de L9 como hito de la Unidad 6. Rúbrica: puesta en marcha 10, unión diagnosticada 12, trama binaria 12, decodificador 8, barrido 13, integración MQTT 8, análisis de 8 ítems 22, discusión con referencias 8, conclusiones 4, repositorio Git 3. Reto: 4 por la excepción funcionando con latido y demostrada en vivo, 4 por la Tabla L10.9 y 2 por la autonomía. **La AppKey no se sube al repositorio** (se penaliza).

## Estado frente a esta guía (2026-11-18)
| Elemento | Estado |
|---|---|
| Partes I–V | Hechas en el banco virtual (7/7); datos de RSSI/SNR **simulados**. Falta la serie WiFi superpuesta y el indicador de `ts_nodo` (necesitan L9) |
| Reto (excepción, Tabla L10.9, autonomía) | Hecho en el banco con escenario sintético |
| §i ítems 1, 3, 7 | Ya en el informe |
| §i ítems 2, 4, 6, 7 (umbral y SF frente a excepción), 8 | **Añadidos el 2026-11-18** al informe: η 40,9 % frente a 87,3 % del JSON (89 B); ≈1 295 nodos por pasarela en SF10 (8 484 en SF7); clase A mejor ≈1,1 s, peor ≈600 s, media ≈300 s; la emisión domina desde ≈18 mensajes/día; bajar SF10→SF7 da ×4,7 de autonomía frente a ×2,5 de la excepción en el escenario denso |
| §i ítem 5 (latencia Modbus TCP / MQTT WiFi / LoRaWAN) | **Parcial (2-dic):** fila de LoRaWAN medida con `time` − `ts_nodo` de 11 envíos del 28-nov (0,06–1,00 s, mediana 0,56 s; resolución 1 s, así que solo se afirma «<1 s») y referencia RS-485 de 18,75 ms (Cuadro del informe). Las filas de Modbus TCP (L7) y MQTT sobre WiFi (L9) quedan «sin medir»: L9 aún no está habilitada en la web |
| §j (4 preguntas de discusión) | Respondidas en el informe (sección de discusión) |
| Entregable 6 (foto con antena, croquis de las posiciones) | **Croquis hecho (2-dic):** Fig. 6 del informe, esquemático (5 m mismo nivel; 20, 80 y 200 m otro nivel; sin escala ni orientación, rotulado así). **Foto hecha (2-dic):** el usuario aportó la foto del banco 3 (ESP32 PLC con la antena de 915 MHz y Controllino Mega), incluida como Fig. 3 del informe (`informe_ieee/img/montaje_banco3_antena.jpg`). Entregable 6 completo |
| Entregable 9 (repositorio Git con README y `.gitignore`) | **Hecho el 2026-12-02:** `Laboratorio_L10_LoRa/README.md` (autores, hardware, mapa de registros, trama campo a campo, plan de frecuencias, cómo reproducir) y `.gitignore` de `credenciales.h`; sin claves (revisado: solo marcadores en ceros). Trabajo **individual** (el usuario confirmó el 2-dic que no hay segundo integrante). Falta que el repositorio esté publicado (sin `push` aún) |
| Anexos del informe (§k, X) y referencias (≥4, 2 de 2020+) | **Hecho el 2026-12-02:** anexos A (programas y repositorio) y B (decodificador); TS001 (2020), RP002 (2021, año por confirmar) y Clase 13 (2026) |
| Capturas de la consola del servidor de red (entregables 2 y 3) | **Parcial (2-dic):** Fig. 5 del informe = captura real de la consola del ChirpStack propio (lista de eventos y detalle del nodo2, FCnt 17: carga en hexadecimal/base64 + objeto decodificado + DevAddr). La consola solo guarda ~13 tramas por dispositivo, así que **el JoinRequest/JoinAccept y el FCnt 0 del 28-nov ya no se ven**; van como cuadro (7 uniones del nodo2 y FCnt 0 a las 11:17:36) hecho con las tramas exportadas, rotulado «no es captura». Falta la captura de un fallo provocado, solo posible con la pasarela apuntando a un servidor |
| Entregable 10 | El informe es **solo de L10**; la guía pide el conjunto L9–L10 en pareja |

**Salvedad:** las tres hipótesis de §d no se escribieron antes de encender el banco; el informe las presenta como predicciones calculadas después y lo dice. Las corrientes y la pila del cálculo de autonomía vienen de la guía del banco, no están medidas. En el ítem 6 el orden de magnitud del *watchdog* de un enclavamiento (decenas a cientos de ms) es un valor típico, no de la guía.

Ver también [[laboratorio-l10-lora]], [[taller-lora-p2p]], [[banco-de-control-ot-lab]].

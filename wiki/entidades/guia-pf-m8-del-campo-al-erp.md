---
tipo: entidad
modulo: [M8]
tags: [proyecto-final, guia, rubrica, modbus-tcp, opc-ua, lorawan, node-red, odoo, piramide-cim, chirpstack]
fecha_creacion: 2026-12-02
fecha_actualizacion: 2026-12-11
fuentes: 2
estado: activo
---

# Guía oficial del proyecto final de M8: «Del campo al ERP» (variante presencial)

Fuente cruda: `M8_Informatica Industrial/Proyecto_Final_M8/ii-pf-presencial-v1.pdf` (24 págs.; en esa carpeta es una «impresión a PDF» solo-imagen del 2-dic; el original con texto está en Descargas, `ii-pf-presencial-v1.pdf` del 28-nov). «Versión 1.0, noviembre 2026». Docente [[pablo-barbecho]]. Modalidad **presencial, en parejas**, sobre el banco físico; 7 fases (F0–F6) que suman **27 h de grupo**. Ponderación: la del sílabo (la sesión 16 decía 30 %, ver [[proyecto-final-m8-integrador]]). **Esta guía sustituye al enunciado de la Sesión 16 como definición de qué hay que construir**: el piso ya no es el lazo Modbus RTU con HMI.

## Qué hay que construir

Una planta de agua con dos estaciones y dos caminos de datos que convergen en Node-RED y terminan en Odoo:

| Camino | Elementos | Protocolos |
|---|---|---|
| **Bomba EB-01** (cableado, con mando) | P1 (presión, A0) y relés R0/R1 del **Controllino Mega**, que es **servidor Modbus TCP** 192.168.10.11:502 (unidad 1) con lógica y protección local → pasarela **opcua-py** (objeto `Bombeo`, ns=2) → UaExpert y Node-RED | Modbus TCP 502, OPC UA 4840 |
| **Tanque TR-01** (radio, solo monitoreo) | P2 (nivel, I0.7) en el **ESP32 PLC 14 + RN2903**, clase A, OTAA, **sub-banda 2** (us915_1) → pasarela HT-M7603 (192.168.10.70 → PC 192.168.10.1, UDP 1700) → **ChirpStack propio** (:8089) → broker `tab-broker` 192.168.1.50:1883 → Node-RED | LoRaWAN, UDP 1700, MQTT |
| **Gestión** | Node-RED, pestaña «Gestión» (Nivel 3): reglas R1 (Bombeo.Alarma >10 s → solicitud prioridad '3' sobre B-101) y R2 (alarma_temp o alarma_nivel → prioridad '2' sobre TR-01) → **Odoo 17**, app Mantenimiento, por JSON-RPC (`execute_kw`, `search_count` antes de `create` para **no duplicar**) | HTTP + JSON-RPC 8069 |

Regla de diseño: **LoRaWAN no cierra lazos de protección**; la protección de la bomba vive en el PLC y funciona con el cable Ethernet desconectado (>818 cuentas = 8,0 bar para y enclava; se libera con I18 y <716 cuentas = 7,0 bar). Mapa Modbus: reg. 0 presión, 1 bomba en marcha (R0), 4 orden, 5 baliza de alarma. Pulsadores: I16 marcha, I17 paro, I18 rearme. Trampa señalada: el esqueleto del Taller 3b atiende al cliente dentro de un bucle, así que la lógica hay que sacarla al `loop()`. El servidor Modbus atiende **un cliente a la vez**: la pasarela OPC UA es el único cliente permanente.

Node-RED (ot-lab, :1880) con **un solo tablero** y dos pestañas, «Supervisión» (Nivel 2) y «Gestión» (Nivel 3); cada grupo muestra la **antigüedad del dato** (en el tanque, con `ts_nodo`, no con la hora de recepción) y un indicador «sin datos». Para la bomba se vigila el código de estado y la marca de origen de `Bombeo.Presion`, que distinguen «no cambió» de «el PLC ya no responde».

## Fases, evidencias y entregables

- **F0** (3 h) entorno: red 192.168.10.0/24 en el adaptador USB-Ethernet; ot-lab (solo node-red, opcua-py, opcua-explorer), banco virtual 3D (solo red interna, broker y pila ChirpStack `l10`), Odoo del Ing. Galo; repositorio y borrador de pirámide.
- **F1** (4 h) Controllino Modbus TCP + protección; captura Wireshark (la única que se pide).
- **F2** (3 h) objeto `Bombeo` en opcua-py y validación con UaExpert (cuatro capturas; escritura rechazada; fallo provocado).
- **F3** (5 h) LoRaWAN: antena, P2 a I0.7, DS3231, ChirpStack (app `banco-l10`, perfil `us915-fsb2-banco`), pasarela, unión, ascendente decodificado, `mosquitto_sub`. Plan B autorizado: nodo Heltec V3.
- **F4** (3 h) Node-RED, tablero único. **F5** (4 h) Odoo y antirrepetición. **F6** (5 h) prueba extremo a extremo, fallo provocado, pirámide CIM definitiva y Tabla PF.8.
- **Entregables (12):** informe IEEE `PF_Apellido1_Apellido2.pdf`; **verificación del docente en vivo** (hoja PF.9 firmada, sin ella «no se considera entregado»); pirámide CIM de una página; programas sin claves; modelo OPC UA exportado y 4 capturas; evidencias de ChirpStack; flujos de Node-RED exportados y captura del tablero; evidencias de Odoo; tablas de §h; captura Modbus TCP; **fotos del banco** (montaje con antena, Ethernet, pasarela); repositorio con README de réplica.
- **Informe (§k):** secciones I–X; resumen ≤150 palabras; ≥4 referencias, 2 de 2020+; **cita obligatoria de IEC 62264-1**; ≥3 conclusiones respaldadas por observaciones; anexos con la hoja firmada. Entrega por Moodle **24 h antes de la sesión de cierre**; plagio o generación automática sin verificación experimental = 0.
- **Hitos:** 1 (F0–F2, 10 h), 2 (F3–F4, 8 h), 3 (F5–F6, 9 h, validación final). Fechas: `[FECHA]` en el PDF; la web da **sáb 19-dic-2026 23:00** (ver [[../estudio/pendientes]]).
- **Validación final, por orden:** dato de la bomba (el docente mueve P1), solicitud sin duplicados (alarma forzada dos veces), dato del tanque, `Bombeo.Presion` en Good, pirámide de memoria (pregunta oral), fallo provocado (PLC sin Ethernet: aviso en el tablero y bomba protegida). Las contingencias descuentan en el criterio afectado.

## Rúbrica (100)

PLC de bombeo 6 · objeto Bombeo/OPC UA 6 · LoRaWAN 8 · Node-RED 6 · Odoo 8 · pirámide CIM y trazabilidad 6 (las seis de ejecución = 40) · validación del docente en clase 10 · análisis de resultados 20 · discusión con referencias y justificación normativa 15 · conclusiones 5 · repositorio de **ambos integrantes** y sin claves 10. Análisis (§i): ¿qué camino es más rápido y por qué?, ¿qué pasa al desconectar el PLC?, ¿por qué no se duplican las solicitudes?, ¿qué nivel CIM toma cada decisión? Discusión (§j): una orden baja y un dato sube (Odoo→PLC y por qué no por LoRaWAN), OPC UA como punto único de agregación, dónde termina el Nivel 2 y empieza el 3 (criterio con IEC 62264-1).

## Comparación con la propuesta de arquitectura del 28-nov

La propuesta ([`propuesta/Propuesta_Arquitectura_M8.pdf`](<../../reciclaje/M8_Informatica Industrial/Proyecto_Final_M8/propuesta/>) (retirada a `reciclaje/` el 11-dic-2026)) se hizo con el enunciado de la Sesión 16 y **ya no encaja con esta guía**.

| Aspecto | Propuesta del 28-nov | Guía PF presencial |
|---|---|---|
| Piso | Lazo Modbus RTU/RS-485: PLC 14 esclavo, Mega maestro, relé con foco, HMI Stone RS-232 | Mega como **servidor Modbus TCP** (Ethernet) con bombeo y protección; **sin RS-485 ni HMI** |
| Proceso | Recinto con ventilación (temperatura, histéresis 2 °C) | Bomba (presión P1, umbral 818/716) y tanque (nivel P2) |
| Rol del PLC 14 | Esclavo Modbus **y** nodo LoRaWAN | **Solo nodo LoRaWAN**: lee I0.7 y calcula las alarmas; no hay Modbus en él |
| Trama LoRaWAN | v2 propia: relé, temperatura, **consigna**, hora | La **de L10 tal cual** (VER+alarmas, TEMP, NIV, TS) y su decodificador |
| Servidor LoRaWAN y sub-banda | Duda abierta: ChirpStack y sub-banda 1 | **Resuelta:** ChirpStack propio y **sub-banda 2** (us915_1) |
| Telemetría y tablero | Bróker MQTT con TLS 8883 + **ThingsBoard** | Broker `tab-broker` 1883 sin TLS (aislado) + **Node-RED** (tablero único) |
| Seguridad | Extensión 4: IEC 62443, zonas/conductos, TLS, Wireshark antes/después | **Ya no es entregable**; solo avisos de seguridad (§f) y la cita de IEC 62264-1 |
| Capas nuevas | — | **OPC UA** (opcua-py + UaExpert), **Odoo** (solicitudes sin duplicados), **pirámide CIM** |
| Evaluación | Defensa 12 min con diapositivas | Verificación **en vivo** por fases (hoja firmada) y 3 hitos; sin diapositivas |
| Integrantes | «Por definir» | Parejas (la rúbrica habla de «ambos integrantes») |

**Qué se salva de lo hecho:** el L10 aporta casi toda la fase F3 (nodo OTAA con RN2903, trama de 9 B, decodificador `codec_rn2903_plc14.js`, tablero y flujo Node-RED de la Parte V, README, `.gitignore` de credenciales, patrón de informe IEEE). El programa `esp32plc14_modbus_lorawan.ino` hace del PLC 14 el *maestro* que consulta al Controllino por RS-485; aquí basta **quitar la consulta Modbus y leer I0.7** (más el DS3231 para `ts_nodo`), así que ya no hace falta invertir roles como decía la propuesta. **Qué se descarta:** el mapa de registros 0–3/10–11, el control todo-nada de temperatura, el HMI Stone, la trama v2 y la parte de TLS/zonas (el material de IEC 62443 queda como apoyo de la discusión).

## Riesgos y detalles a vigilar

- **Pasarela:** el Paso 18 manda apuntar la HT-M7603 al PC (192.168.10.1, UDP 1700). En el L10 la pasarela compartida fue el mayor problema (otros grupos la redirigen); la guía la lista como material del banco (1 por banco) y da como plan B el Heltec V3. Confirmar si cada banco tiene la suya.
- **Sub-banda 2:** el ChirpStack propio del L10 está en `us915_0` (sub-banda 1) en el puerto 8080; la guía espera la pila `l10` del banco virtual 3D (:8089, app `banco-l10`, perfil `us915-fsb2-banco`). Hay que comprobar que esa pila sigue instalada y registrar el DevEUI del RN2903 con nombre `nombre-apellido`.
- **Piezas por verificar en el vault:** UaExpert con cuenta, Odoo de la sesión del Ing. Galo (puerto 8069, base `banco`, Odoo 17), ot-lab con las paletas OPC UA y de tablero, DS3231 y potenciómetros del banco.
- **Dos puntos que la guía marca como no ensayados en clase:** la conexión Node-RED del ot-lab con el broker del banco virtual y con Odoo (`host.docker.internal`), y el origen «pasarela Modbus» de opcua-py hacia un PLC físico.
- **Pareja:** el trabajo del L10 lo hizo el usuario solo; la guía da por hecho dos integrantes (demo ejecutable por cualquiera de los dos, repositorio de ambos). Conviene preguntar al docente.

## Inventario del PC (11-dic-2026, sin arrancar nada)

- **Pila `l10`** (banco virtual): instalada, detenida; ChirpStack publicado en :8089.
- **Banco virtual 3D** (`tab-*`, con `tab-broker`): imágenes y contenedores creados, detenidos; vive en `Laboratorio_L10_LoRa/Practicas-Banco-Deet/tablero`.
- **ot-lab** (WSL, `/home/chino111160/ot-lab`): `node-red`, `opcua-py`, `opcua-explorer` creados, detenidos. Node-RED tiene las paletas Modbus y OPC UA; **falta la de tablero**.
- **Odoo: no está instalado** (no hay imagen ni contenedor).
- **UaExpert:** instalado. **ChirpStack propio del L10** (:8080): en marcha; antes de usar las pilas del proyecto conviene detenerlo para no chocar en UDP 1700.
- **Variante virtual:** comparada abajo.

## Variante virtual (`ii-pf-virtual-v1.pdf`, ingerida el 11-dic)

«Proyecto PV», 24 págs., en `Proyecto_Final_M8/`. Todo corre en el banco virtual 3D y Docker; mismo caso, mismos entregables y **la misma rúbrica de 100**. Dice ser la guía «para quienes cursan a distancia» y admite **parejas a distancia o individual**.

| Aspecto | Presencial | Virtual |
|---|---|---|
| PLC de bombeo | Controllino Mega, 192.168.10.11, pulsadores I16–I18 | ESP32 PLC del tablero 2, 192.168.1.20, sirve registros 0–9; rearme escribiendo 0 en el reg. 5 |
| OPC UA | `opcua-py` del ot-lab, :4840/lab/, UInt16 solo lectura | `l13-opcua`, :4841/banco/, `modelo.json`, booleanos, `Bomba`/`Alarma` escribibles con interbloqueo `Remote` |
| Tanque | PLC 14 lee I0.7 (nivel); temperatura fija | Montaje del L10 sin cambios: PLC 1 + Controllino 1 por RS-485; temperatura en P1, nivel fijo por puente (R2 usa solo temperatura) |
| Gateway | HT-M7603 real | Emulada, sub-banda 2 |
| Node-RED | ot-lab (:1880) | Del banco (:1890), Dashboard 2.0; no arrancar el ot-lab |
| Odoo | Entorno del Ing. Galo | El mismo, como pila `l11` del banco (~3,5 GB, se descarga desde el portal) |
| Horas | 27 | 22 |
| Verificación | En el banco, hoja firmada | Remota en la sesión de clase, compartiendo pantalla; sin visto bueno de F0–F6 no se considera entregado |
| Informe | `PF_…pdf`, IEC 62264-1 obligatoria, fotos | `PV_…pdf`, citar la API de Odoo, capturas fechadas del 3D |

El docente advierte como **no comprobado**: que las tres pilas convivan, el servidor Modbus en el PLC del tablero 2, la paleta OPC UA en el Node-RED del banco y la llamada a Odoo desde él.

**Estado del banco local (11-dic):** `Practicas-Banco-Deet` está en un commit del 29-oct y el repositorio remoto tiene commits nuevos (la guía pide `git pull`); hay un cambio local en `tablero/nodered/flows.json`. Prácticas L10, L11 y L13 presentes. 307 GB libres.

**Actualizado y arrancado el 11-dic:** banco al commit `00d0529` (7-dic), portal :8090/lab con pasarela, equipos 4/4 y tablero 3D en verde. Flujo propio respaldado en `Laboratorio_L10_LoRa/respaldo_banco_20261211/` y reañadido; se desactivó la pestaña «L10 referencia» para no publicar dos veces. Se arranca con `.\iniciar.cmd` y se apaga con `.\iniciar.cmd parar`. **Fase 0 hecha:** preparadas L13, L11 y L10 (en ese orden; no volver a pulsar «Preparar») y siete contenedores arriba. El trabajo vive en `Proyecto_Final_M8/virtual/` (pilas OPC UA y Odoo, flujos de Node-RED, programas, evidencias, `arrancar.ps1`/`parar.ps1` y README); solo ChirpStack y el cableado 3D siguen en la carpeta del banco. **Fase 1 hecha (11-dic):** tablero 2 cableado y PLC de bombeo (`esp32plc2_bombeo_modbus_tcp.ino`) en 192.168.1.20; probados con mbpoll el disparo a ≥818 cuentas, el enclavamiento y el rearme solo por debajo de 716. **Fase 2 hecha (11-dic):** objeto `Bombeo` (5 variables) publicado en `opc.tcp://localhost:4841/banco/` y validado con UaExpert (árbol, atributos, suscripción, escritura rechazada con `Remote` en false y arranque con `Remote` en true; contadores 2 escrituras, 1 rechazada). **Fase 3 hecha (11-dic):** el tanque del tablero 1 llega por LoRaWAN a ChirpStack y al broker (autocorrector 7/7; la casilla de Node-RED ya pasa con el flujo heredado de L10). Envío cada 20 s. Hallazgo para el informe: en US915 DR0 la carga máxima es 11 B; cuando el servidor pide el estado del dispositivo (`DevStatusReq`), la respuesta MAC de 3 B deja sin sitio a la trama de 9 B y el módulo rechaza todos los envíos siguientes; se resuelve en el programa mandando antes una trama de 1 B que la transporta. **Fase 4 hecha (11-dic):** un solo tablero (Dashboard 2.0) con el bombeo por OPC UA (suscripción) y el tanque por LoRaWAN, cada uno con la hora de su último dato; autocorrector 7/7. Con la pasarela detenida el tablero muestra «SIN CONEXIÓN» y al volver se resuscribe solo; la presión llega en segundos y el tanque cada 20 s. **Fase 5 hecha (11-dic):** Node-RED crea solicitudes correctivas en Odoo 17 por JSON-RPC (login, `search_count` contra duplicados y `create`); ensayo de la guía cumplido en los dos equipos (la 1.ª alarma crea, la 2.ª no, tras cerrar la 3.ª vuelve a crear: cuatro solicitudes, ninguna duplicada). Es el cierre vertical de la pirámide: del sensor (campo) a la orden de trabajo (ERP). **Fase 6, pruebas hechas e informe en borrador (11-dic):** los dos datos seguidos eslabón por eslabón; tras un cambio simultáneo la presión llegó al broker en 0,47–0,70 s y la temperatura en 7,7–20,6 s. **Hallazgo:** al desconectar la red del PLC, la pasarela OPC UA marca `plc: false` pero sigue entregando el último valor como `Good` (la calidad del dato no avisa); se añadió al tablero una fila «PLC del bombeo» que lee el estado de la pasarela. Informe IEEE de 12 páginas en `Proyecto_Final_M8/virtual/informe/`. El docente **aceptó la variante virtual hecha en solitario** (confirmado por el usuario el 11-dic). Repositorio privado: https://github.com/chino111160/m8-del-campo-al-erp (carpeta `virtual/`, repo propio desde el 11-dic). Las dos predicciones de la sección d) no se anotaron antes de empezar y el informe lo dice así. Faltan la demostración en vivo (visto bueno F0–F6) y dar acceso al repositorio al docente.

## Variante presencial: preparación (11-dic-2026)

El usuario la hace **individualmente y aparte**; la virtual queda como está. Todo vive en `M8_Informatica Industrial/Proyecto_Final_M8/presencial/` (repositorio local propio, ignorado por el vault, sin remoto). La entrada es `PROCESO_banco_presencial.pdf`: hoja de banco por fases, con las dos predicciones en la primera página. **Fecha de acceso al banco: sin confirmar.**

- **Hecho:** programa del Controllino (lógica y protección en cada ciclo, el cliente Modbus nuevo reemplaza al viejo), nodo del PLC 14 (I0.7 + DS3231, sub-banda 2, 30 s, temperatura fija 20,0 °C), modelo `Bombeo`, flujo de Node-RED (pestañas Supervisión y Gestión, contraseñas fuera del flujo), Odoo propio con volúmenes `pfpres_*` y scripts de arranque.
- **Comprobado solo con equipos simulados:** pasarela, flujo, aviso «sin datos» (5 s bomba, 75 s tanque) y reglas sin duplicados. El Controllino compila; el nodo compila sin enlazar. **Nada probado en el banco físico.**
- **Fallo del Explorador OPC UA del ot-lab:** con `UInt16` por «pasarela Modbus» el `server.py` generado muere al arrancar (doble `ua.Variant`), y muere si el esclavo deja de responder. Se corrige después de cada «Guardar y reiniciar» con `scripts/corregir_opcua.ps1`. Probablemente afecta a todo el curso: avisar al docente.
- **En el ot-lab (11-dic):** paleta `@flowfuse/node-red-dashboard` 1.36.1 instalada y flujo presencial importado (carga sin nodos desconocidos; falta `pf_odoo.json`); la pestaña anterior «Flow 1» quedó desactivada. Copias previas en archivos `*.antes_pf` de `~/ot-lab`.
- **Odoo presencial preparado (11-dic):** base `banco` sin datos de demostración, Mantenimiento, equipos B-101 (id 1) y TR-01 (id 2); volúmenes `pfpres_*`, contenedores detenidos (comparten el 8069 con el de la virtual). Login probado con la configuración del flujo; aún no se ha creado ninguna solicitud desde Node-RED contra él.
- **Esquema de la red (11-dic):** `presencial/ARQUITECTURA_red_presencial.pdf` (5 págs.): diagrama campo/red del banco/PC, tabla de cada bloque (dónde vive, IP y puerto, *dónde* está la credencial, qué hace, qué anota), recorrido en 16 pasos con analogías y borrador de la tabla PF.8. Pendiente de confirmar con el docente: si la pasarela HT-M7603 del banco 4 es propia o compartida y su IP real (192.168.10.70 según la guía; 192.168.1.70 en el banco virtual); su clave de fábrica no está registrada.
- **Simulación completa (11-dic):** `presencial/simulacion/` (Controllino falso por Modbus TCP, nodo LoRa falso que publica el evento `up` en el broker, `simular.ps1`, `limpiar_odoo.py`, `LEEME.md` con el paso a lo real). Probado de punta a punta con OPC UA, Node-RED, tablero y el Odoo real: sobrepresión → solicitud B-101 (prioridad 3), nivel 12 % → TR-01 (prioridad 2), sin duplicados, «SIN DATOS» a los 5 s y 75 s. Informe: `simulacion/INFORME_simulacion.pdf` (3 págs.). Las 2 solicitudes de prueba se borraron de Odoo y `arrancar.ps1` ya carga el acceso a Odoo tras copiarlo (fallo hallado: sin eso las reglas daban «Sin sesión en Odoo»). **No es evidencia de la práctica.** Antes del banco: `limpiar_odoo.py --si` y `simular.ps1 real`. Hallazgo: el UDP 1700 lo ocupa el contenedor `chirpstack-gateway-bridge` de la pila anterior de L10, y `l10-gateway-bridge` no arranca; hay que decidir cuál pila usar con la pasarela física.
- **Cableado según los enunciados del banco:** P1 entre +24 V y 0 V, cursor a A0; P2 entre 5 V y GND, cursor a I0.7.
- **Antecedente real:** el 28-nov el PLC 14 con RN2903 se unió a ChirpStack propio por la HT-M7603 con el programa base ([[laboratorio-l10-lora]]); reportó LoRaWAN 1.0.2, distinto del perfil `us915-fsb2-banco` (1.0.4).

Ver también [[proyecto-final-m8-integrador]], [[guia-l10-lorawan-oficial]], [[laboratorio-l10-lora]], [[taller-6-plc-fisicos]], [[banco-de-control-ot-lab]], [[entorno-ot-lab-docker]].

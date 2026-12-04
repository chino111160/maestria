---
tipo: entidad
modulo: [M1, M8]
tags: [iot, smart-cities, coap, 6lowpan, exi, arquitectura, fusion-de-datos, trafico, paper]
fecha_creacion: 2026-12-03
fecha_actualizacion: 2026-12-03
fuentes: 1
estado: activo
---

# Zanella et al. (2014): «Internet of Things for Smart Cities»

A. Zanella, N. Bui, A. Castellani, L. Vangelista y M. Zorzi, *IEEE Internet of Things Journal*, vol. 1, n.º 1, pp. 22–32, feb-2014 (DOI 10.1109/JIOT.2014.2306328). Universidad de Padua y Patavina Technologies. Es uno de los *surveys* más citados sobre IoT urbano. Revisa los servicios de una ciudad inteligente, propone una arquitectura de referencia basada en estándares abiertos del IETF y la ilustra con un despliegue real: **Padova Smart City**.

**Fuente:** `M1_Sistemas de Investigacion/proyecto final/papers/7 Internet_of_Things_for_Smart_Cities.pdf` (11 págs.). Las dos copias idénticas que había (`7 Zanella, A. et al. (2014).pdf` en la raíz de M1 y `proyecto final/14 papers/3 IoTSmartCities.pdf`) se retiraron a `reciclaje/` el 2026-12-03. No se cita en el trabajo final de M1 ([[proyecto-final-iot-ciudades-inteligentes]]), que se limita a 2020–2026.

## 1. Servicios urbanos (Tabla I)

La tabla resume nueve servicios: red sugerida, tasa de tráfico, retardo tolerable, alimentación y factibilidad (1 = fácil, 3 = difícil).

| Servicio | Red | Tráfico | Retardo tolerable | Factibilidad |
|---|---|---|---|---|
| Salud estructural de edificios | 802.15.4, Wi-Fi, Ethernet | 1 paquete / 10 min | 30 min (10 s en alarmas) | 1 |
| Gestión de residuos | Wi-Fi, 3G, 4G | 1 paquete / hora | 30 min | 2 |
| Calidad del aire | 802.15.4, Bluetooth, Wi-Fi | 1 paquete / 30 min | 5 min | 1 |
| Ruido | 802.15.4, Ethernet | 1 paquete / 10 min | 5 min (10 s en alarmas) | 2 |
| **Congestión de tráfico** | 802.15.4, Bluetooth, Wi-Fi, Ethernet | 1 paquete / 10 min | **5 min** | **3** |
| Consumo energético de la ciudad | PLC, Ethernet | 1 paquete / 10 min | 5 min (menos para control) | 2 |
| Estacionamiento inteligente | 802.15.4, Ethernet | Bajo demanda | 1 min | 1 |
| Alumbrado inteligente | 802.15.4, Wi-Fi, Ethernet | Bajo demanda | 1 min | 2 |
| Edificios públicos | 802.15.4, Wi-Fi, Ethernet | 1 paquete / 10 min (control local: cada 30 s) | 5 min (unos segundos en control local) | 2 |

**Tráfico** es el único servicio con factibilidad 3: el artículo lo plantea como combinación de sensores de calidad del aire y acústicos en la vía, más el GPS de los vehículos, como fuente más densa que las cámaras.

La conclusión de la tabla es que **lo que frena estos servicios no es la técnica**, sino la falta de una arquitectura de comunicación y de servicios aceptada por todos. Las barreras son tres: **políticas** (quién decide), **técnicas** (interoperabilidad) y **financieras** (no hay modelo de negocio). Recomiendan empezar por servicios con retorno claro, como el estacionamiento.

## 2. Arquitectura de referencia

- **Centralizada.** Los dispositivos periféricos envían sus datos a un **centro de control**, donde se almacenan y se procesan.
- **Dos pilas de protocolos que se traducen entre sí:**

| Capa | Sin restricciones | Nodos limitados |
|---|---|---|
| Datos | XML | **EXI** (XML binario; con esquema o sin él) |
| Aplicación y transporte | HTTP sobre TCP | **CoAP** sobre UDP (métodos REST, códigos equivalentes) |
| Red | IPv4 / IPv6 | **6LoWPAN** (compresión de cabeceras IPv6 y UDP) |

- **Traducción entre IPv4 e IPv6:** por puertos (v4/v6 PAT), por nombre de dominio (DNS que devuelve el proxy) y por mapeo de URI (proxy inverso).
- **Enlace:** tecnologías sin restricciones (Ethernet, Wi-Fi, fibra, PLC de banda ancha, UMTS, LTE) en el núcleo, y tecnologías limitadas (802.15.4, BLE, Wi-Fi de bajo consumo, PLC, NFC, RFID; menos de 1 Mbit/s y con ciclo de trabajo) en la periferia.
- **Dispositivos:** servidores de *backend* (base de datos, web, ERP), ***gateways*** que traducen entre las pilas y nodos periféricos de unos 10 USD.
- **Proxy HTTP–CoAP con caché.** Mantiene actualizados los recursos vigilados de dos formas:
  1. **consultando** el nodo periódicamente (*polling*), lo que permite moldear el tráfico;
  2. **suscribiéndose** con *observe* de CoAP, de modo que el nodo solo envía cuando el valor sale de un rango.

## 3. Padova Smart City

Es un piloto con el municipio, la universidad y Patavina Technologies.

- **Nodos en los postes de alumbrado.** Miden luz (para vigilar que la lámpara funcione), temperatura y humedad; uno lleva además un sensor de **benceno**, alimentado de la red. Cada nodo está geolocalizado, así que el dato trae su contexto.
- **Red:** malla 6LoWPAN multisalto sobre 802.15.4 con enrutamiento **RPL**. El *gateway* es *border router*, raíz RPL y sumidero, y se conecta por **fibra** al *backend*. El proxy y la base de datos están en el mismo *gateway*.
- **Mantenimiento:** el operario usa un móvil para localizar el poste, mandar órdenes al nodo y registrar la intervención.
- **Datos:** 7 días de octubre de 2013, suavizados con una **media móvil de 1 h** (unas 10 lecturas, o 120 en el sensor de benceno).
  - La luz sigue el ciclo día/noche; de noche hay picos por las luces de los vehículos.
  - El benceno baja de noche, pero no cambia el fin de semana, lo que sorprendió a los autores.
  - **El 29-oct** hay un pico de benceno que coincide con caída de luz y de temperatura y subida de humedad. Los autores lo interpretan como **un aguacero que congestionó el tráfico**: el tráfico se **infiere cruzando sensores**, sin medirlo directamente.

## Lo que no cubre (es de 2014)

No trata LPWAN (LoRaWAN, NB-IoT, Sigfox), MQTT, *edge* o *fog computing*, analítica ni IA, y apenas menciona la seguridad (una sola referencia). La parte de IPv4 frente a IPv6 ha perdido relevancia. El valor vigente está en la **taxonomía de servicios con sus requisitos** y en el patrón de arquitectura.

## Conexión con la tesis y con la maestría

- **SynchroCity: fusión de datos heterogéneos.** El caso del benceno es una fusión hecha a ojo: varios sensores indirectos que juntos sugieren un estado del tráfico que ninguno mide. SynchroCity formaliza ese razonamiento con fusión bayesiana de visión, APIs e históricos, y entrega además la **incertidumbre** del estado estimado. Es una buena cita para motivar el eje de fusión de [[estado-del-arte]].
- **Latencia: monitoreo frente a control.** La Tabla I da **5 min** de retardo tolerable para monitorear tráfico. El control semafórico adaptativo necesita estados actualizados en **segundos**, el orden del ciclo semafórico. Esa diferencia justifica medir la latencia de sincronización de la sombra digital (ver [[protocolo]] y la medición de jitter en [[tankatwin-simulator-tiempo-real]]).
- **Arquitectura.** La forma «sensores → *gateway* que traduce → centro de control → datos abiertos» es la de la sombra digital. El *gateway* que traduce entre pilas cumple el mismo papel que Node-RED entre OPC UA y MQTT en M8.
- **M8: consultar o suscribirse.** El proxy con *polling* u *observe* es el mismo dilema que [[mqtt-publicar-suscribir]] y que las suscripciones de OPC UA con banda muerta ([[m8-aplicada-a-synchrocity-opcua]]): enviar solo los cambios ahorra red y energía, a costa de la regularidad del muestreo.
- **M1.** Es el antecedente fundacional del [[proyecto-final-iot-ciudades-inteligentes|trabajo final de M1]], que solo revisó 2020–2026. Padova y el plan por fases para Cuenca del trabajo final comparten la idea de **empezar con una «isla» piloto** conectada a la red municipal.
- **M2 y M4: tratamiento de las series.** La media móvil de 1 h sobre sensores ruidosos es el filtrado más simple posible. Con un [[filtro-de-kalman]] se podría estimar el mismo estado con su incertidumbre.

## Ver también

[[m1-sistemas-investigacion]], [[proyecto-final-iot-ciudades-inteligentes]], [[estado-del-arte]], [[mqtt-publicar-suscribir]], [[m8-aplicada-a-synchrocity-opcua]]

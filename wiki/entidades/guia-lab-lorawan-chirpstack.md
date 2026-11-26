---
tipo: entidad
modulo: [M8]
tags: [lorawan, chirpstack, docker, gateway, ht-m7603, mqtt, guia, l10]
fecha_creacion: 2026-11-25
fecha_actualizacion: 2026-11-25
fuentes: 1
estado: activo
---

# Guía «Lab LoRaWAN ChirpStack» (manual de prácticas, cap. 11, págs. 145–160)

Fuente: `M8_Informatica Industrial/Laboratorio_L10_LoRa/Guia_Lab_LoRaWAN_ChirpStack.pdf`, enlazada en la tarjeta «Práctica L10 · banco 3D» de la web del docente. Son 16 páginas; el PDF empieza en la Fig. 11.5, así que faltan los apartados a)–d): objetivos y teoría.

## Qué pide
- **Cada grupo despliega su propio ChirpStack v4** con su **pasarela HT-M7603**. El laboratorio presta de 2 a 3 Heltec V3, una pasarela, el PC y un switch o router. El estudiante aporta cuentas de Docker Hub, de GitHub y de The Things Stack (Discovery FREE; el acceso lo da el docente).
- **Parte I, pasarela:**
  - Al encenderse crea una Wi-Fi `HT-M7603-XXXX` y tiene su web en `192.168.8.1`. Por eso la red `192.168.8.x` del laboratorio es la de la propia pasarela.
  - Hay que elegir modo. En **Packet Forwarder** (UDP 1700), la región y la sub-banda se fijan en la pasarela. En **Basic Station** (WebSocket 3001), las impone ChirpStack con `router_config`. Tablas 11.6 y 11.7: opciones del menú frente a sub-bandas.
- **Parte II, ChirpStack:** cinco contenedores con `docker run` en la red `iot_net`: `postgres`, `redis`, `mi_mqtt` (1883), `chirpstack-gateway-bridge` (1700 o 3001) y `chirpstack` (8080). Región **`us915_0` (sub-banda 1)**, no la 2 del gateway común.
- **Registro:** tenant, región, pasarela *online*, perfil (US915, LoRaWAN 1.0.3, OTAA, clase A), aplicación y nodos con DevEUI, JoinEUI y AppKey.
- **Parte III, nodos:** sketch `github.com/Pbarbecho/lorawan_device`, con la librería de Heltec, máscara `0x00FF`, envío cada 15 s, ADR, fPort 2 y 2 B de temperatura simulada, más su códec.
  - Verificación: JoinRequest, JoinAccept y *uplinks* en LoRaWAN frames.
  - Prueba de ADR: alejar un nodo y ver «Data-rate usage».
- **Datos:** Tabla 11.8 (`docker ps`) y Tabla 11.9 (cinco tramas con DevAddr, FCnt, RSSI y payload).

## Erratas detectadas
- En el `docker run` del puente UDP falta la `\` tras `-p 1700:1700/udp`.
- La ruta `-c ...basicstation-us915_0.` está cortada.
- La Tabla 11.8 y el Listado 11.6 dicen «3001» también en modo UDP.
- La clave correcta es `udp_bind`, no `bind`.
- Su `init.sql` omite `hstore`, que el repositorio oficial sí crea.

## Hecho (25-nov-2026)
- Parte II desplegada y probada en el PC con `chirpstack_guia/desplegar.ps1`: mismos nombres y puertos, `us915_0`, Packet Forwarder.
- Un PUSH_DATA falso entró por `192.168.8.240:1700` y llegó a ChirpStack.
- Los nodos se quedan con el firmware del docente de L10, `NodoHeltecL10.ino`. Se pasan a la sub-banda 1 con `sb 1`, y el perfil lleva MAC 1.0.4 y el códec de 9 B. No se usa el sketch de la guía.
- Ese mismo día el usuario se conectó a la Wi-Fi `HT-M7603-11DB`, que es la pasarela común `40d63cfffe8411db`.

## Pendiente
- Configurar la pasarela, después de fotografiar su configuración y devolverla al terminar.
- Registrar la pasarela y los nodos.
- Tablas 11.8 y 11.9, y la prueba de ADR.
- La cuenta de TTS.
- Preguntar al docente si exige su sketch.

Relacionado: [[guia-l10-lorawan-oficial]], [[laboratorio-l10-lora]], [[chirpstack]].

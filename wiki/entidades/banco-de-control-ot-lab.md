---
tipo: entidad
modulo: [M8]
tags: [hardware, plc, docker, ot-lab]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-30
fuentes: 3
estado: activo
---

# Banco de control físico + laboratorio OT en Docker

Infraestructura de laboratorio de [M8 — Informática Industrial](../modulos/m8-informatica-industrial.md), usada en las 16 sesiones del curso ([[pablo-barbecho]]). Todo hardware/software abierto — sin ecosistemas cerrados de fabricante.

## Banco de control (hardware físico)

- **Fuente AC/DC** — 24V DC para ambos PLC.
- **Controllino Mega** (PLC 1) — ATmega2560, PLC industrial open-source compatible Arduino. E/S a 24V, RS-485 (borneras A/B), relés SPST/SPDT, 9 LEDs (D0-D14), 3 botones (I16-I18).
- **ESP32 PLC 14** (PLC 2, Industrial Shields) — RS-485, Ethernet, WiFi, LoRa. Esclavo Modbus TCP, maestro RTU, cliente MQTT. Entradas I0.1-I0.6, salidas Q0.0-Q0.3, relé REL-A/REL-B.
- **HMI Stone STWC050WT-01** — 5", 800×480px, táctil, RS232, fuente propia 12V.
- **EPC (Entrenador de Planta de Control)** — motor DC + encoder (36 pulsos/rev), usado para el lazo PID de velocidad de ejemplo. Mismo modelo (DataLights) que el EPC de las Prácticas 2-5 del Manual de Laboratorios APE de [[../modulos/m7-modelado-identificacion|M7]] — confirmado por la resolución de encoder (36 ppr) coincidente entre ambas fuentes.
- **Módulo LoRa** RN2903, antena 915MHz.
- **Switch de red Ethernet**, fuente propia.
- **Arduino Opta** — relé lógico programable IEC 61131-3/C++ (referencia complementaria).

Cinco buses conviven en el mismo tablero: RS-485, Ethernet, RS232 (HMI), WiFi, LoRaWAN — la maqueta física de los 3 niveles inferiores de la [[piramide-cim-y-modelo-purdue|pirámide CIM]] (campo, control, supervisión). MES/ERP no existen en el banco: se simulan con Node-RED e Ignition del laboratorio Docker.

## Laboratorio OT en Docker (`ot-lab`)

Réplica en contenedores de una planta completa, idéntica en macOS/Windows/Linux — niveles 0-2 + zona de seguridad:

| Herramienta | Sesión | Rol |
|---|---|---|
| Docker (ot-lab) | D0-D8 | Orquestación de todo el laboratorio |
| Wireshark | S6, D2 | Analizador de tramas: Modbus TCP/RTU, OPC UA, MQTT (5 puntos de captura) |
| GNS3 | S6 | Emulador de redes: switches/routers/firewalls virtuales |
| OpenPLC | S3, S10, L7 | PLC virtual IEC 61131-3 (maestro y esclavo Modbus) |
| Ignition | S3, L2 | SCADA comercial real (Inductive Automation) sobre Modbus TCP/OPC UA/MQTT |
| FUXA | — | SCADA open source, contraste con Ignition |
| Conpot | S15, U6 | Honeypot ICS: la plantilla `default` se presenta como un Siemens S7-200 (S7comm, Modbus, SNMP, HTTP, BACnet, IPMI, FTP, TFTP) para el taller de seguridad |
| Mosquitto | D6 | Broker MQTT |
| Node-RED | D6 | Flujo/orquestación, simula el nivel MES |

## Entorno de desarrollo verificado en este equipo

Ver [[entorno-ot-lab-docker]] para el registro completo de instalación (WSL2 + Docker Desktop + Ubuntu 26.04 desde la reinstalación del 23-sep-2026), los problemas encontrados y resueltos, y los hábitos de trabajo para el semestre. La tabla de los 9 servicios con IPs y puertos, y las 4 comprobaciones, están en [[taller-1-docker]]. Las prácticas guiadas completas de los 5 protocolos/capas (Modbus, OPC UA, SCADA, tráfico, honeypot) están en [[taller-5-practicas-guiadas-otlab]].

## Fuentes

- `Clase 1 - Redes industriales e Industria 4.0.pdf`, `Clase 2 - Piramide CIM...pdf`
- `Taller1_Docker_otlab_INI.pdf` (cap. 4 de la guía de ot-lab)
- `Taller2_Practicas_guiadas_otlab_INI.pdf` (Taller 5, prácticas sobre los 9 servicios)

## Ver también

[[redes-industriales-fundamentos]], [[piramide-cim-y-modelo-purdue]], [[entorno-ot-lab-docker]], [[taller-1-docker]], [[taller-5-practicas-guiadas-otlab]], [[contenedores-docker]], [[pablo-barbecho]]

---
tipo: entidad
modulo: [M8]
tags: [profesor]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 2
estado: activo
---

# Pablo Andrés Barbecho Bautista

Profesor de **[M8 — Informática Industrial](../modulos/m8-informatica-industrial.md)** (código 1220, MCIE, tercer semestre). Contacto: `pablo.barbecho@ucuenca.edu.ec`.

## Estructura del curso

16 sesiones de 100 min, 3 pistas de práctica en paralelo sobre las mismas sesiones: **gris** = banco de control físico (laboratorios L0-L10) · **azul** = laboratorio OT en Docker (D0-D8, ver [[entorno-ot-lab-docker]]) · **rojo** = radio/LoRaWAN con 12 nodos XIAO (W, X).

**Evaluación**: ACD 20 (pruebas escritas por unidad) + APE 30 (talleres/laboratorios con rúbrica, informes en LaTeX formato IEEE doble columna) + AA 20 (lecturas, informes técnicos) + producto académico integrador 30 (proyecto final sobre el banco de control, presentado en S16).

**4 resultados de aprendizaje (RA)**: RA1 interpretar/evaluar/implementar redes y SCADA (U1-U3) · RA2 configurar/simular con software (GNS3, Sinetplan, Docker, Python, Wireshark) (U4-U5-U6) · RA3 analizar tramas de protocolos cableados e inalámbricos (U2-U5) · RA4 diagnosticar/solucionar problemas y aplicar seguridad (U6).

## Hoja de ruta (16 sesiones)

| S | Unidad | Tema | Lab físico | Lab Docker |
|---|---|---|---|---|
| 1 | U1 | Redes industriales e Industria 4.0, OT vs IT | L0 | D0 |
| 2 | U1 | Madurez, pirámide CIM, control vs datos (**cierra U1: prueba + informe L1**) | L1 | D0 |
| 3 | U2 | Control centralizado/distribuido, SCADA | L2 | D1 |
| 4 | U2 | Buses de campo, RS-485 | L3 | — |
| 5 | U2 | Modelo OSI aplicado | L3 (taller) | — |
| 6 | U2 | Wireshark y GNS3 | L4 | D2 |
| 7 | U2 | Sinetplan (PROFINET) | L5 | D3 |
| 8 | U3 | Evaluación de buses | L6 | X1 |
| 9 | U3 | Selección de bus (IEC 61158) | L6 | — |
| 10 | U4 | Modbus RTU/TCP, HART | L7 | D4, X1 |
| 11 | U4 | Profibus, PROFINET | L8 | — |
| 12 | U4 | DNP3, IEC 61850, OPC UA | taller D5 | X5 |
| 13 | U5 | Wireless industrial, MQTT | L9 | D6, W1, X3 |
| 14 | U5 | Seguridad WiFi, LoRaWAN | L10 | D7, W2 |
| 15 | U6 | Seguridad OT, IEC 62443 | taller D8 | X6 |
| 16 | — | Proyecto integrador | X3 | — |

## Fuentes ingeridas

- `Clase 1 - Redes industriales e Industria 4.0.pdf` (2026-09-16) — ver [[redes-industriales-fundamentos]], [[industria-4-0]]
- `Clase 2 - Piramide CIM y redes de control vs datos.pdf` (2026-09-16) — ver [[piramide-cim-y-modelo-purdue]], [[redes-de-control-vs-redes-de-datos]]

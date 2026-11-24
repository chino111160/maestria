---
tipo: entidad
modulo: [M8]
tags: [profesor]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-11-24
fuentes: 3
estado: activo
---

# Pablo Andrés Barbecho Bautista

Profesor de **[M8 — Informática Industrial](../modulos/m8-informatica-industrial.md)** (código 1220, MCIE, tercer semestre). Contacto: `pablo.barbecho@ucuenca.edu.ec`.

## Estructura del curso

16 sesiones de 100 min, 3 pistas de práctica en paralelo sobre las mismas sesiones: **gris** = banco de control físico (laboratorios L0-L10) · **azul** = laboratorio OT en Docker (D0-D8, ver [[entorno-ot-lab-docker]]) · **rojo** = radio/LoRaWAN con 12 nodos XIAO (W, X).

**Evaluación**: ACD 20 (pruebas escritas por unidad) + APE 30 (talleres/laboratorios con rúbrica, informes en LaTeX formato IEEE doble columna) + AA 20 (lecturas, informes técnicos) + producto académico integrador 30 (proyecto final sobre el banco de control, presentado en S16).

**4 resultados de aprendizaje (RA)**: RA1 interpretar/evaluar/implementar redes y SCADA (U1-U3) · RA2 configurar/simular con software (GNS3, Sinetplan, Docker, Python, Wireshark) (U4-U5-U6) · RA3 analizar tramas de protocolos cableados e inalámbricos (U2-U5) · RA4 diagnosticar/solucionar problemas y aplicar seguridad (U6).

## Hoja de ruta (16 sesiones)

Fechas confirmadas por el horario oficial (`formato_horario_profesores Pablo Barbecho-signed.pdf`, firmado 22-jul-2025): S1 = 9-sep-2026, S2 = 16-sep-2026. El calendario oficial solo lista 15 fechas (9/16/23/26-sep, 30-sep, 7/14/21/24-oct, 28-oct, 4/11/18/21/25-nov-2026) para 16 sesiones, así que el mapeo S3 en adelante **no está confirmado** — no se completó la columna Fecha más allá de S2 para no inventar una correspondencia.

| S | Unidad | Tema | Lab físico | Lab Docker | Fecha |
|---|---|---|---|---|---|
| 1 | U1 | Redes industriales e Industria 4.0, OT vs IT | L0 | D0 | 9-sep-2026 |
| 2 | U1 | Madurez, pirámide CIM, control vs datos (**cierra U1: prueba + informe L1**) | L1 | D0 | **16-sep-2026** |
| 3 | U2 | Control centralizado/distribuido, SCADA | L2 | D1 | sin confirmar |
| 4 | U2 | Buses de campo, RS-485 | L3 | — | sin confirmar |
| 5 | U2 | Modelo OSI aplicado | L3 (taller) | — | sin confirmar |
| 6 | U2 | Wireshark y GNS3 | L4 | D2 | sin confirmar |
| 7 | U2 | Sinetplan (PROFINET) | L5 | D3 | sin confirmar |
| 8 | U3 | Evaluación de buses | L6 | X1 | sin confirmar |
| 9 | U3 | Selección de bus (IEC 61158) | L6 | — | sin confirmar |
| 10 | U4 | Modbus RTU/TCP, HART | L7 | D4, X1 | sin confirmar |
| 11 | U4 | Profibus, PROFINET | L8 | — | sin confirmar |
| 12 | U4 | DNP3, IEC 61850, OPC UA | taller D5 | X5 | sin confirmar |
| 13 | U5 | Wireless industrial, MQTT | L9 | D6, W1, X3 | sin confirmar |
| 14 | U5 | Seguridad WiFi, LoRaWAN | L10 | D7, W2 | sin confirmar |
| 15 | U6 | Seguridad OT, IEC 62443 | taller D8 | X6 | sin confirmar |
| 16 | — | Proyecto integrador | X3 | — | sin confirmar |

## Fuentes ingeridas

- `Clase 1 - Redes industriales e Industria 4.0.pdf` (2026-09-16) — ver [[redes-industriales-fundamentos]], [[industria-4-0]]
- `Clase 2 - Piramide CIM y redes de control vs datos.pdf` (2026-09-16) — ver [[piramide-cim-y-modelo-purdue]], [[redes-de-control-vs-redes-de-datos]]
- `formato_horario_profesores Pablo Barbecho-signed.pdf` (2026-09-22) — horario oficial firmado, usado para fechar S1 y S2 de la hoja de ruta arriba

## Repositorios del grupo (director de tesis)

- **`Digital_Shadows`** — código y datos del artículo «Vision- and V2I-based Digital Shadows of a Signalized Intersection» (Barbecho, Delgado y Dominguez): [página](digital-shadows-repositorio.md). Demo corriendo en WSL desde 2026-11-24.
- **`SLR---Efrain`** (privado) — repositorio de la revisión sistemática del OE1; el PR #1 con la versión en inglés y español está abierto a su revisión: [página](slr-articulo-oe1.md).

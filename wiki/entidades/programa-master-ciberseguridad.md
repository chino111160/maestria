---
tipo: entidad
modulo: [M4, M5, M8]
tags: [ciberseguridad, ot, scada, iot, smart-cities, riesgo, forense, curso-externo]
fecha_creacion: 2026-12-03
fecha_actualizacion: 2026-12-03
fuentes: 1
estado: activo
---

# Plan de estudios: Máster Universitario en Ciberseguridad

Es un plan de estudios de un máster externo a la maestría. El folleto **no dice qué universidad lo dicta** ni trae fechas, créditos, modalidad o precio. Por la normativa que cita es un máster **español**: RGPD, Esquema Nacional de Seguridad (ENS), Protección de Infraestructuras Críticas (PIC) y Código de Derecho de la Ciberseguridad. Esa parte legal no se aplica tal cual en Ecuador.

**Fuente:** `Automatizacion/ciberseguridad/Plan de Estudios Master Universitario en Ciberseguridad_0_1.pdf` (4 págs., exportado de Word).

## Plan por bloques

| Bloque | Asignatura | Contenido |
|---|---|---|
| I Auditoría de sistemas de información | Hacking ético | etapas y metodologías de auditoría; recopilación de información; CVSS y vulnerabilidades 0-day; herramientas manuales y automáticas; explotación y consideraciones éticas en sistemas críticos; escalada de privilegios; límites legales; informes técnicos y ejecutivos |
| | Análisis de malware | análisis estático (desensambladores, cadenas, grafo de control de flujo, N-gramas de códigos de operación); análisis dinámico (máquinas virtuales, emuladores, trazado de llamadas); análisis en memoria y en Android |
| | Respuesta a incidentes y análisis forense | gestión y notificación de incidentes; CSIRT, CERT y SOC; plan de respuesta y continuidad de negocio; evidencias en registros de red, sistema de ficheros y actividad maliciosa; cadena de custodia, peritaje y artefactos forenses |
| II Gobierno y gestión de TI | Gobierno de la seguridad | COBIT, normas ISO, certificaciones, alineación con el negocio |
| | Amenazas y análisis de riesgo | vectores de ataque en redes; gestión de riesgos con **MAGERIT** y **NIST SP 800-30** |
| | Monitorización y minería de datos | logs de Windows y Linux; tráfico, puertos y puertas traseras; sistemas de detección y su automatización; **correlación de fuentes heterogéneas**; cloud y Big Data; minería de datos con R |
| III Desarrollo, implantación y operación | Diseño de soluciones | arquitecturas de seguridad en redes, servicios web y microservicios; NIST Cybersecurity Framework; ciclo de desarrollo seguro (SDLC); puesta en producción |
| | **Entornos ubicuos (SCADA, móviles) e infraestructuras críticas** | protocolos y cifrado en IoT y **Smart Cities**; móviles (4G/5G, SMS, Bluetooth); **protección de SCADA y seguridad en Industria 4.0**; infraestructuras críticas y su normativa |
| IV Protección de los activos de información | Criptografía y autenticación | TLS, PKI, servicios de confianza, tokens, identidad, biometría, autenticación en la nube |
| | Cumplimiento normativo y RGPD | legislación española; RGPD y notificación de brechas; derechos digitales; ENS y PIC; marcos ISO, SANS, COBIT e ISACA; Convenio de Budapest |
| V Optativa | Formación CISA | entidades y tipos de certificación; bloques técnico y de gestión de CISA |
| | Código seguro y QA | modelado de amenazas; DevSecOps; contenedores y buenas prácticas; fortificación en Kubernetes |
| VI | Trabajo de fin de máster | — |

**Errata del folleto.** Cita el «plan de respuesta a incidentes (ISO 23301) y continuidad de negocio». Casi seguro se refiere a **ISO 22301**, la norma de continuidad de negocio. La norma de gestión de incidentes es ISO/IEC 27035.

## Conexión con la maestría y con automatización + IA
- **M8 (Informática Industrial).** [[seguridad-en-redes-ot]] es la versión práctica de dos asignaturas de este máster: «Entornos industriales (SCADA)» y «Análisis forense». Ahí están el honeypot Conpot, el escaneo con `nmap` que tumbó un servicio y la correlación forense byte a byte del [[taller-5-practicas-guiadas-otlab]]. La segmentación por zonas de [[piramide-cim-y-modelo-purdue]] es la base de la seguridad OT. El curso de PLC y SCADA ([[programa-plc-scada-siemens-rockwell]]) solo menciona IEC 62443 de pasada, y **la norma tampoco aparece en este plan**. La seguridad OT específica (IEC 62443, ISA/IEC) habría que buscarla en otra fuente.
- **M4 y M5 (datos y redes).** «Monitorización y data mining» es donde la IA entra en la ciberseguridad: detección de anomalías y correlación de logs heterogéneos. Lo más cercano en el vault es [[proyecto-julia-deteccion-anomalias-redes]] (centralidad, propagación SIR, Louvain para botnets).
- **Contenedores.** La optativa de Kubernetes continúa lo que [[taller-1-docker]] y [[contenedores-docker]] hicieron con Docker en el laboratorio OT.
- **Tesis (SynchroCity).** El bloque III trata IoT y **Smart Cities**. Una sombra digital que fusiona cámaras, APIs externas e históricos municipales tiene una superficie de ataque propia: datos falsos inyectados, APIs comprometidas, privacidad de matrículas y personas en el video. La **fusión bayesiana con calidad del dato** ya es, en parte, una defensa contra datos anómalos. La integridad y la procedencia de las fuentes encajan como riesgo o trabajo futuro del protocolo; ver [[protocolo]].

## Estado
Solo es material de referencia. No consta que el usuario piense inscribirse.

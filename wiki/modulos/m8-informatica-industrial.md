---
tipo: modulo
modulo: [M8]
tags: [redes-industriales, industria-4.0, docker, scada]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 3
estado: activo
---

# M8 — Informática Industrial

Fuente cruda: [`../../M8_Informatica Industrial/`](<../../M8_Informatica Industrial/>)

Redes industriales e Industria 4.0, pirámide CIM y modelo Purdue, redes de control vs. redes de datos, contenedores Docker para un laboratorio OT completo. Profesor: [[pablo-barbecho]]. Curso muy orientado a práctica: banco de control físico + laboratorio OT en Docker (ver [[banco-de-control-ot-lab]]).

## Fuentes ingeridas

- [x] `Clase 1 - Redes industriales e Industria 4.0.pdf` (2026-09-16, 56 slides) — presentación del módulo, motivación (casos DataLights Cuenca), qué es una red industrial (controladores, SCADA/DCS, modelos de conexión, tipos de tráfico, topologías), Industria 4.0 (4 revoluciones, CPS, tecnologías habilitadoras, arquitectura IIoT), OT vs IT, aterrizaje en el banco de control. Ver [[redes-industriales-fundamentos]], [[industria-4-0]].
- [x] `Clase 2 - Piramide CIM y redes de control vs datos.pdf` (2026-09-16, 74 slides) — modelo de madurez (4 etapas, con el mismo banco de control como hilo conductor), pirámide CIM (5 niveles) vs. modelo Purdue (0-5 + IDMZ 3.5), actualización 2026 (NAMUR NOA), redes de control vs. redes de datos, cierre de Unidad 1 con quiz de 5 preguntas. Ver [[piramide-cim-y-modelo-purdue]], [[redes-de-control-vs-redes-de-datos]].
- [x] `docker/Instalacion Docker y WSL2 - OT-Lab (registro).docx` (2026-09-16) — registro propio de instalación del entorno OT-Lab (WSL2+Docker+Ubuntu), 100% operativo, con 2 problemas reales resueltos. Ver [[entorno-ot-lab-docker]].

## Fuentes de referencia (no ingeridas en detalle)

- `formato_horario_profesores Pablo Barbecho-signed.pdf` — horario del profesor, 1 página, sin contenido de curso.
- `docker/Docker y WSL2 para el OT-Lab.html` (+ `_files/`) — guardado roto de un Artifact (sin contenido real); el registro real está en el `.docx` ya ingerido.

## Conceptos generados

[[redes-industriales-fundamentos]], [[industria-4-0]], [[piramide-cim-y-modelo-purdue]], [[redes-de-control-vs-redes-de-datos]]

## Entidades relacionadas

[[pablo-barbecho]], [[banco-de-control-ot-lab]], [[entorno-ot-lab-docker]]

## Conexión con tesis / enfoque IA+automatización

La pirámide CIM formaliza dónde encaja un sistema de control de tráfico inteligente (nivel de control vs. nivel de datos/supervisión) — marco útil para justificar la arquitectura de SynchroCity, la sombra digital de la tesis. La arquitectura IIoT de 4 eslabones (cosas→edge→premisas→nube) es prácticamente un plano reutilizable para cualquier proyecto de sensado urbano/tráfico: sensores de tráfico como "cosas", un gateway/edge que filtra localmente, y la nube con modelos de IA — el mismo patrón que ya usa DataLights en sus casos de Cuenca (fugas de agua + IA).

**Conexión con M5**: [[../conceptos/redes-de-control-vs-redes-de-datos]] distingue OT/IT a nivel de arquitectura física; [[../conceptos/teoria-de-percolacion]] de M5 da el marco matemático para responder, sobre esa misma red OT, qué tan degradada puede estar (qué fracción de nodos/enlaces caídos) antes de perder funcionalidad — directamente relevante para argumentar la resiliencia de cualquier despliegue industrial o de SynchroCity ante fallos de sensores/comunicación.

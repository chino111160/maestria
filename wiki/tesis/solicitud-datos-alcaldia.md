---
tipo: tesis
modulo: []
tags: [tesis, synchrocity, oe2, oe3, datos, video, camaras, aforos, emov-ep, dgm, proteccion-de-datos]
fecha_creacion: 2026-12-03
fecha_actualizacion: 2026-12-03
fuentes: 3
estado: activo
---

# Solicitud de datos y video a la Alcaldía (DGM y EMOV-EP)

Oficio N.º 2311, del **23 de noviembre de 2026**, dirigido a la Alcaldesa (subrogante) de Cuenca con copia a la **DGM** (Dirección de Gestión de Movilidad) y a la **EMOV-EP**. Lo firman Efraín Alvarado y el director, Ph.D. Pablo Barbecho (DEET). El sello de recepción de la Alcaldía es del **23-nov-2026, a las 12h49**; el número de trámite está escrito a mano y no se lee bien en la foto.

Pide los insumos de datos de los que dependen el **OE2** (video y dataset Cuenca-ITS) y el **OE3** (históricos para la [[fusion-bayesiana-de-datos]]). Es la acción concreta sobre el primer riesgo de la Tabla 3 del protocolo, «No conseguir acceso a cámaras municipales» ([[cronograma]]).

Fuentes:
- la foto del oficio entregado, archivada en [`sombra digital/Desarrollo y produccion/Oficios/oficio_2311_alcaldia_2026-11-23/`](<../../sombra digital/Desarrollo y produccion/Oficios/oficio_2311_alcaldia_2026-11-23/>). Son 4 imágenes de WhatsApp del 3-dic-2026: `p1_oficio`, `p2_compromisos_firmas`, `anexo1_resumen` y `anexo2_informacion_solicitada`. Como llevan firmas, la carpeta `sombra digital/Desarrollo y produccion/Oficios/` está en `.gitignore` y solo existe en local;
- el borrador `sombra digital/Carta_solicitud_Alcaldia.docx` (19-nov), del que el oficio es la versión final con retoques de redacción. Del borrador sale el Anexo 2, que en la foto casi no se lee pero tiene las mismas 8 filas;
- el borrador `sombra digital/Carta_solicitud_EMOV-EP.docx` (27-oct), dirigido solo a la EMOV-EP en el marco de un convenio Universidad–EMOV-EP. Le faltan el destinatario, la fecha y el número del convenio, y no consta que se haya enviado.

## Qué se pide (primera etapa: nov 2026 – jun 2027)

1. **Reunión técnica** para presentar el proyecto y acordar el alcance.
2. **Dos intersecciones piloto**, definidas en conjunto. La propuesta es **Av. de las Américas y Ordóñez Lasso** y **Huayna Cápac y Gran Colombia**, las mismas que el [[protocolo]] da como ejemplo entre sus 35 candidatas. **Desde el 3-dic no son fijas:** se elegirán donde haya datos, y pueden ser más de dos ([[zona-de-estudio]]).
3. **Video** de esas intersecciones, por una de dos vías:
   - (a) permiso para instalar y operar **cámaras IP propias**;
   - (b) acceso a **grabaciones o a la transmisión** de las cámaras municipales, en franjas acordadas.
4. **Control semafórico:** tipo de controlador, si opera aislado o centralizado y con qué plataforma, y el plan vigente (ciclo, fases, verde, ámbar y todo rojo) por franja horaria.
5. **Aforos históricos** de las intersecciones piloto y de sus vecinas, con la mayor resolución disponible, además de los «Conteos de Movilidad 2023» de datos abiertos. También incidentes y eventos del calendario municipal, si existen.
6. **Un contacto técnico** en la DGM y en la EMOV-EP.

### Anexo 2: detalle y uso en la tesis

| Información | Formato | Periodo y resolución | Para qué sirve en la tesis |
|---|---|---|---|
| Plan semafórico vigente | Tabla o PDF | Vigente y cambios de 2025-2026 | Línea base de tiempo fijo como `tlLogic` en SUMO ([[sumo-traci]], Fase 5) |
| Sistema de control | Documento breve | Estado actual | Definir la línea base y la limitación sobre SCATS |
| Aforos históricos | CSV o Excel | 2023 a 2026, cada 15 min o menos | Distribución *a priori* de la fusión y estimación en los nodos sin cámara (OE3) |
| Conteos de Movilidad 2023 | CSV o Excel | Enero a noviembre de 2023 | Calibrar y validar el simulador (GEH ≤ 5) |
| Incidentes y eventos | Tabla | 2023 a 2026 | Identificar días atípicos |
| Video de las intersecciones piloto | Instalación autorizada, o flujo o grabación | Varios días y franjas: picos y valle | Dataset Cuenca-ITS y evaluación del conteo (OE2) |
| Posición y condiciones de las cámaras | Ficha técnica | Estado actual | Calibrar la homografía de la imagen al plano de la calzada |
| GPS de los buses del SIT (opcional) | CSV | 2023 a 2026 | Contexto de velocidades |

## Compromisos asumidos en el oficio

Hay que respetarlos al diseñar el OE2:

- **Uso exclusivamente académico.**
- **Protección de datos personales** según la LOPDP (2021):
  - las matrículas y los rostros se pixelan automáticamente antes de guardar cualquier imagen;
  - no se conserva video sin anonimizar;
  - los identificadores de seguimiento son seudónimos técnicos.

  Esto obliga a **anonimizar en el borde** (en el mismo equipo de la cámara, antes de guardar), como ya plantea la Act 2.2.
- **Confidencialidad:** no se comparte con terceros, y las cifras o los planes semafóricos se publican solo agregados y tras la revisión de la Empresa. Esto afecta al artículo (OE6) y al repositorio reproducible: los datos crudos municipales no pueden ir a un repo público.
- **Devolución:** un informe de resultados y una socialización con el personal técnico.
- **Trámites:** el aval del comité de ética de la Universidad si se requiere, y la firma de un acuerdo específico o de un anexo al convenio vigente.

## Estado y seguimiento

- **2026-11-23:** oficio entregado en la Alcaldía.
- **2026-12-03:** el usuario informa que la **reunión técnica está prevista para la semana siguiente**, del 7 al 11 de diciembre; falta confirmar el día y la hora.

Siguientes pasos:
- Preguntar en la Alcaldía por el número de trámite, o pedirle al director que dé seguimiento por la vía institucional.
- Si responden, preparar la **reunión técnica**: la presentación del proyecto (puede servir la de sustentación del protocolo, ver [[bitacora]]) y la lista de entregables del Anexo 2.
- Averiguar si existe el **convenio Universidad–EMOV-EP** que cita el borrador de la carta a la EMOV-EP, y si conviene enviar esa carta también.
- Mientras tanto, se puede avanzar con fuentes abiertas. **Hecho el 3-dic:** se descargaron y procesaron los [[conteos-movilidad-2023]] y la [[red-osm-cuenca]]. Además, conviene pedirle al grupo del director su red SUMO de Cuenca ([[sumo-traci]] §5).

### Puntos para la reunión técnica

**La agenda completa está en [[agenda-reunion-dgm-emov]]** (3-dic). Los puntos de abajo quedaron integrados en ella.

Salen de lo que se vio en los datos abiertos el 3-dic:
1. **Llevar la lista de candidatas de [[zona-de-estudio]]** y no solo los dos pilotos del oficio, que no están en los conteos de 2023. Preguntar dónde hay cámaras municipales, controladores accesibles o permiso para instalar cámara, si hay aforos de varios días (σ_hist) y **qué datos continuos tienen**: detectores, conteos de los controladores centralizados o video. Eso determina cuántos nodos puede tener el grafo de fusión, que ya no se limita a 5. El candidato más sólido es el corredor Miguel Vélez: 5 intersecciones seguidas con conteo, 3 de ellas contadas el mismo día.
2. **El croquis de accesos** de los conteos publicados (qué calle es A, B, C y D) y la confirmación de que 1 = recto, 2 = izquierda y 3 = derecha. Sin eso no se pueden asignar a SUMO.
3. **Las fechas dudosas** de 7 conteos, sobre todo el 76 (hoja con 2020 y horario desde las 04:45).
4. **El plan semafórico real** de las intersecciones que se elijan. En OSM, Américas y Ordóñez Lasso sale **sin semáforo**, y los 373 programas de la red generada son los de 90 s que SUMO pone por defecto.
5. Si la EMOV-EP o la DGM tienen la red o el inventario de semáforos georreferenciado: 340 según el GAD, frente a 612 nodos semáforo en OSM.

## Ver también

[[protocolo]], [[cronograma]], [[fusion-bayesiana-de-datos]], [[sumo-traci]], [[digital-shadows-repositorio]]

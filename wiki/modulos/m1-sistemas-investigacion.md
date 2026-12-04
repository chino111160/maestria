---
tipo: modulo
modulo: [M1]
tags: [metodologia, redaccion-cientifica, prisma]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-12-03
fuentes: 10
estado: activo
---

# M1 — Sistemas de Investigación

Fuente cruda: [`../../M1_Sistemas de Investigacion/`](<../../M1_Sistemas de Investigacion/>)

Metodología de investigación científica aplicada a ingeniería: fundamentos, redacción y comunicación científica (LaTeX), tipos y enfoques de investigación (estadística), protocolo de revisión sistemática (PRISMA). Profesor: [[santiago-gonzalez]]. El tema elegido por el usuario para todas sus evaluaciones — **IoT/comunicaciones para Smart Cities** — culminó en un [[proyecto-final-iot-ciudades-inteligentes|proyecto final]] con fuerte solapamiento con la línea de tesis.

## Fuentes ingeridas

- [x] `C1_Fundamentos Introductorios a la Investigación.pdf` (2026-09-16) — conocimiento, ciencia, investigación científica. Sin página de concepto dedicada — contenido introductorio de bajo valor de síntesis (definiciones de sentido común), cubierto en el resumen de esta página.
- [x] `C2_Edición de Documentos Científicos.pdf` (2026-09-16) — LaTeX/Overleaf. Ver [[latex-para-documentos-cientificos]].
- [x] `C2_Redacción y Comunicación Científica.pdf` (2026-09-16) — cualidades de redacción, estructura de artículo, formatos de referencia, tipos de publicación. Ver [[redaccion-y-comunicacion-cientifica]].
- [x] `C3_Etapas de la Comunicación Científica.pdf` (2026-09-16) — planteamiento del problema, hipótesis, variables. Ver [[planteamiento-del-problema-e-hipotesis]].
- [x] `C4_Tipos y Enfoques de Investigación.pdf` (2026-09-16) — enfoques cuali/cuantitativo, muestreo, estadística descriptiva/inferencial. Ver [[enfoques-de-investigacion-y-recoleccion-de-datos]], [[muestreo-y-tamano-de-muestra]], [[estadistica-descriptiva-e-inferencial]].
- [x] `C5_Protocolo de Investigación Revisión Sistemática.pdf` (2026-09-16) — proceso de revisión sistemática en 3 fases (estilo Kitchenham; el PDF no nombra PRISMA ni a Kitchenham). Ver [[revision-sistematica-prisma]].
- [x] `Alvarado_Efrain_SI_Eval1.pdf` + `Eval2.pdf` (2026-09-16) — evaluaciones ya resueltas. Ver [[evaluaciones-si-eval1-eval2]].
- [x] `Alvarado_Efrain_SI_T3.pdf` + `Metodo_Maxima_Verosimilitud.pptx` (2026-09-16) — investigación propia sobre MLE. Ver [[metodo-de-maxima-verosimilitud]].
- [x] `proyecto final/Alavarado_Efrain_SI_TF.pdf` (2026-09-16) — Trabajo Final: revisión sistemática de 28 papers IEEE sobre DSP+comunicaciones para IoT en Smart Cities, con plan de despliegue en Cuenca por fases. Ver [[proyecto-final-iot-ciudades-inteligentes]].
- [x] `proyecto final/papers/7 Internet_of_Things_for_Smart_Cities.pdf` (antes también `7 Zanella, A. et al. (2014).pdf` en la raíz; 2026-12-03) — el *survey* «Internet of Things for Smart Cities» (IEEE IoT Journal, 2014): tabla de 9 servicios urbanos con sus requisitos, arquitectura EXI/CoAP/6LoWPAN con proxy HTTP–CoAP y el piloto Padova Smart City. Las copias de la raíz y de `14 papers/` se retiraron a `reciclaje/` el 2026-12-03. Ver [[zanella-2014-iot-smart-cities]].

## Fuentes de referencia (no ingeridas en detalle)

- `proyecto final/papers/19_1 Amara2022_Chapter_SemanticWebTechnologiesForInte.pdf` (11p; la copia de la raíz se retiró el 2026-12-03) — paper de referencia sobre semántica para IoT, relacionado con el tema elegido pero no citado directamente en el TF final (que usa una bibliografía propia de 28 papers 2020-2026).
- `Hipótesis inductiva y deductiva.docx` — entrega de "Trabajo en Clase 2" (5 pts): ejemplo de razonamiento inductivo (confiabilidad de una marca de teléfonos a partir de 3 casos) y deductivo (ocupación de estacionamientos con sensores).
- `resumen abstract.docx`, `abstracs trabajo final.docx` — borradores de "Trabajo en Clase 1" (análisis de abstract), sobre el mismo artículo semilla que luego se expandió al TF final.
- `proyecto final/2.4 Revision sistematica...docx`, `3.1 Revisión Sistemática_Ciencia de Datos.docx`, listas de papers en Excel (14/28/52 papers) — iteraciones intermedias del TF, consolidadas en el documento final ya ingerido.

> **Depuración (2026-12-03):** se retiraron a `reciclaje/` 15 elementos (6,9 MB):
> - las copias sueltas de Zanella y Amara de la raíz;
> - las iteraciones 2.1 a 2.3, el «2.4 borrador», el borrador PRISMA de la raíz (30-ene) y `lista 28 papers_1.xlsx`;
> - las tres notas de clase con nombre de frase (`El documento presenta…`, `Este documento aborda…`, `La redacción y comunicación…`);
> - 4 PDF de `14 papers/` idénticos a otros de `papers/`: el 3 (= papers/7, Zanella), el 6 (= papers/14, Raza), el 8 (= papers/13, Centenaro) y el 10 (= papers/17, Zhang). Esa carpeta queda con 10 PDF; los que faltan están en `papers/`.

## Conceptos generados

[[latex-para-documentos-cientificos]], [[redaccion-y-comunicacion-cientifica]], [[planteamiento-del-problema-e-hipotesis]], [[enfoques-de-investigacion-y-recoleccion-de-datos]], [[muestreo-y-tamano-de-muestra]], [[estadistica-descriptiva-e-inferencial]], [[metodo-de-maxima-verosimilitud]], [[revision-sistematica-prisma]]

## Entidades relacionadas

[[santiago-gonzalez]], [[evaluaciones-si-eval1-eval2]], [[proyecto-final-iot-ciudades-inteligentes]]

## Conexión con tesis / enfoque IA+automatización

El proceso de revisión sistemática (Kitchenham/PRISMA 2020) es directamente reutilizable para la revisión sistemática del estado del arte de la tesis — ver [tesis/estado-del-arte.md](../tesis/estado-del-arte.md). Más fuerte aún: el [[proyecto-final-iot-ciudades-inteligentes|proyecto final]] es casi un estudio de estado del arte ya hecho para la capa de sensado/comunicaciones de SynchroCity, la sombra digital de tráfico urbano en Cuenca de la tesis (su plan de despliegue Fase 1 es literalmente el "Corredor del Tranvía").

**Conexión con M2**: [[enfoques-de-investigacion-y-recoleccion-de-datos]] y [[estadistica-descriptiva-e-inferencial]] cubren, a nivel metodológico y con vocabulario de investigación científica (muestreo, tipos de estudio, inferencia), el mismo terreno que [[../modulos/m2-procesos-estocasticos|M2]] cubre con vocabulario de probabilidad ([[../conceptos/estadistica-descriptiva-y-momentos]], [[../conceptos/fundamentos-de-probabilidad]]). M1 responde "¿qué diseño de estudio y qué tamaño de muestra necesito?"; M2 da la maquinaria matemática (distribuciones, momentos, independencia) que sostiene esas respuestas.

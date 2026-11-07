---
tipo: concepto
modulo: [M1]
tags: [revision-sistematica, prisma, kitchenham, protocolo-de-investigacion]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-11-06
fuentes: 2
estado: activo
---

# Revisión sistemática (protocolo de investigación; Kitchenham y PRISMA 2020)

> **Aclaración (2026-11-06).** Las diapositivas de M1 (C5, sesión 10) **no nombran ni PRISMA ni a Kitchenham**: enseñan el proceso en tres fases (planificación, ejecución, reporte) y un ejemplo MANET. Esa estructura coincide casi punto por punto con la guía de Kitchenham y Charters (2007) para ingeniería, que parece ser su fuente, pero no consta en el material. PRISMA 2020 es otra cosa: una lista de 27 ítems y un diagrama para *reportar*. Hasta esta fecha esta página llamaba «PRISMA» al contenido del curso; ver la sección «Kitchenham y PRISMA 2020» más abajo.

Medio para evaluar e interpretar **toda** la investigación relevante (estudios primarios) sobre una línea de investigación, con metodología fiable, rigurosa y auditable — a diferencia de una revisión bibliográfica narrativa/no sistemática, cuyo valor científico depende enteramente de qué tan cuidadosa y justa sea. Debe reportar tanto los trabajos que apoyan como los que no apoyan la hipótesis.

## Por qué hacer una revisión sistemática

Resumir evidencia existente sobre un tratamiento/tecnología · identificar brechas de investigación (research gaps) · proporcionar el marco para posicionar apropiadamente una nueva investigación.

## Características que la definen

Protocolo predefinido (pregunta + métodos, documentado para que el lector pueda juzgar el rigor) · estrategia de búsqueda explícita (detecta toda la literatura relevante posible) · criterios explícitos de inclusión/exclusión · información especificada por estudio primario (incluyendo calidad) · prerrequisito para análisis cuantitativos posteriores (ej. meta-análisis).

## Las 3 fases del proceso

### 1. Planificación — el protocolo debe incluir

Background · preguntas de investigación · estrategia de búsqueda (palabras clave + sinónimos, en español e inglés) · criterios y procedimientos de selección de estudios · procedimientos/checklists de evaluación de calidad · estrategia de extracción de datos · síntesis de los datos extraídos.

### 2. Ejecución

Identificación de la investigación (aplicar la cadena de búsqueda en bases de datos: IEEE, Scopus, Web of Science...) → selección de estudios (aplicar inclusión/exclusión, justificando cada exclusión: no aborda el tema, artículo repetido, etc.) → evaluación de calidad → extracción de datos (formato estructurado: datos del estudio / metodología propuesta / observaciones) → síntesis.

### 3. Reporte de resultados

Documentar el procedimiento, presentar las soluciones existentes con claridad, describir las brechas, plantear una propuesta propia a partir de la revisión — insumo directo para la denuncia de tesis.

## Ejemplo trabajado en clase: protocolos de enrutamiento sensibles a energía en MANET

Flujo completo con cifras reales:

- **Pregunta**: "¿Qué protocolos de enrutamiento sensibles al consumo de energía en redes MANET existen, y cuáles son sus características y funcionalidad?"
- **Búsqueda**: Web of Science (19) + IEEE (5) + Scopus (16) = 40 artículos iniciales.
- **Selección**: se excluyeron 14 (no orientados a MANET, no enfocados al tema, o repetidos) → **26 estudios primarios**.
- **Extracción**: plantilla de 3 campos (datos del estudio / metodología propuesta / observaciones), ejemplo con referencia bibliográfica completa (autor, año, revista, hallazgos).
- **Síntesis**: gráficas de publicaciones por año, clasificación de mecanismos (mejora de protocolos existentes 42%, nuevo protocolo 38%, imitación de estructura celular 12%, análisis de propuestas 8%), y qué métrica usa cada protocolo (nivel de potencia en nodos 43%, calidad de enlace/retardo 18%, tráfico 15%, ubicación/topología 15%, ancho de banda 9%).

## Kitchenham y PRISMA 2020: cómo se relacionan (2026-11-06)

| | Curso M1 (C5) | Kitchenham y Charters (2007) | PRISMA 2020 (Page et al., 2021) |
|---|---|---|---|
| Qué es | Diapositivas: 3 fases + ejemplo MANET | Guía de proceso para revisiones en ingeniería de software (EBSE-2007-01) | Lista de 27 ítems + diagrama de flujo para informar revisiones (origen: salud) |
| Responde | cómo hacerla | cómo hacerla | cómo contarla |

Se complementan: Kitchenham aporta el proceso (protocolo previo, criterios, lista de calidad, extracción, síntesis); PRISMA aporta el reporte y el diagrama. El Anexo 1 del protocolo de tesis cita solo PRISMA 2020 (ref. [28], que es el artículo de *explicación y elaboración*, BMJ n160, no la declaración n71) y **no cita a Kitchenham**, aunque usa elementos suyos (criterios EC1–EC5, lista de calidad Q1–Q8, plantilla de extracción).

Puntos a cuidar en el Anexo 1 (detalle en la guía de repaso v6, Bloque 5):

- **«Cuatro fases» del diagrama.** PRISMA 2020 organiza el diagrama en tres bloques (identificación, cribado, inclusión); las cuatro etapas (con elegibilidad aparte) eran de la versión de 2009. El PDF dice «cuatro fases/estadios» en 4.1 y en el apartado 2 del anexo. Verificar en la figura oficial.
- **Orden del protocolo.** El borrador del protocolo es del 27-oct-2026, el mismo día que la búsqueda; no afirmar que se fijó antes de buscar. No consta registro del protocolo (p. ej. OSF).
- **Segundo revisor.** No hubo: el cribado lo hizo una sola persona, y está declarado como limitación (Kitchenham también lo recomienda; PRISMA 2020 pide reportar el número de revisores, no exige doble revisión).
- **Bola de nieve** (Wohlin 2014): no se aplicó; la búsqueda en OpenAlex del 28-oct queda fuera del flujo.

La oración propuesta para la sección 4.1 y las entradas `.bib` están aplicadas en una **copia** del `.tex` del protocolo: `tesis/sombra digital/Final/MCIE_corregido/protocolo_kitchenham/` (el original de `corregido_4_vigente/` no se modificó). Los números de ítem de PRISMA y el detalle del diagrama están citados de memoria y deben comprobarse en Page et al. (2021).

## Evaluación asociada: Trabajo Final (40 pts)

Aplicar los pasos de una revisión sistemática al **tema/línea de investigación de tesis del programa MCIE del propio estudiante** — entrega 13-feb-2026, formato `Apellido_Nombre_SI_TF.pdf`. El usuario desarrolló este trabajo sobre **"Modelo IoT para Ciudades Inteligentes aplicado a Cuenca, Ecuador"** — ver [[proyecto-final-iot-ciudades-inteligentes]], que conecta directamente con el enfoque de automatización/IA y con la línea de tesis (SynchroCity, sombra digital de tráfico).

## Fuentes

- [`M1_Sistemas de Investigacion/C5_Protocolo de Investigación Revisión Sistemática.pdf`](<../../M1_Sistemas de Investigacion/C5_Protocolo de Investigación Revisión Sistemática.pdf>)
- Anexo 1 de [`tesis/sombra digital/Final/corregido_4_vigente/MCIE_Efrain_Alvarado_Final_4_corregido.pdf`](<../../tesis/sombra digital/Final/corregido_4_vigente/MCIE_Efrain_Alvarado_Final_4_corregido.pdf>) (aplicación PRISMA 2020 del proyecto)

## Ver también

[[proyecto-final-iot-ciudades-inteligentes]], [[santiago-gonzalez]], [[planteamiento-del-problema-e-hipotesis]]

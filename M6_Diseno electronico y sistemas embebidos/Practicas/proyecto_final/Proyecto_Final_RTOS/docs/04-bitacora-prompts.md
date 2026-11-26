# 04 — Bitácora de prompts

> Se entrega dentro del ZIP. Registrar **todos** los prompts, también los que no sirvieron. Declarar honestamente qué herramienta de IA se usó (el informe lleva una sección «Declaración de uso de IA»).

## Herramientas de IA usadas

| Uso | Herramienta | Dónde |
|---|---|---|
| **Generar el firmware** (la IA que se verifica) | Claude Opus 5.5, chat nuevo de claude.ai, sin herramientas y sin el contexto del proyecto | Prompts de esta tabla |
| Planificar, redactar documentos y scripts, correr la verificación | Claude Code (Claude Sonnet 5.5), en sesiones separadas | Declarado en `01-diseno.md` y en el informe |

La IA que genera no compila ni prueba nada: lo que entrega se copia **tal cual** a `ia/main_v<N>_ia.c` y no se toca. Las correcciones se hacen en `main/main.c` y quedan en el catálogo de `03-verificacion.md`.

## Prompts

| # | Fecha y hora | Versión de la especificación | Prompt | Respuesta resumida | Defectos hallados (IDs del catálogo) | Decisión |
|---|---|---|---|---|---|---|
| 1 | 2026-11-26, ≈ 13:04 | v1 | Bloque completo de `02-especificacion-ia.md` (de `=== INICIO ===` a `=== FIN ===`), sin nada más | Un `main.c` de 479 líneas (`ia/main_v1_ia.c`). Usa el ADC *oneshot* vigente con `ADC_ATTEN_DB_12`; añade por su cuenta un mutex para el ADC y **desfases de arranque** (20/20/70 ms) para que la lectura de temperatura no se descarte; ISR con `xTaskNotifyFromISR` + `portYIELD_FROM_ISR`. La lista de supuestos (12 puntos) sí venía en la respuesta; se pegó aparte y está tal cual en `ia/main_v1_ia_supuestos.md`. La IA **avisa que no compiló** el código y **declara** los desfases (supuesto 1), el mutex del ADC (3) y los mensajes extra (12). Afirma que no quedó ningún requisito sin cumplir | D1–D7 (ronda 1) | Verificar por capas; aún no se pide una v2 |

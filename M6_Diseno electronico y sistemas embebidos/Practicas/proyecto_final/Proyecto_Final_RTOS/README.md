# Proyecto final M6 — Tema 6: Verificación del firmware generado por IA

Curso: Diseño Electrónico y Sistemas Embebidos (tutor: Ing. Juan Diego Belesaca, MsC.) — Maestría en Ciencias de la Ingeniería Eléctrica, Cohorte IV, U. de Cuenca.
Enunciado: `../proyecto final sistemas embebidos.pdf` (versión 2).

> **Estado:** esqueleto. Todo lo marcado `TODO` lo llena el estudiante. La rúbrica premia las decisiones propias registradas **antes** de usar la IA (10 %), el uso crítico de la IA (10 %) y la defensa de cualquier línea (20 %). Por eso este esqueleto no trae decisiones de diseño ni firmware: solo la estructura y las preguntas.

## Orden de trabajo (el enunciado lo exige así)

| Paso | Qué | Archivo | Hecho |
|---|---|---|---|
| 0 | Decidir el caso de aplicación y conseguir el `diagram.json` del repositorio del curso | `docs/01-diseno.md` §0 | ☐ |
| 1 | Investigar el tema y responder las preguntas guía | `docs/05-investigacion.md` | ☐ |
| 2 | Diseñar la demostración (tareas, mecanismos, resultado esperado) y **hacer commit antes de pedir código** | `docs/01-diseno.md` | ☐ |
| 3 | Escribir la especificación que se entrega a la IA | `docs/02-especificacion-ia.md` | ☐ |
| 4 | Generar el firmware (registrar cada prompt) | `docs/04-bitacora-prompts.md`, `main/` | ☐ |
| 5 | Verificar en capas y llenar el catálogo de defectos | `docs/03-verificacion.md` | ☐ |
| 6 | Simular y medir en Wokwi (log, ticks, stack/heap/CPU) | `scripts/`, `tests/` | ☐ |
| 7 | Informe IEEE (4 a 6 págs.), diapositivas (≤ 12) y ZIP | `informe/` | ☐ |

## Qué se debe observar en la demostración (5 min, en vivo)

TODO: describir en 3 o 4 líneas lo que se verá en el monitor serie y por qué demuestra el tema.

## Estructura

```
Proyecto_Final_RTOS/
  README.md              este archivo
  wokwi.toml             configuración de Wokwi (ESP-IDF)
  hardware/diagram.json  circuito  ← MARCADOR: reemplazar por el del repositorio del curso
  CMakeLists.txt         proyecto ESP-IDF
  main/                  firmware (marcador; lo genera la IA tras el diseño)
  docs/                  diseño, especificación, verificación, bitácora, investigación
  scripts/               build (Docker), análisis estático y simulación
  tests/                 escenario de Wokwi CLI
  informe/               informe IEEE (.tex)
```

## Herramientas (instalados el 2026-11-07: wokwi-cli 0.29.1 y la extensión Wokwi for VS Code 4.1.0; faltan la licencia y el token, los demás no están instalados)

| Herramienta | Para qué | Cómo |
|---|---|---|
| ESP-IDF v5.x | compilar (el enunciado pide v5.x y no admite Arduino) | por Docker: `scripts/compilar.ps1` (Docker Desktop ya está instalado) |
| cppcheck | análisis estático | instalador de cppcheck.sourceforge.io |
| clang-tidy | análisis estático | viene con LLVM; ver notas en `docs/03-verificacion.md` |
| wokwi-cli | simulación automática | **ya instalado**; falta la variable `WOKWI_CLI_TOKEN` (token creado por ti en wokwi.com/dashboard/ci; nunca lo pegues en el chat ni lo subas al repositorio) |
| GDB de Xtensa | depuración | el que trae ESP-IDF; Wokwi expone el puerto 3333 |

Límites de Wokwi CLI en el plan gratuito (según su documentación, leída el 2026-11-07): **50 min** de simulación acumulados en una ventana móvil de 30 días y **5 min** por sesión. Planifica las pruebas para no gastarlos en corridas largas.

## Reglas del enunciado que conviene tener a la vista

- C con ESP-IDF v5.x y FreeRTOS; **sin APIs de Arduino**.
- Partir del circuito del repositorio del curso; si se agregan componentes, justificarlo en el informe.
- Evidencia **medida** en Wokwi (log con ticks o métricas), no solo afirmada.
- Entrega: un `.zip` con el nombre completo (diapositivas PDF + informe PDF + bitácora de prompts) y el enlace al repositorio.
- «Lo hizo la IA» no vale como respuesta en la ronda de preguntas.

# Proyecto final M6 — Tema 1: Planificación de tiempo real (variante: análisis de tiempo de respuesta, RTA)

Curso: Diseño Electrónico y Sistemas Embebidos (tutor: Ing. Juan Diego Belesaca, MsC.) — MCIE Cohorte IV, U. de Cuenca.
Enunciado: `../proyecto final sistemas embebidos.pdf` (versión 2). Esqueleto hermano del Tema 6: `../Proyecto_Final_RTOS/`. Se elige **uno** de los dos.

> **Estado:** esqueleto. Todo lo marcado `TODO` lo llena el estudiante. La rúbrica premia las decisiones propias registradas **antes** de usar la IA (10 %), el uso crítico de la IA (10 %) y la defensa de cualquier línea (20 %). Por eso aquí no hay tareas, periodos ni firmware elegidos por nadie: solo plantillas, una guía de teoría y una calculadora.

## Qué pide el tema

Preguntas guía (Tabla 1 del enunciado): ¿cuándo un conjunto de tareas es planificable? ¿qué establece la cota de Liu y Layland? ¿por qué FreeRTOS usa prioridades fijas?
Demostración mínima: **tres tareas con carga ajustable por potenciómetro; mostrar el plazo incumplido al superar la cota.**
Variante (si hay más de seis estudiantes): análisis de tiempo de respuesta (RTA).

## Orden de trabajo

| Paso | Qué | Archivo | Hecho |
|---|---|---|---|
| 0 | Leer la guía de teoría y probar la calculadora con el ejemplo | `docs/06-guia-teoria.md`, `scripts/rta.py` | ☐ |
| 1 | Conseguir el `diagram.json` del repositorio del curso (hay que agregar un potenciómetro si no lo trae) | `docs/01-diseno.md` §0 | ☐ |
| 2 | Investigar y responder las preguntas guía | `docs/05-investigacion.md` | ☐ |
| 3 | Diseñar: tareas, periodos, cómputos, prioridades; predecir con la calculadora; **commit antes de pedir código** | `docs/01-diseno.md`, `tareas.csv` | ☐ |
| 4 | Especificación para la IA | `docs/02-especificacion-ia.md` | ☐ |
| 5 | Generar el firmware (registrar cada prompt) | `docs/04-bitacora-prompts.md`, `main/` | ☐ |
| 6 | Verificar el código y medir en Wokwi | `docs/03-verificacion.md`, `scripts/`, `tests/` | ☐ |
| 7 | Informe IEEE (4–6 págs.), diapositivas (≤ 12), ZIP | `informe/` | ☐ |

## La calculadora

```bash
python scripts/rta.py scripts/ejemplo_clasico.csv            # ejemplo clásico: U = 0,83 > cota 0,78 y aun así planificable
python scripts/rta.py tareas.csv                              # tu diseño
python scripts/rta.py tareas.csv --factor 1.3                 # ¿y si todas las cargas suben un 30 %?
python scripts/rta.py tareas.csv --barrido                    # factor de carga al que se rompe el primer plazo
```

Calcula la utilización, la cota de Liu y Layland, la cota hiperbólica y los tiempos de respuesta de cada tarea. Asume un solo procesador, prioridades fijas y únicas por Rate Monotonic, y no incluye el costo del propio núcleo. Está verificada contra el ejemplo de la guía (R = 1, 3, 10).

## Herramientas

| Herramienta | Para qué | Cómo |
|---|---|---|
| Python 3 | calculadora | ya instalado |
| ESP-IDF v5.x | compilar (sin Arduino) | por Docker: `scripts/compilar.ps1` |
| wokwi-cli | simulación automática | **ya instalado** (0.29.1); falta la variable `WOKWI_CLI_TOKEN` (token creado por ti; no lo pegues en el chat ni lo subas al repositorio) |

Wokwi CLI en el plan gratuito (documentación leída el 2026-11-07): 50 min de simulación acumulados en 30 días y 5 min por sesión. Este tema necesita varias corridas (una por nivel de carga): planifícalas cortas.

## Reglas del enunciado a la vista

C con ESP-IDF v5.x y FreeRTOS, sin Arduino; circuito del repositorio del curso (justificar lo que agregues); evidencia **medida** en Wokwi (log con ticks); código comentado; entrega en ZIP con diapositivas, informe y bitácora de prompts más el enlace al repositorio. «Lo hizo la IA» no vale en la ronda de preguntas.

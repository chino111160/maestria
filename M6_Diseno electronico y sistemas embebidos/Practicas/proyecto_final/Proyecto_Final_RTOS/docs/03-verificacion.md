# 03 — Verificación en capas y catálogo de defectos

El enunciado recomienda: «primero el comportamiento en Wokwi, luego la búsqueda de palabras clave». Aquí se amplía a capas; cada defecto se anota con la **primera capa que lo detectó**.

## Capas

| # | Capa | Herramienta | Qué detecta en principio | Estado |
|---|---|---|---|---|
| 1 | Compilación | `idf.py build` (con `-Wall -Wextra`) | APIs inexistentes, tipos, advertencias | ☐ |
| 2 | Análisis estático | `cppcheck` (`scripts/analisis_estatico.ps1`) | punteros, desbordes, variables sin usar | ☐ |
| 3 | Análisis estático | `clang-tidy` | patrones de error, legibilidad | ☐ |
| 4 | MISRA C | complemento MISRA de cppcheck | incumplimiento de reglas | ☐ |
| 5 | Simulación automática | `wokwi-cli` + `tests/escenario.test.yaml` | comportamiento, salida serie, tiempos | ☐ |
| 6 | Depuración | GDB sobre Wokwi (puerto 3333) | causa de un fallo ya observado | ☐ |
| 7 | Revisión manual | lectura de cada línea | lo que ninguna herramienta ve | ☐ |

**Estado de las herramientas (comprobado el 2026-11-26):**
- Capa 1: `.\scripts\compilar_v55.ps1` (ESP-IDF v5.5.6 nativo; el enunciado pide v5.x).
- Capas 2, 3 y 4: `.\scripts\analisis_estatico.ps1 -Etiqueta <versión>` corre cppcheck 2.22.0, clang-tidy con esp-clang (sin errores de cabeceras) y el complemento MISRA C 2012, y deja `cppcheck_`, `clang-tidy_`, `misra_` y `analisis_<etiqueta>.txt` en `docs/evidencia/`.
- Capa 5: el simulador de Wokwi para VS Code + `scripts/capturar_serie.py` (puerto RFC2217 4000), porque la cuota de Wokwi CLI está agotada hasta ≈ 7-dic. Probado con la Práctica 5: «PASA».
- Capa 6: GDB por el puerto 3333 (`gdbServerPort` en `wokwi.toml`), con *Wokwi: Start Simulator and Wait for Debugger*.

Notas por verificar antes de prometer nada en el informe:
- **MISRA C** es un estándar de pago. cppcheck libre trae el complemento pero no el texto de las reglas: habrá que acotar a un subconjunto y decirlo. TODO: qué subconjunto se pudo aplicar.
- **clang-tidy** sobre código de ESP32 (Xtensa) puede fallar con el clang del sistema por los indicadores del compilador cruzado. Se usa `build/compile_commands.json`. TODO: comprobar si funciona o si hay que limitarlo a verificar sintaxis genérica.
- **Variante (trazas):** la documentación de Wokwi consultada el 2026-11-07 **no menciona** SystemView ni Tracealyzer. Antes de comprometerse con la variante hay que probar si se pueden obtener trazas en el simulador; si no, justificar la alternativa (p. ej., trazas propias con marcas de tiempo por UART) y decirlo en la discusión. Wokwi sí documenta las opciones `--heap-interval` y `--heap-csv`, útiles para medir heap.

## Catálogo de defectos (se llena durante la verificación)

| ID | Defecto | Dónde (archivo:línea) | Hipótesis previa (`01` §5) | Primera capa que lo detectó | Capas que no lo vieron | Corrección | Justificación |
|---|---|---|---|---|---|---|---|
| D1 | TODO | | | | | | |

Tabla resumen para el informe (rellenar al final):

| Capa | Defectos detectados primero | Defectos que dejó pasar |
|---|---|---|
| 1 Compilación | | |
| 2–3 Estático | | |
| 4 MISRA | | |
| 5 Simulación | | |
| 6 GDB | | |
| 7 Manual | | |

## Evidencia medida (Wokwi)

Guardar en `docs/evidencia/` (crear la carpeta): logs seriales con `--serial-log-file`, CSV de heap, capturas. Cada cifra del informe debe poder rastrearse a un archivo de esa carpeta.

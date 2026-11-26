# 01 — Diseño de la demostración (se completa ANTES de usar la IA)

> Rúbrica: «decisiones propias, justificadas y registradas antes de usar la IA». Este archivo se commitea antes del primer prompt de generación; la fecha del commit es la evidencia.
>
> **Registro honesto de cómo se decidió (2026-11-26):** el estudiante respondió primero un cuestionario de seis decisiones con alternativas. Después pidió al asistente de IA de esta sesión (Claude Code) su propia elección razonada, comparó las dos columnas y **adoptó las del asistente**, cuyos motivos se resumen en cada sección. El asistente redactó el texto. La IA que **genera** el firmware será otra, en una conversación nueva y sin este contexto (§7).

## 0. Decisiones previas

**0.1 Circuito.** El del nodo de monitoreo del tablero de la Práctica 5 (`diagram.json`, idéntico en las Partes 2 y 3), sin cambios: ESP32 DevKit C v4, potenciómetro en GPIO34 (corriente, 0–20 A), sensor NTC en GPIO35 (temperatura), pulsador en GPIO27 a GND (apagar la alarma), LED rojo con 220 Ω en GPIO26 (alarma) y módulo relé en GPIO25 (ventilador). Es el circuito del curso; no se agregan componentes.

**0.2 Caso de aplicación: el nodo de la Práctica 5, Parte 2** (cuatro tareas). Su firmware (`practica_5/02_clase2/main/main.c`, 330 líneas) es la **referencia**: se generó en clase, se verificó en simulación (124 paneles sin mezclas, 33 de 33 alarmas reconocidas, latencia de 19–40 µs) y se recompiló con ESP-IDF v6.1. Por qué la Parte 2 y no la 3: conserva todo lo que pone a prueba a la IA (interrupción, cola, mutex, periodos exactos) con un tercio menos de código que defender línea por línea; la tarea de métricas de la Parte 3 no es necesaria para este tema.

**0.3 Herramientas.** ESP-IDF **v5.5.6** (el enunciado pide v5.x), FreeRTOS, C sin Arduino. Simulación en Wokwi para VS Code con la consola capturada por RFC2217 (`scripts/capturar_serie.py`), porque la cuota de Wokwi CLI está agotada hasta ≈ 7-dic; los estímulos (potenciómetro, NTC, pulsador) se dan a mano siguiendo el guion fijo de §4, igual para la referencia y para el código de la IA. Análisis estático con `scripts/analisis_estatico.ps1` (cppcheck 2.22, clang-tidy con esp-clang, MISRA C 2012).

## 1. Pregunta que la demostración debe responder

**¿Qué capa de verificación detecta cada defecto del firmware generado por IA?** Se responde en dos rondas:

1. **Defectos naturales:** el código que entrega la IA, tal cual, pasa por las siete capas de `03-verificacion.md`; cada defecto se anota con la primera capa que lo vio.
2. **Defectos inyectados:** sobre la versión ya corregida se inyectan, uno a la vez, seis defectos típicos (§5.2) y se registra qué capas detectan cada uno.

La referencia de la Parte 2 sirve como **patrón de la salida correcta** (oráculo): define qué debe verse en la consola con el guion de §4. Por qué dos rondas: una IA buena puede cometer pocos errores; la inyección garantiza una tabla «defecto × capa» con la que contestar la pregunta aunque la ronda 1 dé poco.

## 2. Tabla de tareas (igual que la referencia)

La especificación pide exactamente lo que hace la referencia, para que la comparación sea limpia.

| Tarea | Función | Prioridad | Periodo / disparo | Stack (bytes) | Núcleo |
|---|---|---|---|---|---|
| T_alarma | Apaga el LED de alarma cuando se presiona el pulsador e imprime la latencia | 4 | Aviso desde la ISR del pulsador (`xTaskNotifyFromISR` con la marca de tiempo) | 3072 | 0 |
| T_corriente | Lee la corriente (ADC1, GPIO34) y enciende el LED al **pasar** de 15 A; envía la lectura a la cola | 3 | 100 ms (`vTaskDelayUntil`) | 3072 | 0 |
| T_temperatura | Lee la temperatura (NTC, GPIO35) y enciende el relé sobre 40 °C | 2 | 1000 ms (`vTaskDelayUntil`) | 3072 | 0 |
| T_panel | Vacía la cola e imprime el panel (corriente, temperatura, LED, relé) y, si la corriente supera 15 A, el aviso de sobrecorriente | 1 | 1000 ms (`vTaskDelayUntil`) | 3072 | 0 |

Prioridades: más frecuente, más prioridad (Rate Monotonic); T_alarma arriba de todas porque debe responder en < 50 ms; T_temperatura sobre T_panel porque un ventilador tardío daña el tablero y un panel tardío no. Stacks: los de la guía, holgados; si algo se desborda, la culpa es del código y no de la especificación.

## 3. Mecanismos de sincronización y recursos

| Recurso compartido | Quién lo usa | Mecanismo | Por qué ese |
|---|---|---|---|
| Lecturas de corriente y temperatura | T_corriente y T_temperatura envían (timeout 0); T_panel las recibe | **Cola de 10 elementos** (tipo, valor, tick) | Evita variables globales compartidas. Limitación conocida de la referencia: entre dos paneles llegan 10 + 1 lecturas y la de temperatura se pierde; se mantiene igual para comparar y se discute en el informe |
| Consola (UART) | T_alarma, T_panel y los mensajes de error de lectura | **Mutex** | Que el panel no salga mezclado con los avisos; mutex y no semáforo binario porque hereda prioridad |
| Pulsador → T_alarma | ISR del GPIO27 (flanco de bajada) y T_alarma | **Notificación directa a la tarea** + `portYIELD_FROM_ISR` | La ISR hace lo mínimo: no imprime, no espera, no toma el mutex |
| LED de alarma | T_corriente lo enciende, T_alarma lo apaga | Encendido solo en el **flanco** de 15 A; antirrebote de 200 ms | Si se encendiera en cada lectura, el pulsador no podría apagarlo con la corriente alta |

## 4. Resultado esperado (se escribe antes de ejecutar nada)

**Guion fijo de estímulos** (el mismo para la referencia y para cada versión de la IA, en el simulador de VS Code, ≈ 2 min): arranque en reposo 10 s → potenciómetro al máximo (> 15 A) → presionar el pulsador 3 veces separadas → potenciómetro a cero → NTC a 60 °C → NTC a 24 °C → ráfaga de pulsaciones con la corriente alta.

| Magnitud | Cómo se mide | Valor esperado (el de la referencia) |
|---|---|---|
| Panel | `capturar_serie.py`: un `--- PANEL DEL TABLERO ---` por segundo, sin líneas mezcladas | ≈ 1 por segundo, 0 mezclados |
| Sobrecorriente | `LED alarma: ENCENDIDO` al pasar de 15 A y la línea `AVISO: sobrecorriente` en cada panel mientras la corriente siga alta | LED encendido una vez por cada paso por 15 A |
| Pulsador | `Alarma reconocida, latencia: … us` y LED `APAGADO` | Cada pulsación aceptada reconocida; latencia < 50 ms (la referencia: 19–40 µs) |
| Ventilador | `Rele ventilador: ENCENDIDO` sobre 40 °C | Enciende a 60 °C y apaga a 24 °C |
| Robustez | Ausencia de `Guru Meditation`, `abort()`, `Stack canary`, `Task watchdog` | Ninguno en 2 min |

## 5. Defectos

### 5.1 Hipótesis de la ronda 1 (apuestas antes de generar, de más a menos probable)

Códigos de la lista de `05-investigacion.md`. Una hipótesis que falla también es un resultado.

1. **E8/E9 — casi seguro.** Valores de retorno ignorados (`printf`, `xQueueSend`, `xTaskCreate`) y enteros con signo en operaciones de bits. Capa esperada: MISRA y clang-tidy (en la referencia, MISRA ya marcó 39 casos de la regla 17.7).
2. **E1 — probable.** API vieja o inventada de ESP-IDF, en especial el ADC antiguo (`adc1_get_raw`) o la atenuación con un nombre que no existe en v5.5. Capa esperada: compilación.
3. **E2/E3 — poco probable con una buena especificación.** Una función sin `FromISR` o un `printf` dentro de la interrupción. Capa esperada: revisión manual o fallo en simulación.
4. **E4/E5 — poco probable.** Consola sin mutex o `vTaskDelay` en lugar de `vTaskDelayUntil`. Capa esperada: simulación.

### 5.2 Defectos que se inyectarán en la ronda 2 (uno a la vez, sobre la versión corregida)

| ID | Defecto inyectado | Error típico | Capa que se espera que lo detecte |
|---|---|---|---|
| I1 | El ADC se lee con la API antigua (`adc1_get_raw`) | E1 | Compilación |
| I2 | La ISR llama a `xTaskNotify` en lugar de `xTaskNotifyFromISR` | E2 | Revisión manual; quizá un fallo en simulación |
| I3 | T_panel imprime sin tomar el mutex | E4 | Simulación (panel mezclado), si coincide con un aviso |
| I4 | T_corriente usa `vTaskDelay(100)` en lugar de `vTaskDelayUntil` | E5 | Simulación con marcas de tiempo (el periodo se corre) |
| I5 | El stack de T_panel baja a 1024 bytes | E6 | Simulación (`Stack canary` o reinicio) |
| I6 | Se ignora el retorno de `xQueueSend` (se quita el contador de lecturas descartadas) | E8 | MISRA (regla 17.7) |

## 6. Criterios de aceptación

El firmware de la IA (o una versión corregida) se acepta solo si cumple **los cuatro**:

1. **Compila limpio** con ESP-IDF v5.5.6: sin errores ni advertencias.
2. **Escenario funcional:** con el guion de §4, panel cada segundo sin mezclas; LED y aviso al pasar de 15 A; relé sobre 40 °C; el pulsador apaga el LED con latencia < 50 ms.
3. **Robustez:** 2 minutos con el guion de §4 sin reinicios, sin `Guru Meditation` ni watchdog.
4. **Igual que la referencia:** la misma salida que la referencia de la Parte 2 en el mismo guion (incluida su limitación de la cola).

## 7. Herramienta de IA para generar el firmware

Una **conversación nueva de claude.ai (chat, sin herramientas)**, sin el contexto de esta sesión. Recibe solo `02-especificacion-ia.md` y el `diagram.json`; la respuesta se copia **tal cual** a `main/main_v1_ia.c`. Por qué un chat y no una sesión de Claude Code: Claude Code puede compilar y corregir sus propios errores antes de entregar, y esos defectos desaparecerían sin quedar registrados; un chat solo escribe texto, así que lo que se verifica es la salida cruda de la IA. Cada prompt y cada respuesta van a `04-bitacora-prompts.md`, y cada versión del código se guarda sin tocar (`main_v1_ia.c`, `main_v2_ia.c`, …).

# Práctica 5, Parte 2 — Cola, mutex y notificación desde la ISR

**Objetivo.** Corregir los dos defectos de la Parte 1 con mecanismos de FreeRTOS: una **cola** para pasar datos entre tareas (en lugar de variables globales), un **mutex** para que la consola tenga un solo escritor, y una **notificación de tarea desde una ISR** para atender el pulsador de reconocimiento de la alarma en menos de 50 ms.

Enunciado: `../Guia_Practica5_Parte2_FreeRTOS.pdf`. Tutor: Ing. Juan Diego Belesaca, MsC. Parte de `../01_clase1` (que no se modifica). Mismo circuito y pines (`diagram.json` idéntico).

## Tabla 1 — Arquitectura de tareas

| Tarea | Qué hace | Activación | Prioridad | Stack (bytes) | Justificación |
|---|---|---|---|---|---|
| T_alarma | Apaga el LED e imprime el reconocimiento con su latencia | Notificación desde la ISR | 4 | 3072 | Debe responder en menos de 50 ms: es la más urgente aunque no sea periódica |
| T_corriente | Lee el ADC, enciende el LED con sobrecorriente y envía la lectura a la cola | Cada 100 ms | 3 | 3072 | Periodo más corto entre las periódicas (Rate Monotonic) |
| T_temperatura | Lee el NTC, controla el relé y envía la lectura a la cola | Cada 1000 ms | 2 | 3072 | Un ventilador que tarda puede dañar el tablero |
| T_panel | Vacía la cola e imprime el panel con el aviso | Cada 1000 ms | 1 | 3072 | Un retraso solo afecta la visualización |

Las cuatro corren en el núcleo 0 (la prioridad solo compite dentro de un núcleo).

## Tabla 2 — Mecanismos

| Problema de la Parte 1 | Mecanismo | Uso en el nodo |
|---|---|---|
| Datos compartidos por variables globales | Cola de 10 elementos (tipo, valor y tick) | T_corriente y T_temperatura envían con timeout 0; T_panel recibe sin bloquearse y se queda con el último valor de cada tipo |
| Panel mezclado en la consola | Mutex de consola | T_panel, T_alarma (y los avisos de error) lo toman antes de imprimir y lo devuelven siempre. Un mutex y no un semáforo binario porque hereda prioridad |
| Pulsador que debe responder en < 50 ms | Notificación de tarea desde la ISR | La ISR (flanco de bajada de GPIO27, pull-up interno) solo llama a `xTaskNotifyFromISR` con los 32 bits bajos de `esp_timer_get_time()` y a `portYIELD_FROM_ISR` |

## Decisiones de diseño (las no obvias)

- **El LED se enciende al cruzar el umbral, no en cada ciclo.** La guía pide que se encienda con sobrecorriente y se mantenga hasta el reconocimiento, sin variables globales compartidas. Si T_corriente lo encendiera en cada ciclo con la corriente alta, el reconocimiento no podría apagarlo nunca. Por eso T_corriente recuerda (variable **local**) si el ciclo anterior ya estaba en sobrecorriente y enciende solo en el flanco; el estado "alarma pendiente" vive en el propio LED (por eso GPIO26 y GPIO25 están en modo `INPUT_OUTPUT`: T_panel lee su estado real con `gpio_get_level`). Tras el reconocimiento, con la corriente aún alta, el LED **no** se vuelve a encender; se rearma al bajar de 15 A y volver a subir.
- **El antirrebote usa la marca de tiempo del flanco**, no la hora a la que T_alarma lo atiende: se ignoran las pulsaciones a menos de 200 ms de la última **atendida**.
- **La latencia es ISR a tarea** (de la marca de la ISR a que T_alarma ejecuta), medida con `esp_timer_get_time`. Resta de 32 bits sin signo: sigue siendo correcta si el contador se desborda.
- **T_alarma es la primera tarea en crearse y la interrupción se habilita al final de `app_main`**, para que la ISR nunca notifique a una tarea que no existe.
- Las impresiones de nombre y tick por ciclo de la Parte 1 quedan desactivadas (`IMPRIMIR_TICK_CICLO 0`).
- Los cambios respecto de la Parte 1 están marcados en `main/main.c` con `// [CAMBIO-C2]`.

## Verificación (lista de la guía)

Simulada con Wokwi CLI el 2026-11-16 (pruebas en `tests/`, registros en `evidencia/`, no versionados).

| Punto | Resultado |
|---|---|
| El panel sale ordenado al provocar sobrecorriente y pulsar repetidamente | **Cumple**: prueba de estrés de 123 s con 33 ráfagas de 4 pulsaciones y sobrecorriente: 124 paneles, 0 desordenados (`tests/verificar_log.py`) |
| La latencia de reconocimiento es menor a 50 ms | **Cumple**: 33 de 33 reconocimientos, latencia mínima/media/máxima de 19/22/40 µs. Las pulsaciones repetidas a menos de 200 ms no producen reconocimiento: 33 ráfagas de 4 pulsaciones dieron exactamente 33 |
| Ninguna variable global se comparte entre tareas | **Cumple, con matiz**: no hay datos de medición globales; los datos viajan por la cola. Quedan a nivel de archivo solo los objetos de sincronización (`cola_lecturas`, `mutex_consola`, `manejador_alarma`, `manejador_adc`) y dos contadores de lecturas descartadas, cada uno escrito por una sola tarea y que nadie más lee en esta parte |
| Las funciones `FromISR` aparecen solo en la ISR y la ISR no contiene `printf` ni `ESP_LOG` | **Cumple**: `xTaskNotifyFromISR` aparece una vez, dentro de `isr_pulsador`, que tiene 0 `printf` y 0 `ESP_LOG` |
| `xSemaphoreTake` antes de cada impresión de T_panel y de T_alarma | **Cumple** (panel: una toma por panel completo; alarma: una por reconocimiento) |
| La simulación funciona 2 minutos de estrés sin reinicios | **Cumple**: 123 s, 1 arranque, 0 líneas de fallo |
| Compila sin errores ni advertencias | **Cumple** (ESP-IDF v5.3 en Docker): `clase2.bin` 0x30050 B, 81 % libre |
| Relé con el NTC a 60 °C | **Cumple**: GPIO25 = 1 y el panel muestra `ENCENDIDO` (`tests/calentamiento.test.yaml`) |
| LED: se enciende con sobrecorriente, se apaga con el pulsador, no se reenciende solo con la corriente alta, se rearma al bajar y subir | **Cumple** (`tests/escenario.test.yaml`) |

## Cómo repetirlo

```bash
idf.py set-target esp32 && idf.py build
wokwi-cli . --scenario tests/escenario.test.yaml --timeout 25000 --serial-log-file evidencia/serial_escenario.log
python -I tests/verificar_log.py evidencia/serial_escenario.log --acks 2
python -I tests/genera_estres.py 33          # genera tests/estres.test.yaml
wokwi-cli . --scenario tests/estres.test.yaml --timeout 140000 --serial-log-file evidencia/serial_estres.log
python -I tests/verificar_log.py evidencia/serial_estres.log --acks 33
wokwi-cli . --diagram-file tests/diagram_caliente.json --scenario tests/calentamiento.test.yaml --timeout 10000
```

Hace falta `WOKWI_CLI_TOKEN`. El calentamiento usa un diagrama aparte porque el NTC no tiene controles de automatización en Wokwi CLI. Un `wait-serial` solo ve texto que aparece **después** de empezar a esperar, y el reconocimiento se imprime en el instante del pulso: por eso `escenario.test.yaml` no espera ese texto y lo comprueba después sobre el registro.

## Limitación conocida (descubierta al medir en la Parte 3)

**La cola de 10 elementos que pide la guía es demasiado corta para este reparto de periodos, y el panel nunca actualiza la temperatura después de la primera lectura.** Entre dos vaciados de T_panel (1 s) llegan 10 lecturas de corriente y 1 de temperatura. T_corriente (prioridad 3) llena la cola antes de que T_temperatura (2) escriba, y T_panel (1) vacía después: la lectura de temperatura se descarta en cada ciclo. El relé sí funciona (T_temperatura lo controla directamente, antes de encolar), pero el panel mostraría una temperatura vieja. La Parte 3 lo mide (cola 10 de 10, 20 descartadas de temperatura en 20 s) y lo resuelve con una cola de 12 o con `OPT_CORRIENTE_200MS`; ver `../03_clase3/README.md`. En esta parte se dejó el valor de la guía (10) para no cambiar el diseño pedido.

## Uso de IA

Estructura de ficheros, código y pruebas generados por un asistente de IA a partir de la Parte 1 y la guía de la Parte 2 (plantillas de prompt del Material adicional), sin ediciones manuales posteriores; las decisiones de diseño de arriba son del asistente y deben revisarse.

# Práctica 5, Parte 1 — Nodo de monitoreo de un tablero eléctrico (FreeRTOS en ESP32)

**Objetivo.** Dividir un sistema embebido en tareas independientes, cada una con su periodo, prioridad y stack, y dejar que el planificador de FreeRTOS decida cuál corre en cada momento. El nodo mide la corriente (potenciómetro) y la temperatura (NTC) de un tablero, enciende un LED ante sobrecorriente, activa el relé de un ventilador cuando hace calor y muestra el estado por la consola serie.

Enunciado: `../practica_5.pdf` (Guía Práctica 5, Parte 1). Tutor: Ing. Juan Diego Belesaca, MsC.

## Tabla 3 — Arquitectura de tareas

| Tarea | Qué hace | Periodo | Prioridad | Stack (bytes) | Justificación |
|---|---|---|---|---|---|
| T_corriente | Lee el ADC, controla el LED e imprime aviso de sobrecorriente | 100 ms | 3 | 3072 | Periodo más corto: mayor prioridad (Rate Monotonic). |
| T_temperatura | Lee el NTC y controla el relé del ventilador | 1000 ms | 2 | 3072 | Mismo periodo que T_panel; se desempata por la consecuencia de su retraso: si se retrasa, el tablero se calienta sin ventilar. |
| T_panel | Imprime el panel de 4 líneas | 1000 ms | 1 | 3072 | Si se retrasa solo se retrasa lo que se muestra, sin efecto sobre el tablero. |

El stack de 3072 bytes es el valor de partida de la guía; se ajusta con mediciones en la Parte 3. En ESP-IDF el stack se expresa en **bytes**. Las tres tareas corren en el mismo núcleo (el 0).

Decisión de diseño pendiente de tu revisión: el desempate T_temperatura (2) frente a T_panel (1) lo propuse yo a partir de la pista de la guía; confírmalo o cámbialo.

## Circuito (Wokwi)

Armado en `diagram.json` según el Prompt 2 y la Tabla 4 de la guía. Si el repositorio del curso trae un `hardware/diagram.json`, el del curso manda.

| Componente | Tipo en Wokwi | Pin del componente | Conexión |
|---|---|---|---|
| ESP32 DevKitC | `board-esp32-devkit-c-v4` | — | — |
| Potenciómetro (corriente) | `wokwi-potentiometer` | SIG / VCC / GND | GPIO34 (ADC1) / 3V3 / GND |
| Sensor NTC (temperatura) | `wokwi-ntc-temperature-sensor` | OUT / VCC / GND | GPIO35 (ADC1) / 3V3 / GND |
| Pulsador (reconocimiento, Parte 2) | `wokwi-pushbutton`, `bounce = "0"` | 1.l / 2.l | GPIO27 / GND |
| Resistencia 220 Ω | `wokwi-resistor` | 1 / 2 | GPIO26 / ánodo del LED |
| LED rojo (alarma) | `wokwi-led` | A / C | resistencia / GND |
| Módulo relé (ventilador) | `wokwi-relay-module` | IN / VCC / GND | GPIO25 / 3V3 / GND |

## Cómo compilar y simular

```bash
idf.py set-target esp32
idf.py build
```

Luego, en VS Code, `F1` → **Wokwi: Start Simulator**. Hace falta que existan `wokwi.toml`, `diagram.json` y la carpeta `build/` (con `flasher_args.json` y `clase1.elf`).

## Qué se debe ver

- En el monitor serie: `[T_corriente]` cada 100 ms, `[T_temperatura]` y `[T_panel]` cada 1000 ms (±1 tick), y el panel de 4 líneas cada segundo.
- Al subir el potenciómetro sobre 15 A (lectura ≈ 3071 de 4095): se enciende el LED en menos de 100 ms y aparece `AVISO: sobrecorriente`.
- Al calentar el NTC sobre 40 °C: se activa el relé y el panel lo indica.
- A 25 °C el panel debería mostrar unos 25,0 °C (comprobado con la fórmula, no con la simulación).

## Verificación (lista de la guía)

Simulado con `wokwi-cli` el 2026-11-07 (pruebas en `tests/`, logs en `evidencia/`).

| Punto | Resultado |
|---|---|
| El circuito coincide con la Figura 1 y la Tabla 4 | **Cumple**: `wokwi-cli lint` sin errores y revisado a la vista en el simulador (6 piezas con sus cables). |
| En el log aparecen las tres tareas con su periodo (±1 tick) | **Cumple**: en 121 s (`evidencia/serial_2min.log`), `T_corriente` 1215 ciclos con periodo de 100 ms en todos; `T_temperatura` y `T_panel` 122 ciclos con 1000 ms en todos. Desfase constante entre ellas: 1 y 4 ticks tras `T_corriente` (orden de arranque y ejecución por prioridad). |
| El LED se enciende en < 100 ms al subir el potenciómetro | **Cumple**: con el potenciómetro al tope aparece `AVISO: sobrecorriente 20.0 A` y el pin GPIO26 vale 1; al bajarlo vuelve a 0 (`tests/escenario.test.yaml`). La lectura ocurre cada 100 ms, así que la reacción es de a lo más un periodo. |
| El relé se activa al calentar el NTC | **Cumple**: con el NTC a 60 °C el panel muestra `Temperatura: 60.0 C` y `Rele ventilador: ENCENDIDO` y el pin GPIO25 vale 1 (`tests/calentamiento.test.yaml`). |
| `xTaskCreate` aparece tres veces con los valores de la Tabla 3 y `vTaskDelayUntil` en las tres tareas | **Cumple** (3 y 3 en `main/main.c`). |
| No aparecen `delay(` ni `adc1_get_raw` | **Cumple** (0 y 0). |
| La simulación funciona 2 minutos sin reinicios | **Cumple**: 121 s simulados con 1 solo arranque, 0 errores (sin `panic`, `Guru Meditation` ni desbordes) y tick final 121426. |
| Compila sin errores | **Cumple** (ESP-IDF v5.3 en Docker): sin errores ni advertencias; `clase1.bin` de 0x2f100 bytes (82 % libre). |

### Cómo repetir las pruebas

```bash
wokwi-cli . --scenario tests/escenario.test.yaml --timeout 15000 --serial-log-file evidencia/serial.log
wokwi-cli . --diagram-file tests/diagram_caliente.json --scenario tests/calentamiento.test.yaml --timeout 8000
```

Hace falta la variable `WOKWI_CLI_TOKEN`. El calentamiento usa un diagrama aparte porque el NTC no tiene controles de automatización en Wokwi CLI (un `set-control` sobre él no tiene efecto).

## Supuestos y limitaciones

- **Atenuación del ADC:** `ADC_ATTEN_DB_12` (ESP-IDF 5.2 o posterior) o `ADC_ATTEN_DB_11` (anteriores), elegido por versión. La escala 0 a 4095 se toma como 0 a 20 A, como pide la guía.
- **NTC:** divisor con el NTC en la parte baja, 10 kΩ a 25 °C y Beta 3950. **Confirmado en simulación**: a 24 °C el panel muestra 24,0 °C y a 60 °C muestra 60,0 °C, así que la fórmula y el sentido coinciden con el modelo de Wokwi.
- **Relé:** el código pone GPIO25 en 1 para encender el ventilador (confirmado con `expect-pin`). Que el módulo de Wokwi conmute visualmente con nivel alto no se comprobó con la CLI; míralo en el simulador.
- **Sin histéresis** en el umbral de 40 °C (la guía no la pide): cerca de 40 °C el relé puede conmutar en cada lectura.
- **Limitaciones intencionales de la Parte 1:** variables globales sin protección y dos tareas escribiendo en la consola (el panel puede mezclarse con los avisos). Se resuelven en la Parte 2.
- El pulsador está en el circuito pero el código no lo usa todavía (Parte 2).

## Uso de IA

Estructura de ficheros, circuito y código generados por un asistente de IA con las plantillas de prompt del Material adicional de la guía, sin ediciones manuales posteriores. Una edición manual debe marcarse con un comentario y justificarse.

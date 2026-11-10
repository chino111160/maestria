# Práctica 5, Parte 2 — Datos compartidos, consola única y reconocimiento de alarma (BORRADOR PROVISIONAL)

> **Provisional.** La guía de la Parte 2 no estaba disponible cuando se hizo esto (solo existe `../practica_5.pdf`, que es la Parte 1). Los requisitos se **dedujeron** de lo que la Parte 1 deja anunciado ("se resuelven en la Parte 2", pulsador sin usar) y de los parámetros que dio Efraín. Cuando llegue la guía real hay que contrastar cada punto y ajustar lo que difiera.

Tutor: Ing. Juan Diego Belesaca, MsC. Mismo circuito y pines que la Parte 1 (`diagram.json` idéntico).

## Qué cambia respecto de la Parte 1

| Problema de la Parte 1 | Solución en la Parte 2 |
|---|---|
| Variables globales sin protección | Una estructura `datos_tablero_t` protegida por un **mutex** (`mutex_datos`, con herencia de prioridad). Las secciones críticas solo copian datos: nunca imprimen ni esperan con el mutex tomado. Espera máxima 5 ms; si no lo consigue, avisa y sigue. |
| Dos tareas escribiendo en la consola | Una sola tarea escribe (**T_consola**). Las demás envían mensajes completos por una **cola** (`consola()` con formato `printf`). El panel de 4 líneas viaja en un solo mensaje, así que sale entero. Si la cola se llena no se bloquea nada: el mensaje se descarta y se cuenta (`mensajes_perdidos`). |
| Pulsador sin usar | **Interrupción** (flanco de bajada de GPIO27) con **antirrebote por tiempo** (50 ms) que entrega un **semáforo binario**. T_corriente lo consume y marca la alarma como reconocida. |

Comportamiento de la alarma: con sobrecorriente (>15 A) el LED se enciende y se imprime `AVISO` en cada ciclo; al pulsar, se imprime una vez `RECONOCIDA`, el aviso se calla y el LED **sigue encendido** mientras dure la sobrecorriente; al bajar de 15 A la alarma se rearma. Un pulso sin sobrecorriente se descarta.

## Arquitectura (Tabla 3, Parte 2)

| Tarea | Periodo | Prioridad | Núcleo | Stack (B) | Carga simulada |
|---|---|---|---|---|---|
| T_corriente | 100 ms | 3 | 0 | 3072 | 50 ms |
| T_consola | por eventos | 1 | 0 | 3072 | — |
| T_panel | 1 s | 2 | 1 | 3072 | — |
| T_temperatura | 30 s | 1 | 1 | 3072 | 50 ms |

### Cómo se interpretaron los parámetros (y qué se corrigió)

Efraín dio: "corriente 100 ms, temperatura 30 s, panel 1 s; prioridad I 3, T 2, P 1; stack 3072; I 50 ms core 1, T 50 ms core 2 y P core 2", y pidió corregir lo que estuviera mal. Decisiones tomadas:

1. **"50 ms" = carga de cómputo simulada por ciclo** de T_corriente y T_temperatura (no es un periodo). La función `consumir_cpu_ms` solo cuenta tiempo en que la tarea realmente corre; una espera por reloj de pared contaría como cómputo propio el tiempo en que la interrumpe otra tarea.
2. **"Core 1 / core 2" = núcleos 0 y 1** del ESP32 (que cuenta desde 0).
3. **Prioridades corregidas a Rate Monotonic.** Dadas T=2 y P=1, el panel (periodo 1 s) quedaba por debajo de la temperatura (periodo 30 s), al revés de Rate Monotonic. Como la prioridad solo compite entre tareas **del mismo núcleo**, al repartirlas queda: núcleo 0 → T_corriente (3) por encima de T_consola (1); núcleo 1 → T_panel (2) por encima de T_temperatura (1). Es la asignación que se pidió, con panel y temperatura intercambiadas. Si la guía exige T=2 y P=1, basta cambiar dos números en `app_main`; en núcleos distintos o con estas cargas la planificabilidad no cambia (ver Parte 3).
4. **Conflicto abierto:** la Parte 1 y la plataforma ENOVA hablan de "leer temperatura (1 s)"; aquí se usó **30 s** porque lo pidió Efraín. Si 1 s es lo que se evalúa, cambiar `periodo_temperatura_ms`.

## Cómo compilar y simular

```bash
idf.py set-target esp32
idf.py build
```

Pruebas con Wokwi CLI (hace falta `WOKWI_CLI_TOKEN`):

```bash
wokwi-cli . --scenario tests/escenario.test.yaml --timeout 25000 --serial-log-file evidencia/serial_escenario.log
python -I tests/verificar_log.py evidencia/serial_escenario.log
wokwi-cli . --diagram-file tests/diagram_caliente.json --scenario tests/calentamiento.test.yaml --timeout 10000 --serial-log-file evidencia/serial_caliente.log
```

## Verificación (simulada con wokwi-cli, 2026-11-09)

| Punto | Resultado |
|---|---|
| Compila sin errores ni advertencias (ESP-IDF v5.3, Docker) | **Cumple** (`clase2.bin` 0x33460 B, 80 % libre). |
| Reposo: LED y relé apagados | **Cumple** (`expect-pin` 26 y 25 en 0). |
| Sobrecorriente: aparece `AVISO` y se enciende el LED | **Cumple** (GPIO26 = 1). |
| Pulsar el botón: sale `RECONOCIDA`, el aviso se calla, el LED sigue encendido | **Cumple**: 0 avisos entre `RECONOCIDA` y el rearme (`tests/verificar_log.py`); el panel muestra `ENCENDIDO (reconocida)`. |
| Bajar la corriente: se apaga el LED y se rearma; una nueva sobrecorriente vuelve a avisar | **Cumple**. |
| El panel sale con sus 4 líneas seguidas | **Cumple**: 4 paneles completos, 0 mezclados con otra salida. |
| Relé con el NTC a 60 °C | **Cumple** (GPIO25 = 1; `tests/calentamiento.test.yaml`). |
| Sin reinicios, pánicos, fallos de mutex ni mensajes perdidos | **Cumple** (1 arranque, 0 líneas de error). |

## Supuestos y limitaciones

- **El primer panel (t ≈ 86 ms) muestra 0,0 A y 0,0 °C**: sale antes de que las otras tareas hayan escrito sus primeras lecturas. Es solo el primer ciclo.
- **No se probó un rebote real del pulsador**: el diagrama usa `bounce = "0"`. El antirrebote (50 ms) está programado pero sin comprobar en simulación.
- **El log de la CLI de Wokwi** a veces pierde el salto de línea en el borde entre dos trozos de la salida serie, y parece que las líneas se mezclan; `verificar_log.py` lo restituye antes de comprobar. Cada mensaje sale entero de la cola (una sola tarea imprime).
- **Se pierden mensajes si la cola (32 mensajes) se llena**: en las pruebas nunca ocurrió.
- Sin histéresis en el umbral de 40 °C (igual que en la Parte 1).

## Uso de IA

Código, circuito y pruebas generados por un asistente de IA a partir de la Parte 1 y los parámetros dados por el estudiante, sin ediciones manuales. Las interpretaciones de arriba deben revisarse contra la guía real.

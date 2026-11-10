# Práctica 5, Parte 3 — Instrumentación y ajuste de stacks (BORRADOR PROVISIONAL)

> **Provisional.** La guía de la Parte 3 no estaba disponible (solo existe `../practica_5.pdf`, la Parte 1). Se dedujo del encargo de la Parte 1 ("el stack de 3072 se ajusta con mediciones en la Parte 3") y de lo que suele pedirse: medir stack, tiempos de ciclo, CPU y heap, ajustar y volver a verificar. Contrastar con la guía real cuando esté.

Parte de la Parte 2 (`../02_clase2`): misma lógica, mismo circuito, mismas tareas y prioridades, más una tarea **T_monitor** y los stacks ajustados.

## Qué se midió y con qué

T_monitor (prioridad 1, núcleo 1, cada 10 s) publica por la cola de la consola:

| Medida | Cómo |
|---|---|
| Stack libre mínimo (bytes) | `uxTaskGetStackHighWaterMark` (en ESP-IDF ya devuelve bytes) |
| Duración máxima de un ciclo; intervalo mínimo y máximo entre inicios | `esp_timer_get_time()` al principio y al final de cada ciclo (`registrar_ciclo`) |
| % de CPU por tarea (de un núcleo) | `uxTaskGetSystemState` y contador de tiempo de ejecución (`CONFIG_FREERTOS_GENERATE_RUN_TIME_STATS`) |
| Heap libre y mínimo histórico | `esp_get_free_heap_size`, `esp_get_minimum_free_heap_size` |

Caso de medición (`tests/medicion.test.yaml`): el más exigente, NTC a 60 °C (relé encendido) y potenciómetro al tope (un `AVISO` en cada ciclo de 100 ms), durante 40 s para que T_temperatura corra dos veces.

## Resultados

### Stacks: antes y después

El uso de stack es casi determinista (mismo camino de código en cada ciclo): libre mínimo + usado = tamaño, y coincide entre corridas salvo T_consola, que varió entre 2016 y 2064 B según la corrida (el contenido impreso cambia con el instante). Por eso su stack se calculó con el peor valor visto.

| Tarea | Stack inicial | Libre mín. | Usado | Stack ajustado | Libre mín. (re-medido) | Uso |
|---|---|---|---|---|---|---|
| T_consola | 3072 | 1056 | 2016 a 2064 | **2816** | 768 | 73 % |
| T_corriente | 3072 | 1048 | 2024 | **2560** | 536 | 79 % |
| T_panel | 3072 | 1024 | 2048 | **2560** | 512 | 80 % |
| T_temperatura | 3072 | 1544 | 1528 | **2048** | 520 | 74 % |
| T_monitor | 4096 | 1964 | 2132 | **2816** | 684 | 75 % |
| **Total** | 16 384 | | ≈9800 | **12 800** | | |

Regla: usado (el peor valor visto) + 25 % de margen, redondeado a múltiplo de 256 B. Se recuperan **3584 B (22 %)** de RAM. El margen restante de 512 a 768 B es holgado frente a lo que consume un ciclo, pero no es enorme: una rama de código poco frecuente (error del ADC, fallo del mutex) se ejecuta con el mismo `consola()`, por lo que gasta el mismo stack que ya se midió.

### Tiempos y CPU (idénticos con ambos stacks)

| Tarea | Ciclos en 40 s | Duración máx. de un ciclo | Intervalo entre inicios | CPU |
|---|---|---|---|---|
| T_corriente (100 ms) | 401 | 51,1 ms | 99,4 a 100,0 ms | 50,1 % del núcleo 0 |
| T_panel (1 s) | 41 | 0,8 ms | 999,5 a 1000,0 ms | 0,1 % del núcleo 1 |
| T_temperatura (30 s) | 2 | 54,0 ms | 29 999,8 ms | 0,2 % del núcleo 1 |
| T_consola | por eventos | — | — | 1,9 % del núcleo 0 |
| T_monitor (10 s) | 3 | ≈460 ms de reloj | 10 000 a 10 001 ms | 0,1 % |
| Reposo (IDLE) | | | | núcleo 0: 46,6 %; núcleo 1: 98,3 % |

- Núcleo 0 queda al ≈ 53 % y el 1 casi libre: la carga de 50 ms de T_corriente es lo único que pesa.
- **T_corriente cumple su plazo con margen**: 51,1 ms en un periodo de 100 ms, y es la de mayor prioridad de su núcleo, así que nada la retrasa (intervalos dentro de 0,6 ms del nominal).
- Los 460 ms de T_monitor son de reloj, no de CPU: contienen 14 pausas de 30 ms para no desbordar la cola de la consola.
- El reparto por CPU suma ≈100 % en cada núcleo (IDLE + tareas + `ipc`), lo que valida la medición.
- Heap: ≈279 kB libres, mínimo histórico ≈275 kB; `mensajes_perdidos = 0`.

### Re-verificación con los stacks ajustados

| Prueba | Resultado |
|---|---|
| Compila sin errores ni advertencias | **Cumple** (`clase3.bin` 0x342c0 B) |
| Reconocimiento de alarma (`tests/escenario.test.yaml` + `verificar_log.py`) | **Cumple**: 0 avisos tras `RECONOCIDA`, 4 paneles completos y ninguno mezclado, 1 arranque, 0 errores |
| Calentamiento (relé a 60 °C) | **Cumple** |
| Estrés de 40 s (`tests/medicion.test.yaml`) | **Cumple**: 1 arranque, 0 desbordes de stack, 0 pánicos, `mensajes_perdidos = 0` |

## Cómo repetirlo

```bash
idf.py set-target esp32 && idf.py build        # con los stacks ajustados
# medición inicial: compilar con -DSTACK_CONSOLA=3072 -DSTACK_CORRIENTE=3072 -DSTACK_TEMPERATURA=3072 -DSTACK_PANEL=3072 -DSTACK_MONITOR=4096
wokwi-cli . --diagram-file tests/diagram_caliente.json --scenario tests/medicion.test.yaml --timeout 55000 --serial-log-file evidencia/serial_medicion.log
```

Evidencias (sin versionar): `evidencia/serial_medicion_3072.log` (antes) y `evidencia/serial_medicion_ajustado.log` (después).

## Limitaciones

- Es una simulación en Wokwi: los tiempos de CPU y el ADC no son los de una placa real. La proporción entre tareas es informativa; los milisegundos absolutos pueden cambiar en hardware.
- Los 3072 B iniciales de T_consola y 4096 B de T_monitor son supuestos propios (la guía fija 3072 solo para las tareas de la Parte 1).
- La medición cubre la ruta de estrés habitual; no se forzaron los errores (fallo del ADC o del mutex). Para una garantía más fuerte conviene un margen mayor o inyectar esos fallos.
- Los 50 ms de "carga" son una carga simulada pedida por el estudiante; no son el costo real de leer un ADC.

## Uso de IA

Código y pruebas generados por un asistente de IA; el análisis de los números lo debe revisar el estudiante.

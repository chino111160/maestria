# Referencia (Práctica 5, Parte 2) con ESP-IDF v5.5.6 — corrida del guion de `01-diseno.md` §4

- Fecha: 2026-11-26, 12:52. Simulador de Wokwi para VS Code (licencia Community), consola capturada por RFC2217 (puerto 4001) con `scripts/capturar_serie.py`.
- Log: `serial-20261126-125230.log` (la primera columna son ms del PC desde que se conectó la captura, no ticks del ESP32).
- Estímulos dados a mano por el estudiante siguiendo el guion; los tiempos no son exactos.
- Dos capturas anteriores del mismo día se descartaron (en `reciclaje/`): se habían conectado al simulador de la Práctica 5, Parte 3, que seguía abierto en el puerto 4000.

| Magnitud | Resultado |
|---|---|
| Paneles | 150 en 150 s, **0 mezclados** (cada `--- PANEL` seguido de Corriente, Temperatura y LED) |
| Sobrecorriente | LED encendido al cruzar 15 A (a los 34,5 s y a los 79,4 s); línea `AVISO` en cada panel con la corriente alta |
| Pulsador | **11 alarmas reconocidas**, latencia de **19 a 38 µs**; ráfaga final de 8 pulsaciones aceptadas cada ≈ 0,4 s (el antirrebote de 200 ms no rechazó ninguna porque estaban más separadas) |
| Ventilador | Relé **encendido** entre los 81,5 s y los 98,4 s (NTC a 60 °C y vuelta a 24 °C) |
| Temperatura del panel | **24,0 °C en los 150 paneles**, también con el relé encendido: es la limitación conocida de la cola de 10 (entre dos paneles llegan 10 lecturas de corriente y 1 de temperatura, y la de temperatura se descarta). El control del relé funciona; el panel muestra un dato viejo |
| Robustez | Sin reinicios, sin `Guru Meditation` ni watchdog |
| Validación automática | `capturar_serie.py`: **PASA** (panel, LED encendido, aviso, alarma reconocida y relé encendido) |

Consecuencia para el criterio 4 («igual que la referencia»): un firmware de la IA que **sí** muestre 60 °C en el panel se aparta de la referencia porque es mejor, no peor. Si pasa, se registra como diferencia y se discute, no como defecto.

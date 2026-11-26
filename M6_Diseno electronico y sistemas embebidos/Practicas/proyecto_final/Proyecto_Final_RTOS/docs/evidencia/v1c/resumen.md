# v1c (v1 de la IA corregida, `main/main.c`) — corrida del guion de `01-diseno.md` §4 (capa 5)

- Fecha: 2026-11-26, 13:46. Simulador de Wokwi para VS Code, consola capturada por RFC2217 (puerto 4000) con `scripts/capturar_serie.py`, que además marca como falla cualquier `Temperatura: 0.0 C`.
- Log: `serial-20261126-134627.log` (ms del PC desde que se conectó la captura; no incluye el arranque).
- El simulador arrancó con el potenciómetro al máximo de la corrida anterior: el LED se encendió desde el primer panel y siguió encendido hasta la primera pulsación (40,9 s), aunque la corriente bajó entre medias. Es lo esperado: el LED solo lo apaga el pulsador (R3, R9), igual que en la referencia.

| Magnitud | v1c | v1 (`../v1_ia/resumen.md`) |
|---|---|---|
| Paneles | 135 en 134 s, **0 mezclados** | 149, 0 mezclados |
| Sobrecorriente | LED en el cruce de 15 A (arranque y 112,8 s); `AVISO` con corriente alta | Igual |
| Pulsador | **13 alarmas reconocidas**, latencia de **6 a 20 µs** | 13, 19 a 39 µs |
| Ventilador | Relé encendido entre 70,7 s y 92,8 s | 67,5 s a 85,5 s |
| Temperatura del panel | Sigue a la NTC (hasta 66,0 °C; vuelta a 24,8 °C) | Igual |
| `Temperatura: 0.0 C` | **Ninguno** en lo capturado | Primer panel tras el arranque (D4) |
| Robustez | Sin reinicios, sin `Guru Meditation` ni watchdog | Igual |
| Validación automática | **PASA** | PASA |

## Arranque: D4 corregido (14:03–14:05)

Capturas de pantalla de la Wokwi Terminal tras reiniciar el simulador:
- `arranque-1-bootloader.png`: `compile time Nov 26 2026 13:39:39`, la compilación de la v1c.
- `arranque-2-primer-panel.png`: tras `Returned from app_main()`, el **primer panel ya muestra `Temperatura: 24.0 C`** (en la v1 mostraba `0.0 C`). **D4 corregido y verificado.**

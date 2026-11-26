# v1 de la IA (`ia/main_v1_ia.c`) — corrida del guion de `01-diseno.md` §4 (capa 5)

- Fecha: 2026-11-26, 13:24. Simulador de Wokwi para VS Code, consola capturada por RFC2217 (puerto 4000) con `scripts/capturar_serie.py`.
- Log: `serial-20261126-132443.log` (la primera columna son ms del PC desde que se conectó la captura).
- Estímulos dados a mano siguiendo el guion; los tiempos no son exactos y no coinciden segundo a segundo con los de la referencia.
- La captura se conectó con el simulador ya en marcha: **no incluye el arranque**. D4 se comprobó aparte (ver abajo).

## Arranque: comprobación de D4 (13:35)

Captura de pantalla de la Wokwi Terminal de VS Code: `arranque-primer-panel.png`. Tras `Returned from app_main()`, el **primer panel** muestra `Temperatura: 0.0 C`; el segundo ya muestra `24.0 C`. En la referencia, el primer panel tras el arranque muestra `Temperatura: 24.0 C` (`../referencia/serial-20261126-125230.log`, línea 43). **D4 confirmado.** (El potenciómetro seguía al máximo de la corrida anterior: la primera lectura, 20 A, encendió el LED como cruce, tal como declara el supuesto 6 de la IA.) Un intento previo de capturar el arranque por RFC2217 salió vacío y está en `reciclaje/`.

| Magnitud | v1 de la IA | Referencia (`../referencia/resumen.md`) |
|---|---|---|
| Paneles | 149 en 148 s, **0 mezclados** | 150 en 150 s, 0 mezclados |
| Sobrecorriente | LED encendido solo al cruzar 15 A (22,5 s y 105,5 s); `AVISO` en cada panel con corriente alta; tras reconocer la alarma con la corriente alta, el LED **no** se vuelve a encender (R3) | Igual |
| Pulsador | **13 alarmas reconocidas**, latencia de **19 a 39 µs**; ráfaga final de 10 pulsaciones aceptadas cada ≈ 0,4–0,6 s | 11 alarmas, 19 a 38 µs |
| Ventilador | Relé encendido entre los 67,5 s y los 85,5 s | Encendido entre los 81,5 s y los 98,4 s |
| **Temperatura del panel** | **Sigue a la NTC**: 24,0 → 40,3 → 49,8 → 57,2 → **60,9 °C** y de vuelta a 24,8 °C | **24,0 °C en los 150 paneles**, también con el relé encendido |
| Robustez | Sin reinicios, sin `Guru Meditation` ni watchdog | Igual |
| Validación automática | `capturar_serie.py`: **PASA** (180 s) | PASA |

Conclusión: la v1 cumple los criterios 1 a 3 de `01-diseno.md` §6. En el criterio 4 («igual que la referencia») se aparta en un punto, y a favor: los desfases de arranque (D3) hacen que el panel muestre la temperatura real, cosa que la referencia no logra por la cola de 10. Se registra como **diferencia**, no como defecto.

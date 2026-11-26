# I2 — `xTaskNotify` en la ISR en lugar de `xTaskNotifyFromISR`: capa 5

- 2026-11-26, 14:34. Log: `serial-20261126-143422.log` (45 s; 3 pulsaciones a los ≈ 11,7 s, 13,8 s y 15,4 s).
- Resultado: **la simulación NO lo detecta.** Las 3 pulsaciones se reconocen con latencias de 20–21 µs (las mismas que la base), 28 paneles sin mezclas, sin reinicios, `abort()` ni watchdog. `capturar_serie.py`: PASA.
- La hipótesis previa («quizá un fallo en simulación») **falló**: en ESP-IDF v5.5 la versión de tarea de la notificación usa la misma sección crítica con *spinlock* que la de ISR, así que en un caso simple y con un solo pulsador funciona por casualidad. El defecto sigue ahí: llamar a una función de FreeRTOS que no termina en `FromISR` desde una interrupción está prohibido por la documentación (puede intentar un cambio de contexto dentro de la ISR) y fallaría con otra carga, otra configuración o en el hardware real.
- Conclusión: **solo la revisión manual** (buscar en las ISR toda llamada a FreeRTOS sin el sufijo `FromISR`) detecta I2. Es el mejor ejemplo de «pasa la prueba, pero está mal».

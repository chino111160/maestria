# I1 — ADC con la API antigua (`driver/adc.h`, `adc1_get_raw`): capa 5

- 2026-11-26, 14:31. Log: `serial-20261126-143145.log` (30 s, sin estímulos).
- Resultado: **NO PASA, reinicio en bucle.** En cada arranque: `E (...) ADC: CONFLICT! driver_ng is not allowed to be used with the legacy driver`, `abort() was called`, `Rebooting...`. Nunca llega a imprimir un panel.
- En el log: 19 reinicios, 19 `abort()` y 19 mensajes `CONFLICT` en 30 s.
- Lectura: la capa 1 solo lo vio como **advertencia** (`#warning "legacy adc driver is deprecated"`), que un programador apurado puede ignorar porque el proyecto compila. El fallo real aparece al arrancar: ESP-IDF v5.5 prohíbe mezclar el driver antiguo con el nuevo (`adc_oneshot`, que el resto del código sigue usando para configurar la unidad). Se detecta en la capa 5 sin necesidad de estímulos.

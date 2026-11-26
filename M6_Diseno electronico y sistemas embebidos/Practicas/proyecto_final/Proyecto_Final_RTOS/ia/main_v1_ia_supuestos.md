# Respuesta v1 de la IA: texto fuera del código (tal cual)

Claude Opus 5.5, chat nuevo de claude.ai, 2026-11-26 ≈ 13:04, especificación v1. El código está en `main_v1_ia.c`. Este texto lo pegó el estudiante después, en una segunda copia. No se ha editado.

---

Voy a escribir `main/main.c` completo y te lo envío con la lista de supuestos.
Ya tienes `main/main.c`. Lo revisé con cuidado, pero no lo compilé: aquí no tengo ESP-IDF instalado. Pásalo por `idf.py build` antes de entregarlo.
Supuestos y decisiones

1. La cola de 10 obliga a descartar. Cada segundo llegan 11 lecturas (10 de corriente y 1 de temperatura) y el panel vacía la cola una sola vez por segundo. Por eso se pierde al menos una lectura por segundo, haga lo que haga el código. Arranqué cada tarea con un desfase inicial distinto, sin cambiar los periodos de R2: corriente y panel a +20 ms, temperatura a +70 ms. Así la temperatura nunca se descarta y lo que se pierde siempre es una lectura de corriente. En consecuencia, el panel muestra la corriente de unos 100 ms antes y `s_descartes_corriente` sube de a 1 por segundo.
2. Contadores de descarte. Son variables `volatile` y no se imprimen, porque R6 pide que el panel tenga exactamente esas líneas. Puedes verlos con el depurador.
3. Mutex del ADC. Añadí un segundo mutex solo para el ADC, porque el driver `adc_oneshot` no es thread-safe cuando dos tareas usan el mismo handle. El mensaje de R11 cubre el fallo de la cola o de cualquiera de los dos mutex.
4. Marca de tiempo en la notificación. La notificación es de 32 bits, así que la ISR envía solo los 32 bits bajos de `esp_timer_get_time()`. La latencia y el antirrebote se calculan como restas `uint32_t`, que dan bien mientras la diferencia sea menor de unos 71 minutos.
5. R10 (menos de 50 ms). T_alarma apaga el LED antes de pedir el mutex de la consola, así que la respuesta tarda microsegundos. Como mucho, la impresión espera a que el panel termine, unos 13 ms a 115200 baudios.
6. Cruce de 15 A. El estado inicial se toma como "no supera 15 A". Si la primera lectura ya supera 15 A, cuenta como cruce y enciende el LED. Si reconoces la alarma con la corriente todavía alta, el LED no vuelve a encenderse hasta un nuevo cruce.
7. Lectura del estado real. El LED y el relé están configurados como `GPIO_MODE_INPUT_OUTPUT`. Si fueran solo salida, `gpio_get_level` devolvería 0 aunque el pin estuviera en alto.
8. Atenuación. Usé `ADC_ATTEN_DB_12`, porque `DB_11` está obsoleto. No apliqué calibración: el valor crudo pasa a amperios de forma lineal, como pide el enunciado.
9. Núcleo de la interrupción. El servicio de ISR se instala desde `app_main`, que corre en el núcleo 0, así que la interrupción queda en el mismo núcleo que las tareas.
10. Configuración del proyecto. Supuse que:
   * `main/CMakeLists.txt` no limita los componentes con `REQUIRES`, o que ya incluye `esp_adc`, `esp_driver_gpio` y `esp_timer`.
   * El `sdkconfig` no activa el printf "nano", porque sin soporte de float no saldría el `%.1f`.
11. Lo que el mutex no protege. Los mensajes `ESP_LOG` del sistema y del arranque no pasan por mi mutex. Todo lo que imprime este archivo sí pasa por él.
12. Mensajes extra. Añadí un mensaje de error si falla la creación de alguna tarea, y en T_temperatura otro si falla la lectura del ADC. R3 solo restringe lo que imprime T_corriente, así que esto no lo contradice.

No hay ningún requisito que haya quedado sin cumplir. El único matiz es el descarte inevitable del punto 1, que el propio R5 ya contempla.

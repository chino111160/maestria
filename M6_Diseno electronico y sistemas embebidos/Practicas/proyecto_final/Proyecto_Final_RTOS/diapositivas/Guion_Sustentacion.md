# Guion de sustentación — Tema 6: Verificación del firmware generado por IA

Lunes 30 de noviembre de 2026. Exposición de 12 a 15 min (12 diapositivas, [Diapositivas_Verificacion_IA.pdf](Diapositivas_Verificacion_IA.pdf)) y demostración en vivo de 5 min en Wokwi.

Tiempo objetivo: unos **13 min** de exposición. Al lado de cada diapositiva va el minuto en que conviene ir.

---

## Antes de empezar (10 min antes, sin público)

1. Abrir VS Code en la carpeta `Proyecto_Final_RTOS` y abrir una terminal de PowerShell.
2. Dejar compilada la versión corregida:

   ```powershell
   powershell -ExecutionPolicy Bypass -File .\scripts\demo_variante.ps1 base
   ```

   Apuntar la huella que imprime (9 caracteres).
3. F1 → **Wokwi: Start Simulator**. En la consola de Wokwi, la línea `ELF file SHA256:` debe empezar con esa huella. Si no coincide, parar (■) y arrancar otra vez con F1 (no con el botón verde de reinicio).
4. Dejar el potenciómetro **abajo** y la NTC en temperatura ambiente, para que la demo empiece sin alarma.
5. Tener abiertos en pestañas: `inyecciones/I2_notify_sin_fromisr.diff` y `docs/evidencia/ronda2/I1/serial-20261126-143145.log` (plan B de la demo).
6. Abrir el PDF de las diapositivas en pantalla completa.

---

## Exposición

### Portada (0:00 — 20 s)

> Buenos días. Mi tema es la verificación del firmware generado por IA. El sistema es un nodo FreeRTOS en una ESP32, y la pregunta es qué capa de verificación detecta cada defecto que comete la IA.

### 1. El problema y la pregunta (0:20 — 1 min)

- La IA ya escribe firmware, pero no compila, no ejecuta y no ve el hardware: escribe el código más probable.
- En embebidos eso es peligroso porque sus errores **compilan y parecen funcionar**. Leer en voz alta la lista: API de otra versión del SDK, funciones prohibidas en una interrupción, recursos compartidos sin mutex, periodos que se corren y stack escaso.
- Leer la pregunta del bloque. Cerrar con: *"y la respuesta no es una opinión: está medida en Wokwi y todo está en el repositorio"*.

### 2. El caso (1:20 — 1 min)

- Es el nodo de monitoreo del tablero de la Práctica 5. Tiene un potenciómetro que simula la corriente, una NTC para la temperatura y un pulsador que genera una interrupción. Como salidas, un LED de alarma, un relé de ventilador y un panel en la consola.
- Hay cuatro tareas. Por prioridad: alarma (la despierta la interrupción), corriente cada 100 ms, temperatura cada segundo y panel cada segundo. Se comunican con una cola y un mutex.
- Lo importante para el método: el firmware de la Parte 2, ya verificado en clase, es la **referencia** para comparar. El diseño, las hipótesis y los criterios de aceptación se guardaron en git **antes** de pedirle nada a la IA, para no acomodar los resultados después.

### 3. Método (2:20 — 1,5 min)

- Siete capas, de la más barata a la más cara. Las cuatro primeras (compilación, cppcheck, clang-tidy y MISRA C) son automáticas y las corre un script. La simulación y la medición se hacen en Wokwi. La revisión manual es la última.
- La especificación (R1 a R11) describe el **comportamiento** y los textos de la consola, pero **no la solución**. A propósito, no nombra la API del ADC ni MISRA, para ver qué elige la IA sola.
- Se la pasé a Claude Opus 5.5 en un chat nuevo y sin herramientas. Su código se guardó sin tocar.
- Hubo dos rondas:
  1. El código de la IA tal cual.
  2. Seis defectos típicos inyectados a propósito en la versión corregida, uno a la vez.
- En ambas rondas se anota **la primera capa** que ve cada defecto.

### 4. Ronda 1 (3:50 — 1,5 min)

- Recorrer la tabla por columnas:
  - Ni la referencia ni la IA tienen advertencias del compilador, y cppcheck no encuentra nada en ninguna.
  - clang-tidy y MISRA sí marcan cosas en las tres versiones, pero todo es estilo y retornos ignorados.
  - Las tres pasan la simulación: cero paneles mezclados y la latencia de la alarma en microsegundos.
- Primera sorpresa: esperaba que la IA usara la API vieja del ADC (hipótesis E1) y **no lo hizo**: usó la vigente.
- La hipótesis E8 (las herramientas solo encontrarían estilo y retornos ignorados) sí se cumplió.
- El asterisco en "Corregida" significa que lo que queda de MISRA son desviaciones justificadas; por ejemplo, la especificación exige `printf`.
- Transición: *"Ninguna herramienta encontró un defecto de comportamiento. Lo interesante lo encontró la revisión manual."*

### 5. Hallazgo D3/D4 (5:20 — 1,5 min)

- **D3:** la IA cambió el diseño por su cuenta. Desfasó el arranque de las tareas (20, 20 y 70 ms) para que la cola de 10 no perdiera la temperatura. Lo declaró en sus supuestos y funciona mejor que la referencia: el panel muestra la temperatura **real** (60,9 °C), mientras que la referencia se quedaba en 24,0 fija.
- **D4:** lo que **no** declaró fue el efecto secundario. El panel arranca antes de la primera lectura, así que el primer panel dice **0.0 C**. Señalar la figura: arriba la IA, abajo la corregida con 24.0 C.
- Mensaje: la revisión manual lo **predijo** leyendo el código y la simulación lo **confirmó**. Ninguna herramienta lo ve, porque no es un error de lenguaje: es un error de **orden en el tiempo**.

### 6. Hallazgo D5: la cita falsa (6:50 — 1,5 min)

- Leer la frase de la IA: el driver del ADC *oneshot* "no es thread-safe", según la documentación de ESP-IDF. Por eso puso un mutex.
- La documentación de ESP-IDF v5.5 dice lo contrario: `adc_oneshot_read()` está garantizada como thread-safe.
- El mutex no hace daño; el problema es que **la afirmación es falsa** y viene con una cita.
- Decirlo con honestidad: *"mi primera revisión manual se lo creyó; llegué a anotar un fallo en la referencia por no tener ese mutex. Lo descubrí solo cuando fui a leer la fuente citada."*
- Lección (leer el bloque rojo): toda afirmación de la IA que cite documentación se comprueba en la documentación.

### 7. Ronda 2: la matriz (8:20 — 1,5 min)

- Explicar cómo leer la tabla: cada fila es un defecto inyectado y cada columna una capa; "Sí" significa que esa capa lo detectó.
- Resultados:
  - cppcheck y clang-tidy detectaron **0 de 6**.
  - El compilador vio solo I1, y apenas con un aviso; en la simulación, I1 se reinicia en bucle.
  - MISRA vio solo I6, el retorno sin revisar de `xQueueSend`.
  - Los cuatro defectos de concurrencia y tiempo real, de I2 a I5, **también pasaron la simulación**.
  - La revisión manual los encontró todos.
- Mis hipótesis acertaron en I1 e I6 y fallaron en I3, I4 e I5: esperaba que la simulación los mostrara.

### 8. ¿Por qué la simulación no los vio? (9:50 — 1,5 min)

- **I2:** llamar `xTaskNotify` desde una interrupción está prohibido; hay que usar la versión `FromISR`. Aquí funciona por casualidad, porque la carga es simple, pero puede fallar con otra carga.
- **I3:** sin mutex, una alarma tendría que caer justo en los ~17 ms por segundo en que el panel escribe, es decir, en menos del 2 % del tiempo. En 60 paneles no se mezcló ninguno.
- **I4:** `vTaskDelay` debería derivar, pero la tarea trabaja microsegundos y vuelve a esperar en el mismo tick, así que con esta carga no se nota.
- **I5:** con 1024 bytes de stack sobran 52 bytes (5 %), medido con `uxTaskGetStackHighWaterMark`. Cabe... por ahora; un `printf` más y se desborda.
- Frase de cierre, leerla: **"Pasan una prueba funcional y están mal."**

### 9. Demostración en vivo (11:20 — 15 s)

- Anunciar las tres partes y pasar a VS Code. **La demo tiene su propio guion abajo (5 min)**, y al terminar se vuelve a la diapositiva 10.
- Mencionar la nota: antes de cada corrida se comprueba la huella del ELF, porque el simulador de VS Code no siempre recarga el firmware. Me pasó, y dos capturas se descartaron por eso.

### 10. Limitaciones (11:35 — 1 min)

- La cuota de Wokwi CLI se agotó, así que se usó el simulador de VS Code con estímulos a mano. El guion de estímulos fue el mismo, pero los tiempos no son idénticos.
- Sin trazas de SystemView ni Tracealyzer, porque Wokwi no las documenta. En su lugar se usaron marcas de tiempo propias y la medición del stack.
- Los tiempos simulados no son los del hardware real: I2 e I3 podrían fallar en el equipo.
- MISRA se aplicó como subconjunto, sin los textos de las reglas; no es una certificación.
- Hubo una sola generación de la IA, y los defectos inyectados los elegí yo. Por eso no se generaliza en porcentajes.

### 11. Conclusiones (12:35 — 1 min)

- Leer las cuatro viñetas, con énfasis en la tercera: **los defectos de tiempo real solo los encontró la revisión manual**, guiada por una lista de errores típicos.
- La simulación no descubre esos defectos: sirve para **confirmar o medir** lo que ya se sospecha.
- Cerrar con el bloque rojo, que es la receta práctica: especificar el comportamiento, conservar una referencia, revisar contra una lista de errores típicos y comprobar en la fuente cada cita de la IA.
- *"Gracias. Quedo atento a sus preguntas."* (≈ 13:35)

---

## Demostración en vivo (5 min)

> **Aprendido en el ensayo del 26-nov:**
> - **Perilla:** se **arrastra** en círculo; un clic solo no la mueve.
> - **NTC:** con un clic aparece un deslizador de temperatura.
> - **Comandos:** se escriben en una terminal **powershell** abierta con el **+** del panel Terminal. La *Wokwi Terminal* no acepta comandos.
> - **Compilación:** I1 tarda unos 30 s. El script compila sin ccache y limpia las variables que deja Git Bash (`MSYSTEM`, la `PATH` duplicada), porque sin eso fallaba en la terminal de VS Code.
> - **Al arrancar I1:** en un primer arranque, las líneas de inicio marcan pocos milisegundos; aquí marcan miles (`I (16685) cpu_start…`). El chip ya llevaba un rato encendido y está arrancando otra vez: es uno de los reinicios del bucle. Que el cargador de arranque marque ~33 000 y la aplicación ~16 000 no es otro reinicio: es el mismo instante contado con relojes distintos (33 367 / 16 685 = 2,0).

> Si algo falla (el simulador no arranca o la compilación tarda), usar el **plan B** de cada parte: mostrar el log guardado en `docs/evidencia/`. No intentar arreglar nada en vivo.

### Parte 1 — Versión corregida funcionando (≈ 2 min)

El simulador ya está corriendo con la v1c (preparado antes).

1. Señalar la línea `ELF file SHA256:` de la consola: *"esta huella coincide con la del firmware que acabo de compilar"*.
2. Subir el **potenciómetro** al máximo. El LED rojo se enciende y el panel muestra `Corriente: 20.0 A`, `LED alarma: ENCENDIDO` y `AVISO: sobrecorriente 20.0 A (limite 15.0 A)`.
3. Bajar el potenciómetro. El LED **sigue encendido**: *"la especificación dice que solo lo apaga el operador"*.
4. Presionar el **pulsador**. Aparece `Alarma reconocida, latencia: NN us` y el LED se apaga. *"Esta es la latencia de la interrupción a la tarea, unas decenas de microsegundos."*
5. Subir la **NTC** a unos 60 °C. Al siguiente panel aparece `Temperatura: 60.x C` y `Rele ventilador: ENCENDIDO` (el límite es 40 °C). *"Y la temperatura es la real, no 24 fija: eso es D3 funcionando."*

### Parte 2 — I1: la API antigua del ADC (≈ 2 min)

1. Parar el simulador (■) y, en la terminal:

   ```powershell
   powershell -ExecutionPolicy Bypass -File .\scripts\demo_variante.ps1 I1
   ```

2. Mientras compila (alrededor de 30 s), explicar: *"esta variante usa el driver antiguo del ADC, `adc1_get_raw`, mezclado con el nuevo"*.
3. Señalar la salida en amarillo: el compilador da **solo un aviso** (el `#warning` del driver legado) y la compilación termina bien.
4. F1 → **Wokwi: Start Simulator**. Comprobar que la huella coincide con la que imprimió el script.
5. Señalar en la consola `ADC: CONFLICT! driver_ng is not allowed to be used with the legacy driver`, luego `abort()` y el reinicio, que se repite en bucle.
6. *"Compila con un simple aviso y no llega ni a arrancar. Este sí lo ve la simulación."*

**Plan B:** abrir `docs/evidencia/ronda2/I1/serial-20261126-143145.log` (19 reinicios en 30 s).

### Parte 3 — I2: la revisión manual en una línea (≈ 1 min)

1. En la terminal:

   ```powershell
   Get-Content -Encoding UTF8 inyecciones\I2_notify_sin_fromisr.diff
   ```

2. Señalar la diferencia: `xTaskNotifyFromISR` pasó a ser `xTaskNotify`, dentro de la rutina de interrupción.
3. Buscarlo como lo haría una lista de errores típicos:

   ```powershell
   Select-String -Encoding UTF8 -Path inyecciones\I2_notify_sin_fromisr.c -Pattern 'IRAM_ATTR','xTaskNotify'
   ```

   Señalar la línea 186 (`static void IRAM_ATTR isr_pulsador`) y la 195 (`xTaskNotify` sin `FromISR`, dentro de esa ISR). *"Dentro de una función `IRAM_ATTR` (una ISR) no puede haber una llamada sin `FromISR`. Ninguna de las cinco capas automáticas lo vio, ni la simulación. Una revisión guiada lo ve en una línea."*

### Al terminar la demo

Dejar el proyecto en la versión corregida. Se puede hacer después de la exposición, sin público:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\demo_variante.ps1 base
```

---

## Preguntas probables

| Pregunta | Respuesta corta |
|---|---|
| ¿Por qué no usaste hardware real? | El enunciado pide demo en Wokwi. Además, los defectos I2 e I3 dependen del tiempo, y en el hardware podrían aparecer; está en las limitaciones. |
| ¿Por qué solo una generación de la IA? | Es un estudio de caso, no una estadística. El valor está en la matriz capa × defecto, que se puede repetir con otro modelo usando los mismos scripts. |
| ¿MISRA sirve entonces? | Detectó el único defecto de retorno ignorado (I6) y obliga a revisar los retornos; no ve concurrencia ni tiempos. |
| ¿Quién eligió los defectos inyectados? | Yo, a partir de errores típicos de FreeRTOS y ESP-IDF documentados (sección de investigación). Es un sesgo declarado. |
| ¿La IA mintió en D5? | No tiene intención: generó una justificación plausible con una cita que no comprobó. Por eso la lección es comprobar la fuente, no desconfiar en general. |
| ¿Qué hiciste tú y qué la IA? | Opus 5.5 generó el firmware. Claude Code me asistió en el diseño del método, los scripts y la redacción. Yo di los estímulos, revisé y respondo por el resultado. Está declarado en el informe y en la bitácora de prompts. |
| ¿Por qué la latencia de la corregida es menor? | No se investigó la causa. Es una medición en simulación con pocas pulsaciones; todas las versiones quedan en decenas de microsegundos, muy por debajo del criterio de 50 ms (R10), así que no cambia ninguna conclusión. |

# Guion de sustentación — Tema 6: ¿Cómo saber si el firmware escrito por una IA está bien?

Lunes 30 de noviembre de 2026. Exposición de 12 a 15 min (12 diapositivas: [Diapositivas_Verificacion_IA.pdf](Diapositivas_Verificacion_IA.pdf) o [Diapositivas_Verificacion_IA.pptx](Diapositivas_Verificacion_IA.pptx), que trae estas mismas notas debajo de cada diapositiva) y una demostración en vivo de 5 min en Wokwi.

Tiempo objetivo: unos **14 min** de exposición (sin contar los 5 min de la demo). Junto a cada diapositiva va el minuto en que conviene llegar a ella.

> **Cómo usar este guion.** Lo que va entre comillas y en cursiva se puede decir tal cual. Lo demás son ideas para decir con tus palabras. Si te quedas en blanco, lee el título de la diapositiva y la primera viñeta: con eso retomas el hilo.

### Palabras que vas a usar (por si te preguntan)

| Palabra | Qué significa, dicho sencillo |
|---|---|
| Firmware | El programa que vive dentro de un equipo electrónico (aquí, dentro de la ESP32). |
| ESP32 | El chip pequeño (microcontrolador) que ejecuta el programa. |
| FreeRTOS | Un "organizador" que reparte el procesador entre varias tareas: lo urgente va primero. |
| Tarea | Una parte del programa que hace un solo trabajo (medir corriente, imprimir el panel…). |
| Interrupción | Aviso inmediato del hardware (por ejemplo, al presionar el pulsador) que corta lo que se esté haciendo. |
| Candado (mutex) | Permiso para que una sola tarea use algo a la vez, por ejemplo la consola. |
| Wokwi | Simulador: un "equipo virtual" en la computadora, sin hardware real. |
| cppcheck, clang-tidy | Programas que leen el código y avisan de errores comunes, sin ejecutarlo. |
| MISRA | Un reglamento de buenas prácticas de programación usado en autos e industria. |
| Huella (SHA256) | Un código que identifica un programa compilado; si cambia el programa, cambia la huella. |
| Latencia | Cuánto se tarda en responder (aquí, del pulsador a la tarea de alarma). |

---

## Antes de empezar (10 min antes, sin público)

1. Abrir VS Code en la carpeta `Proyecto_Final_RTOS` y abrir una terminal de PowerShell (con el **+** del panel Terminal).
2. Dejar compilada la versión corregida:

   ```powershell
   powershell -ExecutionPolicy Bypass -File .\scripts\demo_variante.ps1 base
   ```

   Apuntar la huella que imprime (los primeros 9 caracteres).
3. F1 → **Wokwi: Start Simulator**. En la consola de Wokwi, la línea `ELF file SHA256:` debe empezar con esa misma huella. Si no coincide, parar (■) y arrancar otra vez con F1 (no con el botón verde de reinicio).
4. Dejar el potenciómetro **abajo** y el sensor de temperatura (NTC) en temperatura ambiente, para que la demo empiece sin alarma.
5. Tener abiertos en pestañas, por si algo falla (plan B): `inyecciones/I2_notify_sin_fromisr.diff` y `docs/evidencia/ronda2/I1/serial-20261126-143145.log`.
6. Abrir la presentación (PDF o PowerPoint) en pantalla completa.

---

## Exposición

Los números de cada título son los del círculo de la diapositiva (la portada no lleva número). En PowerPoint, la posición es una más: la diapositiva «1» es la segunda del archivo.

### Portada (0:00 — 40 s)

> *"Buenos días. Mi tema es cómo saber si un programa escrito por una inteligencia artificial está bien. Lo probé en un equipo de monitoreo de un tablero eléctrico, hecho con una ESP32 y FreeRTOS.*
>
> *Estos siete círculos son los siete métodos de revisión que comparé. Los azules leen el código sin ejecutarlo, los verdes lo prueban en el simulador Wokwi y el rojo es una persona revisando con una lista de errores típicos.*
>
> *La pregunta es: ¿cuál de estos métodos encuentra cada error que comete la IA? Al final verán que el rojo fue el único que encontró todos los errores de tiempo real."*

- Señalar los círculos por grupos (azules, verdes, rojo); la leyenda de la derecha repite los colores.
- Los siete métodos, por si preguntan:
  1. **Compilar:** traduce el código a lenguaje de máquina y avisa si algo está mal escrito.
  2. **cppcheck:** lee el código sin ejecutarlo y busca errores comunes.
  3. **clang-tidy:** otro lector automático, más de estilo y buenas prácticas.
  4. **MISRA:** revisar contra un reglamento de buenas prácticas de autos e industria.
  5. **Simular:** hacer correr el programa en un equipo virtual (Wokwi).
  6. **Medir:** tomar tiempos y memoria mientras corre la simulación.
  7. **Manual:** una persona lee el código con una lista de errores típicos.

### 1. El problema y la pregunta (0:40 — 1 min)

> *"Hoy una IA ya puede escribir el programa de un equipo electrónico. Pero la IA no prueba lo que escribe: no lo compila, no lo ejecuta y no conoce el equipo. Escribe lo que le parece más probable.*
>
> *Por eso sus errores son traicioneros: el programa arranca, parece funcionar en una prueba sencilla y aun así está mal. Abajo están los errores típicos de este tipo de programas; los vamos a volver a ver en la segunda ronda.*
>
> *Entonces la pregunta es: ¿qué método de revisión encuentra cada error? Y la respuesta no es una opinión: está medida en el simulador Wokwi y todo el registro está guardado en el repositorio."*

- Señalar las viñetas, el recuadro azul de la pregunta y la franja roja de errores típicos (I1 a I5).
- Si preguntan: «escribe lo más probable» significa que la IA arma el texto que suele venir después; no razona como un ingeniero que prueba.

### 2. El caso: nodo de monitoreo del tablero (1:40 — 1 min 15 s)

> *"Este es el equipo que usé: vigila un tablero eléctrico. Entra la corriente, que aquí la simula un potenciómetro; la temperatura, con un sensor NTC; y un pulsador para que el operador reconozca la alarma. Si la corriente pasa de 15 amperios se enciende un LED de alarma; si la temperatura pasa de 40 grados, un ventilador; y cada segundo se imprime un panel en la consola.*
>
> *El programa tiene cuatro tareas, y FreeRTOS reparte el procesador por prioridad: primero la alarma, luego la corriente cada 100 milisegundos, después la temperatura y el panel cada segundo. Se comunican con una cola, que es como un buzón, y con un candado para que dos tareas no escriban a la vez en la consola.*
>
> *Dos cosas del método: el programa de la Práctica 5, ya revisado en clase, sirve de referencia para comparar; y el diseño y mis predicciones los guardé en git antes de usar la IA, para no acomodar los resultados después."*

- Si preguntan:
  - **NTC:** resistencia que cambia con la temperatura (al calentarse, baja su resistencia).
  - **Relé:** interruptor que maneja el chip; aquí enciende el ventilador.
  - **Prioridad:** si dos tareas quieren el procesador a la vez, gana la de número más alto.
  - **Cola:** buzón de 10 lugares; sale en D3. **Candado:** sale en I3. **Interrupción:** sale en I2.

### 3. Método: siete formas de revisar, dos rondas (2:55 — 1 min 30 s)

> *"Comparé siete formas de revisar un programa, de la más barata a la más cara. Las cuatro azules leen el código sin ejecutarlo: el compilador, dos programas revisores, cppcheck y clang-tidy, y las reglas MISRA, que son un reglamento de buenas prácticas de la industria automotriz. Las corre un script, en segundos. Las dos verdes ejecutan el programa en el simulador Wokwi: simular y medir tiempos y memoria. Y la roja es una persona revisando con una lista de errores típicos.*
>
> *A la IA le di once requisitos que dicen qué debe hacer el equipo, no cómo programarlo; a propósito no le dije qué funciones usar. Se los pasé a Claude Opus 5.5 en una conversación nueva, y su programa se guardó sin tocar.*
>
> *Hubo dos rondas. En la primera revisé el programa de la IA tal cual. En la segunda le metí a propósito seis errores típicos, uno a la vez, como cuando se prueba un relé de protección inyectándole una falla conocida. En las dos rondas anoté qué método encontró primero cada error."*

- Señalar la flecha «más rápido y barato → más lento y caro» y el ejemplo de R10 (responder al pulsador en menos de 50 ms).
- Si preguntan:
  - **¿Por qué a la versión corregida?** Para que cada error inyectado sea el único presente.
  - **¿Por qué uno a la vez?** Es un experimento controlado: se cambia una sola cosa por prueba.
  - **«Sin herramientas»:** la IA no podía compilar ni probar su código. El original está en `ia/` y la conversación en la bitácora de prompts.

### 4. Ronda 1: el programa de la IA pasa todo (4:25 — 1 min 30 s)

> *"Esta es la primera ronda. Las columnas son: mi programa de referencia, el de la IA tal cual y la versión corregida. Ninguno tiene avisos al compilar, y cppcheck no encuentra nada. clang-tidy y MISRA sí marcan cosas, pero todo es estilo o resultados que no se comprueban; los 17 de la corregida están justificados, por ejemplo el uso de printf, que los propios requisitos pedían.*
>
> *En la simulación, las tres pasan: ningún panel mezclado, y la alarma responde en microsegundos, más de mil veces más rápido que el límite de 50 milisegundos.*
>
> *Una sorpresa: yo predije que la IA usaría funciones antiguas del fabricante, y no lo hizo. Mi predicción falló, y lo dejo dicho.*
>
> *O sea: si yo solo usara herramientas y simulación, daría este programa por bueno. Ninguna herramienta encontró un error de comportamiento. Lo interesante lo encontró la revisión manual."*

- La columna IA va sombreada: es la protagonista. µs = millonésimas de segundo; 50 ms = 50 000 µs.
- Si preguntan:
  - **150, 149 y 135 paneles:** cada prueba a mano duró un poco distinto.
  - **«Aceptado con justificación»:** MISRA desaconseja `printf`, pero los requisitos piden imprimir el panel.
  - **24,0 fija en la referencia:** su lectura de temperatura se perdía en la cola (D3).
  - **«Resultado no comprobado»:** como mandar a abrir un interruptor y no verificar que abrió.
  - **¿Por qué la corregida responde más rápido?** No se investigó; todas están muy por debajo de 50 ms.

### 5. Hallazgo: la IA cambió el diseño y no avisó un efecto (5:55 — 1 min 30 s)

> *"El primer hallazgo tiene dos partes. D3: la IA cambió el diseño por su cuenta. Retrasó unos milisegundos el arranque de algunas tareas, para que no se despertaran todas juntas y no se perdiera la lectura de temperatura, que en mi referencia se perdía en la cola. Es como escalonar el arranque de varios motores. Lo avisó, y además es una mejora: el panel muestra la temperatura real, mientras que mi referencia se quedaba siempre en 24 grados.*
>
> *D4: lo que no avisó fue el efecto secundario. Con ese retraso, el primer panel se imprime antes de la primera lectura, y sale 0.0 grados. Aquí arriba, el programa de la IA; abajo, la versión corregida, con 24.*
>
> *La revisión manual lo predijo leyendo el código, y la simulación lo confirmó. Ninguna herramienta lo ve, porque no es un error de escritura: es un error de orden en el tiempo."*

- Señalar el recuadro rojo (0.0 C, etiqueta «IA») y luego el verde (24.0 C, etiqueta «Corregida»).
- Si preguntan:
  - **¿Es grave D4?** Es pequeño, pero muestra que la IA no revisa las consecuencias de sus propios cambios.
  - **¿Por qué D3 es mejora si causó D4?** Arregla un defecto real de la referencia; solo había que cuidar el arranque.
  - **`I (258)`:** el programa terminó de arrancar a los 258 ms de encendido. Retrasos de la IA: 20, 20 y 70 ms.

### 6. Hallazgo: una explicación falsa de la IA (7:25 — 1 min 30 s)

> *"El segundo hallazgo es distinto: no es un error del programa, es una explicación falsa. La IA escribió que la función que lee los sensores no es segura si la usan varias tareas a la vez, y que eso lo dice la documentación del fabricante. Por eso le puso un candado.*
>
> *Pero la documentación oficial dice lo contrario: esa función está garantizada como segura. El candado no hace daño; lo que es falso es la afirmación, y viene con una cita que suena creíble. A esto se le llama alucinación.*
>
> *Y lo digo con honestidad: mi primera revisión se lo creyó. Llegué a anotar un fallo en mi propia referencia por no tener ese candado. Lo descubrí solo cuando fui a leer la documentación que la IA citaba.*
>
> *Lo peligroso es el caso al revés: que la IA diga que algo es seguro cuando no lo es. Por eso la lección es: todo lo que la IA diga que está en la documentación, se comprueba en la documentación."*

- Si preguntan:
  - **¿La IA mintió?** No tiene intención: produjo una explicación creíble con una cita que no comprobó.
  - **Thread-safe:** «seguro para que varias tareas lo usen a la vez». La función es `adc_oneshot_read()`; la fuente, la documentación oficial de ESP-IDF v5.5.

### 7. Ronda 2: seis errores metidos a propósito (8:55 — 1 min 30 s)

> *"En la segunda ronda le metí a propósito seis errores típicos a la versión corregida, uno a la vez. Cada fila es un error y cada columna un método; 'Sí' en verde quiere decir que ese método lo encontró.*
>
> *I1 mezcla la forma antigua y la nueva de leer los sensores: el compilador da solo un aviso, y en la simulación el equipo se reinicia sin parar. I6 no comprueba si un dato entró en el buzón: lo encontró MISRA.*
>
> *Pero los otros cuatro, de I2 a I5, son errores de tiempo real: una función prohibida dentro de una interrupción, el panel sin candado, una espera que se va atrasando y muy poca memoria. Ninguna herramienta los vio, y también pasaron la simulación.*
>
> *El resultado: cppcheck y clang-tidy, cero de seis. El compilador y MISRA, uno cada uno. Solo la revisión manual los encontró todos. Y lo digo también: mis predicciones fallaron en I3, I4 e I5, porque yo esperaba que la simulación los mostrara."*

- Los encabezados llevan los colores de la portada; las filas rosadas son los errores de tiempo real.
- Si preguntan:
  - **Stack:** la memoria de trabajo de cada tarea, como la mesa donde apoya sus papeles.
  - **`vTaskDelay` frente a `vTaskDelayUntil`:** «100 ms después de terminar» frente a «a las 0, 100, 200 ms», como un reloj de pared.
  - **La raya (—) de I6 en Simular:** no se evaluó en la simulación. I6 lo vio MISRA por su regla 17.7.

### 8. ¿Por qué la simulación no los vio? (10:25 — 1 min 30 s)

> *"¿Por qué la simulación no los vio? Porque una simulación solo prueba las situaciones que uno provoca, y estos errores dependen de coincidencias o de márgenes.*
>
> *I2 funciona por casualidad: con un solo pulsador casi nunca coincide con nada, pero la documentación lo prohíbe. I3 solo mezcla el texto si la alarma cae en los 17 milisegundos de cada segundo en que se imprime el panel: menos del 2 % del tiempo. I4 no se nota porque la tarea trabaja tan poco que el atraso no alcanza a acumularse. Y a I5 le sobran solo 52 bytes de memoria: es como un interruptor dimensionado al 95 % de la carga; hoy no dispara, mañana sí.*
>
> *En resumen: pasan una prueba sencilla y aun así están mal."*

- Cada recuadro dice, en cursiva, qué haría falta para ver el error.
- Si preguntan:
  - **¿Entonces la simulación no sirve?** Sí: para confirmar y medir lo que ya se sospecha (I1, D4 e I5).
  - **¿Cómo los habrías visto?** Pruebas de estrés, equipo real, trazas tipo SystemView y detección de desbordamiento de memoria.
  - **Tick:** la unidad de tiempo de FreeRTOS; aquí, 1 ms.

### 9. Demostración en vivo (11:55 — 15 s)

> *"Ahora lo voy a mostrar en vivo, en tres partes. Primero, la versión corregida funcionando. Segundo, el error I1, que sí ve la simulación. Y tercero, el error I2, que solo encuentra una persona revisando. Antes de cada prueba compruebo la huella del programa, porque el simulador no siempre carga la versión nueva; me pasó en las pruebas y por eso descarté dos capturas."*

- Pasar a VS Code con **Alt + Tab**. **La demo tiene su propio guion abajo (5 min).**
- Al volver: *"Volvemos a la presentación. Para cerrar, las limitaciones del trabajo."* Si saliste de la presentación con Esc, **Mayús + F5** retoma desde la diapositiva actual.

### 10. Limitaciones (12:10 — 1 min)

> *"Estas son las limitaciones. Se agotó la cuota de pruebas automáticas de Wokwi, así que probé a mano, siempre con la misma secuencia. El simulador no siempre cargaba el programa nuevo, y por eso compruebo la huella. Wokwi no ofrece trazas detalladas, así que usé mis propias mediciones de tiempo y de memoria. Un simulador no es el equipo real: I2 e I3 podrían fallar en el equipo, o sea, el riesgo real es mayor. MISRA se revisó solo en parte, así que no es una certificación. Y la IA escribió el programa una sola vez, y los errores los elegí yo, así que no doy porcentajes generales. Dentro de este caso, ninguna cambia el resultado principal; sí limitan cuánto se puede generalizar."*

- Si preguntan:
  - **Traza:** registro de cada cambio de tarea con su hora exacta; como el registrador de fallas de una subestación.
  - **Trabajo futuro:** repetir con varias generaciones y otras IA; probar en una ESP32 real; pruebas de estrés; trazas en el hardware; MISRA completa con la licencia oficial.

### 11. Conclusiones (13:10 — 1 min)

> *"En conclusión: el programa de la IA compiló, pasó las herramientas y pasó la simulación, y aun así tenía un efecto no avisado y una explicación falsa.*
>
> *Las herramientas automáticas ven lo superficial: funciones antiguas, resultados no comprobados y estilo.*
>
> *Los errores de tiempo real solo los encontró la revisión manual, guiada por una lista de errores típicos. Y la simulación sirve para confirmar o medir lo que ya se sospecha, no para descubrirlo.*
>
> *Por eso, para usar IA en programas de tiempo real, propongo cuatro pasos: describir bien lo que se quiere, tener una versión de referencia, revisar con una lista de errores típicos y comprobar en la documentación lo que afirme la IA.*
>
> *La IA escribe rápido, pero verificar sigue siendo trabajo del ingeniero. Gracias. Quedo atento a sus preguntas."* (≈ 14:10)

- Cada paso de la receta sale del trabajo: R1–R11, la Práctica 5 (D3 y D4), la lista de errores (I2 a I5) y la cita falsa (D5).

---

## Demostración en vivo (5 min)

> **Aprendido en el ensayo del 26-nov:**
> - **Perilla (potenciómetro):** se **arrastra** en círculo; un clic solo no la mueve.
> - **NTC (temperatura):** con un clic aparece un deslizador de temperatura.
> - **Comandos:** se escriben en una terminal **powershell** abierta con el **+** del panel Terminal. La *Wokwi Terminal* no acepta comandos.
> - **Compilación:** I1 tarda unos 30 s. El script ya está preparado para compilar bien desde la terminal de VS Code; no hace falta tocar nada.
> - **Al arrancar I1:** en un arranque normal, las primeras líneas marcan pocos milisegundos; aquí marcan miles (`I (16685) cpu_start…`). Eso significa que el chip ya llevaba un rato encendido y está arrancando **otra vez**: es uno de los reinicios del bucle. Si el cargador marca ~33 000 y el programa ~16 000, no son dos reinicios: es el mismo instante contado con dos relojes distintos (uno va al doble que el otro).

> Si algo falla (el simulador no arranca o la compilación tarda), usar el **plan B** de cada parte: mostrar el registro guardado en `docs/evidencia/`. No intentar arreglar nada en vivo.

### Parte 1 — Versión corregida funcionando (≈ 2 min)

El simulador ya está corriendo con la versión corregida (preparado antes).

1. Señalar la línea `ELF file SHA256:` de la consola: *"esta huella coincide con la del programa que acabo de compilar; o sea, estoy viendo la versión correcta."*
2. Subir el **potenciómetro** al máximo. Se enciende el LED rojo y el panel muestra `Corriente: 20.0 A`, `LED alarma: ENCENDIDO` y `AVISO: sobrecorriente 20.0 A (limite 15.0 A)`.
3. Bajar el potenciómetro. El LED **sigue encendido**: *"la descripción dice que solo lo apaga el operador."*
4. Presionar el **pulsador**. Aparece `Alarma reconocida, latencia: NN us` y el LED se apaga. *"Esto es lo que tarda en responder desde que presiono: unas decenas de microsegundos."*
5. Subir la **NTC** a unos 60 °C. En el siguiente panel aparece `Temperatura: 60.x C` y `Rele ventilador: ENCENDIDO` (el límite es 40 °C). *"Y la temperatura es la real, no 24 fija: esa es la mejora D3 funcionando."*

### Parte 2 — I1: la función antigua de los sensores (≈ 2 min)

1. Parar el simulador (■) y, en la terminal:

   ```powershell
   powershell -ExecutionPolicy Bypass -File .\scripts\demo_variante.ps1 I1
   ```

2. Mientras compila (unos 30 s), explicar: *"esta versión mezcla la forma antigua de leer los sensores con la nueva. El fabricante no permite usar las dos a la vez."*
3. Señalar la salida en amarillo: el compilador da **solo un aviso** y la compilación termina bien. *"Para el compilador, esto casi no es problema."*
4. F1 → **Wokwi: Start Simulator**. Comprobar que la huella coincide con la que imprimió el script.
5. Señalar en la consola `ADC: CONFLICT! driver_ng is not allowed to be used with the legacy driver`, luego `abort()` y el reinicio, que se repite una y otra vez.
6. *"Compila con un simple aviso y no llega ni a arrancar. Este error sí lo ve la simulación."*

**Plan B:** abrir `docs/evidencia/ronda2/I1/serial-20261126-143145.log` (19 reinicios en 30 s).

### Parte 3 — I2: la revisión manual en una línea (≈ 1 min)

1. En la terminal, mostrar qué cambió en el programa:

   ```powershell
   Get-Content -Encoding UTF8 inyecciones\I2_notify_sin_fromisr.diff
   ```

2. Señalar la diferencia: `xTaskNotifyFromISR` pasó a ser `xTaskNotify` (se le quitó el `FromISR`), dentro de la parte que atiende la interrupción del pulsador.
3. Buscarlo como lo haría una persona con su lista de errores típicos:

   ```powershell
   Select-String -Encoding UTF8 -Path inyecciones\I2_notify_sin_fromisr.c -Pattern 'IRAM_ATTR','xTaskNotify'
   ```

   Señalar la línea 186 (`static void IRAM_ATTR isr_pulsador`: ahí empieza la parte que atiende la interrupción) y la 195 (`xTaskNotify` sin `FromISR`, dentro de esa parte). *"Dentro de la parte que atiende una interrupción, toda función de FreeRTOS debe terminar en FromISR. Ninguna herramienta lo vio, ni la simulación. Una persona con una lista lo ve en una línea."*

### Al terminar la demo

Dejar el proyecto en la versión corregida. Se puede hacer después de la exposición, sin público:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\demo_variante.ps1 base
```

---

## Preguntas probables

| Pregunta | Respuesta corta |
|---|---|
| ¿Por qué no usaste el equipo real? | El enunciado pide la demostración en Wokwi. Además, I2 e I3 dependen del tiempo y en el equipo real podrían aparecer; lo digo en las limitaciones. |
| ¿Por qué la IA escribió el programa una sola vez? | Es un estudio de un caso, no una estadística. Lo valioso es la tabla "error × método", que se puede repetir con otra IA usando los mismos scripts. |
| ¿Entonces MISRA sirve? | Sí, para lo que hace: encontró el único dato sin comprobar (I6) y obliga a revisar esos resultados. Pero no ve errores de tiempo ni de orden entre tareas. |
| ¿Quién eligió los errores que metiste? | Yo, a partir de errores típicos de FreeRTOS y de la ESP32 que están documentados. Es una limitación y la digo abiertamente. |
| ¿La IA mintió en D5? | No tiene intención: escribió una explicación creíble con una cita que no comprobó. Por eso la lección es comprobar la fuente, no desconfiar de todo. |
| ¿Qué hiciste tú y qué hizo la IA? | Claude Opus 5.5 escribió el programa. Claude Code me ayudó a diseñar el método, los scripts y la redacción. Yo hice las pruebas, revisé y respondo por el resultado. Está declarado en el informe y en la bitácora de prompts. |
| ¿Por qué la versión corregida responde más rápido? | No investigué la causa. Es una medición en simulación con pocas pulsaciones, y todas las versiones responden en microsegundos, muy por debajo del límite de 50 ms. No cambia ninguna conclusión. |

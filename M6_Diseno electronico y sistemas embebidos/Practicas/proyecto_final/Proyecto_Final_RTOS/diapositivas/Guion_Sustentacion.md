# Guion de sustentación — Tema 6: ¿Cómo saber si el firmware escrito por una IA está bien?

Lunes 30 de noviembre de 2026. Exposición de 12 a 15 min (12 diapositivas: [Diapositivas_Verificacion_IA.pdf](Diapositivas_Verificacion_IA.pdf) o [Diapositivas_Verificacion_IA.pptx](Diapositivas_Verificacion_IA.pptx), que trae estas mismas notas debajo de cada diapositiva) y una demostración en vivo de 5 min en Wokwi.

Tiempo objetivo: unos **13 min** de exposición. Junto a cada diapositiva va el minuto en que conviene llegar a ella.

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

### Portada (0:00 — 20 s)

> *"Buenos días. Mi tema es cómo saber si un programa escrito por una inteligencia artificial está bien. Lo probé en un equipo de monitoreo hecho con una ESP32, y la pregunta es: ¿qué método de revisión encuentra cada error que comete la IA?"*

### 1. El problema y la pregunta (0:20 — 1 min)

- Hoy una IA ya puede escribir el programa de un equipo electrónico.
- Pero la IA **no prueba** lo que escribe: no lo compila, no lo ejecuta y no conoce el equipo. Escribe lo que le parece más probable.
- Por eso sus errores son traicioneros: el programa **funciona en una prueba sencilla y aun así está mal**.
- Leer la pregunta del recuadro: *"¿Qué método de revisión encuentra cada error del programa escrito por la IA?"*
- Cerrar con: *"Y la respuesta no es una opinión: está medida en el simulador Wokwi y todo el registro está guardado en el repositorio."*

### 2. El caso: nodo de monitoreo del tablero (1:20 — 1 min)

- Señalar el dibujo: es un equipo que vigila un tablero eléctrico (el de la Práctica 5).
  - Entradas: un **potenciómetro** que hace de corriente, un **sensor NTC** de temperatura y un **pulsador** para reconocer la alarma.
  - Salidas: un **LED de alarma** si la corriente pasa de 15 A, un **ventilador** si la temperatura pasa de 40 °C y un **panel de texto** en la consola cada segundo.
- Señalar la tabla: el programa tiene **cuatro tareas**. *"FreeRTOS reparte el procesador: primero la alarma, después la corriente cada 100 ms, luego la temperatura y el panel cada segundo."*
- Dos cosas importantes del método:
  - El programa de la Práctica 5, ya revisado en clase, sirve de **referencia** para comparar.
  - El diseño y mis predicciones se **guardaron antes** de usar la IA, para no acomodar los resultados después.

### 3. Método: siete formas de revisar, dos rondas (2:20 — 1,5 min)

- Recorrer la fila de cajas de izquierda a derecha, de la más barata a la más cara:
  - **1 a 4 leen el código sin ejecutarlo**: compilar, cppcheck, clang-tidy y las reglas MISRA. Las corre un script, solas.
  - **5 y 6 se hacen en Wokwi**: simular el equipo y medir tiempos y memoria.
  - **7 es una persona** revisando con una lista de errores típicos.
- Recuadro izquierdo: a la IA le di una descripción de **qué** debe hacer el equipo (requisitos R1 a R11), **no de cómo** programarlo. A propósito no le dije qué funciones usar, para ver qué elegía sola.
  - *"Se la pasé a Claude Opus 5.5 en una conversación nueva, y su programa se guardó sin tocar."*
- Recuadro derecho, las dos rondas:
  1. Revisar el programa de la IA tal cual.
  2. Meterle **a propósito seis errores típicos**, uno a la vez, a la versión corregida.
- En las dos rondas se anota **qué método encontró primero** cada error.

### 4. Ronda 1: el programa de la IA pasa todo (3:50 — 1,5 min)

- Explicar las columnas: **Referencia** (Práctica 5), **IA** (tal cual la escribió) y **Corregida** (la IA con los arreglos).
- Recorrer la tabla:
  - Ninguna versión tiene avisos al compilar, y cppcheck no encuentra nada.
  - clang-tidy y MISRA sí marcan cosas, pero **todo es estilo** y resultados que no se comprueban.
  - Las tres pasan la simulación: **cero paneles mezclados** y responden al pulsador en **microsegundos** (el límite era 50 ms, es decir, unas mil veces más).
- Primera sorpresa: yo predije que la IA usaría funciones antiguas del fabricante, y **no lo hizo**: usó las actuales. *"Mi predicción falló, y lo dejo dicho."*
- El asterisco en "Corregida": los 17 avisos MISRA que quedan están **aceptados con justificación**; por ejemplo, el uso de `printf`, que la propia descripción pedía.
- Transición: *"Ninguna herramienta encontró un error de comportamiento. Lo interesante lo encontró la revisión manual."*

### 5. Hallazgo: la IA cambió el diseño y no avisó un efecto (5:20 — 1,5 min)

- **D3:** la IA **cambió el diseño por su cuenta**. Retrasó unos milisegundos (20, 20 y 70 ms) el arranque de algunas tareas, para que no se perdiera la lectura de temperatura.
  - Lo avisó, y además es una **mejora**: el panel muestra la temperatura **real** (60,9 °C), mientras que la referencia se quedaba siempre en 24,0 °C.
- **D4:** lo que **no avisó** fue el efecto secundario. El primer panel se imprime **antes** de la primera lectura, así que dice **0.0 C**.
  - Señalar la figura: *"Arriba, el programa de la IA con 0.0 C; abajo, la versión corregida con 24.0 C."*
- Mensaje: *"La revisión manual lo predijo leyendo el código, y la simulación lo confirmó. Ninguna herramienta lo ve, porque no es un error de escritura: es un error de orden en el tiempo."*

### 6. Hallazgo: una explicación falsa de la IA (6:50 — 1,5 min)

- Leer el recuadro azul: la IA escribió que la función que lee los sensores **no es segura** si la usan varias tareas a la vez, y que **eso lo dice la documentación** del fabricante. Por eso le puso un **candado** (mutex).
- Leer el recuadro verde: la documentación oficial dice **lo contrario**: esa función está garantizada como segura para varias tareas.
- El candado no hace daño; el problema es que **la afirmación es falsa y viene con una cita** que suena creíble.
- Decirlo con honestidad: *"Mi primera revisión se lo creyó. Llegué a anotar un fallo en la referencia por no tener ese candado. Lo descubrí solo cuando fui a leer la documentación que la IA citaba."*
- Lección (recuadro rojo): *"Todo lo que la IA diga que está en la documentación, se comprueba en la documentación."*

### 7. Ronda 2: seis errores metidos a propósito (8:20 — 1,5 min)

- Explicar cómo se lee la tabla: **cada fila es un error** que metí a propósito y **cada columna un método**. "Sí" en verde = ese método lo encontró.
- Resultados, de arriba abajo:
  - **I1** (función antigua de los sensores): el compilador da solo un aviso, y en la simulación el equipo se reinicia sin parar.
  - **I6** (dato sin comprobar): lo encontró MISRA.
  - **I2 a I5** son errores de **tiempo real** (de orden y de tiempos): ninguna herramienta los vio y **también pasaron la simulación**.
- Cerrar: *"cppcheck y clang-tidy: cero de seis. Solo la revisión manual los encontró todos."*
- Honestidad: mis predicciones acertaron en I1 e I6 y **fallaron** en I3, I4 e I5: yo esperaba que la simulación los mostrara.

### 8. ¿Por qué la simulación no los vio? (9:50 — 1,5 min)

Un recuadro por error:

- **I2, falta `FromISR`:** desde una interrupción hay que usar la versión especial de la función, la que termina en `FromISR`. Aquí funciona **por casualidad**, porque el caso es sencillo; con más carga puede fallar.
- **I3, panel sin candado:** el texto solo se mezcla si la alarma cae justo mientras se imprime el panel, y eso es **menos del 2 %** del tiempo. En 60 paneles no se mezcló ninguno.
- **I4, espera que se atrasa:** la tarea trabaja tan poco antes de volver a esperar que, con esta carga, el atraso **no se nota**.
- **I5, poca memoria:** se midió: de 1024 bytes le sobran **52** (5 %). Funciona… al límite: *"un mensaje más y se desborda."*
- Leer la frase de abajo: ***"Pasan una prueba sencilla y aun así están mal."***

### 9. Demostración en vivo (11:20 — 15 s)

- Anunciar las tres partes (los tres recuadros) y pasar a VS Code. **La demo tiene su propio guion más abajo (5 min)**; al terminar se vuelve a la diapositiva 10.
- Mencionar la nota: *"Antes de cada prueba compruebo la huella del programa, porque el simulador no siempre carga la versión nueva. Me pasó, y por eso descarté dos capturas."*

### 10. Limitaciones (11:35 — 1 min)

- Se agotó la **cuota gratuita** de las pruebas automáticas de Wokwi, así que las pruebas se hicieron **a mano**: misma secuencia, pero tiempos no idénticos.
- El simulador **no siempre cargaba el programa nuevo**: por eso la huella antes de cada prueba.
- Wokwi no ofrece **trazas detalladas** de ejecución: usé mis propias mediciones de tiempo y de memoria.
- Un simulador **no es el equipo real**: I2 e I3 podrían fallar en el equipo físico.
- MISRA se revisó **solo en parte**: no es una certificación.
- La IA escribió el programa **una sola vez**, y los errores los elegí yo: por eso no doy porcentajes generales.

### 11. Conclusiones (12:35 — 1 min)

- Leer las cuatro viñetas, con énfasis en la tercera: ***"los errores de tiempo real solo los encontró la revisión manual, guiada por una lista de errores típicos."***
- La simulación no descubre esos errores: sirve para **confirmar o medir** lo que ya se sospecha.
- Cerrar con el recuadro rojo, que es la receta práctica:
  1. describir bien lo que se quiere;
  2. tener una versión de referencia;
  3. revisar con una lista de errores típicos;
  4. comprobar en la documentación lo que afirme la IA.
- *"Gracias. Quedo atento a sus preguntas."* (≈ 13:35)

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

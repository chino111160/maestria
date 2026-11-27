---
tipo: entidad
modulo: [M6]
tags: [freertos, esp32, wokwi, verificacion, ia, cppcheck, misra, proyecto-final]
fecha_creacion: 2026-11-07
fecha_actualizacion: 2026-11-27
fuentes: 4
estado: activo
---

# Proyecto final M6: FreeRTOS en ESP32 con demostración en Wokwi (Tema 6)

Proyecto final individual de M6 (tutor [[juan-diego-belesaca]]). Enunciado: `M6_Diseno electronico y sistemas embebidos/Practicas/proyecto_final/proyecto final sistemas embebidos.pdf` (versión 2, 4 págs.; es una impresión a PDF sin capa de texto, se leyó como imagen). Cada estudiante investiga uno de seis temas de FreeRTOS en ESP32 y lo demuestra en Wokwi. Se eligió el **Tema 6, verificación del firmware generado por IA**. Esqueleto en `M6_.../Practicas/proyecto_final/Proyecto_Final_RTOS/`.

## Lo que exige el enunciado

- **Método de clase:** el estudiante diseña, la IA genera el código, Wokwi lo ejecuta y el estudiante verifica y defiende. La nota premia la comprensión, el diseño y la evidencia medida, no el código.
- Requisitos: C con ESP-IDF v5.x y FreeRTOS (sin Arduino); partir del circuito `hardware/diagram.json` del repositorio del curso; código comentado; evidencia medida en Wokwi.
- Entregables: exposición de 12–15 min (≤ 12 diapositivas), demo en vivo de 5 min, informe IEEE de 4–6 págs. en tercera persona impersonal (con «Declaración de uso de IA» y mínimo 6 referencias, 3 primarias), ronda de preguntas de 5 min, y un ZIP con diapositivas, informe y bitácora de prompts más el enlace al repositorio.
- Rúbrica: dominio conceptual 20 %, diseño de la demostración 10 %, demostración y evidencia 10 %, uso crítico de la IA 10 %, comunicación y defensa 20 % (incluye una línea de código elegida al azar), informe 30 %.
- Nota VIII: se puede proponer un tema distinto relacionado con la tesis, debidamente justificado.

## Tema 6 y su variante

Preguntas guía: errores típicos de la IA en embebidos, análisis estático (cppcheck, clang-tidy), MISRA C, depuración con GDB en Wokwi y pruebas con Wokwi CLI. Variante (si hay más de seis estudiantes): trazas de ejecución con SystemView o Tracealyzer.

## Lo no obvio (verificado en la documentación de Wokwi el 2026-11-07)

- `wokwi.toml` para ESP-IDF usa `firmware = 'build/flasher_args.json'` y `elf` con el nombre del `project()` de CMake.
- El YAML de escenarios (API en alpha) tiene `wait-serial`, `delay`, `set-control`, `expect-pin`, `write-serial`; **no tiene `expect-text`** (eso es un flag de la CLI, `--expect-text`).
- **Plan gratuito de Wokwi CLI:** 50 min de simulación acumulados en 30 días y 5 min por sesión. Requiere un token (`WOKWI_CLI_TOKEN`) que crea el usuario.
- **GDB:** soportado para ESP32 por el puerto `gdbServerPort` (3333).
- **SystemView y Tracealyzer no aparecen** en la documentación consultada: la variante de trazas es el punto de mayor riesgo y hay que probarla antes de comprometerse.
- MISRA C es un estándar de pago: el cppcheck libre aporta el complemento pero no el texto de las reglas, así que habrá que acotar a un subconjunto.
- El repositorio del curso con `diagram.json` y el «nodo de monitoreo» no están en el vault; el esqueleto trae un marcador.

## Estado (2026-11-26): listo para entregar el lunes 30-nov

Todo está en `Proyecto_Final_RTOS/` y subido a GitHub (repositorio privado `chino111160/maestria`, push del 26-nov). **Falta que el usuario agregue al tutor como colaborador** para que pueda abrir el enlace.

Lo que se entrega:
- **ZIP:** `entrega/Efrain_Adolfo_Alvarado_Plasencia.zip`, con tres PDF:
  - las diapositivas (12);
  - el informe IEEE de 4 págs. (`informe/Informe_Proyecto_RTOS.tex`);
  - la bitácora de prompts de 4 págs. (`informe/Bitacora_Prompts.tex`), que incluye tal cual el prompt y los supuestos de la IA.
- **Guion:** `diapositivas/Guion_Sustentacion.md`, con la exposición (~13 min), la demo de 5 min con plan B y preguntas probables.
- **Script de demo:** `scripts/demo_variante.ps1 <base|I1..I6>` cambia de variante, compila e imprime la huella del ELF.

**Versión sencilla del informe y las diapositivas (2026-11-27).** El usuario pidió bajar el nivel técnico de ambos. Se reescribieron con los mismos datos, el mismo orden y los mismos nombres de archivo, y cada término se explica al usarlo. El informe sigue en formato IEEE, con 4 páginas, y añade una tabla de «términos usados». Las diapositivas siguen siendo 12, así que el guion vale igual. El ZIP se reconstruyó con estos PDF. La versión técnica está en `reciclaje/.../Proyecto_Final_RTOS/version_tecnica/` (registrada en el manifiesto).

**Guion sencillo y PowerPoint con notas (2026-11-27).** El guion se reescribió en el mismo lenguaje sencillo que las diapositivas, con un glosario corto al inicio. Conserva los tiempos, los comandos de la demo, el plan B y las preguntas probables. `diapositivas/generar_pptx.py` (python-pptx) crea `Diapositivas_Verificacion_IA.pptx`: las mismas 12 diapositivas, cada una con su parte del guion en las notas del orador. La última trae además las respuestas cortas a las preguntas probables. El `.pptx` queda solo local porque `*.pptx` está ignorado; se regenera con el script. Se comprobó abriéndolo y exportándolo con PowerPoint.

### Qué se hizo

- **Caso:** el nodo de monitoreo del tablero de la Práctica 5, Parte 2 ([[practica-5-nodo-monitoreo-freertos]]), con cuatro tareas, cola, mutex e ISR. Su firmware hace de **referencia**.
- **Especificación:** R1–R11, de comportamiento.
- **IA generadora:** Claude Opus 5.5, con un solo prompt (26-nov, ≈ 13:04).
- **Siete capas:** compilación, cppcheck, clang-tidy, MISRA C (subconjunto del complemento de cppcheck), simulación, medición y revisión manual.
- **Ronda 1 (código de la IA tal cual):** compiló sin advertencias, pasó lo automático y pasó la simulación.
  - **D3:** la IA desfasó el arranque de las tareas por su cuenta. Es mejor diseño: el panel muestra la temperatura real.
  - **D4:** efecto secundario no declarado: el primer panel dice 0.0 C. La revisión manual lo predijo y la simulación lo confirmó.
  - **D5:** la IA afirmó, citando la documentación de ESP-IDF, que el ADC *oneshot* no es *thread-safe*. Es falso: la documentación de v5.5 lo garantiza. La primera revisión manual se lo creyó, y solo se detectó al leer la fuente.
  - **Versión corregida:** v1c.
- **Ronda 2 (seis defectos inyectados en la v1c):**
  - cppcheck y clang-tidy detectaron 0 de 6.
  - El compilador vio solo I1 (ADC legado), con un simple aviso; en la simulación, I1 se reinicia en bucle.
  - MISRA vio solo I6 (retorno de `xQueueSend` ignorado).
  - **I2–I5 (concurrencia y tiempo real) pasaron también la simulación:** `xTaskNotify` en la ISR, panel sin mutex, `vTaskDelay` y stack de 1024 B (sobran 52 B). Solo los vio la revisión manual.
- **Conclusión:** las herramientas ven lo superficial; los defectos de tiempo real solo los encuentra una revisión guiada por una lista de errores típicos. La simulación sirve para confirmar o medir, no para descubrir.

### Lo no obvio aprendido en la ejecución

- **Wokwi para VS Code no siempre recarga el firmware** al reiniciar. Antes de cada captura hay que comprobar que la línea `ELF file SHA256:` coincide con el sha256 de `build/proyecto_final_rtos.elf`. Para arrancar, usar ■ y luego F1 → *Start Simulator*, no el botón de reinicio. Dos capturas se invalidaron por esto (están en `reciclaje/`).
- `Copy-Item` conserva la fecha del archivo original, así que ninja no recompila. Después de copiar una variante a `main/main.c` hay que tocar su `LastWriteTime`.
- Mezclar el driver legado del ADC con el nuevo provoca `ADC: CONFLICT! driver_ng is not allowed to be used with the legacy driver`, luego `abort()` y un reinicio en bucle.
- `adc_oneshot_read()` es *thread-safe* (docs de ESP-IDF v5.5, sección *Thread Safety*), pero no se puede llamar desde una ISR.
- La cuota gratuita de Wokwi CLI se agotó, así que la consola se capturó por RFC2217 (puerto 4000) con estímulos a mano.

### Guía de estudio personal (2026-11-26)

`Proyecto_Final_RTOS/guia_estudio/Guia_Estudio_Proyecto_Final_RTOS.docx` (con copia en PDF) es una guía de unas 38 páginas pensada para un principiante:

- teoría desde cero (ESP32, RTOS, colas, mutex, ISR, pila, ADC/NTC);
- las siete capas de verificación y los errores E1–E10;
- el paso a paso del proyecto;
- `main.c` explicado línea a línea;
- números clave y preparación de la defensa;
- anexos con un glosario y el mapa de archivos y comandos.

El enunciado `proyecto final pcd.pdf` (PCB con ESP32 en Altium) que está en la misma carpeta **no es un proyecto del usuario**: su único proyecto final de M6 es este.

Se regenera con `python figuras.py && python generar_guia.py`. El `.docx` y el `.pdf` no se versionan.

**Complemento: «Fundamentos y términos técnicos explicados» (2026-11-26).** El usuario pidió más explicación de los términos técnicos, porque desconocía la mayoría. Se creó `guia_estudio/Fundamentos_Explicados_Proyecto_RTOS.docx` (con PDF), un diccionario comentado de unas 74 páginas con 184 términos numerados. Cada término trae:

- una definición «en una frase»;
- una explicación más a fondo;
- una analogía con sistemas de potencia (LOTO para el mutex, maleta de inyección para la inyección de defectos);
- dónde aparece en el proyecto;
- la trampa típica.

Partes del documento:

1. La computadora por dentro.
2. El hardware del nodo.
3. El lenguaje C, lo justo para leer `main.c`.
4. Las herramientas.
5. El RTOS (la parte más larga).
6. La verificación, con la matriz de detección de la ronda 2.
7. La IA.
8. «El viaje de una pulsación», que encadena los términos.

Al final de cada parte hay una autoevaluación (36 preguntas, con respuestas en el anexo A), seguida de los anexos de siglas y del índice alfabético. Se regenera con `python figuras_fundamentos.py && python generar_fundamentos.py`. El contenido está en los módulos `fund_base.py`, `fund_p12.py`, `fund_p34.py`, `fund_p5.py` y `fund_p678.py`, y las referencias cruzadas `[[clave]]` se resuelven a números de término.

## Estado del esqueleto (histórico)

Creado el 2026-11-07, sin firmware ni decisiones de diseño a propósito (la rúbrica evalúa las decisiones propias registradas antes de usar la IA). Contiene README con el orden de trabajo, plantillas `docs/01..05` (diseño, especificación para la IA, verificación en capas con catálogo de defectos, bitácora de prompts, investigación), scripts de PowerShell (compilar con Docker, análisis estático, simulación), un escenario de prueba marcador y la plantilla del informe IEEE. **No se compiló ni se simuló nada.** Herramientas: `wokwi-cli` 0.29.1 (en `~/.wokwi/bin`, agregado al PATH del usuario) y la extensión de VS Code *Wokwi for VS Code* 4.1.0 se instalaron el 2026-11-07; faltan la licencia de la extensión y el token de la CLI (los crea el usuario en su cuenta de Wokwi) y siguen sin instalar cppcheck y clang-tidy; ESP-IDF se usaría por Docker. Decisión pendiente: caso de aplicación (nodo del curso, o controlador de semáforo ligado a SynchroCity, que habría que justificar y consultar con el tutor).

## Alternativa preparada: Tema 1, planificación de tiempo real (variante RTA) — no usada

Preparado también el 2026-11-07 en `M6_.../Practicas/proyecto_final/Proyecto_Final_RTOS_Tema1/`, por si se prefiere el Tema 1 (mejor encaje técnico con la tesis; el 6 encaja mejor con el perfil del usuario). Se elige **uno** de los dos. Mismo criterio: sin tareas ni firmware elegidos por nadie. Aporta una guía de teoría en lenguaje sencillo y la calculadora `scripts/rta.py` (cota de Liu y Layland, cota hiperbólica y tiempos de respuesta), verificada contra el ejemplo clásico (R = 1, 3, 10). Teoría en [[planificacion-tiempo-real-rta]]. Puntos finos del tema en ESP32: dos núcleos frente al modelo de un procesador, tick de 10 ms por defecto, turnos entre tareas de igual prioridad y la forma de consumir C. Las dos plantillas de informe compilan (se corrigió en ambas un comando de URL sin su paquete).

## Conexión con automatización + IA y con la tesis

Es el tema más cercano a la línea del usuario (llevar la automatización hacia la IA): validar código generado por IA antes de que toque un controlador. El flujo de verificación en capas es reutilizable para el código de [[../tesis/protocolo]] (scripts de SUMO/TraCI, pipeline de visión) y para cualquier controlador de semáforo que salga de aprendizaje por refuerzo. La conexión con SynchroCity es metodológica; el embebido de la tesis es una Jetson Orin Nano, no un ESP32.

## Ver también

[[sistemas-embebidos-soc-esp]], [[planificacion-tiempo-real-rta]], [[../modulos/m6-diseno-electronico-sistemas-embebidos]]

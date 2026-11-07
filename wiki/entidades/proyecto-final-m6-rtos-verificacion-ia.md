---
tipo: entidad
modulo: [M6]
tags: [freertos, esp32, wokwi, verificacion, ia, cppcheck, misra, proyecto-final]
fecha_creacion: 2026-11-07
fecha_actualizacion: 2026-11-07
fuentes: 1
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

## Estado del esqueleto

Creado el 2026-11-07, sin firmware ni decisiones de diseño a propósito (la rúbrica evalúa las decisiones propias registradas antes de usar la IA). Contiene README con el orden de trabajo, plantillas `docs/01..05` (diseño, especificación para la IA, verificación en capas con catálogo de defectos, bitácora de prompts, investigación), scripts de PowerShell (compilar con Docker, análisis estático, simulación), un escenario de prueba marcador y la plantilla del informe IEEE. **No se compiló ni se simuló nada.** Herramientas: `wokwi-cli` 0.29.1 (en `~/.wokwi/bin`, agregado al PATH del usuario) y la extensión de VS Code *Wokwi for VS Code* 4.1.0 se instalaron el 2026-11-07; faltan la licencia de la extensión y el token de la CLI (los crea el usuario en su cuenta de Wokwi) y siguen sin instalar cppcheck y clang-tidy; ESP-IDF se usaría por Docker. Decisión pendiente: caso de aplicación (nodo del curso, o controlador de semáforo ligado a SynchroCity, que habría que justificar y consultar con el tutor).

## Alternativa preparada: Tema 1, planificación de tiempo real (variante RTA)

Preparado también el 2026-11-07 en `M6_.../Practicas/proyecto_final/Proyecto_Final_RTOS_Tema1/`, por si se prefiere el Tema 1 (mejor encaje técnico con la tesis; el 6 encaja mejor con el perfil del usuario). Se elige **uno** de los dos. Mismo criterio: sin tareas ni firmware elegidos por nadie. Aporta una guía de teoría en lenguaje sencillo y la calculadora `scripts/rta.py` (cota de Liu y Layland, cota hiperbólica y tiempos de respuesta), verificada contra el ejemplo clásico (R = 1, 3, 10). Teoría en [[planificacion-tiempo-real-rta]]. Puntos finos del tema en ESP32: dos núcleos frente al modelo de un procesador, tick de 10 ms por defecto, turnos entre tareas de igual prioridad y la forma de consumir C. Las dos plantillas de informe compilan (se corrigió en ambas un comando de URL sin su paquete).

## Conexión con automatización + IA y con la tesis

Es el tema más cercano a la línea del usuario (llevar la automatización hacia la IA): validar código generado por IA antes de que toque un controlador. El flujo de verificación en capas es reutilizable para el código de [[../tesis/protocolo]] (scripts de SUMO/TraCI, pipeline de visión) y para cualquier controlador de semáforo que salga de aprendizaje por refuerzo. La conexión con SynchroCity es metodológica; el embebido de la tesis es una Jetson Orin Nano, no un ESP32.

## Ver también

[[sistemas-embebidos-soc-esp]], [[planificacion-tiempo-real-rta]], [[../modulos/m6-diseno-electronico-sistemas-embebidos]]

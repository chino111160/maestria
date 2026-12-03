---
tipo: concepto
modulo: [M6, M8]
tags: [rtos, freertos, tiempo-real, planificacion, rate-monotonic, esp32]
fecha_creacion: 2026-11-07
fecha_actualizacion: 2026-11-07
fuentes: 1
estado: activo
---

# Planificación de tiempo real: cota de Liu y Layland y tiempo de respuesta (RTA)

Idea central: en tiempo real duro la respuesta correcta también debe llegar **antes de un plazo**. Una tarea periódica se describe con C (cómputo en el peor caso), T (periodo) y D (plazo, por defecto T). Con prioridades fijas y **Rate Monotonic** (menor periodo, mayor prioridad), se puede saber de antemano si todas cumplen.

- **Utilización:** U = ΣCᵢ/Tᵢ. Si U > 1, ninguna política alcanza.
- **Cota de Liu y Layland (1973):** con RM, n tareas con D = T cumplen si U ≤ n(2^(1/n) − 1) (n = 3: 0,780; límite ln 2 ≈ 0,693). Es **suficiente, no necesaria**; supone un procesador, tareas independientes y sin costo del núcleo.
- **RTA:** R = C + B + Σⱼ⌈R/Tⱼ⌉Cⱼ sobre las tareas de mayor prioridad; se itera hasta que R se estabilice. Planificable si R ≤ D. Es exacta para ese modelo y menos pesimista que la cota.
- **Ejemplo comprobado** (C/T = 1/4, 2/6, 3/12): U = 0,833 supera la cota 0,780, pero R = 1, 3, 10 cumplen todos los plazos. La calculadora `Proyecto_Final_RTOS_Tema1/scripts/rta.py` lo reproduce.

## Trampas al llevarlo a un ESP32 con FreeRTOS

1. El ESP32 tiene dos núcleos y el análisis supone uno: hay que fijar las tareas a un núcleo o usar un chip de un solo núcleo.
2. El tick por defecto de ESP-IDF es de 100 Hz (10 ms): demasiado grueso para plazos cortos.
3. FreeRTOS reparte el tiempo en turnos entre tareas de igual prioridad: el análisis exige prioridades únicas.
4. Para «consumir» C no sirve esperar por reloj de pared: el tiempo en que la tarea fue interrumpida cuenta como cómputo propio y el C efectivo sale menor.

## Conexión con automatización, IA y tesis

Un controlador de semáforo es un conjunto de tareas periódicas con plazos duros (cambio de fase) más tareas lentas. El RTA permite afirmar que el cambio de fase no se retrasa por el resto. En SynchroCity la cadena cámara → detección → fusión → decisión tiene un presupuesto de tiempo análogo, aunque corre en una Jetson con Linux y no en un RTOS: la idea de calcular un peor caso y compararlo con un plazo se transfiere, el modelo exacto no. Relacionado con el OE2 de [[../tesis/protocolo]] (latencia en el borde).

## Fuentes (por verificar al citar)

Liu y Layland, *J. ACM* 20(1), 1973; Joseph y Pandya, *The Computer Journal*, 1986; Audsley et al., *Software Engineering Journal*, 1993; Buttazzo, *Hard Real-Time Computing Systems*; Barry, *Mastering the FreeRTOS Real Time Kernel*. Usado en [[../entidades/proyecto-final-m6-rtos-verificacion-ia]].

## Ver también

[[tankatwin-simulator-tiempo-real]]: la medición práctica (jitter, *overrun*, `SCHED_FIFO`, afinidad de CPU, espera absoluta) del mismo lazo en Python, C, Arduino, Linux RT y PLECS RT Box.

[[sistemas-embebidos-soc-esp]]

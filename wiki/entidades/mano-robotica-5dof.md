---
tipo: entidad
modulo: [M6, M7]
tags: [robotica, servo, pwm, embebidos, vision-por-computadora, kit]
fecha_creacion: 2026-12-03
fecha_actualizacion: 2026-12-03
fuentes: 1
estado: activo
---

# Mano robótica de 5 dedos (kit 5DOF de metal)

Es un kit comercial de mano robótica de aluminio con 5 dedos y **5 grados de libertad, un servo por dedo**. Se arma como mano derecha o izquierda. Es la primera fuente de **robótica** del vault.

**Fuentes** en `Automatizacion/laboratorio/mano/`:
- `5DOF Robot Five Fingers Metal Manipulator Arm install.pdf`: tutorial de ensamblaje en inglés, 39 págs., hecho en Word 2007. El texto parece traducido a máquina: al servo lo llama «steering gear».
- `81ethG9mOFL._AC_SL1500_.jpg` y `WhatsApp Image 2026-09-07….jpeg`: **fotos de producto** (contenido del kit y mano derecha armada), no del montaje propio.

No consta si el kit ya está armado.

## Cómo funciona
- **Actuadores.** Un **micro servo de 9 g** por dedo; la foto del kit dice «Guo Hua Micro Servo 9g A0090». El kit trae 12 servos y dos interruptores con conector JST rojo, es decir, material para las dos manos.
- **Transmisión.** El brazo en cruz del servo empuja o tira de una **brida plástica** que actúa como tendón hasta el dedo, articulado con columnas de cobre. El pulgar tiene piezas propias; los otros cuatro dedos son iguales.
- **Calibración, lo delicado del montaje:**
  1. **Centrar cada servo antes de montarlo** (con un probador de servos o un controlador).
  2. Montar el brazo lo más paralelo posible al servo.
  3. Con el servo en su posición extrema, ajustar el largo de la brida hasta que el dedo quede recto o apenas levantado.
  4. Apretar los tornillos y cortar la brida dejando margen.
- **Advertencia térmica del fabricante.** No dejar los servos mucho tiempo en las posiciones extremas, con el dedo totalmente recto o totalmente cerrado: quedan forzados contra el tope y se calientan. Si pasa, hay que devolverlos al centro, dejarlos enfriar y reajustar la brida.
- **Ampliación.** Detrás de la palma hay cuatro agujeros M2.5 para un servo de muñeca, que el manual menciona sin detallar.

## Lo que el manual no trae
No da tensión de alimentación, especificaciones del servo, cableado, controlador ni programa. Para moverla hay que generar las señales de servo. Lo siguiente son **datos generales de micro servos, no del manual**:
- PWM de 50 Hz con pulso de unos 1–2 ms;
- alimentación típica de 4.8–6 V, **separada** de la del microcontrolador;
- consumo alto cuando el servo está bloqueado contra el tope.

Se puede usar un ESP32 o Arduino con salidas PWM, o un driver PCA9685 por I²C.

## Conexión con automatización + IA
- **M6 (embebidos).** Controlar 5 servos desde un ESP32 con tareas de FreeRTOS es el mismo terreno de [[practica-5-nodo-monitoreo-freertos]] y [[sistemas-embebidos-soc-esp]]. El consumo con los servos bloqueados es un buen caso para la parte de integridad de potencia ([[ejercicio-integridad-potencia-power-analyzer]]).
- **Visión por computadora (eje de la tesis).** La aplicación más natural es que la mano **imite los gestos de una mano humana**: una cámara y un detector de puntos de la mano (por ejemplo MediaPipe Hands) dan el ángulo de cada dedo, que se envía a los servos. Es la misma cadena percepción → decisión → actuación de SynchroCity, a escala de escritorio.
- **M7 (modelado).** Cada dedo es un servo con carga no lineal, porque la brida se dobla. Se puede identificar su respuesta al escalón como en [[identificacion-grafica]].

## Pendiente
Confirmar si el kit está armado, qué controlador se usará y con qué fuente se alimentará.

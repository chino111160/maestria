---
tipo: estudio
modulo: [M6]
tags: [repaso, spice, altium, filtros, opamp, practica-real]
fecha_creacion: 2026-10-27
fecha_actualizacion: 2026-10-27
fuentes: 2
estado: activo
---

# Guía de repaso de la Práctica 4 (simulación SPICE en Altium)

Repaso guiado por capítulos, hecho el 26-oct-2026 con el usuario, que es nuevo en estos temas: explicaciones con analogías, una pregunta de comprobación por capítulo. Los datos son los de la versión final (componentes genéricos); el detalle técnico está en [[practica-4-simulacion-spice-altium]].

## Capítulos

1. **Para qué simular.** Ver si el circuito funciona antes de gastar; cambiar un valor es gratis. Método: dibujar → simular → mirar gráficas → **comparar con la teoría** (sin ese paso la simulación no prueba nada). *Integridad de señal*: que la señal llegue como salió; se pierde en **altura** (amplitud), **forma** (rectificador) o **tiempo** (retardo, tiempo de subida).
2. **Voltaje, corriente y tierra.** Agua en tuberías: voltaje = presión, corriente = caudal, resistencia = estrechamiento. V = I·R (5 V sobre 1 kΩ → 5 mA). GND es el cero común; sin él el simulador no sabe respecto a qué medir.
3. **Senoide y frecuencia.** `SIN(offset amplitud frecuencia retardo amortiguamiento fase)`; T = 1/f. En SPICE **`M` = mili y `Meg` = mega** (`1M` daría 0,001 Hz).
4. **Capacitor y filtros.** Bloquea lo que casi no cambia y deja pasar lo rápido. RC pasa bajos (corte 1,59 MHz) y CR pasa altos (15,9 kHz); fc = 1/(2πRC); en fc la señal sale al 70,7 % (−3 dB). A 1 MHz el RC deja pasar el **85 %** (no «casi nada»: ese ejemplo se corrigió durante el repaso). Pasa banda = CR + RC.
5. **Diodo, rectificador, inversor.** El diodo es una válvula de un sentido y «gasta» ~0,7 V (10 V → 9,29 V). El inversor digital genérico trabaja con 0/1 V: la salida baja a 0 cuando Vrec supera ~0,94 V y vuelve a 1 V por debajo de ~0,08 V.
6. **Opamp y sumador.** Ganancia en lazo abierto 1 Meg (`GAIN`, **no** es un ancho de banda); con realimentación negativa aparece la *tierra virtual*. Sumador inversor: Vout = −(R8/R7·V5 + R8/R9·V6); con resistencias iguales, −(V5+V6). Seguidores: ganancia 1, aíslan la carga. R8 = 50/100/200 kΩ → ganancia 0,5/1/2.
7. **Los seis análisis** (ver tabla).
8. **Leer resultados y qué entregar.** Siempre teoría contra simulación. Entrega: dos hojas (`Sheet1`, `Sumador`), los seis análisis en `.sdf`, informe IEEE y ZIP con el nombre del alumno.

| Pregunta | Análisis | Analogía (música) |
|---|---|---|
| ¿Qué voltaje hay en reposo? | Punto de operación | Foto con la caja «dormida» |
| ¿Cómo cambia en el tiempo? | Transitorio | Video |
| ¿Qué frecuencias contiene? | FFT | Separar un acorde en sus notas |
| ¿Cuánto pasa a cada frecuencia? | AC / Bode | Tocar todas las notas del piano y anotar el volumen |
| ¿Qué pasa si cambio un valor? | Barrido | Girar una perilla y repetir |
| ¿Y si las piezas no son exactas? | Monte Carlo | Fabricar 100 cajas imperfectas y probarlas |

Decibelios (volumen de salida respecto a la entrada): 1 → 0 dB; 0,707 → −3 dB; 0,5 → −6 dB; 0,1 → −20 dB; 2 → +6 dB; 10 → +20 dB.

## Dónde se atoró el usuario
En el capítulo 7 dijo que no le había quedado claro: se rehízo con la analogía musical. Quedan por repasar con un ejemplo sobre una gráfica real de la práctica: **decibelios**, **FFT** (por qué los picos salen < 1 V: ventana de 128 puntos) y **Monte Carlo** (qué indica un «abanico» ancho). Están marcados en [repaso.md](repaso.md).

## Conexión con automatización + IA
El Bode es la herramienta de estabilidad de M7; el Monte Carlo responde «¿seguirá funcionando con piezas reales?»; la FFT es el diagnóstico de ruido y vibraciones; el sumador inversor es el bloque base de un PID analógico.

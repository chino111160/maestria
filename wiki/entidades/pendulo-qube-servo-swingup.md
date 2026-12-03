---
tipo: entidad
modulo: [M6, M7]
tags: [pendulo-invertido, furuta, quanser, qube-servo, quarc, simulink, realimentacion-de-estados, lqr, swing-up, control-hibrido, tiempo-real]
fecha_creacion: 2026-12-03
fecha_actualizacion: 2026-12-03
fuentes: 3
estado: activo
---

# Péndulo rotatorio Quanser QUBE-Servo: levantamiento y balanceo

Es un modelo de Simulink con QUARC para el **péndulo rotatorio de Quanser** (péndulo de Furuta): un brazo movido por un motor DC lleva en la punta un péndulo libre. Hay que **levantarlo** desde abajo y **mantenerlo arriba**. El material es una **plantilla para el estudiante** y una captura del modelo terminado. No consta de qué curso o taller es.

**Fuentes** en `Automatizacion/laboratorio/Pendulo/`:

| Archivo | Fecha | Contenido |
|---|---|---|
| `q_qube2_moswingup_student.slx.r2024b` | 18-jun-2026 | Plantilla (autor «Estudiante», MATLAB R2024b) |
| `q_qube2_moswingup_student.slx` | 27-ago-2026 | La misma plantilla guardada en R2026a, sin cambios de bloques |
| `Q_qube2_swingup.png` | 18-jun-2026 | Captura del **modelo terminado**, con el levantamiento por energía |

Los `.slx` son ZIP con XML. Se leyeron los bloques, las conexiones y la configuración sin abrir MATLAB.

## El equipo y la ejecución
- **Es un QUBE-Servo 3, no un QUBE-2.** El archivo se llama `q_qube2_…`, pero el bloque HIL Initialize usa la tarjeta **`qube_servo3_usb`**. Conviene saberlo si se sigue una guía del QUBE-Servo 2.
- Corre con **QUARC** (`quarc_win64.tlc`), a paso fijo de **2 ms (500 Hz)**, sin tiempo de parada.
- Salida analógica limitada a **±15 V** y compensación de zona muerta de 0.3.
- Encoders de 512 líneas en cuadratura: **2048 cuentas por vuelta**.

## Lo que trae la plantilla
1. **Ángulos.**
   - Brazo: θ = −2π/2048 · cuentas. El signo negativo ajusta el sentido de giro.
   - Péndulo: α = mod(2π/2048 · cuentas, 2π) − π. Si el péndulo cuelga al arrancar, el encoder lee 0 abajo y **α = 0 queda arriba**, que es el equilibrio que se quiere estabilizar.
2. **Velocidades.** Se obtienen con una **derivada filtrada 50s/(s+50)**, un filtro de primer orden de 50 rad/s (≈ 8 Hz). El estado queda **x = [θ, α, θ̇, α̇]**. Derivar sin filtrar amplificaría el ruido de cuantización del encoder.
3. **Balanceo.** Es una realimentación de estados: u = −K·(x_ref − x), con x_ref = [θ_ref, 0, 0, 0] (θ_ref en grados, convertido a radianes). Ver [[control-por-realimentacion-de-estados]].
4. **Conmutación.** Un selector activa el balanceo **solo si |α| ≤ 10°**. Fuera de esa zona la salida es una **constante 0**: es el hueco donde el estudiante pone el levantamiento.
5. **Falta la ganancia.** **`K` no está definida** en el modelo. Viene de un script de MATLAB (LQR o ubicación de polos sobre el modelo linealizado) que no está en la carpeta.

## El modelo terminado (captura)
- Un subsistema **«Balanceo Control»**, que pese al nombre es el **levantamiento por energía**. Recibe α filtrado y el estado, y entrega la **energía del péndulo E (mJ)**, que se muestra en un scope, y el voltaje u (V). La ley típica empuja el brazo en el sentido que aumenta la energía hasta igualar la del péndulo arriba, con u ∝ (E_ref − E) · signo(α̇ cos α).
- Umbral de cambio de **0.34907 rad = 20°**, frente a 10° en la plantilla.
- Referencia del brazo de **45°**: el balanceo sostiene el péndulo con el brazo girado.
- Un **saturador** antes de la salida analógica y una tercera señal, `alpha_f_rad`, el ángulo filtrado.

## Lo que enseña
- **Control híbrido.** Une un controlador **no lineal por energía** (lejos del equilibrio), uno **lineal** (cerca) y una **regla de cambio**. Con un umbral muy amplio, el lineal recibe estados donde la linealización ya no vale; con uno muy estrecho, nunca logra «atrapar» el péndulo. Por eso la solución usa 20° y no 10°.
- **Linealizar alrededor de un equilibrio inestable** es el caso clásico de M7. El cart-pole de [[observadores-de-estado]] es el mismo problema con carro en vez de brazo.
- **Medición:** convertir las cuentas del encoder, cambiar dónde queda el cero del ángulo y estimar la velocidad con un derivador filtrado, en lugar de un observador o un [[filtro-de-kalman]].

## Conexión con automatización + IA
- **M7.** Es el ejemplo físico de [[control-por-realimentacion-de-estados]] y [[observadores-de-estado]]. Un ejercicio natural es sustituir el derivador por un observador de Luenberger o un Kalman, y comparar el ruido de θ̇ y α̇.
- **M6 / tiempo real.** Un lazo de 2 ms con QUARC es otro ejemplo de período fijo y determinismo para comparar con [[tankatwin-simulator-tiempo-real]].
- **IA.** El levantamiento del péndulo es una **prueba estándar de aprendizaje por refuerzo**. Se puede comparar la ley de energía con una política aprendida (por ejemplo, entrenada en simulación y probada en el QUBE), con el LQR como base de referencia para el balanceo. Es un caso pequeño, con hardware real, de la línea «control clásico frente a política aprendida» que también toca el control semafórico adaptativo de la tesis ([[estado-del-arte]]).

## Pendiente
- Conseguir el script que calcula `K` (¿LQR? ¿con qué Q y R?) y los parámetros del modelo del QUBE-Servo 3.
- Saber de qué curso o taller es la plantilla.
- Completar la plantilla en Simulink a partir de la captura, si se va a usar el equipo.

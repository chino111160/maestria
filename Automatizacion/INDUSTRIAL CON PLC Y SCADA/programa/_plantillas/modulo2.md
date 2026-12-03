# Módulo 2. Procesos y control industrial

> **Fuente:** unidades 3 y 4 del folleto (págs. 5–6). Los ejemplos usan `plc.py`; la salida es la real.

**Objetivo del módulo:** leer un circuito de mando y un P&ID, y entender el control automático de procesos lo bastante bien para elegir entre ON/OFF y PID, identificar un proceso con una prueba al escalón y sintonizar un lazo con criterio.

**Sesiones:** 3 y 4 (lun 14-dic y mié 16-dic).

| Sesión | Unidad del folleto | Entregable de estudio propio |
|---|---|---|
| 3 | U3 Fundamentos eléctricos, procesos y P&ID | Diagrama de mando de un arranque directo y un estrella-triángulo; lectura de un P&ID |
| 4 | U4 Control de procesos y PID | Modelo FOPDT identificado y dos sintonías comparadas |

---

## 1. Fundamentos eléctricos, procesos industriales y planos P&ID (U3)

### 1.1 Teoría

**Fundamentos eléctricos aplicados a la automatización.** En un tablero conviven tres circuitos que no deben mezclarse:
- **Potencia.** 220/440 V AC trifásica en Ecuador (60 Hz): motores, resistencias.
- **Mando.** 24 V DC, a veces 120/220 V AC: bobinas de contactores, pulsadores, entradas y salidas del PLC.
- **Señal.** 4–20 mA y 0–10 V, con cable apantallado y separado de la potencia.

**Elementos de mando, protección y potencia.**

| Elemento | Función | Notas |
|---|---|---|
| Interruptor termomagnético / guardamotor | protege contra cortocircuito y sobrecarga | el guardamotor integra el térmico ajustable |
| Contactor | conecta la potencia con una bobina de mando | categoría AC-3 para motores |
| Relé térmico | sobrecarga del motor (se ajusta a In) | su contacto NC entra al PLC como falla |
| Relé de interfaz | separa la salida del PLC de la carga | protege la salida y aísla |
| Variador (VDF) | arranque suave y velocidad variable | se manda por bornes, 4–20 mA o red |
| Relé de seguridad | paros de emergencia, puertas | **categoría de seguridad**: no se confía solo al PLC estándar |

**Relés, contactores y motores.** La corriente nominal de un motor trifásico es $I_n = \frac{P}{\sqrt3\,V\,\eta\cos\varphi}$. En arranque directo el pico es de 6 a 8 veces $I_n$. El estrella-triángulo lo reduce a 1/3 y el variador lo elimina.

**Interpretación de circuitos de control.** Hay tres patrones básicos:
- **Marcha/paro con enclavamiento (autorretención).** Un contacto del propio contactor, en paralelo con marcha, lo mantiene. El paro es **NC** y en serie.
- **Enclavamiento eléctrico.** Un contacto NC de KM2 en la bobina de KM3 y viceversa impide que ambos cierren (estrella y triángulo, o giro izquierda/derecha).
- **Temporizado.** El cambio de estrella a triángulo tras unos segundos, con un pequeño tiempo muerto entre ambos.

**Simbología y diagramas P&ID (ISA-5.1).** Un P&ID muestra equipos, tuberías, instrumentos y lazos. Cada instrumento lleva un **tag** formado por letras y un número de lazo:
- **Primera letra:** la variable. F caudal, L nivel, P presión, T temperatura.
- **Letras siguientes:** la función. T transmisor, I indicador, C controlador, V válvula, S interruptor, A alarma, H/L alto/bajo.
- Ejemplos: `LIC-101` es controlador indicador de nivel del lazo 101; `FCV-111`, válvula de control de caudal; `LAHH-104`, alarma de nivel muy alto.
- **Burbujas:** un círculo simple es un instrumento de campo. Si tiene una línea, está en panel. Un círculo dentro de un cuadrado es una función de DCS/PLC.
- **Líneas:** continua para el proceso, discontinua para la señal eléctrica, con cruces para la neumática.

**Lectura de un lazo:** «LT-101 mide el nivel y lo envía a LIC-101 (en el PLC), que manda FV-111 (válvula de salida); LAH-101 y LAL-101 son sus alarmas».

### 1.2 Ejemplo ejecutado: mando eléctrico y tags ISA

{{run:modulo2/u03_mando.py}}

**Cómo leer la salida**
- El mismo motor de 5.5 kW toma la mitad de corriente a 440 V que a 220 V. El térmico se ajusta a la corriente de placa, no a la del arranque.
- Con **RS** (prioridad al paro), si alguien pulsa marcha y paro a la vez, el motor se detiene. Con SR seguiría en marcha. En seguridad siempre gana el paro.
- En el estrella-triángulo la columna KM2/KM3 nunca muestra «1 1». En el tablero ese enclavamiento se hace **también** con contactos físicos, no solo en el programa.
- Con el decodificador se lee un P&ID sin leyenda: la primera letra dice *qué* se mide, el resto *qué hace* el instrumento.

---

## 2. Control de procesos y aplicaciones PID (U4)

### 2.1 Teoría

**Fundamentos.** Hay que nombrar las variables sin ambigüedad:
- **PV** (variable de proceso): lo que se mide, por ejemplo el nivel.
- **SP** (setpoint): lo que se quiere.
- **MV / CV** (variable manipulada / salida del controlador): lo que se mueve, por ejemplo la velocidad de la bomba.
- **Perturbación:** lo que mueve la PV sin que el controlador lo decida, como el consumo aguas abajo.

**Lazo abierto vs lazo cerrado.** En lazo abierto la salida se fija sin mirar la PV (un temporizador de riego). En lazo cerrado se mide la PV y se corrige: compensa perturbaciones y errores de modelo, pero puede oscilar si se sintoniza mal.

**Control ON/OFF.** La salida está en 0 o en 100 %. Necesita **histéresis**: sin ella la bomba arrancaría y pararía cientos de veces por hora. Más histéresis significa menos arranques y más desvío. Es adecuado cuando el proceso tolera un rango (un tanque pulmón, un termostato).

**El controlador PID (forma estándar ISA):**
$$u(t) = K_p\left[e(t) + \frac{1}{T_i}\int_0^t e\,d\tau + T_d\frac{de}{dt}\right],\quad e = SP - PV$$

- **P.** Reacciona al error actual. Por sí sola deja un **error estacionario** en procesos autorregulados.
- **I.** Acumula el error hasta anularlo. Si es demasiado fuerte, oscila. Con la salida saturada sufre **windup**, que se evita con antiwindup.
- **D.** Anticipa con la pendiente. Se calcula **sobre la PV** (no sobre el error) para no dar un golpe cuando cambia el SP, y se filtra porque amplifica el ruido. Casi nunca se usa en caudal y presión, que son rápidos y ruidosos; sí en temperatura.
- **Acción.** **Inversa** si la salida debe subir cuando la PV baja (calentar, llenar). **Directa** si debe subir cuando la PV sube (enfriar, vaciar).

**Comportamiento de un proceso.** La mayoría se describe bien con un modelo de **primer orden con tiempo muerto (FOPDT)**: $G(s) = \frac{K e^{-\theta s}}{\tau s + 1}$.
- **K** es la ganancia: cuánto cambia la PV por cada % de salida.
- **τ** es la constante de tiempo: qué tan lento es el proceso.
- **θ** es el tiempo muerto: cuánto tarda en empezar a responder.
- La relación **θ/τ** mide la dificultad: si es mayor que 0.5, el PID sufre.
- Un tanque con salida libre es autorregulado. Si la salida la fija una bomba, el tanque es **integrador**.

**Introducción a la sintonización.**
1. Prueba al escalón en manual: cambiar la salida un 10–20 % y registrar la PV.
2. Identificar K, τ y θ (método de dos puntos de Smith: $\tau = 1.5(t_{63} - t_{28})$, $\theta = t_{63} - \tau$).
3. Aplicar reglas:
   - **Ziegler–Nichols** de lazo abierto: agresiva, con sobreimpulso de 10–25 %.
   - **Lambda / IMC** para PI: $K_p = \frac{\tau}{K(\lambda + \theta)}$, $T_i = \tau$. Se elige λ, la velocidad deseada del lazo: λ = τ es suave, λ ≈ 3θ es más rápido. No da sobreimpulso y es la más usada en procesos continuos.
4. Ajustar en planta mirando la respuesta a cambios de SP **y** a perturbaciones.

**Aplicaciones típicas.**

| Lazo | Velocidad | Controlador típico |
|---|---|---|
| Caudal | rápido (s), ruidoso | PI, Kp bajo, Ti corto, sin D |
| Presión de líquido | rápido | PI |
| Nivel | lento, a menudo integrador | P o PI suave (se permite que el nivel «flote» para amortiguar) |
| Temperatura | lento, con tiempo muerto | PID |

### 2.2 Ejemplo ejecutado: ON/OFF vs PI en el tanque

{{run:modulo2/u04_onoff_pid.py}}

{{fig:figs/u04_onoff_pid.png}}

**Cómo leer la salida**
- **ON/OFF.** Con histéresis de 5 cm la bomba arranca 155 veces por hora, cosa que ningún contactor ni motor soporta. Con 50 cm arranca 17 veces, pero el nivel se pasea ±25 cm.
- **PI con variador.** Mantiene el nivel a ±6 cm sin arranques. Cuando la demanda sube, la velocidad pasa sola de 47 % a 65 %: eso es la acción integral.
- **Decisión de ingeniería.** Si el nivel puede variar, el ON/OFF con histéresis amplia es suficiente y barato. Si debe ser constante, o la bomba sufre con los arranques, se usa variador + PI.

### 2.3 Ejemplo ejecutado: identificar y sintonizar un lazo de temperatura

{{run:modulo2/u04b_sintonia.py}}

{{fig:figs/u04b_sintonia.png}}

**Cómo leer la salida**
- La prueba al escalón recupera el modelo casi exacto: θ sale 24 s en vez de 25, porque el método de dos puntos es una aproximación.
- **ZN** es el más rápido, con el menor IAE y el menor desvío ante la perturbación, a costa de 12 % de sobreimpulso y de una salida muy movida (Kp = 7.5).
- **Lambda** no tiene sobreimpulso. Con λ = τ es lento (481 s); con λ = 3θ queda en un punto intermedio. En una planta real se suele empezar con Lambda y acelerar si hace falta.

---

## Conexión con la maestría
- **M7 (Modelado e identificación).** La prueba al escalón y el FOPDT son la versión de planta de la identificación de M7, y el PID es el caso más simple de lo visto en realimentación de estados. Ver [[control-por-realimentacion-de-estados]] y [[proyecto-identificacion-valvula-control]].
- **M2.** El ruido de medición que obliga a filtrar la derivada es un proceso estocástico. Si se quiere filtrar mejor, el siguiente paso es el filtro de Kalman del proyecto de M7.
- **Tesis.** Un controlador semafórico adaptativo también es un lazo cerrado: la PV es la cola, la MV el tiempo de verde. Los conceptos de tiempo muerto y saturación (el verde no puede pasar del ciclo) son los mismos.

## Ejercicios propuestos
1. En `u04_onoff_pid.py` prueba un control **P puro** (Ti muy grande) y mide el error estacionario después del cambio de demanda.
2. En `u04b_sintonia.py` duplica θ (θ/τ = 0.4) y repite: ¿qué regla se degrada más?
3. Dibuja el diagrama de mando (bornes, contactos, bobinas) del estrella-triángulo con su enclavamiento físico.
4. Toma un P&ID real (de tu trabajo o un ejemplo público) y lista sus lazos con el formato «mide – controla – actúa».

## Lista de comprobación
- [ ] Calculo la In de un motor y elijo el ajuste del térmico.
- [ ] Explico por qué el paro es NC y por qué el reset tiene prioridad.
- [ ] Leo cualquier tag ISA-5.1 y sigo un lazo en un P&ID.
- [ ] Sé qué hace cada acción del PID, qué es el windup y por qué la D va sobre la PV.
- [ ] Identifico K, τ y θ con una prueba al escalón y sintonizo con Lambda.

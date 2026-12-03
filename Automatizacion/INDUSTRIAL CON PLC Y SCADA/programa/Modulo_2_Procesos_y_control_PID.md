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

<details><summary><b>Código</b> (<code>modulo2/u03_mando.py</code>)</summary>

```python
"""U3 — Mando, protección y potencia; lectura de tags ISA en un P&ID."""
import math
from plc import RS, SR, TON

print("1) Corriente nominal de un motor trifásico y ajuste del relé térmico")
print("   I = P / (sqrt(3)·V·eta·cos phi)")
for p_kw, v, eta, fp in [(5.5, 220, 0.88, 0.85), (5.5, 440, 0.88, 0.85), (22, 440, 0.92, 0.87)]:
    i = p_kw * 1000 / (math.sqrt(3) * v * eta * fp)
    print(f"   {p_kw:5.1f} kW a {v} V -> In = {i:5.1f} A; térmico ajustado a {i:5.1f} A "
          f"(arranque directo: pico ~{6 * i:5.0f} A)")

print("\n2) Marcha/paro con enclavamiento. ¿Qué pasa si se pulsan marcha y paro a la vez?")
secuencia = [("reposo", 0, 0), ("marcha", 1, 0), ("suelta", 0, 0),
             ("ambos", 1, 1), ("suelta", 0, 0), ("paro", 0, 1)]
q_rs = q_sr = False
print(f"   {'evento':8} {'RS (prior. paro)':>16} {'SR (prior. marcha)':>18}")
for ev, marcha, paro in secuencia:
    q_rs, q_sr = RS(marcha, paro, q_rs), SR(marcha, paro, q_sr)
    print(f"   {ev:8} {('ON' if q_rs else 'off'):>16} {('ON' if q_sr else 'off'):>18}")
print("   -> En marcha/paro se usa prioridad al PARO (RS). Y el pulsador de paro es NC:")
print("      si se corta el cable, el PLC lee 0 = paro (falla segura).")

print("\n3) Arranque estrella-triángulo: KM1 línea, KM2 estrella, KM3 triángulo")
t_est, ton, dt = 4.0, TON(4.0), 0.5
ton_pausa = TON(0.1)           # tiempo muerto entre abrir KM2 y cerrar KM3
km1 = km2 = km3 = False
print("   t(s)  KM1 KM2 KM3")
for k in range(13):
    t = k * dt
    marcha = t >= 0.5
    km1 = marcha
    fin_estrella = ton(km1, dt)
    km2 = km1 and not fin_estrella and not km3          # enclavamiento eléctrico con KM3
    km3 = km1 and ton_pausa(fin_estrella and not km2, dt) and not km2
    if k % 2 == 0 or 4.0 <= t <= 5.5:
        print(f"   {t:4.1f}   {int(km1)}   {int(km2)}   {int(km3)}")
print("   KM2 y KM3 nunca están en 1 a la vez: el enclavamiento evita el cortocircuito.")

print("\n4) Decodificador de tags ISA-5.1 (primera letra = variable; siguientes = función)")
VAR = {"F": "caudal", "L": "nivel", "P": "presión", "T": "temperatura", "A": "análisis",
       "H": "manual", "S": "velocidad", "Y": "evento/estado", "Z": "posición"}
FUN = {"T": "transmisor", "I": "indicador", "C": "controlador", "V": "válvula", "E": "elemento primario",
       "S": "interruptor", "A": "alarma", "R": "registrador", "Y": "relé/convertidor",
       "H": "alto", "L": "bajo", "Q": "totalizador"}
for tag in ("LIC-101", "FT-103", "FCV-111", "PSH-201", "TY-112", "LAHH-104", "FQI-301"):
    letras, lazo = tag.split("-")
    texto = [VAR[letras[0]]]
    resto = letras[1:]
    if resto.startswith("CV"):
        texto.append("válvula de control")
        resto = resto[2:]
    for i, c in enumerate(resto):
        if c == "Q" and i == 0:
            texto.append("totalizador")
        elif c == "H" and i > 0 and resto[i - 1] == "H":
            texto[-1] = "muy alto"
        else:
            texto.append(FUN[c])
    print(f"   {tag:9} lazo {lazo}: " + ", ".join(texto))
```

</details>

**Salida real**

```text
1) Corriente nominal de un motor trifásico y ajuste del relé térmico
   I = P / (sqrt(3)·V·eta·cos phi)
     5.5 kW a 220 V -> In =  19.3 A; térmico ajustado a  19.3 A (arranque directo: pico ~  116 A)
     5.5 kW a 440 V -> In =   9.6 A; térmico ajustado a   9.6 A (arranque directo: pico ~   58 A)
    22.0 kW a 440 V -> In =  36.1 A; térmico ajustado a  36.1 A (arranque directo: pico ~  216 A)

2) Marcha/paro con enclavamiento. ¿Qué pasa si se pulsan marcha y paro a la vez?
   evento   RS (prior. paro) SR (prior. marcha)
   reposo                off                off
   marcha                 ON                 ON
   suelta                 ON                 ON
   ambos                 off                 ON
   suelta                off                 ON
   paro                  off                off
   -> En marcha/paro se usa prioridad al PARO (RS). Y el pulsador de paro es NC:
      si se corta el cable, el PLC lee 0 = paro (falla segura).

3) Arranque estrella-triángulo: KM1 línea, KM2 estrella, KM3 triángulo
   t(s)  KM1 KM2 KM3
    0.0   0   0   0
    1.0   1   1   0
    2.0   1   1   0
    3.0   1   1   0
    4.0   1   0   1
    4.5   1   0   1
    5.0   1   0   1
    5.5   1   0   1
    6.0   1   0   1
   KM2 y KM3 nunca están en 1 a la vez: el enclavamiento evita el cortocircuito.

4) Decodificador de tags ISA-5.1 (primera letra = variable; siguientes = función)
   LIC-101   lazo 101: nivel, indicador, controlador
   FT-103    lazo 103: caudal, transmisor
   FCV-111   lazo 111: caudal, válvula de control
   PSH-201   lazo 201: presión, interruptor, alto
   TY-112    lazo 112: temperatura, relé/convertidor
   LAHH-104  lazo 104: nivel, alarma, muy alto
   FQI-301   lazo 301: caudal, totalizador, indicador
```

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

<details><summary><b>Código</b> (<code>modulo2/u04_onoff_pid.py</code>)</summary>

```python
"""U4 — Control de nivel: ON/OFF con histéresis vs PI con variador de velocidad."""
import matplotlib.pyplot as plt
from plc import Tanque, PID

DT, T_FIN, SP = 1.0 / 60, 120.0, 2.0           # paso 1 s, 2 h de simulación, SP 2 m
Q_BOMBA = 1.2                                   # m3/min a plena velocidad


def apertura(t):                                # demanda: la válvula de salida cambia a los 60 min
    return 0.8 if t < 60 else 1.1


def onoff(hist):
    tq, h, encendida, arranques, t, ts, hs = Tanque(), [], False, 0, 0.0, [], []
    while t < T_FIN:
        lvl = tq.h
        if not encendida and lvl < SP - hist / 2:
            encendida, arranques = True, arranques + 1
        elif encendida and lvl > SP + hist / 2:
            encendida = False
        tq.paso(Q_BOMBA if encendida else 0.0, apertura(t), DT)
        ts.append(t), hs.append(tq.h)
        t += DT
    err = max(abs(x - SP) for x in hs[len(hs) // 4:])
    return ts, hs, arranques, err


def pi():
    tq, pid, t, ts, hs, us = Tanque(), PID(kp=200, ti=4, dt=DT), 0.0, [], [], []   # Kp en %/m, Ti en min
    while t < T_FIN:
        u = pid(SP, tq.h)                        # % de velocidad del variador
        tq.paso(Q_BOMBA * u / 100, apertura(t), DT)
        ts.append(t), hs.append(tq.h), us.append(u)
        t += DT
    err = max(abs(x - SP) for x in hs[len(hs) // 4:])
    return ts, hs, us, err


print(f"Tanque 2 m², SP = {SP} m, bomba {Q_BOMBA} m3/min, cambio de demanda a los 60 min\n")
print(f"{'Estrategia':24} {'arranques/h':>11} {'desvío máx (m)':>14}")
resultados = {}
for hist in (0.05, 0.2, 0.5):
    ts, hs, n, err = onoff(hist)
    resultados[f"ON/OFF h={hist}"] = (ts, hs)
    print(f"{'ON/OFF histéresis ' + str(hist) + ' m':24} {n / (T_FIN / 60):11.1f} {err:14.3f}")
ts, hs, us, err = pi()
resultados["PI + variador"] = (ts, hs)
print(f"{'PI + variador':24} {'0 (continuo)':>11} {err:14.3f}")
print(f"Velocidad del variador: {us[3500]:.0f} % antes y {us[-1]:.0f} % después del cambio de demanda")

fig, ax = plt.subplots(figsize=(8, 3.5))
for nombre, (t, h) in resultados.items():
    if "0.05" in nombre:
        continue
    ax.plot(t, h, label=nombre, lw=1)
ax.axhline(SP, color="k", ls=":", lw=0.8)
ax.set_xlabel("tiempo (min)"), ax.set_ylabel("nivel (m)"), ax.legend(fontsize=8)
ax.set_title("Nivel: ON/OFF con histéresis vs PI")
fig.tight_layout(), fig.savefig("figs/u04_onoff_pid.png", dpi=110)
print("Figura: figs/u04_onoff_pid.png")
```

</details>

**Salida real**

```text
Tanque 2 m², SP = 2.0 m, bomba 1.2 m3/min, cambio de demanda a los 60 min

Estrategia               arranques/h desvío máx (m)
ON/OFF histéresis 0.05 m       155.0          0.031
ON/OFF histéresis 0.2 m         41.0          0.105
ON/OFF histéresis 0.5 m         17.0          0.255
PI + variador            0 (continuo)          0.063
Velocidad del variador: 47 % antes y 65 % después del cambio de demanda
Figura: figs/u04_onoff_pid.png
```

![u04_onoff_pid](figs/u04_onoff_pid.png)

**Cómo leer la salida**
- **ON/OFF.** Con histéresis de 5 cm la bomba arranca 155 veces por hora, cosa que ningún contactor ni motor soporta. Con 50 cm arranca 17 veces, pero el nivel se pasea ±25 cm.
- **PI con variador.** Mantiene el nivel a ±6 cm sin arranques. Cuando la demanda sube, la velocidad pasa sola de 47 % a 65 %: eso es la acción integral.
- **Decisión de ingeniería.** Si el nivel puede variar, el ON/OFF con histéresis amplia es suficiente y barato. Si debe ser constante, o la bomba sufre con los arranques, se usa variador + PI.

### 2.3 Ejemplo ejecutado: identificar y sintonizar un lazo de temperatura

<details><summary><b>Código</b> (<code>modulo2/u04b_sintonia.py</code>)</summary>

```python
"""U4 — Sintonía: prueba al escalón, modelo FOPDT y comparación ZN vs Lambda."""
import matplotlib.pyplot as plt
from plc import FOPDT, PID, fopdt_dos_puntos, sintonia_zn, sintonia_lambda, metricas

DT = 1.0
REAL = dict(k=0.8, tau=120.0, theta=25.0)       # horno: °C por % de potencia; s

# 1) Prueba al escalón en lazo abierto (manual): potencia 30 % -> 50 %
proc = FOPDT(**REAL, dt=DT, y0=45.0, u0=30.0)
t, y = [], []
for k in range(900):
    t.append(k * DT), y.append(proc.paso(50.0))
k, tau, theta = fopdt_dos_puntos(t, y, du=20.0)
print("1) Prueba al escalón (30 % -> 50 % de potencia)")
print(f"   temperatura: {y[0]:.1f} -> {y[-1]:.1f} °C")
print(f"   Modelo identificado: K = {k:.3f} °C/%, tau = {tau:.1f} s, theta = {theta:.1f} s")
print(f"   (proceso real:       K = {REAL['k']}, tau = {REAL['tau']}, theta = {REAL['theta']})")
print(f"   Relación theta/tau = {theta / tau:.2f} (si > 0.5 el proceso es difícil para un PID)")

sintonias = {
    "Ziegler-Nichols PID": sintonia_zn(k, tau, theta),
    "Lambda PI (λ = τ)": sintonia_lambda(k, tau, theta, lam=tau),
    "Lambda PI (λ = 3θ)": sintonia_lambda(k, tau, theta, lam=3 * theta),
}

print("\n2) Lazo cerrado: SP 61 -> 70 °C en t = 0; perturbación −10 % de potencia en t = 900 s")
print(f"   {'Sintonía':22} {'Kp':>5} {'Ti(s)':>6} {'Td(s)':>6} {'IAE':>6} {'sobreimp.':>9} {'t_est(s)':>8} {'desvío pert.':>12}")
fig, ax = plt.subplots(figsize=(8, 3.5))
for nombre, (kp, ti, td) in sintonias.items():
    proc = FOPDT(**REAL, dt=DT, y0=61.0, u0=50.0)   # equilibrio inicial
    pid = PID(kp, ti, td, dt=DT)
    pid.manual(50.0), pid(61.0, 61.0), pid.retomar_auto()
    ts, ys = [], []
    for n in range(1800):
        u = pid(70.0, proc.y)
        ys.append(proc.paso(u - (10.0 if n >= 900 else 0.0)))
        ts.append(n * DT)
    iae, sob, test = metricas(ts[:900], ys[:900], 70.0)
    desv = 70.0 - min(ys[900:])
    print(f"   {nombre:22} {kp:5.2f} {ti:6.1f} {td:6.1f} {iae:6.0f} {sob:8.1f}% {test:8.0f} {desv:10.2f} °C")
    ax.plot(ts, ys, lw=1, label=nombre)
ax.axhline(70, color="k", ls=":", lw=0.8)
ax.set_xlabel("tiempo (s)"), ax.set_ylabel("temperatura (°C)"), ax.legend(fontsize=8)
ax.set_title("Cambio de SP y rechazo de perturbación")
fig.tight_layout(), fig.savefig("figs/u04b_sintonia.png", dpi=110)
print("Figura: figs/u04b_sintonia.png")
```

</details>

**Salida real**

```text
1) Prueba al escalón (30 % -> 50 % de potencia)
   temperatura: 45.0 -> 61.0 °C
   Modelo identificado: K = 0.799 °C/%, tau = 120.0 s, theta = 24.0 s
   (proceso real:       K = 0.8, tau = 120.0, theta = 25.0)
   Relación theta/tau = 0.20 (si > 0.5 el proceso es difícil para un PID)

2) Lazo cerrado: SP 61 -> 70 °C en t = 0; perturbación −10 % de potencia en t = 900 s
   Sintonía                  Kp  Ti(s)  Td(s)    IAE sobreimp. t_est(s) desvío pert.
   Ziegler-Nichols PID     7.51   48.0   12.0    424     12.3%      244       1.62 °C
   Lambda PI (λ = τ)       1.04  120.0    0.0   1285      0.0%      481       3.59 °C
   Lambda PI (λ = 3θ)      1.56  120.0    0.0    854      0.0%      286       3.07 °C
Figura: figs/u04b_sintonia.png
```

![u04b_sintonia](figs/u04b_sintonia.png)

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

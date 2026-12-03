# Módulo 1. Instrumentación y automatización industrial

> **Fuente:** unidades 1 y 2 del folleto (`INDUSTRIAL CON PLC Y SCADA.pdf`, págs. 3–4). Los temas siguen el orden del folleto. Los ejemplos usan la biblioteca `plc.py` y su salida es la real.

**Objetivo del módulo:** leer una planta como un ingeniero de automatización. Identificar qué se mide, con qué señal llega al PLC, cómo se convierte en unidades de ingeniería y en qué nivel de la arquitectura vive cada cosa.

**Sesiones:** 1 y 2 (lun 7-dic y mié 9-dic).

| Sesión | Unidad del folleto | Entregable de estudio propio |
|---|---|---|
| 1 | U1 Fundamentos de instrumentación y automatización | Lista de instrumentos y conteo de E/S de una planta propia |
| 2 | U2 Variables de proceso, sensores y actuadores | Hoja de escalamiento de 4 transmisores, con diagnóstico NAMUR |

---

## 1. Fundamentos de instrumentación y automatización industrial (U1)

### 1.1 Teoría

**Instrumentación, automatización y control.**
- La **instrumentación** mide y actúa: transmisores, interruptores, válvulas y variadores.
- El **control** decide: con qué ley se mueve la variable manipulada para que la variable de proceso siga al setpoint.
- La **automatización** coordina todo lo anterior sin intervención humana: secuencias, enclavamientos, arranques y paradas, y además control continuo.

**Arquitectura básica de un sistema automatizado.** Son cuatro piezas en lazo:

```
 proceso ──► sensor/transmisor ──► entrada del PLC ──► programa ──► salida del PLC ──► actuador ──► proceso
                                         ▲                                │
                                         └──── HMI / SCADA (supervisión) ◄┘
```

**Instrumentos de campo y elementos de control.**

| Familia | Ejemplos | Señal típica |
|---|---|---|
| Transmisores | nivel (radar, presión hidrostática), presión, temperatura (Pt100, termopar), caudal (electromagnético, placa orificio, Coriolis) | 4–20 mA, a veces con HART |
| Interruptores | de nivel (flotador, vibratorio), de presión, finales de carrera, sensores inductivos | contacto seco o 24 V DC (PNP) |
| Elementos finales | válvula de control con posicionador, válvula on/off (solenoide), contactor, variador, relé de estado sólido | 4–20 mA (continuo) o 24 V DC (discreto) |
| Mando local | pulsadores, selectores, paro de emergencia | 24 V DC; los paros son **NC** |

**Variables digitales y analógicas.** Una variable **digital** (discreta) tiene dos estados: bomba en marcha, nivel alto alcanzado. Una variable **analógica** es continua: nivel en metros, temperatura en °C. Dentro del PLC la analógica llega como un **entero** que hay que escalar. Esto se ve en la sección 2.

**PLC, HMI y SCADA: funciones dentro de la planta.**
- **PLC.** Ejecuta la lógica en ciclos de milisegundos. Es determinista, robusto y sigue funcionando aunque se caiga la red.
- **HMI.** Panel local para operar una máquina o un área: pantallas, mando y alarmas inmediatas.
- **SCADA.** Supervisa varias áreas o plantas: histórico, tendencias, gestión de alarmas, reportes y acceso remoto. **No cierra lazos críticos.** Si el SCADA se cae, la planta debe seguir funcionando.

**Niveles de automatización.** El folleto usa tres: **campo**, **control** y **supervisión**. Sobre ellos se ubican gestión (MES) y empresa (ERP), y así se forma la pirámide completa CIM / ISA-95. Ver [[piramide-cim-y-modelo-purdue]].

**Aplicaciones.** Sirve tanto para procesos continuos (agua potable, química, alimentos) como por lotes (mezclado, farmacéutica) o discretos (envasado, ensamblaje). La herramienta es la misma: el tipo de proceso cambia qué pesa más. En los continuos pesa el PID, en los de lotes la secuencia y en los discretos los temporizadores y contadores.

### 1.2 Ejemplo ejecutado: lista de instrumentos y conteo de E/S

La planta guía de todo el programa es un **tanque de agua con bomba, válvula de salida y calentador**. Es pequeña, pero tiene los cuatro tipos de E/S y sirve para PID, secuencias, alarmas e integración.

<details><summary><b>Código</b> (<code>modulo1/u01_arquitectura.py</code>)</summary>

```python
"""U1 — Arquitectura de una planta automatizada: lista de instrumentos y conteo de E/S.
Planta guía: tanque de agua con bomba, válvula de salida y calentador."""
import math

# (tag, descripción, nivel, tipo de señal, sentido)
instrumentos = [
    ("LT-101",  "Transmisor de nivel del tanque",        "campo",  "AI 4-20 mA", "entrada"),
    ("TT-102",  "Transmisor de temperatura (Pt100)",     "campo",  "AI 4-20 mA", "entrada"),
    ("FT-103",  "Caudalímetro de salida",                "campo",  "AI 4-20 mA", "entrada"),
    ("LSH-104", "Interruptor de nivel muy alto",         "campo",  "DI 24 V",    "entrada"),
    ("LSL-105", "Interruptor de nivel muy bajo",         "campo",  "DI 24 V",    "entrada"),
    ("HS-106",  "Pulsador de marcha",                    "campo",  "DI 24 V",    "entrada"),
    ("HS-107",  "Pulsador de paro (NC)",                 "campo",  "DI 24 V",    "entrada"),
    ("HS-108",  "Paro de emergencia (NC)",               "campo",  "DI 24 V",    "entrada"),
    ("YS-109",  "Confirmación de marcha de la bomba",    "campo",  "DI 24 V",    "entrada"),
    ("TSH-110", "Relé térmico de la bomba disparado",    "campo",  "DI 24 V",    "entrada"),
    ("P-101",   "Bomba (arranque por contactor)",        "campo",  "DQ 24 V",    "salida"),
    ("FV-111",  "Válvula de control de salida",          "campo",  "AQ 4-20 mA", "salida"),
    ("TY-112",  "Calentador por relé de estado sólido",  "campo",  "DQ 24 V",    "salida"),
    ("XL-113",  "Baliza de alarma",                      "campo",  "DQ 24 V",    "salida"),
]

print("Lista de instrumentos (nivel de campo)")
print(f"{'Tag':8} {'Señal':11} {'Sentido':8} Descripción")
for tag, desc, _, senal, sentido in instrumentos:
    print(f"{tag:8} {senal:11} {sentido:8} {desc}")

conteo = {}
for *_, senal, _s in instrumentos:
    tipo = senal.split()[0]
    conteo[tipo] = conteo.get(tipo, 0) + 1

print("\nConteo de E/S y dimensionamiento con 20 % de reserva")
print(f"{'Tipo':5} {'usadas':>6} {'con reserva':>11}")
for tipo in ("DI", "DQ", "AI", "AQ"):
    n = conteo.get(tipo, 0)
    print(f"{tipo:5} {n:>6} {math.ceil(n * 1.2):>11}")

# CPU 1214C DC/DC/DC: 14 DI, 10 DQ, 2 AI integradas (las AI integradas son 0-10 V)
cpu = {"DI": 14, "DQ": 10, "AI": 2, "AQ": 0}
print("\nComparación con una CPU S7-1214C (14 DI / 10 DQ / 2 AI 0-10 V integradas)")
for tipo in ("DI", "DQ", "AI", "AQ"):
    req = math.ceil(conteo.get(tipo, 0) * 1.2)
    falta = max(req - cpu[tipo], 0)
    nota = "suficiente" if falta == 0 else f"faltan {falta}: módulo de ampliación"
    if tipo == "AI":
        nota = "las AI integradas son 0-10 V: los 4-20 mA van a un módulo SM 1231"
    print(f"  {tipo}: requiere {req}, CPU trae {cpu[tipo]} -> {nota}")

print("\nNiveles de la pirámide para esta planta")
niveles = {
    "Campo": "LT/TT/FT, interruptores, pulsadores, contactor, válvula, SSR",
    "Control": "PLC: lógica de marcha/paro, enclavamientos, lazos PID de nivel y temperatura",
    "Supervisión": "HMI/SCADA: pantallas, alarmas, tendencias, histórico",
}
for k, v in niveles.items():
    print(f"  {k:12} {v}")
```

</details>

**Salida real**

```text
Lista de instrumentos (nivel de campo)
Tag      Señal       Sentido  Descripción
LT-101   AI 4-20 mA  entrada  Transmisor de nivel del tanque
TT-102   AI 4-20 mA  entrada  Transmisor de temperatura (Pt100)
FT-103   AI 4-20 mA  entrada  Caudalímetro de salida
LSH-104  DI 24 V     entrada  Interruptor de nivel muy alto
LSL-105  DI 24 V     entrada  Interruptor de nivel muy bajo
HS-106   DI 24 V     entrada  Pulsador de marcha
HS-107   DI 24 V     entrada  Pulsador de paro (NC)
HS-108   DI 24 V     entrada  Paro de emergencia (NC)
YS-109   DI 24 V     entrada  Confirmación de marcha de la bomba
TSH-110  DI 24 V     entrada  Relé térmico de la bomba disparado
P-101    DQ 24 V     salida   Bomba (arranque por contactor)
FV-111   AQ 4-20 mA  salida   Válvula de control de salida
TY-112   DQ 24 V     salida   Calentador por relé de estado sólido
XL-113   DQ 24 V     salida   Baliza de alarma

Conteo de E/S y dimensionamiento con 20 % de reserva
Tipo  usadas con reserva
DI         7           9
DQ         3           4
AI         3           4
AQ         1           2

Comparación con una CPU S7-1214C (14 DI / 10 DQ / 2 AI 0-10 V integradas)
  DI: requiere 9, CPU trae 14 -> suficiente
  DQ: requiere 4, CPU trae 10 -> suficiente
  AI: requiere 4, CPU trae 2 -> las AI integradas son 0-10 V: los 4-20 mA van a un módulo SM 1231
  AQ: requiere 2, CPU trae 0 -> faltan 2: módulo de ampliación

Niveles de la pirámide para esta planta
  Campo        LT/TT/FT, interruptores, pulsadores, contactor, válvula, SSR
  Control      PLC: lógica de marcha/paro, enclavamientos, lazos PID de nivel y temperatura
  Supervisión  HMI/SCADA: pantallas, alarmas, tendencias, histórico
```

**Cómo leer la salida**
- La lista de instrumentos es el primer documento de cualquier proyecto. Con ella se dimensiona el PLC: siempre se deja **reserva** (10–20 %), porque la planta crece.
- La S7-1214C alcanza en E/S digitales, pero sus 2 entradas analógicas integradas son **0–10 V**. Los transmisores de 4–20 mA necesitan un módulo de entradas analógicas de corriente, y la válvula de control un módulo de salida analógica.
- Cada tag sigue la norma ISA-5.1, que se ve en el módulo 2: **LT** es *level transmitter*, **HS** *hand switch* y **LSH** *level switch high*.

---

## 2. Variables de proceso, sensores y actuadores (U2)

### 2.1 Teoría

**Variables fundamentales y cómo se miden.**

| Variable | Principios de medición | Detalles a cuidar |
|---|---|---|
| Presión | galga extensiométrica, piezorresistivo, capacitivo | manométrica vs absoluta; sellos remotos |
| Temperatura | **Pt100** (RTD, 0–600 °C, muy exacta), **termopar** (J, K: alta temperatura, necesita compensación de junta fría) | a 2, 3 o 4 hilos (Pt100); la vaina introduce retardo |
| Nivel | presión hidrostática (h = P/ρg), radar, ultrasonido, flotador | la densidad cambia con la temperatura; espuma y turbulencia |
| Caudal | electromagnético (líquidos conductores), **presión diferencial** (placa orificio), Coriolis (másico), vórtice | por dP el caudal es la **raíz cuadrada** de dP |

**Sensor, transductor y transmisor.** El **sensor** responde a la variable física (la resistencia de la Pt100). El **transductor** convierte una magnitud en otra. El **transmisor** acondiciona la señal y la entrega normalizada (4–20 mA) a distancia.

**Señales de 4–20 mA y 0–10 V.**
- **4–20 mA.** Una corriente no se pierde por la resistencia del cable y es inmune a buena parte del ruido. El **cero vivo** (4 mA = 0 %) permite distinguir «valor cero» de «cable cortado» (0 mA). Además, en los transmisores a dos hilos la misma corriente alimenta al instrumento.
- **0–10 V.** Es simple y barata, pero sufre caídas de tensión y ruido en distancias largas. Sirve dentro del tablero.
- **NAMUR NE43** define rangos de falla: ≤ 3.6 mA o ≥ 21 mA. Con eso el PLC detecta un transmisor dañado o un lazo abierto, y no lo confunde con un proceso vacío.

**Linealización y escalamiento.** La conversión lineal es $x = x_{min} + \frac{I - 4}{16}(x_{max} - x_{min})$. Dos instrumentos clásicos **no** son lineales:
- **Pt100.** $R(T) = R_0(1 + AT + BT^2)$ (Callendar–Van Dusen). La aproximación lineal con α = 0.00385 se equivoca varios grados a alta temperatura. Normalmente el transmisor linealiza; si la Pt100 entra directo a un módulo RTD, linealiza el módulo.
- **Caudal por dP.** $Q = Q_{max}\sqrt{\Delta P / \Delta P_{max}}$. Cerca de cero la raíz amplifica el ruido, por eso se aplica un **corte de bajo caudal**.

**Selección de sensores y actuadores.** Se considera rango y exactitud, fluido (corrosivo, sólidos, conductividad), temperatura y presión, área clasificada (Ex), tiempo de respuesta, mantenimiento y costo de vida útil. En actuadores se elige entre on/off o modulante, falla segura (abre o cierra si falta aire o energía) y tiempo de carrera.

### 2.2 Ejemplo ejecutado: del miliamperio a la unidad de ingeniería

<details><summary><b>Código</b> (<code>modulo1/u02_senales.py</code>)</summary>

```python
"""U2 — Señales industriales: 4-20 mA, cuentas del PLC, linealización y raíz cuadrada."""
from plc import (ma_a_ing, ing_a_ma, estado_namur, norm_x, scale_x, S7_NOMINAL,
                 pt100_r, pt100_t, caudal_dp)

print("1) Transmisor de nivel LT-101: 0–4 m en 4–20 mA")
for ma in (2.0, 3.7, 4.0, 8.0, 12.0, 20.0, 20.8, 22.0):
    print(f"  {ma:5.1f} mA -> {ma_a_ing(ma, 0, 4):6.3f} m   [{estado_namur(ma)}]")
print(f"  Inverso: 2.5 m -> {ing_a_ma(2.5, 0, 4):.2f} mA")

print("\n2) Lo que ve el PLC Siemens: 4–20 mA -> 0..27648 cuentas -> NORM_X/SCALE_X")
for ma in (4.0, 12.0, 20.0):
    cuentas = round((ma - 4) / 16 * S7_NOMINAL)
    nivel = scale_x(0.0, norm_x(0, cuentas, S7_NOMINAL), 4.0)
    print(f"  {ma:4.1f} mA = {cuentas:5d} cuentas -> {nivel:.3f} m")
res = 4.0 / S7_NOMINAL * 1000
print(f"  Resolución: 4 m / 27648 = {res:.3f} mm por cuenta")

print("\n3) Pt100: linealización. Aproximación lineal (alfa = 0.00385) vs Callendar–Van Dusen")
print(f"  {'T real °C':>9} {'R (ohm)':>8} {'T lineal':>8} {'error':>6}")
for t in (0, 50, 100, 200, 400):
    r = pt100_r(t)
    t_lin = (r / 100 - 1) / 0.00385
    print(f"  {t:9.0f} {r:8.3f} {t_lin:8.2f} {t_lin - t:6.2f}")
print(f"  CVD inversa en 175.86 ohm -> {pt100_t(175.86):.2f} °C (exacta)")

print("\n4) Caudal por placa orificio: el transmisor mide dP, el caudal es la raíz")
print("   FT-103: dP 0–250 mbar <-> Q 0–60 m3/h; corte de bajo caudal al 5 %")
for frac in (0.0, 0.002, 0.01, 0.25, 0.5, 1.0):
    dp = frac * 250
    q_lin = 60 * frac
    q = caudal_dp(dp, 250, 60, corte=0.05)
    print(f"  dP = {dp:6.1f} mbar ({frac:6.1%}) -> Q = {q:5.2f} m3/h   (si se olvida la raíz: {q_lin:5.2f})")
```

</details>

**Salida real**

```text
1) Transmisor de nivel LT-101: 0–4 m en 4–20 mA
    2.0 mA -> -0.500 m   [FALLA baja (<=3.6 mA: lazo abierto o sensor dañado)]
    3.7 mA -> -0.075 m   [bajo rango (3.6–3.8 mA)]
    4.0 mA ->  0.000 m   [ok]
    8.0 mA ->  1.000 m   [ok]
   12.0 mA ->  2.000 m   [ok]
   20.0 mA ->  4.000 m   [ok]
   20.8 mA ->  4.200 m   [sobre rango (20.5–21 mA)]
   22.0 mA ->  4.500 m   [FALLA alta (>=21 mA)]
  Inverso: 2.5 m -> 14.00 mA

2) Lo que ve el PLC Siemens: 4–20 mA -> 0..27648 cuentas -> NORM_X/SCALE_X
   4.0 mA =     0 cuentas -> 0.000 m
  12.0 mA = 13824 cuentas -> 2.000 m
  20.0 mA = 27648 cuentas -> 4.000 m
  Resolución: 4 m / 27648 = 0.145 mm por cuenta

3) Pt100: linealización. Aproximación lineal (alfa = 0.00385) vs Callendar–Van Dusen
  T real °C  R (ohm) T lineal  error
          0  100.000     0.00   0.00
         50  119.397    50.38   0.38
        100  138.505   100.01   0.01
        200  175.856   197.03  -2.97
        400  247.092   382.06 -17.94
  CVD inversa en 175.86 ohm -> 200.01 °C (exacta)

4) Caudal por placa orificio: el transmisor mide dP, el caudal es la raíz
   FT-103: dP 0–250 mbar <-> Q 0–60 m3/h; corte de bajo caudal al 5 %
  dP =    0.0 mbar (  0.0%) -> Q =  0.00 m3/h   (si se olvida la raíz:  0.00)
  dP =    0.5 mbar (  0.2%) -> Q =  0.00 m3/h   (si se olvida la raíz:  0.12)
  dP =    2.5 mbar (  1.0%) -> Q =  6.00 m3/h   (si se olvida la raíz:  0.60)
  dP =   62.5 mbar ( 25.0%) -> Q = 30.00 m3/h   (si se olvida la raíz: 15.00)
  dP =  125.0 mbar ( 50.0%) -> Q = 42.43 m3/h   (si se olvida la raíz: 30.00)
  dP =  250.0 mbar (100.0%) -> Q = 60.00 m3/h   (si se olvida la raíz: 60.00)
```

**Cómo leer la salida**
- **NAMUR.** 2 mA no es «−0.5 m»: es una **falla**. Si el programa no lo detecta, el PID ve un tanque vacío y arranca la bomba a tope. La validación de la señal va **antes** de usarla.
- **Cuentas.** En Siemens, 4–20 mA llegan como 0..27648. La resolución (0.145 mm) es mucho mejor que la exactitud del transmisor; el límite lo pone el instrumento, no el PLC.
- **Pt100.** La aproximación lineal es buena cerca de 0–100 °C, pero a 400 °C se equivoca casi 18 °C.
- **Raíz cuadrada.** Si se olvida, al 25 % de dP el caudal real es el **50 %** y no el 25 %. El corte de bajo caudal evita leer 0.12 m³/h cuando la bomba está parada.

---

## Conexión con la maestría
- **M8 (Informática Industrial).** El conteo de E/S y la pirámide son la base del proyecto final M8 «Del campo al ERP». Ver [[proyecto-final-m8-integrador]] y [[taller-6-plc-fisicos]].
- **M6 (embebidos).** El acondicionamiento de 4–20 mA (resistencia de 250 Ω → 1–5 V) es lo que hace el ADC de un microcontrolador. Ver [[sistemas-embebidos-soc-esp]].
- **Tesis.** La validación de la señal antes de usarla (NAMUR) es la versión industrial de la «calidad del dato» que la sombra digital adjunta a cada medición.

## Ejercicios propuestos
1. Haz la lista de instrumentos de un proceso que conozcas (por ejemplo una subestación o una planta de bombeo) y dimensiona el PLC con 20 % de reserva.
2. En `u02_senales.py`, añade un transmisor de temperatura de 0–150 °C y calcula qué corriente debe medir el multímetro a 37 °C.
3. ¿Qué lectura en cuentas Siemens corresponde a 3.6 mA? (pista: el rango por debajo de 0 llega a −4864 en 4–20 mA).
4. Repite el cálculo de caudal con un corte del 2 % y discute el compromiso.

## Lista de comprobación
- [ ] Distingo sensor, transductor y transmisor.
- [ ] Sé por qué 4–20 mA tiene cero vivo y qué significa 2 mA o 22 mA.
- [ ] Escalo cuentas → unidades de ingeniería en Siemens (NORM_X/SCALE_X) y en general.
- [ ] Sé cuándo hace falta linealizar (Pt100, dP) y dónde se hace.
- [ ] Dimensiono las E/S de un PLC con reserva.

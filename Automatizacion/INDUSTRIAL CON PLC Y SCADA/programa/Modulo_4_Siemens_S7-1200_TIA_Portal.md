# Módulo 4. Automatización industrial con Siemens (S7-1200 y TIA Portal)

> **Fuente:** unidades 6 y 7 del folleto (págs. 8–9). Los ejemplos de Python explican qué hace el PLC por dentro. Los listados en SCL/Ladder son **esquemas para escribir en TIA Portal**: no se han probado aquí contra una CPU ni contra PLCSIM.

**Objetivo del módulo:** crear un proyecto S7-1200 completo en TIA Portal: variables, Ladder, temporizadores, secuencias, escalamiento analógico, un PID_Compact y una pantalla WinCC, todo probado en S7-PLCSIM.

**Sesiones:** 6 y 7 (mié 23-dic y lun 28-dic).

| Sesión | Unidad del folleto | Entregable de estudio propio |
|---|---|---|
| 6 | U6 Programación con PLC Siemens | Proyecto TIA con la marcha/paro y la secuencia del mezclador, probado en PLCSIM |
| 7 | U7 Señales, control y supervisión con Siemens | Lazo PID_Compact de nivel + pantalla HMI con tendencia |

---

## 1. Programación y automatización con PLC Siemens (U6)

### 1.1 Teoría

**El ecosistema de automatización Siemens.**

| Pieza | Qué es |
|---|---|
| **TIA Portal** | entorno único: STEP 7 (programación PLC), WinCC (HMI), Startdrive (variadores) |
| **SIMATIC S7-1200** | PLC compacto: CPU 1211C, 1212C, 1214C, 1215C, 1217C |
| **S7-1500** | gama media y alta, misma programación con más recursos |
| **ET 200SP** | E/S distribuidas por PROFINET |
| **KTP Basic / Comfort / Unified** | paneles HMI |
| **S7-PLCSIM** | simulador de la CPU (permite probar sin hardware) |

**Arquitectura del S7-1200.**
- **CPU con E/S integradas.** La 1214C trae 14 DI, 10 DQ y 2 AI.
- **Ampliación.** Hasta 3 módulos de comunicación a la izquierda, una signal board al frente y módulos de señal (SM) a la derecha (8 en la 1214C).
- **Comunicación.** Puerto PROFINET integrado (programación, HMI, comunicación entre PLC y como controlador de E/S).
- **Variantes según la alimentación y el tipo de salida:** DC/DC/DC (salidas a transistor) y AC/DC/RLY (salidas a relé).

**Organización del programa.**
- **OB1.** Programa cíclico principal.
- **OB30 a OB38 / OB ≥ 123.** Interrupciones cíclicas, para los PID a período fijo.
- **OB100.** Arranque: inicializar valores.
- **FC.** Función sin memoria propia.
- **FB.** Bloque con memoria: su **DB de instancia** guarda el estado. Cada TON es un FB con su instancia.
- **DB global.** Datos compartidos: setpoints, recetas, mapas para el SCADA.

**Creación y administración de variables.**
- **Tabla de variables PLC.** Da nombre simbólico a las direcciones: `I0.0` → `"Marcha"`, `Q0.0` → `"Bomba"`.
- **Direccionamiento absoluto.** I (entradas), Q (salidas), M (marcas), en bit (`M10.3`), byte (`MB10`), palabra (`MW10`) o doble palabra (`MD10`). S7 es **big-endian**: MB10 es el byte alto de MW10.
- **DB optimizados** (los predeterminados en S7-1200 y 1500). No tienen dirección absoluta; se accede solo por nombre. Son más rápidos y evitan los solapamientos. Algunos accesos externos (PUT/GET, drivers viejos) necesitan DB **no optimizados**.

### 1.2 Ejemplo ejecutado: memoria, solapamientos y tipos de datos

<details><summary><b>Código</b> (<code>modulo4/u06_s7_memoria.py</code>)</summary>

```python
"""U6 — Siemens S7: direccionamiento, solapamiento de marcas y tipos de datos."""
import struct

M = bytearray(32)                                # área de marcas M (simulada)


def mw_escribir(byte, valor):                    # S7 es big-endian: MB10 es el byte ALTO de MW10
    M[byte:byte + 2] = struct.pack(">h", valor)


def mw_leer(byte):
    return struct.unpack(">h", M[byte:byte + 2])[0]


def bit(byte, n):
    return (M[byte] >> n) & 1


print("1) MW10 ocupa MB10 y MB11; MD10 ocupa MB10..MB13")
mw_escribir(10, 300)
print(f"   MW10 := 300 (16#{300:04X}) -> MB10 = {M[10]}, MB11 = {M[11]}")
print(f"   bits de MB11: " + " ".join(f"M11.{n}={bit(11, n)}" for n in range(8)))

print("\n2) El error clásico: usar MW10 y MW11 como si fueran independientes")
mw_escribir(11, 5)
print(f"   MW11 := 5 -> MW10 ahora vale {mw_leer(10)} (antes 300). Se pisaron el byte 11.")
print("   Regla: las palabras van en direcciones pares y separadas: MW10, MW12, MW14...;")
print("   los dobles: MD20, MD24, MD28... Mejor aún: usar DB optimizados con nombres simbólicos.")

print("\n3) Un REAL (IEEE 754, 32 bits) en MD20")
M[20:24] = struct.pack(">f", 3.75)
print(f"   MD20 := 3.75 -> bytes {M[20:24].hex(' ').upper()} ; leído como DINT = {struct.unpack('>i', M[20:24])[0]}")
print("   Leer un REAL como entero (o al revés) no da error: da basura. Por eso existen las")
print("   conversiones explícitas (CONV, NORM_X/SCALE_X, ROUND, TRUNC).")

print("\n4) Tipos de datos más usados en S7-1200")
tipos = [("BOOL", "1 bit", "0/1"), ("BYTE", "8 bits", "16#00..16#FF"), ("WORD", "16 bits", "patrón de bits"),
         ("INT", "16 bits", "-32768..32767"), ("DINT", "32 bits", "±2 147 483 647"),
         ("REAL", "32 bits", "±3.4e38, ~7 cifras"), ("LREAL", "64 bits", "~15 cifras"),
         ("TIME", "32 bits", "ms con signo, T#24D20H31M23S647MS máx.")]
for n, tam, rango in tipos:
    print(f"   {n:6} {tam:8} {rango}")

print("\n5) Desbordamiento de INT: el contador de piezas que «se vuelve negativo»")
x = 32760
for _ in range(10):
    x = struct.unpack(">h", struct.pack(">H", (x + 1) & 0xFFFF))[0]
print(f"   32760 + 10 en INT = {x}. Para contadores de producción usar DINT (o UDINT).")

print("\n6) Precisión de REAL: sumar 0.1 L un millón de veces (totalizador mal hecho)")
tot = 0.0
for _ in range(1_000_000):
    tot = struct.unpack(">f", struct.pack(">f", tot + 0.1))[0]
print(f"   resultado en REAL = {tot:,.1f} L (debía ser 100,000.0). Con LREAL el error es despreciable.")
```

</details>

**Salida real**

```text
1) MW10 ocupa MB10 y MB11; MD10 ocupa MB10..MB13
   MW10 := 300 (16#012C) -> MB10 = 1, MB11 = 44
   bits de MB11: M11.0=0 M11.1=0 M11.2=1 M11.3=1 M11.4=0 M11.5=1 M11.6=0 M11.7=0

2) El error clásico: usar MW10 y MW11 como si fueran independientes
   MW11 := 5 -> MW10 ahora vale 256 (antes 300). Se pisaron el byte 11.
   Regla: las palabras van en direcciones pares y separadas: MW10, MW12, MW14...;
   los dobles: MD20, MD24, MD28... Mejor aún: usar DB optimizados con nombres simbólicos.

3) Un REAL (IEEE 754, 32 bits) en MD20
   MD20 := 3.75 -> bytes 40 70 00 00 ; leído como DINT = 1081081856
   Leer un REAL como entero (o al revés) no da error: da basura. Por eso existen las
   conversiones explícitas (CONV, NORM_X/SCALE_X, ROUND, TRUNC).

4) Tipos de datos más usados en S7-1200
   BOOL   1 bit    0/1
   BYTE   8 bits   16#00..16#FF
   WORD   16 bits  patrón de bits
   INT    16 bits  -32768..32767
   DINT   32 bits  ±2 147 483 647
   REAL   32 bits  ±3.4e38, ~7 cifras
   LREAL  64 bits  ~15 cifras
   TIME   32 bits  ms con signo, T#24D20H31M23S647MS máx.

5) Desbordamiento de INT: el contador de piezas que «se vuelve negativo»
   32760 + 10 en INT = -32766. Para contadores de producción usar DINT (o UDINT).

6) Precisión de REAL: sumar 0.1 L un millón de veces (totalizador mal hecho)
   resultado en REAL = 100,958.3 L (debía ser 100,000.0). Con LREAL el error es despreciable.
```

**Cómo leer la salida**
- Escribir `MW11` modificó `MW10`: comparten el byte 11. Esto **no da error en el PLC** y se descubre en la puesta en marcha. Por eso: palabras en direcciones pares y separadas, o mejor DB optimizados con nombres simbólicos.
- **REAL leído como DINT.** El patrón de bits es el mismo y el valor es basura. Hay que convertir siempre con instrucciones explícitas.
- **INT desbordado.** Un contador de producción en INT se vuelve negativo a las 32 768 piezas; se usa DINT.
- **REAL para totalizar.** Sumar 0.1 un millón de veces en REAL (7 cifras) da casi 1 % de error. Los totalizadores se hacen en LREAL o en enteros (litros como DINT).
- **Caso real: bits de alarma en una WORD.** En un trabajo práctico de gestión de alarmas (S7-1200 con un panel TP900), diez fallas se enclavan en `DBX4.0`…`DBX5.1` y el HMI las lee como una sola WORD (`DBW4`). Como S7 es **big-endian**, el byte de dirección más baja (`DBB4`) es el **byte alto** de la palabra: `DBX4.0`…`DBX4.7` son los bits 8–15 y `DBX5.0`–`DBX5.1` los bits 0–1. Por eso los avisos 1–8 se disparan con los bits 8–15 y los avisos 9–10 con los bits 0–1. Quien numere los bits «en orden» desde el byte 4 conectará mal todas las alarmas.

**Programación Ladder en TIA Portal: equivalencias.**

| Concepto (módulo 3) | En TIA Portal |
|---|---|
| contacto NA / NC | `-| |-` / `-|/|-` |
| bobina, set, reset | `-( )-`, `-(S)-`, `-(R)-`; o las cajas SR y RS |
| flanco | `-|P|-` (con un bit de memoria propio) o `R_TRIG` |
| TON, TOF, TP, TONR | cajas IEC con DB de instancia (`"T_Mezcla".Q`, `.ET`) |
| CTU, CTD, CTUD | cajas IEC con DB de instancia |
| comparadores | `CMP ==`, `CMP >`, `IN_RANGE`, `OUT_RANGE` |
| mover y calcular | `MOVE`, `CALCULATE` (fórmula en una caja) |

> **Atención: SR y RS en Siemens van al revés que en IEC.** En TIA Portal la caja **`SR`** (entradas `S` y `R1`) da **prioridad al reset**, y la caja **`RS`** (entradas `R` y `S1`) da **prioridad al set**: domina la entrada marcada con «1». En la norma IEC 61131-3, y en `plc.py`, los nombres son los contrarios: `SR` = prioridad al set y `RS` = prioridad al reset. Antes de copiar un enclavamiento entre plataformas, mire qué entrada lleva el «1». Para enclavar alarmas conviene el `SR` de Siemens: si la falla sigue presente, el reset la borra un ciclo y el `S` la vuelve a enclavar en el siguiente.

**Secuencias.** Con una variable `"Etapa"` (INT) y comparadores, tal como en el módulo 3. En S7-1500 existe además S7-GRAPH (SFC nativo). En la S7-1200 la secuencia se programa en Ladder o en SCL con `CASE`.

```pascal
// SCL — secuencia del mezclador (FB "Mezclador", llamado en OB1)
CASE #Etapa OF
    0: IF #EnMarcha AND NOT #Lotes.Q THEN #Etapa := 1; END_IF;
    1: IF #LSH_A THEN #Etapa := 2; END_IF;
    2: IF #LSH_B THEN #Etapa := 3; END_IF;
    3: IF #T_Mezcla.Q THEN #Etapa := 4; END_IF;
    4: IF #LSL THEN #Etapa := 0; END_IF;
END_CASE;
#T_Mezcla(IN := #Etapa = 3, PT := T#10S);
#XV_A   := #Etapa = 1;
#XV_B   := #Etapa = 2;
#XV_Sal := #Etapa = 4;
```

**Simulación con S7-PLCSIM.** Se compila, se carga en PLCSIM, se ponen las entradas en la **tabla de forzado/observación** o en una tabla SIM, y se observa el programa **online** (los contactos verdes son los que conducen).

**Monitoreo y diagnóstico.**
- **Online y diagnóstico.** El búfer de diagnóstico de la CPU registra eventos y errores con fecha.
- **Tabla de observación.** Muestra y modifica variables.
- **Referencias cruzadas.** Dónde se lee y se escribe cada variable; detecta dobles bobinas.
- **Trazas** (Trace). Un osciloscopio de variables a la velocidad del ciclo.

---

## 2. Señales, control y supervisión con Siemens (U7)

### 2.1 Teoría

**Escalamiento de variables de instrumentación.** Para el PLC, una entrada analógica de 4–20 mA es un INT de 0 a 27648 (nominal). Fuera de ese rango aparecen el **sobrerrango** (hasta 32511) y el **bajorrango**. El valor 32767 (7FFF) indica desborde o rotura de hilo si el diagnóstico del canal está activo. Se escala con dos instrucciones:

```pascal
// FC "Escalar_AI": cuentas -> unidades de ingeniería, con falla NAMUR
#norm  := NORM_X(MIN := 0, VALUE := #Raw, MAX := 27648);   // 0.0 .. 1.0
#Valor := SCALE_X(MIN := #Lo, VALUE := #norm, MAX := #Hi);  // p. ej. 0 .. 4 m
#Falla := (#Raw < -691) OR (#Raw > 29376);                   // < 3.6 mA o > 21 mA
```

Para una salida analógica se hace al revés: `NORM_X(0, %, 100)` y luego `SCALE_X(0, norm, 27648)` hacia `QW...`.

**Integración de sensores y transmisores.** En la configuración del dispositivo se define para cada canal el tipo de medición (corriente a 4 hilos o 2 hilos, tensión, RTD), el rango, el filtro (supresión de 50/60 Hz) y los **diagnósticos** (rotura de hilo, desborde). Hay que hacerlo **antes** de programar, o la lectura no tendrá sentido.

**Control de motores, bombas y actuadores.** El patrón profesional es un **bloque por tipo de equipo** (FB «Motor», FB «Válvula»), reutilizable, con:
- Entradas: orden de marcha, confirmación, térmico, modo manual/automático.
- Salidas: contactor, estado, falla por discrepancia (orden sin confirmación en N segundos).
- Horas de marcha y número de arranques.

Cada equipo real es una **instancia** de ese FB. Es lo mismo que una AOI en Rockwell (módulo 5).

**Control PID en TIA Portal: PID_Compact.**
- Se llama en una **interrupción cíclica** (OB30, por ejemplo cada 100 ms), no en OB1, porque el PID necesita período fijo.
- **Entradas:** `Setpoint`, y `Input` (REAL ya escalado) o `Input_PER` (cuentas, que el propio bloque escala).
- **Salidas:** `Output` (REAL en %), `Output_PER` (cuentas para una salida analógica) u **`Output_PWM`** (un tren de pulsos para un relé de estado sólido).
- **Puesta en servicio.** El asistente tiene **optimización inicial** (hace una prueba al escalón, como en el módulo 2) y **optimización fina** (oscila alrededor del SP). Después se pueden ajustar a mano Ganancia, Ti y Td (en segundos).
- **Modos:** inactivo, optimización, automático, manual. La transición manual → automático es sin salto.

### 2.2 Ejemplo ejecutado: lazo de temperatura completo, de las cuentas al PWM

<details><summary><b>Código</b> (<code>modulo4/u07_pid_compact.py</code>)</summary>

```python
"""U7 — Lazo de temperatura «a la Siemens»: entrada analógica en cuentas -> NORM_X/SCALE_X
-> PID en un OB cíclico -> salida continua (tiristor) o PWM (relé de estado sólido)."""
import matplotlib.pyplot as plt
from plc import FOPDT, PID, norm_x, scale_x, S7_NOMINAL, sintonia_lambda

DT = 0.1                                            # s: paso de simulación = ciclo del OB30
K, TAU, THETA, T_AMB = 1.5, 180.0, 10.0, 25.0       # horno: °C/% de potencia
SP, T_FIN = 120.0, 1500.0
kp, ti, _ = sintonia_lambda(K, TAU, THETA, lam=3 * THETA)
print(f"Horno: K = {K} °C/%, tau = {TAU} s, theta = {THETA} s; sintonía Lambda PI: Kp = {kp:.2f} %/°C, Ti = {ti:.0f} s")


def lectura_plc(temp):
    """TT: 0–200 °C en 4–20 mA; el módulo entrega cuentas enteras 0..27648."""
    cuentas = int(round((temp - 0.0) / 200.0 * S7_NOMINAL))
    return scale_x(0.0, norm_x(0, cuentas, S7_NOMINAL), 200.0)


def simular(modo, periodo_pwm=None):
    horno = FOPDT(K, TAU, THETA, DT, y0=T_AMB, u0=0.0)
    t_alg = periodo_pwm if modo == "pwm" else DT       # tiempo de muestreo del algoritmo PID
    pid = PID(kp, ti, dt=t_alg)
    ts, ys, u, fase = [], [], 0.0, 0.0
    for n in range(int(T_FIN / DT)):
        t = n * DT
        if modo == "continua" or abs(t / t_alg - round(t / t_alg)) < 1e-9:
            u = pid(SP, lectura_plc(horno.y))
            fase = 0.0
        if modo == "pwm":                                 # el SSR conduce u % del período
            potencia = 100.0 if fase < u / 100.0 * periodo_pwm - 1e-9 else 0.0
            fase += DT
        else:
            potencia = u
        ts.append(t), ys.append(horno.paso(potencia))
    estable = ys[int(1000 / DT):]
    return ts, ys, max(estable) - min(estable), sum(estable) / len(estable)


print(f"\nResolución de la medición: 200 °C / 27648 = {200 / S7_NOMINAL * 1000:.1f} m°C por cuenta")
print(f"\n{'Salida':26} {'rizado pico-pico':>16} {'media (SP 120)':>14}")
fig, ax = plt.subplots(figsize=(8, 3.5))
for nombre, modo, per in (("continua (tiristor)", "continua", None), ("PWM período 2 s (SSR)", "pwm", 2.0),
                          ("PWM período 30 s", "pwm", 30.0)):
    ts, ys, rizo, media = simular(modo, per)
    print(f"{nombre:26} {rizo:13.3f} °C {media:11.2f} °C")
    ax.plot(ts, ys, lw=1, label=nombre)
ax.axhline(SP, color="k", ls=":", lw=0.8)
ax.set_xlabel("tiempo (s)"), ax.set_ylabel("°C"), ax.legend(fontsize=8)
ax.set_title("Horno con PID: salida continua vs PWM")
fig.tight_layout(), fig.savefig("figs/u07_pid_compact.png", dpi=110)
print("Figura: figs/u07_pid_compact.png")
print("\nConclusión: si el período PWM es mucho menor que tau (2 s << 180 s) el horno «filtra»")
print("los pulsos: con el SSR el rizado queda por debajo de 1 °C. Con 30 s el rizado ya es de")
print("varios grados y la media se aleja del SP, porque el PID solo corrige una vez por período.")
```

</details>

**Salida real**

```text
Horno: K = 1.5 °C/%, tau = 180.0 s, theta = 10.0 s; sintonía Lambda PI: Kp = 3.00 %/°C, Ti = 180 s

Resolución de la medición: 200 °C / 27648 = 7.2 m°C por cuenta

Salida                     rizado pico-pico media (SP 120)
continua (tiristor)                0.122 °C      119.96 °C
PWM período 2 s (SSR)              0.933 °C      120.14 °C
PWM período 30 s                   6.052 °C      117.77 °C
Figura: figs/u07_pid_compact.png

Conclusión: si el período PWM es mucho menor que tau (2 s << 180 s) el horno «filtra»
los pulsos: con el SSR el rizado queda por debajo de 1 °C. Con 30 s el rizado ya es de
varios grados y la media se aleja del SP, porque el PID solo corrige una vez por período.
```

![u07_pid_compact](figs/u07_pid_compact.png)

**Cómo leer la salida**
- La medición pasa por el mismo camino que en el PLC: transmisor → 0..27648 cuentas → NORM_X/SCALE_X. La resolución (7 m°C) no limita el control.
- **PWM con período corto (2 s).** El rizado queda por debajo de 1 °C, porque el horno (τ = 180 s) promedia los pulsos. Por eso un SSR barato sirve para hornos y extrusoras.
- **PWM con período de 30 s.** El rizado sube a unos 6 °C y la media cae 2 °C bajo el SP. Con un contactor electromecánico (que no admite conmutar cada 2 s) hay que aceptar un período largo, y por eso en ese caso se prefiere un ON/OFF con histéresis o un SSR.

**Introducción a la visualización HMI con WinCC.**
1. Agregar el panel (por ejemplo KTP700 Basic PN) y crear la **conexión HMI** con el PLC por PROFINET.
2. **Variables HMI** enlazadas a las variables del PLC. En el PLC, la variable o el DB deben tener marcado «Accesible desde HMI/OPC UA».
3. **Pantallas:** campos de E/S (SP), indicadores (nivel, estado de la bomba), botones (marcha y paro, que **ponen y quitan un bit**; la lógica sigue en el PLC) y una **vista de curvas** (tendencia).
4. **Alarmas:** alarmas de bit (falla del térmico) y analógicas (nivel alto), con clases y acuse.
5. Simular el panel (WinCC Runtime) junto a PLCSIM: el lazo completo sin hardware.

**Comunicación PLC-HMI.** Va por PROFINET/Industrial Ethernet con el protocolo S7. El panel lee las variables cíclicamente según el **ciclo de adquisición** de cada una (no todo a 100 ms: se recarga la red y el PLC).

**Aplicación integrada.** Proyecto de la sesión 7: el tanque de nivel con
- marcha/paro de la bomba con permisivo de nivel mínimo,
- PID_Compact de nivel actuando sobre el variador,
- alarmas LAH y LAL,
- una pantalla con el sinóptico del tanque, el SP, la tendencia y las alarmas.

---

## Conexión con la maestría
- **M8.** Los laboratorios de M8 usaron TIA Portal y OPC UA sobre S7-1200 (servidor OPC UA integrado en la CPU desde el firmware 4.4). Ver [[taller-6-plc-fisicos]], [[practicas-opcua-prosys-uaexpert]] y [[protocolos-modbus-opcua-practica]]. Los instaladores de TIA Portal y los proyectos del laboratorio están en `Automatizacion/laboratorio/`.
- **M7.** La «optimización inicial» del PID_Compact es una identificación al escalón automática. Comparar sus parámetros con los del método de Smith (módulo 2).

## Ejercicios propuestos
1. Crea en TIA Portal el FB «Motor» con confirmación de marcha y falla por discrepancia a 5 s; instáncialo dos veces.
2. Repite `u07_pid_compact.py` con un período PWM de 10 s y busca a partir de qué período el rizado supera 2 °C.
3. Agrega a `u06_s7_memoria.py` un ejemplo de UDINT y compara su rango con DINT.
4. Pon en PLCSIM el lazo de nivel y compara los parámetros que da la optimización inicial con los del método de Smith.

## Lista de comprobación
- [ ] Sé crear un proyecto S7-1200, la tabla de variables y un DB.
- [ ] Distingo OB, FC, FB y DB, y sé dónde va cada parte del programa.
- [ ] Evito solapamientos de memoria y elijo el tipo de dato correcto.
- [ ] Escalo entradas y salidas analógicas y detecto fallas de señal.
- [ ] Configuro y pongo en servicio un PID_Compact en una interrupción cíclica.
- [ ] Hago una pantalla WinCC con mando, valores, tendencia y alarmas, y la pruebo con PLCSIM.

# Módulo 5. Automatización industrial con Rockwell (Logix y FactoryTalk)

> **Fuente:** unidades 8 y 9 del folleto (págs. 10–11). Los ejemplos de Python emulan el comportamiento de las instrucciones Logix. Los listados en Ladder son **esquemas para Studio 5000**: no se han probado aquí contra un controlador ni un emulador.

**Objetivo del módulo:** hacer en Rockwell lo mismo que en el módulo 4 con Siemens, y saber traducir entre ambos mundos (tags vs direcciones, bits de temporizador, unidades del PID).

**Sesiones:** 8 y 9 (mié 30-dic y lun 4-ene).

| Sesión | Unidad del folleto | Entregable de estudio propio |
|---|---|---|
| 8 | U8 Programación con PLC Rockwell | El mezclador por lotes reescrito en Studio 5000 (o en papel con instrucciones Logix) |
| 9 | U9 Control y supervisión con Rockwell | Lazo PID con los parámetros convertidos desde Siemens + pantalla FactoryTalk View |

---

## 1. Programación y automatización con PLC Rockwell (U8)

### 1.1 Teoría

**El ecosistema Rockwell Automation.**

| Pieza | Qué es |
|---|---|
| **Studio 5000 Logix Designer** | programación de ControlLogix y CompactLogix |
| **ControlLogix (1756, 5580)** | controlador modular de gama alta |
| **CompactLogix (5370, 5380)** | gama media, con E/S 5069 o 1769 |
| **Micro800 (Connected Components Workbench)** | gama baja, otro software |
| **FactoryTalk View ME / SE** | HMI de máquina (PanelView Plus) / SCADA de planta |
| **FactoryTalk Linx (antes RSLinx)** | drivers de comunicación |
| **FactoryTalk Logix Echo / Studio 5000 Logix Emulate** | emulación del controlador sin hardware |

**Arquitectura de controladores Allen-Bradley.** Chasis o carril con fuente, controlador y módulos de E/S. Las E/S remotas van por **EtherNet/IP** y cada módulo aparece en el árbol *I/O Configuration*. Los datos de E/S llegan como tags con estructura, por ejemplo `Local:1:I.Data.0` o `Local:3:I.Ch0Data`.

**Organización de proyectos.**
- **Tareas.** **Continua** (una sola, equivalente al OB1), **periódicas** (equivalen al OB30: para PID) y de **evento**.
- **Programas** dentro de cada tarea, con sus propios tags (*program-scoped*).
- **Rutinas** dentro de cada programa: la `MainRoutine` llama a las demás con `JSR`.
- **Tags de controlador** (*controller-scoped*): globales; los de E/S siempre lo son.

**Tags y variables de proceso.** Logix **no tiene direcciones absolutas**: todo es un tag con nombre y tipo.
- **Tipos básicos.** BOOL, SINT, INT, **DINT** (el tipo nativo: usarlo siempre que se pueda), REAL.
- **Tipos estructurados.** `TIMER` (.PRE, .ACC, .EN, .TT, .DN), `COUNTER` (.PRE, .ACC, .CU, .DN, .OV), `PID`.
- **UDT** (tipos de usuario, como un `struct`) y **AOI** (Add-On Instructions: bloques reutilizables con lógica propia, el equivalente a un FB de Siemens).
- **Alias.** Un nombre legible que apunta a una E/S: `Marcha` → `Local:1:I.Data.0`.

**Ladder en Rockwell: instrucciones básicas.**

| Logix | Significado | Siemens |
|---|---|---|
| `XIC` | examinar si cerrado (contacto NA) | `-| |-` |
| `XIO` | examinar si abierto (contacto NC) | `-|/|-` |
| `OTE` | bobina | `-( )-` |
| `OTL` / `OTU` | enclavar / desenclavar | `-(S)-` / `-(R)-` |
| `ONS` | un solo pulso (flanco) | `-|P|-` |
| `TON`, `TOF`, `RTO` | temporizadores (ms) | TON, TOF, TONR |
| `CTU`, `CTD`, `RES` | contadores y su reset | CTU, CTD, entrada R |
| `EQU NEQ GRT LES GEQ LEQ LIM` | comparadores | CMP, IN_RANGE |
| `MOV`, `CPT` | mover, calcular expresión | MOVE, CALCULATE |

**Marcha/paro en Logix (texto de renglón tal como lo muestra Studio 5000):**
```
BST XIC(Marcha) NXB XIC(Bomba) BND XIC(Paro_NC) XIC(Termico_NC) OTE(Bomba)
```
`BST … NXB … BND` es la rama en paralelo (marcha OR autorretención). Los paros, NC en el campo, se examinan con `XIC`, igual que en Siemens.

### 1.2 Ejemplo ejecutado: TON, RTO y CTU como estructuras

<details><summary><b>Código</b> (<code>modulo5/u08_logix_temporizadores.py</code>)</summary>

```python
"""U8 — Rockwell Logix: TON, RTO y CTU como estructuras con bits (EN, TT, DN, ACC, PRE)."""
from plc import TON_AB, RTO_AB, CTU_AB, TON

print("1) TON Timer_1 con PRE = 3000 ms; el renglón es verdadero de 1 a 5 s y de 6 a 7 s")
tmr = TON_AB(3000)
print(f"   {'t (s)':>5} {'renglón':>7} {'EN':>3} {'TT':>3} {'DN':>3} {'ACC':>5}")
for k in range(0, 17):
    t = k * 0.5
    rung = 1.0 <= t < 5.0 or 6.0 <= t < 7.0
    tmr(rung, 500)
    if k % 2 == 0 or t in (4.0, 4.5, 5.0):
        print(f"   {t:5.1f} {int(rung):>7} {int(tmr.EN):>3} {int(tmr.TT):>3} {int(tmr.DN):>3} {tmr.ACC:>5}")
print("   Entre 6 y 7 s el renglón vuelve a 1 pero ACC parte de 0: TON no acumula.")

print("\n2) RTO: horas de marcha de la bomba P-101 (aviso de mantenimiento a las 2 h simuladas)")
horas = RTO_AB(2 * 3600 * 1000)
marcha = [(0, 3000, True), (3000, 4200, False), (4200, 8400, True)]     # (desde s, hasta s, en marcha)
for t0, t1, en in marcha:
    for _ in range(int((t1 - t0) / 60)):
        horas(en, 60_000)
    print(f"   {t0:5d}–{t1:5d} s bomba {'en marcha' if en else 'parada   '} -> ACC = {horas.ACC / 3.6e6:4.2f} h, DN = {int(horas.DN)}")
horas.RES()
print(f"   Tras el mantenimiento: RES -> ACC = {horas.ACC}, DN = {int(horas.DN)}")

print("\n3) CTU de cajas con PRE = 12 y reinicio por RES")
cnt = CTU_AB(12)
sensor = [k % 2 == 1 for k in range(30)]                                   # 15 flancos
for s in sensor:
    cnt(s)
print(f"   15 pulsos -> ACC = {cnt.ACC}, DN = {int(cnt.DN)} (DN se activa en 12 y el contador sigue contando)")
cnt.RES()
print(f"   RES -> ACC = {cnt.ACC}, DN = {int(cnt.DN)}")

print("\n4) El mismo temporizador en los dos mundos")
siemens, rockwell = TON(3.0), TON_AB(3000)
for k in range(8):
    siemens(True, 0.5), rockwell(True, 500)
print(f"   Siemens TON (IEC, instancia en un DB): PT = T#3S, ET = {siemens.et:.1f} s, Q = {int(siemens.q)}")
print(f"   Rockwell TON (tag tipo TIMER):          PRE = {rockwell.PRE}, ACC = {rockwell.ACC}, DN = {int(rockwell.DN)}")
equiv = [("Q", ".DN"), ("ET", ".ACC (ms, DINT)"), ("PT", ".PRE (ms, DINT)"), ("IN (entrada)", ".EN (refleja el renglón)"),
         ("— (no existe)", ".TT (temporizando)"), ("TONR (S7-1200/1500)", "RTO"), ("R de CTU", "instrucción RES aparte")]
for s, r in equiv:
    print(f"   {s:22} <-> {r}")
```

</details>

**Salida real**

```text
1) TON Timer_1 con PRE = 3000 ms; el renglón es verdadero de 1 a 5 s y de 6 a 7 s
   t (s) renglón  EN  TT  DN   ACC
     0.0       0   0   0   0     0
     1.0       1   1   1   0   500
     2.0       1   1   1   0  1500
     3.0       1   1   1   0  2500
     4.0       1   1   0   1  3000
     4.5       1   1   0   1  3000
     5.0       0   0   0   0     0
     6.0       1   1   1   0   500
     7.0       0   0   0   0     0
     8.0       0   0   0   0     0
   Entre 6 y 7 s el renglón vuelve a 1 pero ACC parte de 0: TON no acumula.

2) RTO: horas de marcha de la bomba P-101 (aviso de mantenimiento a las 2 h simuladas)
       0– 3000 s bomba en marcha -> ACC = 0.83 h, DN = 0
    3000– 4200 s bomba parada    -> ACC = 0.83 h, DN = 0
    4200– 8400 s bomba en marcha -> ACC = 2.00 h, DN = 1
   Tras el mantenimiento: RES -> ACC = 0, DN = 0

3) CTU de cajas con PRE = 12 y reinicio por RES
   15 pulsos -> ACC = 15, DN = 1 (DN se activa en 12 y el contador sigue contando)
   RES -> ACC = 0, DN = 0

4) El mismo temporizador en los dos mundos
   Siemens TON (IEC, instancia en un DB): PT = T#3S, ET = 3.0 s, Q = 1
   Rockwell TON (tag tipo TIMER):          PRE = 3000, ACC = 3000, DN = 1
   Q                      <-> .DN
   ET                     <-> .ACC (ms, DINT)
   PT                     <-> .PRE (ms, DINT)
   IN (entrada)           <-> .EN (refleja el renglón)
   — (no existe)          <-> .TT (temporizando)
   TONR (S7-1200/1500)    <-> RTO
   R de CTU               <-> instrucción RES aparte
```

**Cómo leer la salida**
- **TON.** **EN** copia el renglón, **TT** está en 1 mientras cuenta y **DN** se activa al llegar a PRE. Si el renglón cae, ACC vuelve a 0.
- **RTO.** Conserva ACC con la bomba parada: es el temporizador de horas de marcha. Solo `RES` lo pone a cero, normalmente desde un botón «mantenimiento hecho» en el HMI.
- **CTU.** Sigue contando después de DN; quien usa el contador decide qué hacer al llegar a PRE.
- **Tabla final.** Es el «diccionario» Siemens ↔ Rockwell para temporizadores.

**Desarrollo de secuencias automáticas.** Es la misma máquina de estados del módulo 3, con un tag DINT `Etapa`:
```
EQU(Etapa,1) XIC(LSH_A) MOV(2,Etapa)          // transición 1 → 2
EQU(Etapa,1) XIO(XV_B) XIO(XV_Sal) OTE(XV_A)   // acción de la etapa 1
EQU(Etapa,3) TON(T_Mezcla,10000,0)             // temporizador de la etapa 3
EQU(Etapa,3) XIC(T_Mezcla.DN) MOV(4,Etapa)     // transición 3 → 4
```

**Control de motores y dispositivos.** Se hace con una **AOI «Motor»**, con los mismos parámetros que el FB de Siemens (orden, confirmación, falla por discrepancia, horas de marcha con RTO). Rockwell publica además la biblioteca **PlantPAx** con AOI estándar de motor, válvula y PID, y sus faceplates.

**Monitoreo y diagnóstico del controlador.**
- **Online:** los renglones verdes son los que conducen. Se pueden editar en línea (*online edits*) con prueba y aceptación.
- **Fallas mayores y menores:** pestaña *Major/Minor Faults* del controlador. Una falla mayor (por ejemplo un índice fuera de rango) detiene el programa.
- **Instrucción `GSV`** para leer el estado del controlador y de los módulos desde el programa.
- **Trends** del propio Studio 5000.
- **Forzados:** permitidos, pero señalados con un indicador. Nunca se dejan forzados al irse.

---

## 2. Control y supervisión industrial con Rockwell (U9)

### 2.1 Teoría

**Procesamiento de señales digitales y analógicas.** En los módulos analógicos modernos (5069-IF8, 1756-IF8I) el escalamiento se configura **en el propio módulo**: cada canal entrega un REAL en unidades de ingeniería, con bits de estado (`Ch0Fault`, `Ch0Underrange`, `Ch0Overrange`). Si el módulo entrega cuentas, se usa **`SCP`** (*Scale with Parameters*), una sola instrucción lineal.

**Escalamiento e integración de sensores y actuadores.** Es igual que en Siemens: validar la señal (bits de falla) **antes** de usarla y llevar el PID a manual o a un valor seguro si el transmisor falla.

**Implementación de lazos PID.** Hay dos instrucciones:
- **`PID`.** Disponible en Ladder. Se elige ecuación **dependiente** (ISA: Kc, Ti, Td) o **independiente** (Kp, Ki, Kd). En la dependiente, Ti y Td van en **minutos**.
- **`PIDE`** (*enhanced*). Disponible en diagrama de bloques (FBD) y texto estructurado. Es la recomendada para procesos: mejor manejo de modos, antiwindup y autotuning. También tiene forma dependiente e independiente.
- La instrucción se ejecuta en una **tarea periódica** cuyo período coincide con el tiempo de muestreo del PID.

**El problema de las unidades.** Siemens expresa Ti y Td en **segundos**. Rockwell, en la forma dependiente, en **minutos**. En la forma independiente, Ki y Kd llevan Kc incorporada. Convertir mal es el error más frecuente al migrar un lazo. **Verificar siempre las unidades exactas en la ayuda de la instrucción de la versión instalada**: `PID` y `PIDE` no usan las mismas.

### 2.2 Ejemplo ejecutado: SCP y conversión de parámetros PID

<details><summary><b>Código</b> (<code>modulo5/u09_formas_pid.py</code>)</summary>

```python
"""U9 — Escalamiento con SCP y conversión de parámetros PID entre Siemens y Rockwell."""
from plc import scp, FOPDT, PID

print("1) SCP: transmisor de presión PT-201, 0–10 bar, módulo configurado en cuentas 0..32767")
for raw in (0, 8192, 16384, 32767):
    print(f"   raw {raw:5d} -> {scp(raw, 0, 32767, 0.0, 10.0):6.3f} bar")
print("   Con módulos 1756/5069 se suele escalar en la propia configuración del módulo")
print("   (canal en unidades de ingeniería) y SCP queda para casos especiales.")

# Parámetros en la forma estándar (ISA, «dependiente»): Kc, Ti, Td
KC, TI_S, TD_S = 2.4, 90.0, 15.0
print("\n2) Un mismo controlador escrito en tres formas")
print(f"   Siemens PID_Compact (estándar):  Gain = {KC},  Ti = {TI_S} s,  Td = {TD_S} s")
print(f"   Rockwell PIDE dependiente:       Gain = {KC},  Ti = {TI_S / 60:.3f} min,  Td = {TD_S / 60:.3f} min")
ki_s, kd_s = KC / TI_S, KC * TD_S
print(f"   Forma independiente (paralela):  Kp = {KC},  Ki = Kc/Ti = {ki_s:.4f} 1/s = {ki_s * 60:.3f} 1/min,  "
      f"Kd = Kc·Td = {kd_s:.1f} s = {kd_s / 60:.3f} min")
print("   Errores típicos: Ti en segundos donde el bloque espera minutos -> integral 60 veces más lenta;")
print("   Ti en minutos (1.5) donde espera segundos -> integral 60 veces más rápida.")


class PIDParalelo:
    """u = Kp·e + Ki·∫e dt − Kd·d(PV)/dt (derivada sobre la PV, sin filtro para comparar)."""
    def __init__(self, kp, ki, kd, dt):
        self.kp, self.ki, self.kd, self.dt, self.i, self.pv_ant = kp, ki, kd, dt, 0.0, None

    def __call__(self, sp, pv):
        if self.pv_ant is None:
            self.pv_ant = pv
        e = sp - pv
        inc = self.ki * e * self.dt
        u = self.kp * e + self.i + inc - self.kd * (pv - self.pv_ant) / self.dt
        if 0.0 <= u <= 100.0:
            self.i += inc
        self.pv_ant = pv
        return min(max(u, 0.0), 100.0)


def lazo(ctrl):
    p = FOPDT(0.9, 150.0, 20.0, 1.0, y0=40.0, u0=40.0)
    ys = []
    for _ in range(900):
        ys.append(p.paso(ctrl(55.0, p.y)))
    return ys


y_std = lazo(PID(KC, TI_S, TD_S, dt=1.0, n=1e9))         # n muy grande = sin filtro derivativo
y_par = lazo(PIDParalelo(KC, ki_s, kd_s, 1.0))
y_mal = lazo(PIDParalelo(KC, KC / (TI_S / 60), kd_s, 1.0))  # Ti = 1.5 (minutos) cargado como si fueran segundos
dif = max(abs(a - b) for a, b in zip(y_std, y_par))
print(f"\n3) Verificación en un lazo simulado (SP 40 -> 55):")
print(f"   máxima diferencia entre forma estándar y paralela convertida: {dif:.2e} (iguales)")
print(f"   sobreimpulso con la conversión correcta: {max(y_std) - 55:5.2f}")
print(f"   sobreimpulso con Ti mal convertido:      {max(y_mal) - 55:5.2f}  <- integral 60 veces más fuerte")
```

</details>

**Salida real**

```text
1) SCP: transmisor de presión PT-201, 0–10 bar, módulo configurado en cuentas 0..32767
   raw     0 ->  0.000 bar
   raw  8192 ->  2.500 bar
   raw 16384 ->  5.000 bar
   raw 32767 -> 10.000 bar
   Con módulos 1756/5069 se suele escalar en la propia configuración del módulo
   (canal en unidades de ingeniería) y SCP queda para casos especiales.

2) Un mismo controlador escrito en tres formas
   Siemens PID_Compact (estándar):  Gain = 2.4,  Ti = 90.0 s,  Td = 15.0 s
   Rockwell PIDE dependiente:       Gain = 2.4,  Ti = 1.500 min,  Td = 0.250 min
   Forma independiente (paralela):  Kp = 2.4,  Ki = Kc/Ti = 0.0267 1/s = 1.600 1/min,  Kd = Kc·Td = 36.0 s = 0.600 min
   Errores típicos: Ti en segundos donde el bloque espera minutos -> integral 60 veces más lenta;
   Ti en minutos (1.5) donde espera segundos -> integral 60 veces más rápida.

3) Verificación en un lazo simulado (SP 40 -> 55):
   máxima diferencia entre forma estándar y paralela convertida: 1.63e-10 (iguales)
   sobreimpulso con la conversión correcta:  0.56
   sobreimpulso con Ti mal convertido:       6.53  <- integral 60 veces más fuerte
```

**Cómo leer la salida**
- **Equivalencia exacta.** La forma estándar y la paralela, bien convertidas, dan la **misma** respuesta (diferencia de 1e-10, error numérico de redondeo). Son el mismo controlador escrito de dos maneras.
- **Unidades mal cargadas.** Con Ti en minutos cargado como si fueran segundos, el sobreimpulso pasa de 0.6 a 6.5 unidades y el lazo oscila. El lazo «funciona», así que el error se descubre tarde.

**Introducción a FactoryTalk View.**
- **ME** (Machine Edition). Aplicación para un PanelView Plus, con una sola estación.
- **SE** (Site Edition). SCADA cliente-servidor para planta, con servidores HMI, de datos y de alarmas.
- **Comunicación.** FactoryTalk Linx crea un **acceso directo** (*shortcut*) al controlador y las pantallas leen los tags Logix **por nombre**, sin tabla de direcciones intermedia. Es una ventaja práctica sobre los sistemas por direcciones.

**Creación de interfaces HMI e integración PLC-HMI.**
- Pantallas con objetos enlazados a tags (`{::[PLC]Program:Tanque.Nivel}`).
- **Global objects / faceplates** reutilizables: un faceplate de motor sirve para todos los motores, enlazado a cada instancia de la AOI.
- Alarmas de tag (digitales y analógicas) o alarmas basadas en el controlador (instrucciones `ALMD`/`ALMA`, que evalúan la alarma en el propio PLC con marca de tiempo exacta).
- Tendencias y registro de datos (*data log*).

**Aplicación integrada (sesión 9).** El mismo tanque de los módulos anteriores en Logix:
- tarea periódica de 100 ms con PIDE de nivel,
- AOI de bomba,
- alarmas ALMA para LAH y LAL,
- pantalla FactoryTalk View ME con sinóptico, faceplate del PID y tendencia.

---

## Conexión con la maestría
- **M8.** El proyecto final M8 «Del campo al ERP» admite cualquier marca de PLC. Saber traducir entre Siemens y Rockwell permite reutilizar la lógica. Ver [[proyecto-final-m8-integrador]].
- **Ingeniería eléctrica (tu formación de base).** Rockwell domina en Norteamérica y en minería; Siemens, en Europa y Latinoamérica. En subestaciones conviven con IEC 61850, que no está en este programa.

## Ejercicios propuestos
1. Reescribe la secuencia del mezclador completa en texto de renglón Logix, con la etapa de falla del módulo 3.
2. Convierte un PID de Siemens (Ganancia 1.8, Ti 45 s, Td 0) a PIDE dependiente e independiente; verifica la equivalencia modificando `u09_formas_pid.py`.
3. Diseña una AOI «Válvula on/off» con finales de carrera abierta/cerrada y falla por tiempo de carrera.
4. Explica con tus palabras por qué Logix recomienda DINT en lugar de INT.

## Lista de comprobación
- [ ] Explico tareas, programas, rutinas y el alcance de los tags.
- [ ] Programo en Ladder Logix con XIC/XIO/OTE/OTL/OTU/ONS, temporizadores y contadores.
- [ ] Sé qué significan EN, TT, DN y ACC, y cuándo usar RTO y RES.
- [ ] Escalo con SCP o en la configuración del módulo y uso los bits de falla del canal.
- [ ] Convierto parámetros PID entre Siemens y Rockwell sin equivocarme de unidades.
- [ ] Hago una pantalla FactoryTalk View con faceplates y alarmas.

# Módulo 3. Programación y automatización con PLC

> **Fuente:** unidad 5 del folleto (pág. 7). Es independiente de la marca: lo que se aprende aquí vale igual para Siemens (módulo 4) y Rockwell (módulo 5). Los ejemplos usan `plc.py`; la salida es la real.

**Objetivo del módulo:** entender cómo «piensa» un PLC (el ciclo de scan) y programar en Ladder los patrones que resuelven el 80 % de la automatización: enclavamientos, temporizadores, contadores, comparadores y secuencias.

**Sesión:** 5 (lun 21-dic).

---

## 1. Arquitectura y funcionamiento de un PLC

### 1.1 Teoría

**CPU, memoria, módulos y E/S.**
- **CPU.** Ejecuta el programa y gestiona las comunicaciones.
- **Memoria.** De carga (el proyecto), de trabajo (lo que se ejecuta) y remanente (valores que sobreviven a un corte de energía: contadores de producción, horas de marcha).
- **Módulos de E/S.** Digitales (24 V DC, sumidero o fuente) y analógicos (corriente, tensión, RTD, termopar). Pueden ser locales o remotos (E/S distribuidas por red: módulo 6).
- **Fuente.** 24 V DC para el PLC y los sensores, idealmente separada de la de las cargas.

**Ciclo de funcionamiento (scan).**

```
 ┌─► 1. leer entradas → imagen de proceso de entradas (PII / I)
 │   2. ejecutar el programa de arriba abajo, renglón por renglón
 │   3. escribir la imagen de salidas (PIQ / Q) → salidas físicas
 │   4. comunicaciones y diagnóstico
 └── (vuelve; un ciclo típico dura 1–20 ms; el watchdog vigila que no se pase del máximo)
```

Tres consecuencias que hay que tener presentes:
- **Pulsos perdidos.** Un pulso de entrada más corto que el ciclo puede no verse nunca. Para eso existen los contadores rápidos (HSC) y las interrupciones.
- **Orden de los renglones.** Durante el ciclo la imagen de entradas está congelada, pero las marcas y salidas internas se actualizan al instante. Por eso el orden de los renglones cambia el resultado.
- **Doble bobina.** Si dos renglones escriben la misma salida, gana el último. El PLC no da error.

**Lenguajes IEC 61131-3.**

| Lenguaje | Tipo | Para qué |
|---|---|---|
| **LD** (Ladder) | gráfico | lógica discreta, enclavamientos; lo lee un electricista |
| **FBD** (bloques) | gráfico | control continuo, bloques reutilizables |
| **ST / SCL** (texto estructurado) | texto | cálculos, bucles, manejo de datos |
| **SFC** (GRAFCET) | gráfico | secuencias por etapas y transiciones |
| IL | texto | obsoleto en la 3.ª edición |

### 1.2 Ejemplo ejecutado: el ciclo de scan en acción

<details><summary><b>Código</b> (<code>modulo3/u05_ciclo_scan.py</code>)</summary>

```python
"""U5 — El ciclo de scan: imagen de proceso, pulsos perdidos, orden de los renglones
y la «doble bobina»."""
import random

print("1) Un pulso más corto que el ciclo de scan puede perderse")
random.seed(1)
SCAN = 20.0                                     # ms
for ancho in (5, 10, 15, 25):
    perdidos = 0
    for _ in range(10000):
        inicio = random.uniform(0, SCAN)        # fase aleatoria respecto a la lectura de entradas
        # las entradas se leen en t = 0, 20, 40...; el pulso se ve si cubre algún instante de lectura
        if not any(inicio <= k * SCAN < inicio + ancho for k in range(1, 4)):
            perdidos += 1
    teo = max(0.0, 1 - ancho / SCAN)
    print(f"   pulso de {ancho:2d} ms, scan 20 ms -> perdidos {perdidos / 100:5.1f} % (teoría {teo:5.1%})")
print("   Solución: entradas rápidas (HSC), alarmas de proceso/OB de interrupción, o alargar el pulso.")


def ciclo(programa, entradas, memoria):
    """Un scan: 1) copiar entradas a la imagen (PII); 2) ejecutar; 3) copiar la imagen a las salidas."""
    pii = dict(entradas)                         # la imagen no cambia durante el ciclo
    piq = {}
    programa(pii, piq, memoria)
    return piq


print("\n2) El orden de los renglones importa: un renglón ve el valor que dejó el anterior")


def programa_a(i, q, m):                          # renglón 1 usa M0.0 ANTES de que el renglón 2 lo escriba
    q["Q0.0"] = m.get("M0.0", False)
    m["M0.0"] = i["I0.0"]


def programa_b(i, q, m):                          # mismo código con los renglones invertidos
    m["M0.0"] = i["I0.0"]
    q["Q0.0"] = m.get("M0.0", False)


for nombre, prog in (("A (lee y luego escribe)", programa_a), ("B (escribe y luego lee)", programa_b)):
    mem, salidas = {}, []
    for entrada in (False, True, True, False, False):
        salidas.append(int(ciclo(prog, {"I0.0": entrada}, mem)["Q0.0"]))
    print(f"   Programa {nombre}: I0.0 = 0 1 1 0 0 -> Q0.0 = {' '.join(map(str, salidas))}")
print("   El programa A responde un ciclo tarde: a 20 ms de scan es invisible, pero en una")
print("   secuencia rápida o con contadores puede producir errores difíciles de encontrar.")

print("\n3) Doble bobina: dos renglones escriben la misma salida; gana el último")


def doble_bobina(i, q, m):
    q["Q0.1"] = i["marcha_local"]               # renglón 5
    q["Q0.1"] = i["marcha_remota"]              # renglón 40 (otro programador, otro día)


for loc, rem in ((1, 0), (0, 1), (1, 1)):
    q = ciclo(doble_bobina, {"marcha_local": bool(loc), "marcha_remota": bool(rem)}, {})
    print(f"   local = {loc}, remota = {rem} -> bomba = {int(q['Q0.1'])}")
print("   Con local = 1 la bomba NO arranca: el renglón 40 la sobrescribe. Regla: cada salida")
print("   se escribe en un solo lugar (q = local OR remota). TIA Portal lo advierte en las")
print("   referencias cruzadas; el PLC lo acepta sin error.")
```

</details>

**Salida real**

```text
1) Un pulso más corto que el ciclo de scan puede perderse
   pulso de  5 ms, scan 20 ms -> perdidos  74.9 % (teoría 75.0%)
   pulso de 10 ms, scan 20 ms -> perdidos  49.4 % (teoría 50.0%)
   pulso de 15 ms, scan 20 ms -> perdidos  25.0 % (teoría 25.0%)
   pulso de 25 ms, scan 20 ms -> perdidos   0.0 % (teoría  0.0%)
   Solución: entradas rápidas (HSC), alarmas de proceso/OB de interrupción, o alargar el pulso.

2) El orden de los renglones importa: un renglón ve el valor que dejó el anterior
   Programa A (lee y luego escribe): I0.0 = 0 1 1 0 0 -> Q0.0 = 0 0 1 1 0
   Programa B (escribe y luego lee): I0.0 = 0 1 1 0 0 -> Q0.0 = 0 1 1 0 0
   El programa A responde un ciclo tarde: a 20 ms de scan es invisible, pero en una
   secuencia rápida o con contadores puede producir errores difíciles de encontrar.

3) Doble bobina: dos renglones escriben la misma salida; gana el último
   local = 1, remota = 0 -> bomba = 0
   local = 0, remota = 1 -> bomba = 1
   local = 1, remota = 1 -> bomba = 1
   Con local = 1 la bomba NO arranca: el renglón 40 la sobrescribe. Regla: cada salida
   se escribe en un solo lugar (q = local OR remota). TIA Portal lo advierte en las
   referencias cruzadas; el PLC lo acepta sin error.
```

**Cómo leer la salida**
- Un pulso de 5 ms con un scan de 20 ms se pierde el 75 % de las veces: la simulación coincide con la teoría $1 - w/T$. Un encoder o un sensor de botellas rápido **no** va a una entrada normal.
- El programa A responde un ciclo tarde. No es un error grave, pero en una secuencia puede hacer que un contador cuente de más o de menos.
- La doble bobina es el error más común de quien empieza. La regla: **cada salida se escribe en un solo renglón**, combinando las condiciones con OR.

---

## 2. Programación en Ladder

### 2.1 Teoría

**Contactos, bobinas y operaciones lógicas.**
- `--| |--` es un contacto NA: deja pasar si el bit es 1. `--|/|--` es un contacto NC: deja pasar si el bit es 0. Contactos en serie forman un AND, en paralelo un OR.
- `--( )--` es una bobina: escribe el resultado del renglón. `--(S)--` y `--(R)--` son set y reset (enclavan). `--(P)--` o `R_TRIG` detectan un flanco.
- **Cuidado con el paro NC:** en el campo el pulsador de paro es **NC**, así que el PLC lee 1 en reposo. En el programa se usa un contacto **NA** de esa entrada. Es la confusión clásica.

**Marcha/paro con autorretención (el renglón más importante):**

```
      Marcha        Paro(NC)   Térmico(NC)   Bomba
 ──┬──| |──┬────────| |────────| |──────────( )──
   │       │
   └──| |──┘
      Bomba
```

**Temporizadores, contadores y comparadores.**

| Instrucción | Qué hace | Uso típico |
|---|---|---|
| **TON** | Q = 1 cuando IN lleva PT en 1 | filtrar un sensor, retardo de arranque |
| **TOF** | Q sigue en 1 un tiempo PT después de que IN cae | ventilador que sigue tras apagar |
| **TP** | pulso de duración fija | impulso a una electroválvula |
| **TONR / RTO** | acumula tiempo aunque IN caiga | horas de marcha para mantenimiento |
| **CTU / CTD / CTUD** | cuentan flancos | piezas, lotes, ciclos |
| **CMP** (==, <>, >, <) | comparan valores | nivel > 80 % → alarma; contador = 12 → caja llena |

**Enclavamientos e interbloqueos.**
- **Permisivos.** Condiciones para *arrancar*: nivel mínimo antes de la bomba (protección contra marcha en seco).
- **Disparos.** Condiciones que *paran*: térmico, nivel muy alto.
- **Interbloqueos entre equipos.** Dos válvulas que no se abren a la vez; giro izquierda y derecha.
- Lo crítico para las personas va por un **relé de seguridad** o un PLC de seguridad, no solo por el programa.

**Diseño de secuencias automáticas.** El método robusto es la **máquina de estados** (GRAFCET/SFC):
1. Numerar las **etapas**; solo una está activa a la vez.
2. Cada etapa tiene **acciones** (qué salidas activa).
3. Entre etapas hay **transiciones** (condición para avanzar).
4. Se programa en dos bloques separados: primero las transiciones (que actualizan la etapa) y después las acciones (que dependen solo de la etapa). Así cada salida queda escrita en un solo lugar.
5. Se agregan un modo automático/manual, un paro de emergencia que lleva a la etapa 0 y un contador de lotes.

**Desarrollo de aplicaciones con motores, bombas y actuadores.** Las aplicaciones típicas son:
- Bomba con alternancia (dos bombas que se turnan por horas de marcha).
- Arranque de motores escalonado (para no sumar picos de corriente).
- Cinta transportadora con conteo y paro por atasco (temporizador de vigilancia: si el sensor no cambia en T segundos, falla).
- Válvula con supervisión de posición (orden de abrir sin confirmación en 10 s es una falla).

### 2.2 Ejemplo ejecutado: secuencia de un tanque mezclador por lotes

<details><summary><b>Código</b> (<code>modulo3/u05b_secuencia.py</code>)</summary>

```python
"""U5 — Secuencia automática (estilo GRAFCET) de un tanque mezclador por lotes.
Etapas: 0 espera -> 1 llenar A -> 2 llenar B -> 3 mezclar -> 4 vaciar -> 0.
Enclavamientos: nunca dos válvulas abiertas a la vez; el agitador solo con nivel > 30 %.
Un contador detiene la planta tras 3 lotes."""
from plc import TON, CTU, RS

DT = 0.5                                     # s (ciclo del ejemplo)
nivel = 0.0                                  # %
etapa = 0
t_mezcla, lotes, en_marcha = TON(10.0), CTU(3), False
anterior, t = None, 0.0
eventos = []

while t < 400:
    pulsador = 5.0 <= t < 6.0                    # el operador pulsa marcha una sola vez
    en_marcha = RS(pulsador, lotes.q, en_marcha) # modo automático enclavado hasta completar 3 lotes
    emergencia = False
    lsh_a, lsh_b, lsl = nivel >= 40, nivel >= 80, nivel <= 2  # interruptores de nivel

    fin_lote = etapa == 4 and lsl                # se evalúa ANTES de cambiar de etapa

    # ── transiciones (se evalúan con las entradas de ESTE ciclo) ──
    if emergencia:
        etapa = 0
    elif etapa == 0 and en_marcha and not lotes.q:
        etapa = 1
    elif etapa == 1 and lsh_a:
        etapa = 2
    elif etapa == 2 and lsh_b:
        etapa = 3
    elif etapa == 3 and t_mezcla.q:
        etapa = 4
    elif etapa == 4 and lsl:
        etapa = 0

    # ── acciones de cada etapa ──
    xv_a = etapa == 1
    xv_b = etapa == 2
    xv_salida = etapa == 4
    agitador = etapa == 3 and nivel > 30          # enclavamiento de proceso
    t_mezcla(etapa == 3, DT)
    lotes(fin_lote)                               # cuenta un lote al terminar el vaciado

    assert xv_a + xv_b + xv_salida <= 1, "dos válvulas abiertas a la vez"

    # ── planta (simulada) ──
    nivel += (2.0 * xv_a + 1.5 * xv_b - 3.0 * xv_salida) * DT
    nivel = min(max(nivel, 0.0), 100.0)

    if etapa != anterior:
        eventos.append((t, etapa, nivel, lotes.cv))
        anterior = etapa
    t += DT

NOMBRES = {0: "espera", 1: "llenar A", 2: "llenar B", 3: "mezclar", 4: "vaciar"}
print(f"{'t (s)':>6}  {'etapa':10} {'nivel %':>7} {'lotes':>5}")
for t_ev, e, n, c in eventos:
    print(f"{t_ev:6.1f}  {e} {NOMBRES[e]:8} {n:7.1f} {c:5d}")
print(f"\nTras {t:.0f} s: contador CV = {lotes.cv}, PV = {lotes.pv} -> Q = {lotes.q}; el modo automático"
      " se desenclava (RS con prioridad al reset) y la planta queda en espera.")
print("Duración de un lote = llenar A 20 s + llenar B 26.7 s + mezclar 10 s + vaciar 26.7 s ≈ 83 s")
```

</details>

**Salida real**

```text
 t (s)  etapa      nivel % lotes
   0.0  0 espera       0.0     0
   5.0  1 llenar A     1.0     0
  25.0  2 llenar B    40.8     0
  52.0  3 mezclar     80.5     0
  62.0  4 vaciar      79.0     0
  88.5  0 espera       1.0     1
  89.0  1 llenar A     2.0     1
 108.5  2 llenar B    40.8     1
 135.5  3 mezclar     80.5     1
 145.5  4 vaciar      79.0     1
 172.0  0 espera       1.0     2
 172.5  1 llenar A     2.0     2
 192.0  2 llenar B    40.8     2
 219.0  3 mezclar     80.5     2
 229.0  4 vaciar      79.0     2
 255.5  0 espera       1.0     3

Tras 400 s: contador CV = 3, PV = 3 -> Q = True; el modo automático se desenclava (RS con prioridad al reset) y la planta queda en espera.
Duración de un lote = llenar A 20 s + llenar B 26.7 s + mezclar 10 s + vaciar 26.7 s ≈ 83 s
```

**Cómo leer la salida**
- Cada fila es un cambio de etapa. El nivel muestra qué interruptor disparó la transición: 40 % (LSH-A), 80 % (LSH-B), ≤ 2 % (LSL).
- `fin_lote` se evalúa **antes** de cambiar de etapa. La primera versión de este ejemplo lo evaluaba después y el contador nunca contaba, porque en el mismo ciclo la etapa ya había vuelto a 0. Es un error real del orden de ejecución, el mismo de la sección 1.
- El `assert` verifica en cada ciclo el interbloqueo de válvulas. En el PLC eso se hace con contactos NC cruzados en los renglones de las válvulas.
- El modo automático se enclava con **RS** y se suelta cuando el contador llega a 3: la planta queda en espera sin que nadie la pare.

**El mismo patrón en Ladder (esquema, válido para cualquier marca):**

```
 // Transición 1 → 2
 ──| Etapa=1 |──| LSH_A |──────────────────[MOV 2 → Etapa]──
 // Acción de la etapa 1 (único renglón que escribe XV_A)
 ──| Etapa=1 |──|/ XV_B |──|/ XV_SAL |─────────────( XV_A )──
```

---

## Conexión con la maestría
- **M6 (embebidos).** El ciclo de scan es un ejecutivo cíclico. En FreeRTOS se resuelve lo mismo con tareas periódicas y prioridades, y el análisis de tiempo de respuesta da el peor caso. Ver [[planificacion-tiempo-real-rta]].
- **M8.** El [[taller-6-plc-fisicos]] programó PLC reales; este módulo da el vocabulario para escribir la secuencia del proyecto final.
- **Tesis.** Las fases de un semáforo son una secuencia por etapas con temporizadores, y los conflictos entre movimientos son interbloqueos. Un controlador de tráfico es, en el fondo, un PLC con un SFC.

## Ejercicios propuestos
1. Agrega a `u05b_secuencia.py` un paro de emergencia en t = 150 s: ¿en qué etapa queda y qué pasa con el lote a medio hacer?
2. Agrega un temporizador de vigilancia: si en la etapa 1 el LSH-A no llega en 40 s, se va a la etapa de falla 9.
3. Escribe en Ladder (papel o TIA/Studio) la alternancia de dos bombas por horas de marcha.
4. Simula un pulso de 25 ms con un scan de 30 ms en `u05_ciclo_scan.py`.

## Lista de comprobación
- [ ] Explico las 4 fases del ciclo de scan y sus consecuencias.
- [ ] Escribo una marcha/paro con autorretención, térmico y paro NC.
- [ ] Elijo el temporizador correcto (TON, TOF, TP, TONR) para cada caso.
- [ ] Diseño una secuencia como máquina de estados, con transiciones y acciones separadas.
- [ ] Nunca escribo la misma bobina en dos lugares.

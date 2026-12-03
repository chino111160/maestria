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

{{run:modulo3/u05_ciclo_scan.py}}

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

{{run:modulo3/u05b_secuencia.py}}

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

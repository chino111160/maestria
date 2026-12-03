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

{{run:modulo4/u06_s7_memoria.py}}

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

{{run:modulo4/u07_pid_compact.py}}

{{fig:figs/u07_pid_compact.png}}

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

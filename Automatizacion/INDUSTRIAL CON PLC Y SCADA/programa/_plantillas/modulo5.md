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

{{run:modulo5/u08_logix_temporizadores.py}}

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

{{run:modulo5/u09_formas_pid.py}}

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

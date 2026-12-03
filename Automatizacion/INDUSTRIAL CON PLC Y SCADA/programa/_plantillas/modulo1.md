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

{{run:modulo1/u01_arquitectura.py}}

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

{{run:modulo1/u02_senales.py}}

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

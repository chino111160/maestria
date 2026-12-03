# Módulo 6. SCADA, redes industriales e Industria 4.0

> **Fuente:** unidades 10, 11 y 12 del folleto (págs. 12–14). Los ejemplos usan `plc.py`. El de Modbus abre un servidor y un cliente **TCP reales** en 127.0.0.1. La salida es la real.

**Objetivo del módulo:** llevar el proceso del módulo 4/5 a un sistema supervisado: SCADA con alarmas bien diseñadas e histórico, una red industrial dimensionada y diagnosticable, y los datos de planta disponibles para sistemas superiores (MES, nube) con OPC UA o MQTT.

**Sesiones:** 10 a 13 (mié 6-ene, lun 11-ene, mié 13-ene y lun 18-ene).

| Sesión | Unidad del folleto | Entregable de estudio propio |
|---|---|---|
| 10 | U10 Diseño y operación de sistemas SCADA | Filosofía de alarmas del tanque + configuración del histórico |
| 11 | U11 Redes industriales e integración PLC-SCADA | Mapa de registros Modbus y esquema de red con direcciones IP |
| 12 | U12 Integración de sistemas de automatización 4.0 | Arquitectura de datos campo → nube con OPC UA/MQTT |
| 13 | Proyecto integrador | Ejecución y defensa del integrador (sección 4) |

---

## 1. Diseño y operación de sistemas SCADA (U10)

### 1.1 Teoría

**Fundamentos y aplicaciones.** Un SCADA (*Supervisory Control And Data Acquisition*) **supervisa y registra**: muestra el estado de una o varias plantas, permite al operador cambiar setpoints y modos, gestiona alarmas, guarda históricos y genera reportes. **No reemplaza al PLC**: los lazos y los enclavamientos viven en el controlador.

Se usa en agua potable (captación, tratamiento y tanques de reserva de una empresa municipal), distribución eléctrica, oleoductos, alimentos y manufactura. Productos típicos: WinCC (Siemens), FactoryTalk View SE (Rockwell), AVEVA/Wonderware, Ignition.

**Arquitectura y componentes.**

```
 [PLC/RTU] ──red de control──► [Servidor SCADA: drivers + base de tags + alarmas + historian]
                                          │
                               red de supervisión
                                          │
                        [Clientes: estaciones de operación, web, reportes]
```
- **Drivers / servidor de E/S.** Hablan el protocolo del PLC (S7, EtherNet/IP, Modbus, OPC UA).
- **Base de datos de tags.** Cada tag tiene dirección, escala, unidades y ciclo de adquisición.
- **Servidor de alarmas** y **historian** (base de series de tiempo).
- **Redundancia.** Servidores en par activo/reserva en sistemas críticos.

**Relación entre sensores, PLC, HMI y SCADA.** El sensor mide; el PLC decide y actúa; el HMI opera localmente; el SCADA supervisa y registra todo. Un mismo dato (el nivel LT-101) recorre los cuatro.

**Adquisición y visualización.**
- **Por sondeo** (*polling*). El SCADA pregunta cada N segundos (Modbus, S7).
- **Por suscripción.** El servidor avisa cuando el valor cambia más que una banda muerta (OPC UA).
- **Clases de refresco.** No todo a 1 s: lo que se ve en pantalla, rápido; lo que se historiza, a su ritmo.

**Diseño de pantallas (ISA-101, HMI de alto desempeño).**
- **Jerarquía:** nivel 1, vista general de planta; nivel 2, área o unidad; nivel 3, equipo; nivel 4, diagnóstico.
- **Fondo gris y equipos en tonos neutros.** El **color se reserva para lo anormal** (rojo y amarillo para alarmas). Una pantalla «arcoíris» oculta lo importante.
- **Valores con contexto:** tendencia corta junto al número, rangos normales marcados, unidades siempre.

**Gestión de alarmas y eventos (ISA-18.2 / IEC 62682).**
- **Una alarma exige una acción del operador.** Si no hay acción, es un **evento**, que se registra pero no suena.
- Cada alarma tiene prioridad, causa, consecuencia y respuesta esperada. Esa es la **filosofía de alarmas** y su **racionalización**.
- **Herramientas contra el ruido:** banda muerta, retardo de activación y desactivación, supresión por estado (no alarmar «caudal bajo» con la bomba parada).
- **Estados:** normal → activa sin reconocer → activa reconocida → normal. Si la condición se va antes del acuse, queda «retornada sin reconocer».
- **Indicadores de desempeño (EEMUA 191 / ISA-18.2):**
  - alrededor de 1 alarma cada 10 min por operador es manejable;
  - más de 10 en 10 min es una **inundación**;
  - se vigilan también las alarmas que parpadean (*chattering*) y las que quedan activas días enteros (*stale*).

**Tendencias, registro e históricos.**
- Un **historian** guarda series de tiempo comprimidas: tiempo, valor y **calidad del dato** (Good, Bad, Uncertain).
- **Banda muerta (excepción):** guarda si el valor cambió más que X.
- **Puerta giratoria** (*swinging door*): guarda solo donde cambia la pendiente, con un error máximo garantizado. Es la compresión de los historiadores tipo PI.
- **Retención.** Datos crudos por meses y agregados (promedios horarios y diarios) por años.

**Supervisión y diagnóstico de procesos.** Comparar tendencias de causa y efecto, revisar la secuencia de eventos (SOE) ordenada por tiempo y generar reportes de turno: producción, paradas y alarmas.

### 1.2 Ejemplo ejecutado: alarmas que parpadean y estados ISA-18.2

<details><summary><b>Código</b> (<code>modulo6/u10_alarmas.py</code>)</summary>

```python
"""U10 — Gestión de alarmas: alarmas que «parpadean» (chattering), banda muerta,
retardo y estados ISA-18.2."""
import math
import random
from plc import Alarma

random.seed(7)
DT = 1.0                                                  # s
# Nivel que ronda el límite de alarma alta (85 %) con ruido de medición
nivel = [84.0 + 1.5 * math.sin(2 * math.pi * k / 600) + random.gauss(0, 0.6) for k in range(3600)]

print("Nivel LT-101 rondando el límite LAH = 85 % durante 1 h, ruido de ±0.6 %\n")
print(f"{'Configuración':36} {'activaciones/h':>14}")
for nombre, banda, retardo in (("sin banda ni retardo", 0.0, 0.0), ("banda muerta 1 %", 1.0, 0.0),
                              ("retardo 10 s", 0.0, 10.0), ("banda 1 % + retardo 10 s", 1.0, 10.0)):
    a = Alarma("LAH-101", 85.0, "H", banda, retardo)
    n = sum(1 for pv in nivel if a.actualizar(pv, DT) == "ACTIVA")
    print(f"{nombre:36} {n:14d}")
print("Referencia ISA-18.2 / EEMUA 191: ~1 alarma cada 10 min por operador es manejable;")
print("más de 10 en 10 min es una «inundación de alarmas».")

print("\nEstados de una alarma (ISA-18.2) ante un ciclo completo")
a = Alarma("TAH-102", 90.0, "H", banda=2.0)
pasos = [("normal", 80), ("supera 90", 93), ("operador reconoce", None), ("baja a 89 (dentro de banda)", 89),
         ("baja a 87", 87), ("supera de nuevo", 95), ("retorna sin reconocer", 80), ("operador reconoce", None)]
for desc, pv in pasos:
    if pv is None:
        a.reconocer()
        ev = "—"
    else:
        ev = a.actualizar(pv, DT) or "—"
    print(f"   {desc:28} evento: {ev:8} estado: {a.estado}")
```

</details>

**Salida real**

```text
Nivel LT-101 rondando el límite LAH = 85 % durante 1 h, ruido de ±0.6 %

Configuración                        activaciones/h
sin banda ni retardo                            351
banda muerta 1 %                                 86
retardo 10 s                                     10
banda 1 % + retardo 10 s                          8
Referencia ISA-18.2 / EEMUA 191: ~1 alarma cada 10 min por operador es manejable;
más de 10 en 10 min es una «inundación de alarmas».

Estados de una alarma (ISA-18.2) ante un ciclo completo
   normal                       evento: —        estado: NORMAL
   supera 90                    evento: ACTIVA   estado: ACTIVA_NO_REC
   operador reconoce            evento: —        estado: ACTIVA_REC
   baja a 89 (dentro de banda)  evento: —        estado: ACTIVA_REC
   baja a 87                    evento: RETORNO  estado: NORMAL
   supera de nuevo              evento: ACTIVA   estado: ACTIVA_NO_REC
   retorna sin reconocer        evento: RETORNO  estado: RTN_NO_REC
   operador reconoce            evento: —        estado: NORMAL
```

**Cómo leer la salida**
- **Sin banda ni retardo.** Una alarma configurada «a lo bruto» se activa 351 veces en una hora: el operador deja de mirarla.
- **Con banda y retardo.** La banda de 1 % baja a 86 activaciones y el retardo de 10 s a 10; combinados, 8. El retardo es lo más eficaz contra el **ruido**; la banda, contra la **oscilación lenta** alrededor del límite.
- **Estados.** Bajar a 89 °C (dentro de la banda de 2 °C) **no** normaliza la alarma, y si retorna sin acuse queda «RTN_NO_REC» hasta que alguien la reconoce.

**Caso real en WinCC.** En un trabajo práctico de gestión de alarmas (S7-1200 con un panel TP900 Comfort) se ven los mismos estados con los nombres de Siemens:
1. Diez fallas activas: diez avisos en estado **E** (entrante).
2. Se pulsa «Restablecer alarmas», que quita la condición en el PLC. Los avisos de la categoría *Warnings* desaparecen; los de *Errors*, que exigen acuse, quedan en estado **ES** (entrante-saliente). Es el «RTN_NO_REC» de la salida anterior.
3. El operador **acusa** y la lista de activas queda vacía. El histórico conserva toda la secuencia y además los avisos de sistema del panel (conexión con el PLC, cambio a modo online).

La lección: **restablecer** (en el PLC) y **acusar** (en el HMI) son dos acciones distintas, y una alarma importante no debe desaparecer sin que alguien la haya visto. El botón de restablecer usa el evento *ActivarBitMientrasTeclaPulsada*: con *ActivarBit* el reset quedaría enclavado y bloquearía las alarmas nuevas.

### 1.3 Ejemplo ejecutado: compresión del histórico

<details><summary><b>Código</b> (<code>modulo6/u10b_historico.py</code>)</summary>

```python
"""U10 — Históricos: cuánto guardar. Banda muerta vs compresión «puerta giratoria»."""
import math
import random
import matplotlib.pyplot as plt
from plc import banda_muerta, puerta_giratoria, interpolar

random.seed(3)
# 8 h de temperatura muestreada cada segundo: rampa, meseta, perturbación y ruido
t = list(range(8 * 3600))
y = []
for s in t:
    base = 25 + min(s, 3600) / 3600 * 95                # rampa a 120 °C en 1 h
    if 4 * 3600 <= s < 4.5 * 3600:
        base -= 6 * math.sin(math.pi * (s - 4 * 3600) / 1800)   # perturbación (puerta abierta)
    y.append(base + random.gauss(0, 0.05))

print(f"Serie original: {len(y):,} muestras (8 h a 1 s)\n")
print(f"{'Método':28} {'puntos':>7} {'compresión':>10} {'error máx':>9}")
fig, axs = plt.subplots(1, 2, figsize=(9, 3.2), sharey=True)
for nombre, idx in (("banda muerta 0.2 °C", banda_muerta(t, y, 0.2)),
                    ("puerta giratoria 0.2 °C", puerta_giratoria(t, y, 0.2))):
    rec = interpolar(t, y, idx)
    err = max(abs(a - b) for a, b in zip(rec, y))
    print(f"{nombre:28} {len(idx):7,d} {len(y) / len(idx):9.0f}x {err:8.2f} °C")
    ax = axs[0] if "banda" in nombre else axs[1]
    ax.plot([v / 3600 for v in t], y, lw=0.4, color="0.6", label="original")
    ax.plot([t[i] / 3600 for i in idx], [y[i] for i in idx], "o-", ms=2, lw=0.8, label=f"guardado ({len(idx)})")
    ax.set_title(nombre, fontsize=9), ax.set_xlabel("h"), ax.legend(fontsize=7)
axs[0].set_ylabel("°C")
fig.tight_layout(), fig.savefig("figs/u10b_historico.png", dpi=110)
print("Figura: figs/u10b_historico.png")
print("\nLa banda muerta guarda cada vez que el valor cambia más de 0.2 °C; en una rampa eso es")
print("muchísimas veces. La puerta giratoria guarda solo donde cambia la PENDIENTE: una rampa")
print("recta se resume en sus dos extremos, con la misma tolerancia de error.")
```

</details>

**Salida real**

```text
Serie original: 28,800 muestras (8 h a 1 s)

Método                        puntos compresión error máx
banda muerta 0.2 °C              539        53x     0.38 °C
puerta giratoria 0.2 °C           16      1800x     0.31 °C
Figura: figs/u10b_historico.png

La banda muerta guarda cada vez que el valor cambia más de 0.2 °C; en una rampa eso es
muchísimas veces. La puerta giratoria guarda solo donde cambia la PENDIENTE: una rampa
recta se resume en sus dos extremos, con la misma tolerancia de error.
```

![u10b_historico](figs/u10b_historico.png)

**Cómo leer la salida**
- Con 8 h a 1 s salen 28 800 muestras. La puerta giratoria las reduce a 16 (1800 veces menos) con un error máximo de 0.31 °C. El ruido de ±0.05 °C hace que el error supere un poco los 0.2 nominales, porque la compresión no corrige el ruido.
- La banda muerta guarda 539 puntos con un error parecido: en una rampa, cada 0.2 °C es un registro.

---

## 2. Redes industriales e integración PLC-SCADA (U11)

### 2.1 Teoría

**Fundamentos.** Las redes industriales tienen requisitos que la red de oficina no tiene:
- **Determinismo:** el dato llega siempre en su ciclo.
- **Robustez:** ruido eléctrico, temperatura, vibración.
- **Disponibilidad:** anillos con recuperación en milisegundos.
- **Vida útil:** 15–20 años.

**Arquitectura de una red de automatización.**
- **Segmentación por niveles:** campo/control, supervisión y planta/empresa.
- **Switches gestionados industriales.** VLAN por área y **anillo** (MRP en PROFINET, DLR en EtherNet/IP) para tolerar un cable cortado.
- **Una DMZ y un firewall entre OT e IT** (modelo de zonas y conductos de IEC 62443; ver [[piramide-cim-y-modelo-purdue]]).

**Ethernet industrial.** Es el mismo Ethernet (IEEE 802.3) con conectores M12 o RJ45 industriales, switches de carril DIN y protocolos de aplicación encima.

**Comunicación entre PLC, HMI y SCADA.**
- PLC ↔ E/S remotas: cíclica, cada pocos ms.
- PLC ↔ HMI/SCADA: acíclica, cada 100 ms a varios segundos.
- PLC ↔ PLC: intercambio de datos, por ejemplo con PUT/GET, I-Device o tags producidos/consumidos.

| Protocolo | Fabricante / ecosistema | Cómo funciona | Configuración |
|---|---|---|---|
| **PROFINET** | Siemens (PI) | E/S cíclicas en tiempo real (RT, IRT) directamente sobre Ethernet; cada equipo tiene un **nombre de dispositivo**; tiempo de actualización por equipo | archivo **GSDML** del equipo |
| **EtherNet/IP** | Rockwell (ODVA) | protocolo **CIP** sobre TCP/UDP; mensajes **implícitos** (E/S cíclicas con un **RPI**) y **explícitos** (bajo demanda) | archivo **EDS** del equipo |
| **Modbus TCP** | abierto (todas las marcas) | cliente/servidor, puerto 502, sin tipos: solo bits y registros de 16 bits | un **mapa de registros** en documento |

**Modbus TCP en detalle.**
- **Trama** = cabecera MBAP (transacción, protocolo = 0, longitud, unidad) + PDU (función + datos).
- **Funciones:** 01/02 bits; 03/04 registros; 05/06 escribir uno; 15/16 escribir varios.
- **Respuesta de excepción:** función + 0x80 y un código (01 función ilegal, 02 dirección ilegal…).
- **Un REAL ocupa dos registros, y el orden de palabras no está normalizado** (ABCD vs CDAB). La notación 40001 corresponde a la dirección 0 en la trama.

**Intercambio de variables.** Se documenta **siempre** un mapa: tag, dirección, tipo, escala, sentido (lectura o escritura) y quién escribe. Cada variable tiene **un solo escritor**: la misma regla de la doble bobina, ahora en la red.

**Diagnóstico de problemas de conectividad.**
- **LED del puerto y del equipo** (BF/SF en Siemens, NS/MS en Rockwell).
- `ping` y `arp -a` para detectar **IP duplicada** o máscara mal puesta.
- En PROFINET, un **nombre de dispositivo** distinto al configurado es la causa número uno de «el equipo no levanta».
- En EtherNet/IP, el estado de la conexión en el árbol de E/S (*connection fault*, código de error).
- **Wireshark**, que decodifica S7comm, PROFINET, CIP y Modbus.
- Contadores de errores en los puertos del switch gestionado (CRC: cable o conector malo).

**Diseño de una red básica.**
- Plan de direcciones IP por área.
- VLAN de control separada de la de supervisión.
- Anillo en el nivel de campo y switches gestionados.
- Carga cíclica por debajo de ~50 % (sección 2.3).

### 2.2 Ejemplo ejecutado: Modbus TCP por dentro

<details><summary><b>Código</b> (<code>modulo6/u11_modbus.py</code>)</summary>

```python
"""U11 — Modbus TCP por dentro: tramas MBAP, funciones 03/06/16, excepciones y REAL en
dos registros. Servidor y cliente reales sobre TCP en 127.0.0.1."""
from plc import ServidorModbus, ClienteModbus, float_a_regs, regs_a_float, hexa

srv = ServidorModbus(n_regs=20)
srv.regs[0:2] = float_a_regs(2.37)               # nivel (m) como REAL en 40001-40002
srv.regs[2] = 1                                  # estado de la bomba en 40003
cli = ClienteModbus(srv.puerto, unidad=1)

print("1) Leer 3 registros de retención desde la dirección 0 (= 40001 en notación «Modicon»)")
regs = cli.leer(0, 3)
tx, rx = cli.ultima_trama
print(f"   petición  : {hexa(tx)}")
print("               tid=0001 proto=0000 largo=0006 unidad=01 | FC=03 inicio=0000 cantidad=0003")
print(f"   respuesta : {hexa(rx)}")
print(f"               FC=03 bytes=06 | {regs}")
print(f"   nivel = regs_a_float({regs[:2]}) = {regs_a_float(regs[:2]):.2f} m; bomba = {regs[2]}")

print("\n2) El mismo REAL leído con el orden de palabras equivocado (CDAB en vez de ABCD)")
print(f"   {regs_a_float(regs[:2], 'CDAB'):.4g}  <- típico al integrar equipos de marcas distintas")

print("\n3) Escribir un setpoint: FC16 (varios registros) con un REAL de 2.80 m en 40011-40012")
cli.escribir_varios(10, float_a_regs(2.80))
print(f"   petición  : {hexa(cli.ultima_trama[0])}")
print(f"   en el servidor: {regs_a_float(srv.regs[10:12]):.2f} m")

print("\n4) FC06 (un registro) y una excepción")
cli.escribir(2, 0)
print(f"   bomba := 0 -> servidor regs[2] = {srv.regs[2]}")
try:
    cli.leer(18, 5)
except IOError as e:
    print(f"   leer 5 registros desde 18 (solo hay 20): {e}")
    print(f"   respuesta : {hexa(cli.ultima_trama[1])}   (FC 03 + 0x80 = 0x83, código 02)")

cli.cerrar()
srv.shutdown()

print("\n5) Notación de direcciones (fuente frecuente de errores de «uno»)")
for area, rango, fc in (("Bobinas (coils)", "00001–09999", "01 leer / 05, 15 escribir"),
                        ("Entradas discretas", "10001–19999", "02 leer"),
                        ("Registros de entrada", "30001–39999", "04 leer"),
                        ("Registros de retención", "40001–49999", "03 leer / 06, 16 escribir")):
    print(f"   {area:24} {rango:12} FC {fc}")
print("   En la trama la dirección es la posición desde 0: 40001 -> 0, 40011 -> 10.")
```

</details>

**Salida real**

```text
1) Leer 3 registros de retención desde la dirección 0 (= 40001 en notación «Modicon»)
   petición  : 00 01 00 00 00 06 01 03 00 00 00 03
               tid=0001 proto=0000 largo=0006 unidad=01 | FC=03 inicio=0000 cantidad=0003
   respuesta : 00 01 00 00 00 09 01 03 06 40 17 AE 14 00 01
               FC=03 bytes=06 | [16407, 44564, 1]
   nivel = regs_a_float([16407, 44564]) = 2.37 m; bomba = 1

2) El mismo REAL leído con el orden de palabras equivocado (CDAB en vez de ABCD)
   -3.371e-11  <- típico al integrar equipos de marcas distintas

3) Escribir un setpoint: FC16 (varios registros) con un REAL de 2.80 m en 40011-40012
   petición  : 00 02 00 00 00 0B 01 10 00 0A 00 02 04 40 33 33 33
   en el servidor: 2.80 m

4) FC06 (un registro) y una excepción
   bomba := 0 -> servidor regs[2] = 0
   leer 5 registros desde 18 (solo hay 20): excepción Modbus 2: dirección ilegal
   respuesta : 00 04 00 00 00 03 01 83 02   (FC 03 + 0x80 = 0x83, código 02)

5) Notación de direcciones (fuente frecuente de errores de «uno»)
   Bobinas (coils)          00001–09999  FC 01 leer / 05, 15 escribir
   Entradas discretas       10001–19999  FC 02 leer
   Registros de entrada     30001–39999  FC 04 leer
   Registros de retención   40001–49999  FC 03 leer / 06, 16 escribir
   En la trama la dirección es la posición desde 0: 40001 -> 0, 40011 -> 10.
```

**Cómo leer la salida**
- **Petición.** Se lee byte a byte: `00 01` transacción, `00 00` protocolo, `00 06` bytes que siguen, `01` unidad, `03` función, `00 00` inicio, `00 03` cantidad.
- **REAL.** 2.37 en IEEE 754 es `40 17 AE 14`: los registros 16407 y 44564. Leído con las palabras invertidas da −3.4e−11, un valor absurdo que **no produce ningún error de comunicación**.
- **Excepción.** Pedir registros que no existen devuelve `83 02`: la función con el bit alto en 1, y «dirección ilegal».

### 2.3 Ejemplo ejecutado: carga de la red y capacidad de sondeo

<details><summary><b>Código</b> (<code>modulo6/u11b_carga_red.py</code>)</summary>

```python
"""U11 — Dimensionar una red de automatización: carga cíclica de PROFINET / EtherNet/IP
y capacidad de sondeo de un SCADA por Modbus TCP."""

ENLACE = 100e6                         # 100 Mbit/s


def bits_trama(datos_bytes):
    """Trama Ethernet en el cable: preámbulo+SFD 8 + cabecera 14 + datos (mín. 46) + FCS 4 + IFG 12."""
    return (8 + 14 + max(datos_bytes, 46) + 4 + 12) * 8


print("1) Carga cíclica de E/S distribuidas en el puerto del controlador")
print("   (Ethernet conmutada full duplex: cada equipo envía una trama por ciclo hacia el")
print("   controlador; se mide el sentido más cargado, equipos -> controlador)")
print(f"   {'red':20} {'equipos':>7} {'bytes E/S':>9} {'ciclo':>6} {'carga':>7}")
casos = [("PROFINET RT", 16, 32, 0.004), ("PROFINET RT", 64, 64, 0.002), ("PROFINET RT", 128, 100, 0.001),
         ("EtherNet/IP (RPI)", 30, 64, 0.010), ("EtherNet/IP (RPI)", 30, 64, 0.002)]
for red, n, datos, ciclo in casos:
    # PROFINET RT y EtherNet/IP llevan cabeceras propias (~10 y ~42 bytes sobre Ethernet)
    extra = 10 if "PROFINET" in red else 42
    bps = n * bits_trama(datos + extra) / ciclo
    print(f"   {red:20} {n:7d} {datos:9d} {ciclo * 1000:4.0f} ms {bps / ENLACE:6.1%}")
print("   Regla práctica: mantener la carga cíclica por debajo de ~50 % del enlace; en anillos")
print("   y con tráfico de diagnóstico/HMI se reserva el resto.")

print("\n2) ¿Cuántos tags puede sondear un SCADA por Modbus TCP?")
print("   Cada petición FC03 trae hasta 125 registros; el tiempo de ida y vuelta lo pone el equipo.")
print(f"   {'tags (registros)':>16} {'peticiones':>10} {'resp. 10 ms':>11} {'resp. 50 ms':>11}")
for tags in (100, 1000, 5000, 20000):
    pet = -(-tags // 125)
    print(f"   {tags:16,d} {pet:10d} {pet * 0.010:9.2f} s {pet * 0.050:9.2f} s")
print("   Con 20 000 registros y 50 ms por respuesta, un barrido secuencial tarda 8 s:")
print("   se agrupan direcciones contiguas, se reparten tags por clases de refresco (1 s / 10 s / 60 s)")
print("   o se cambia a un modelo por suscripción (OPC UA, MQTT) en vez de sondeo.")
```

</details>

**Salida real**

```text
1) Carga cíclica de E/S distribuidas en el puerto del controlador
   (Ethernet conmutada full duplex: cada equipo envía una trama por ciclo hacia el
   controlador; se mide el sentido más cargado, equipos -> controlador)
   red                  equipos bytes E/S  ciclo   carga
   PROFINET RT               16        32    4 ms   2.7%
   PROFINET RT               64        64    2 ms  28.7%
   PROFINET RT              128       100    1 ms 151.6%
   EtherNet/IP (RPI)         30        64   10 ms   3.5%
   EtherNet/IP (RPI)         30        64    2 ms  17.3%
   Regla práctica: mantener la carga cíclica por debajo de ~50 % del enlace; en anillos
   y con tráfico de diagnóstico/HMI se reserva el resto.

2) ¿Cuántos tags puede sondear un SCADA por Modbus TCP?
   Cada petición FC03 trae hasta 125 registros; el tiempo de ida y vuelta lo pone el equipo.
   tags (registros) peticiones resp. 10 ms resp. 50 ms
                100          1      0.01 s      0.05 s
              1,000          8      0.08 s      0.40 s
              5,000         40      0.40 s      2.00 s
             20,000        160      1.60 s      8.00 s
   Con 20 000 registros y 50 ms por respuesta, un barrido secuencial tarda 8 s:
   se agrupan direcciones contiguas, se reparten tags por clases de refresco (1 s / 10 s / 60 s)
   o se cambia a un modelo por suscripción (OPC UA, MQTT) en vez de sondeo.
```

**Cómo leer la salida**
- Una red típica (16 equipos a 4 ms) usa menos del 3 % del enlace. El cuello de botella casi nunca es el ancho de banda, sino el tiempo de ciclo del controlador y la configuración.
- **128 equipos a 1 ms** no caben en 100 Mbit/s: hay que segmentar en varias redes o subir el tiempo de actualización. El número sirve para saberlo en el diseño y no en la puesta en marcha.
- **Sondeo Modbus.** Escala mal: 20 000 registros a 50 ms por respuesta son 8 s por barrido. Es la razón práctica para pasar a OPC UA o MQTT por suscripción.

---

## 3. Integración de sistemas de automatización 4.0 (U12)

### 3.1 Teoría

**Evolución hacia Industria 4.0.** Del relé (1960) al PLC (1970), del SCADA (1980–90) a la integración con MES/ERP (2000). En 2011 aparece **Industria 4.0**: sistemas ciberfísicos, datos de planta disponibles para toda la empresa y la nube, y analítica sobre esos datos. Ver [[industria-4-0]].

**Integración instrumentación–PLC–HMI–SCADA.** Es lo construido en los módulos 1 a 6. La novedad 4.0 está en **qué se hace con el dato** después del SCADA.

**IIoT (Industrial Internet of Things).**
- Sensores y equipos conectados directamente o mediante un **gateway de borde** (*edge*).
- El gateway lee los PLC (S7, EtherNet/IP, Modbus, OPC UA), normaliza, filtra y publica.
- Los datos llevan **contexto**: unidades, calidad, activo al que pertenecen.

**Conectividad de equipos y activos.** Los equipos antiguos solo tienen E/S cableada o Modbus RTU, y se conectan por gateway. Los nuevos traen OPC UA integrado: S7-1200 desde el firmware 4.4, S7-1500, CompactLogix 5380 en versiones recientes.

**OPC UA para interoperabilidad.**
- Estándar IEC 62541, **independiente del fabricante**.
- **Modelo de información.** Nodos con tipos, jerarquía y metadatos, no solo «registro 40001».
- **Seguridad integrada:** certificados, firma y cifrado.
- **Dos modelos de comunicación:** cliente/servidor (con suscripciones) y PubSub.
- Las «companion specifications» estandarizan modelos por industria.

Es lo que M8 practicó con Prosys y UaExpert: ver [[practicas-opcua-prosys-uaexpert]] y [[protocolos-modbus-opcua-practica]].

**MQTT.**
- Publicar/suscribir mediante un **broker**: muy liviano y pensado para enlaces inestables y la nube. Ver [[mqtt-publicar-suscribir]].
- **Sparkplug B** le agrega a MQTT tipos de datos y estado de los dispositivos para uso industrial.

**Adquisición y disponibilidad de datos de planta.** El patrón es el **espacio unificado de nombres** (*Unified Namespace*): todos publican su estado actual en una jerarquía empresa/sitio/área/línea/equipo, y los consumidores (MES, analítica, tableros) se suscriben sin conexiones punto a punto.

**Monitoreo remoto.** Hay dos caminos:
- VPN industrial hacia el SCADA, para operar.
- Datos publicados hacia la nube, para ver y analizar.

En ningún caso se abre el PLC a Internet. La escritura remota se restringe y se registra.

**Uso de datos operacionales para decidir.**
- **KPI** como OEE, disponibilidad, consumo específico y horas de marcha.
- **Mantenimiento basado en condición:** horas, arranques, vibración.
- **Detección de anomalías y modelos predictivos.** Aquí entra la IA, alimentada por los datos que este programa aprendió a obtener bien: escalados, validados, con calidad y marca de tiempo.

**Arquitectura de una planta conectada.**

```
 Nivel 4  ERP / nube / analítica ◄─── MQTT (Sparkplug) o OPC UA ───┐
 Nivel 3  MES, historian de planta                                  │  (DMZ + firewall)
 Nivel 2  SCADA / HMI  ◄── OPC UA / S7 / EtherNet/IP ──► gateway edge ┘
 Nivel 1  PLC (lazos, secuencias, enclavamientos)
 Nivel 0  sensores y actuadores (4–20 mA, 24 V, IO-Link)
```

### 3.2 Ejemplo ejecutado: proyecto integrador del campo a la plataforma

<details><summary><b>Código</b> (<code>modulo6/u12_integrador.py</code>)</summary>

```python
"""U12 — Proyecto integrador: campo -> PLC -> red -> SCADA -> plataforma de datos.

  Campo     : tanque, bomba con variador, transmisor LT-101 4-20 mA (cuentas 0..27648)
  PLC (1 s) : escalamiento, PID de nivel, alarmas LAH/LAL, horas de marcha (RTO),
              mapa de registros Modbus
  Red       : Modbus TCP real sobre 127.0.0.1
  SCADA (5 s): sondeo FC03, registro de alarmas, histórico comprimido, escritura del SP (FC16)
  I4.0      : resumen de KPI en JSON, listo para publicar por MQTT u OPC UA hacia un MES/nube

Guion: SP 2.0 m; t = 600 s el operador sube el SP a 2.8 m; t = 1200 s se dispara el variador
(caudal 0); t = 1500 s se rearma."""
import json
import matplotlib.pyplot as plt
from plc import (Tanque, PID, Alarma, RTO_AB, norm_x, scale_x, S7_NOMINAL, ServidorModbus,
                 ClienteModbus, float_a_regs, regs_a_float, puerta_giratoria)

T_FIN, DT_PLC, DT_SCADA = 2100, 1, 5
# ── mapa de registros (documentarlo es parte del entregable) ──
MAPA = {"nivel_m": (0, 2), "velocidad_pct": (2, 2), "alarmas": (4, 1), "min_marcha": (5, 1), "sp_m": (10, 2)}

planta = Tanque(area=2.0, h=2.0, cv=0.5)
srv = ServidorModbus(n_regs=20)
srv.regs[10:12] = float_a_regs(2.0)                  # SP inicial
pid = PID(kp=150, ti=120, dt=DT_PLC)                 # Kp %/m, Ti s
pid.manual(53.0), pid(2.0, 2.0), pid.retomar_auto()   # arranque sin salto desde el punto de equilibrio
lah, lal = Alarma("LAH-101", 3.2, "H", 0.05, 5), Alarma("LAL-101", 1.2, "L", 0.05, 5)
horas = RTO_AB(10_000 * 3600 * 1000)
scada = ClienteModbus(srv.puerto)

hist_t, hist_h, log_alarmas, alarmas_prev = [], [], [], 0
serie = {"t": [], "h": [], "sp": [], "u": []}
for t in range(T_FIN):
    # ─────────── PLC: un ciclo de la tarea de 1 s ───────────
    cuentas = int(round(planta.h / 4.0 * S7_NOMINAL))             # LT-101 0–4 m
    nivel = scale_x(0.0, norm_x(0, cuentas, S7_NOMINAL), 4.0)
    sp = regs_a_float(srv.regs[10:12])                            # SP escrito por el SCADA
    u = pid(sp, nivel)
    falla_vdf = 1200 <= t < 1500
    alarmas = 0
    for bitn, al in ((0, lah), (1, lal)):
        al.actualizar(nivel, DT_PLC)
        alarmas |= int(al.cond) << bitn
    alarmas |= int(falla_vdf) << 2
    horas(u > 5 and not falla_vdf, 1000)
    srv.regs[0:2] = float_a_regs(nivel)
    srv.regs[2:4] = float_a_regs(u)
    srv.regs[4] = alarmas
    srv.regs[5] = horas.ACC // 60000
    # ─────────── planta ───────────
    q_bomba = 0.0 if falla_vdf else 1.2 * u / 100
    planta.paso(q_bomba, 0.9 if t < 900 else 1.0, DT_PLC / 60)   # Tanque trabaja en minutos
    serie["t"].append(t), serie["h"].append(planta.h), serie["sp"].append(sp), serie["u"].append(u)

    # ─────────── SCADA: sondeo cada 5 s ───────────
    if t % DT_SCADA == 0:
        r = scada.leer(0, 6)
        h_s, u_s, al_s = regs_a_float(r[0:2]), regs_a_float(r[2:4]), r[4]
        hist_t.append(t), hist_h.append(h_s)
        cambios = al_s ^ alarmas_prev
        for bitn, nombre in ((0, "LAH-101 nivel alto"), (1, "LAL-101 nivel bajo"), (2, "falla del variador")):
            if cambios >> bitn & 1:
                log_alarmas.append((t, nombre, "ACTIVA" if al_s >> bitn & 1 else "normal", round(h_s, 2)))
        alarmas_prev = al_s
        if t == 600:
            scada.escribir_varios(10, float_a_regs(2.8))           # el operador cambia el SP

scada.cerrar()
srv.shutdown()

print("Mapa de registros Modbus (retención, dirección desde 0):")
for k, (d, n) in MAPA.items():
    print(f"   {k:14} 4{d + 1:04d}{'-4%04d' % (d + n) if n > 1 else '      '}  ({'REAL' if n == 2 else 'INT'})")

print("\nRegistro de alarmas visto por el SCADA (resolución 5 s):")
for t, nombre, est, h in log_alarmas:
    print(f"   t = {t:5d} s  {nombre:20} {est:7} nivel {h:.2f} m")

idx = puerta_giratoria(hist_t, hist_h, 0.02)
print(f"\nHistórico: {len(hist_h)} muestras sondeadas -> {len(idx)} guardadas (puerta giratoria ±2 cm)")

def media(a, b, k):
    v = serie[k][a:b]
    return sum(v) / len(v)

kpi = {
    "planta": "tanque-101",
    "periodo_s": T_FIN,
    "nivel_medio_m": {"sp_2.0": round(media(300, 600, "h"), 3), "sp_2.8": round(media(900, 1200, "h"), 3)},
    "velocidad_media_pct": round(media(900, 1200, "u"), 1),
    "minutos_marcha_bomba": srv.regs[5],
    "alarmas_activadas": sum(1 for a in log_alarmas if a[2] == "ACTIVA"),
    "nivel_minimo_en_falla_m": round(min(serie["h"][1200:1500]), 2),
    "segundos_saturado_100pct": sum(1 for x in serie["u"] if x >= 99.9),
}
print("\nResumen para la plataforma (JSON que publicaría un gateway por MQTT / OPC UA):")
print(json.dumps(kpi, indent=2, ensure_ascii=False))

fig, (a1, a2) = plt.subplots(2, 1, figsize=(8, 4.5), sharex=True)
a1.plot(serie["t"], serie["h"], lw=1, label="nivel real")
a1.plot(serie["t"], serie["sp"], "k:", lw=1, label="SP")
a1.plot([hist_t[i] for i in idx], [hist_h[i] for i in idx], "o", ms=3, label="histórico guardado")
a1.axhline(1.2, color="r", lw=0.6, ls="--"), a1.set_ylabel("m"), a1.legend(fontsize=7)
a2.plot(serie["t"], serie["u"], lw=1, color="C2"), a2.set_ylabel("velocidad %"), a2.set_xlabel("s")
a2.axvspan(1200, 1500, color="r", alpha=0.1, label="falla del variador"), a2.legend(fontsize=7)
fig.tight_layout(), fig.savefig("figs/u12_integrador.png", dpi=110)
print("Figura: figs/u12_integrador.png")
```

</details>

**Salida real**

```text
Mapa de registros Modbus (retención, dirección desde 0):
   nivel_m        40001-40002  (REAL)
   velocidad_pct  40003-40004  (REAL)
   alarmas        40005        (INT)
   min_marcha     40006        (INT)
   sp_m           40011-40012  (REAL)

Registro de alarmas visto por el SCADA (resolución 5 s):
   t =  1200 s  falla del variador   ACTIVA  nivel 2.80 m
   t =  1485 s  LAL-101 nivel bajo   ACTIVA  nivel 1.16 m
   t =  1500 s  falla del variador   normal  nivel 1.10 m
   t =  1530 s  LAL-101 nivel bajo   normal  nivel 1.26 m

Histórico: 420 muestras sondeadas -> 11 guardadas (puerta giratoria ±2 cm)

Resumen para la plataforma (JSON que publicaría un gateway por MQTT / OPC UA):
{
  "planta": "tanque-101",
  "periodo_s": 2100,
  "nivel_medio_m": {
    "sp_2.0": 2.0,
    "sp_2.8": 2.805
  },
  "velocidad_media_pct": 68.5,
  "minutos_marcha_bomba": 30,
  "alarmas_activadas": 2,
  "nivel_minimo_en_falla_m": 1.1,
  "segundos_saturado_100pct": 743
}
Figura: figs/u12_integrador.png
```

![u12_integrador](figs/u12_integrador.png)

**Cómo leer la salida**
- **Los cuatro niveles conversan de verdad.** El PLC publica en registros Modbus, el SCADA los lee por TCP cada 5 s y escribe el nuevo SP (2.8 m) en t = 600 s, y el PLC lo toma de los mismos registros.
- **Registro de alarmas.** La falla del variador se detecta al instante. LAL se activa recién a los 285 s de la falla, cuando el nivel cruza 1.2 m: con un caudal de salida de ~0.7 m³/min y 2 m² de área, el tanque tarda eso en bajar. Esa es la ventana que tiene el operador.
- **Histórico.** De 420 muestras sondeadas se guardan 11, y la tendencia (puntos naranjas) sigue siendo fiel.
- **JSON de KPI.** Es lo que un gateway publicaría hacia un MES o la nube: nivel medio en cada SP, minutos de marcha, número de alarmas y tiempo en saturación. Los 743 s saturados al 100 % muestran que **la bomba está justa** para subir el nivel 0.8 m o para recuperarse de una falla. Es una conclusión de ingeniería que sale de los datos, no del programa.
- **Mejora pendiente (ejercicio 4).** Durante la falla el PID siguió pidiendo 100 %. En un PLC real, una falla del variador debe pasar el PID a manual (salida 0) y, al rearmar, volver a automático sin salto.

---

## 4. Proyecto integrador (sesión 13)

**Enunciado.** Automatizar y supervisar el tanque guía con la marca que elijas (Siemens o Rockwell):

| # | Requisito | Módulo |
|---|---|---|
| R1 | Lista de instrumentos, conteo de E/S y selección del PLC con reserva | 1 |
| R2 | Escalamiento de LT-101 con detección de falla NAMUR | 1, 4/5 |
| R3 | Marcha/paro de la bomba con autorretención, térmico, paro NC y permisivo de nivel | 2, 3 |
| R4 | Lazo PID de nivel identificado (escalón) y sintonizado (Lambda), en tarea cíclica | 2, 4/5 |
| R5 | Secuencia de llenado/vaciado por lotes con contador | 3 |
| R6 | HMI/SCADA: sinóptico ISA-101, alarmas racionalizadas (banda + retardo), tendencia | 4/5, 6 |
| R7 | Mapa de registros Modbus u OPC UA documentado y probado con un cliente | 6 |
| R8 | Publicación de 5 KPI hacia una plataforma (MQTT u OPC UA) | 6 |

**Entregables:**
- proyecto del PLC y del HMI (probados en PLCSIM o Logix Echo),
- informe corto con el P&ID, el mapa de E/S, la filosofía de alarmas y la arquitectura de red,
- demo en vivo.

`u12_integrador.py` es la **referencia en Python** del comportamiento esperado.

---

## Conexión con la maestría
- **M8.** Este módulo cubre casi todo el temario de Informática Industrial: pirámide, Modbus, OPC UA, MQTT, Docker para los servicios. El proyecto integrador es prácticamente el proyecto final M8 «Del campo al ERP». Ver [[proyecto-final-m8-integrador]] y [[contenedores-docker]].
- **M5 / M4.** La detección de anomalías en datos de planta es la puerta de entrada de la IA a la automatización. Ver [[proyecto-julia-deteccion-anomalias-redes]].
- **Tesis (SynchroCity).** La sombra digital es un SCADA con historian para el tráfico:
  - adquisición heterogénea (cámaras, APIs) en vez de PLC;
  - **calidad del dato** como en OPC UA;
  - compresión e histórico;
  - **sincronización unidireccional** físico → virtual, como un SCADA que solo lee.

  La diferencia: un SCADA escribe setpoints y la sombra no.

## Ejercicios propuestos
1. Escribe la filosofía de alarmas del tanque: para LAH, LAL, falla de la bomba y falla del transmisor, define prioridad, causa, consecuencia, acción del operador, banda y retardo.
2. En `u10_alarmas.py` agrega supresión por estado: LAL no alarma si la bomba está en mantenimiento.
3. En `u11_modbus.py` lee el REAL con orden CDAB en ambos lados (servidor y cliente) y verifica que vuelve a funcionar.
4. En `u12_integrador.py` haz que la falla del variador pase el PID a manual con salida 0 y que, al rearmar, vuelva a automático sin salto. Compara `segundos_saturado_100pct`.
5. Reemplaza el sondeo Modbus del SCADA por un servidor OPC UA, partiendo de los ejercicios de `Automatizacion/laboratorio/OPC UA/ejercicios/`.

## Lista de comprobación
- [ ] Explico la diferencia entre PLC, HMI y SCADA, y por qué el SCADA no cierra lazos críticos.
- [ ] Diseño pantallas con criterio ISA-101 y alarmas con criterio ISA-18.2.
- [ ] Sé cómo comprime un historian y qué es la calidad del dato.
- [ ] Distingo PROFINET, EtherNet/IP y Modbus TCP, y diagnostico las fallas típicas de cada uno.
- [ ] Leo una trama Modbus en hexadecimal y documento un mapa de registros.
- [ ] Explico OPC UA, MQTT y la arquitectura de una planta conectada hasta la nube.

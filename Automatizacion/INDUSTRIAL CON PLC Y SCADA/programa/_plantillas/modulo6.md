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

{{run:modulo6/u10_alarmas.py}}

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

{{run:modulo6/u10b_historico.py}}

{{fig:figs/u10b_historico.png}}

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

{{run:modulo6/u11_modbus.py}}

**Cómo leer la salida**
- **Petición.** Se lee byte a byte: `00 01` transacción, `00 00` protocolo, `00 06` bytes que siguen, `01` unidad, `03` función, `00 00` inicio, `00 03` cantidad.
- **REAL.** 2.37 en IEEE 754 es `40 17 AE 14`: los registros 16407 y 44564. Leído con las palabras invertidas da −3.4e−11, un valor absurdo que **no produce ningún error de comunicación**.
- **Excepción.** Pedir registros que no existen devuelve `83 02`: la función con el bit alto en 1, y «dirección ilegal».

### 2.3 Ejemplo ejecutado: carga de la red y capacidad de sondeo

{{run:modulo6/u11b_carga_red.py}}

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

{{run:modulo6/u12_integrador.py}}

{{fig:figs/u12_integrador.png}}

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

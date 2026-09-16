---
tipo: concepto
modulo: [M8]
tags: [redes-industriales, scada, plc, modbus]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Redes industriales: fundamentos

## Definición

**Red industrial**: sistema de comunicación que interconecta los equipos de un proceso productivo — sensores, actuadores y controladores — para intercambiar datos de medición y control en las condiciones del entorno industrial. No es "solo cable": incluye medios físicos, protocolos y equipos. Características definitorias: **tolerancia a fallos, escalabilidad, operación en tiempo real**.

## Controladores: PLC, PAC/PC industrial, RTU

- **PLC** (Controlador Lógico Programable) — ejecuta la lógica de control junto al proceso, E/S industriales, construcción robusta.
- **PAC/PC industrial** — mayor capacidad de cómputo: coordinación de varias máquinas, algoritmos avanzados, registro intensivo de datos.
- **RTU** (Unidad Terminal Remota) — mide y transmite desde sitios distantes (pozos, subestaciones, estaciones de bombeo); protagonista de SCADA y del sector eléctrico.

Los tres conviven en la misma red — la diferencia está en dónde se instalan y cuánta "inteligencia" local aportan.

## HMI, sensores/actuadores, SCADA, DCS

- **HMI**: ventana del operador — ve el proceso y lo comanda.
- **Sensores/actuadores**: miden (temperatura, presión, caudal, posición) y actúan (motores, válvulas, relés) — origen y destino de casi todo el tráfico de la red.
- **SCADA**: supervisa y adquiere datos de procesos **remotos y dispersos** (pozos, subestaciones). Vive sobre la red industrial, no la sustituye.
- **DCS** (control distribuido): controla una planta **concentrada** (refinería, papelera), 100% autónomo por unidad, cierra lazos críticos en tiempo real continuo, redundante, sigue operando aunque se pierda el enlace superior.

**Regla**: SCADA = disperso y remoto · DCS = concentrado e in situ. **El DCS controla, el SCADA supervisa** — si cae el enlace, la planta sigue operando con su DCS local; el centro pierde visibilidad, no control.

## Evolución histórica: del 4-20mA a la convergencia IIoT

1. **Bucle de corriente 4-20mA** — señal analógica clásica: un par de hilos, corriente proporcional a la variable (4mA=mínimo, 20mA=máximo). Ventajas: simple, no se degrada con la distancia, robusta al ruido. Límites: un par de hilos por variable, un solo sentido, sin diagnóstico remoto → de estas limitaciones nacen los buses de campo.
2. **Buses de campo digitales** (Modbus 1979, Profibus, AS-i, CAN) — varios equipos comparten un medio; viajan valor + diagnóstico + configuración. Nace el concepto de **trama**.
3. **Ethernet industrial** (PROFINET, EtherNet/IP) — la planta adopta tecnología de redes de datos, endurecida (conectores, EMI) y con determinismo.
4. **Convergencia IIoT** — el dato de campo cruza todos los niveles hasta la nube.

**La historia no reemplaza, superpone**: una planta real de hoy tiene las cuatro capas conviviendo a la vez.

## Los 4 requisitos que distinguen a una red industrial de una de oficina

Una red de datos convencional optimiza el promedio (*best-effort*); una red industrial **garantiza el peor caso**:

1. **Determinismo/tiempo real**: el mensaje llega dentro de un tiempo máximo garantizado, siempre.
2. **Ciclos periódicos** de milisegundos entre sensor-controlador-actuador.
3. **Robustez EMI**: inmunidad al ruido electromagnético (cableado/conectores/transceptores de grado industrial).
4. **Disponibilidad**: operación continua 24/7 — un fallo de red puede parar la planta.

## Cuatro modelos de conexión

| Modelo | Cómo fluye el dato | Ejemplo |
|---|---|---|
| Maestro/esclavo | Uno pregunta, los demás solo responden — orden total, determinista | Modbus |
| Publicador/suscriptor | Quien produce publica, quien necesita se suscribe — desacopla productor/consumidor | MQTT |
| Fuente/sumidero | Flujo continuo hacia un colector | Telemetría/monitoreo |
| Cliente/servidor | Modelo clásico IT: pides y te responden | Modbus TCP, OPC UA, la web |

## Cuatro tipos de tráfico que conviven en la planta

**Datos de control** (periódicos, ciclo ~ms, tráfico rey del nivel de campo) · **Comandos** (aperiódicos, deben llegar y confirmarse) · **Alarmas** (ráfagas impredecibles, prioridad) · **Supervisión** (volumen alto, tolerante al retardo) — una sola red debe atenderlos a la vez sin que la supervisión pise al control ni se pierdan alarmas.

## Dos topologías dominantes

- **Bus compartido** (Profibus, Modbus RTU, CAN, AS-i) — medio común, acceso arbitrado, barato de cablear, domina en campo.
- **Estrella conmutada** (Ethernet industrial/PROFINET) — cada nodo con enlace dedicado al switch, domina del nivel de control hacia arriba.

## Fuentes

- [`M8 Informatica Industrial/Clase 1 - Redes industriales e Industria 4.0.pdf`](<../../M8 Informatica Industrial/Clase 1 - Redes industriales e Industria 4.0.pdf>)

## Ver también

[[industria-4-0]], [[piramide-cim-y-modelo-purdue]], [[redes-de-control-vs-redes-de-datos]], [[banco-de-control-ot-lab]]

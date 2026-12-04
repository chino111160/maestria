---
tipo: entidad
modulo: [M8]
tags: [tia-portal, s7-1500, opc-ua, cliente-opcua, open62541, multitanque, wincc, hmi, tendencias, gemelo-digital, siome, modelo-de-informacion, tia-v20]
fecha_creacion: 2026-12-03
fecha_actualizacion: 2026-12-03
fuentes: 4
estado: activo
---

# Proyectos TIA del multitanque: un PLC S7-1500 como cliente OPC UA

Son proyectos de TIA Portal (V15.1 y V20) en los que **un PLC Siemens se conecta como cliente OPC UA al multitanque**, más el ejemplo oficial de Siemens que sirvió de referencia. Los nodos son exactamente los del servidor open62541 de [[dt-multitanque-gemelo-digital]]:

- el objeto `MultiTanque`;
- las mediciones `NivelTanque1/2` y `CaudalEntrada/Intermedio/Salida`;
- los mandos `CtrlBomba` y `CtrlPValve/CtrlSValve/CtrlBValve`.

Los tres proyectos propios son de [[luis-ismael-minchala]]: en los archivos aparecen el usuario «Ismael» y su PC `DESKTOP-QQT551I`. Las fechas son posteriores a los TP de [[practicas-tia-portal-wincc-s7-1200]]. No consta si formaban parte de ese curso; por el tema, parecen trabajo propio para el laboratorio.

**Fuentes**, en orden cronológico. Todas están en `Automatizacion/laboratorio/Projects/` salvo `OPC UA SMT`, que está en `Automatizacion/laboratorio/`:

| Carpeta | Fechas | Contenido |
|---|---|---|
| `109762770_OPC_UA_PLC-Client_15_PROJ_V1_2/` (zip + `OpcUaClientServer15/`) | descargado el 4-sep-2025 (proyecto de 2019–2020) | **Ejemplo oficial de Siemens**: cliente y servidor OPC UA en dos S7-1500 |
| `OPC_Multitank/` (`.ap15_1`) | 4–5-sep-2025 | Cliente OPC UA mínimo |
| `twoTank/` (`.ap15_1`) | 16-jul → 5-sep-2025 | El mismo cliente con un HMI completo |
| `twoTank.backup/` | 21-ago-2025 | 4 copias automáticas de TIA del mismo día, solo con `RtData`; **retiradas a `reciclaje/` el 2026-12-03** |
| `OPC UA SMT/` (`.ap20`) | 8–9-sep-2025 | Cliente OPC UA **programado paso a paso**, en TIA V20 |
| `twoTanks/` (`.ap15_1`) | 16-jul-2025 | Proyecto **casi vacío** (sin equipos ni programa); sirvió como referencia «en blanco» para filtrar el texto de los otros |

**Método.** No se abrieron en TIA Portal. Se extrajo el texto legible de `System/PEData.plf` y, en `twoTank`, de la compilación del HMI (`IM/HMI/C/1`). Se quitó lo que también aparece en `twoTanks` y en el TP1. Del ejemplo de Siemens también se leyeron el *NodeSet* `adsfas.xml` y el registro de conversión de versión.

## El ejemplo de Siemens 109762770 («OPC UA PLC-Client», V1.2)
Es un ejemplo de aplicación de Siemens Industry Support, descargado el mismo día en que se empezó `OPC_Multitank`: fue la referencia.
- **Proyecto:** `OpcUaClientServer15`, en TIA V15.1, convertido a V16 en 2020.
- **Arquitectura:** **dos S7-1500**, `OPC_UA_Server` y `OPC_UA_Client` (la biblioteca de hardware incluye ET 200SP).
- **Modelo de información propio.** `adsfas.xml` es un *NodeSet* generado con **SiOME 1.9.4**, el editor de modelos OPC UA de Siemens. Define el espacio `http://robotNamespace` con un objeto `myRobot` (tipo `myRobotType`), las velocidades `speed`, `maxSpeed` y `actMachineSpeed`, un tipo `machineSpeedType` y unidades. El servidor publica además **métodos** (`OPC_UA_ServerMethodPre` y `OPC_UA_ServerMethodPost`).
- **Cliente completo:** un FB `OpcUaClient` que usa todas las instrucciones:
  - `Connect` y `Disconnect`;
  - **`ConnectionGetStatus`**;
  - `NamespaceGetIndexList`;
  - `NodeGetHandleList` y `NodeReleaseHandleList`;
  - `ReadList` y `WriteList`;
  - **`MethodGetHandleList` y `MethodCall`**;
  - la tabla completa de códigos de estado OPC UA (`OpcUa_Bad…`, `OpcUa_Uncertain…`).
- **Lo que enseña y los proyectos propios no tienen:** vigilar la conexión y reconectar, liberar los *handles*, llamar métodos y, sobre todo, **diseñar un modelo de información con tipos** en lugar de publicar variables sueltas.

## `OPC_Multitank`: el cliente OPC UA mínimo
- **CPU:** S7-1500 **1513-1 PN** (`6ES7 513-1AL01-0AB0`).
- **Instrucciones del cliente OPC UA de Siemens:**
  - `OPC_UA_Connect`, con `OPC_UA_SessionConnectInfo`;
  - **`OPC_UA_NamespaceGetIndexList`**, que pregunta al servidor el índice del espacio de nombres a partir de su URI (`urn:open62541.server.application`) en vez de fijarlo a mano;
  - `OPC_UA_ReadList`;
  - una interfaz de cliente (`OpcUa_Tanks`, «Client interface_1») con listas de lectura y escritura.
- **Servidor:** `opc.tcp://DESKTOP-QQT551I:4840`.
- **Direcciones:** aparecen 192.168.0.1 (el PLC), 192.168.0.11, 192.168.18.229 y **192.168.56.1**, que es la red solo-anfitrión de VirtualBox. Sugiere que el PLC estaba simulado o en una máquina virtual; no se puede confirmar.
- **Programa:** solo trae el OB1 (`Main`) y los bloques de sistema del cliente. Lee niveles y caudales y escribe mandos.

## `twoTank`: el cliente con un HMI completo
- **Equipos.** Un panel TP900 Comfort (`HMI_1`, 192.168.0.2). El HMI se compiló el 21-ago contra una **1214C**; después el PLC pasó a una **S7-1500 1512C-1 PN** (`6ES7 512-1CK01-0AB0`). Lo más probable es que el cambio fuera para tener el **cliente OPC UA**, que en TIA V15.1 no está disponible en la S7-1200.
- **Cliente OPC UA.** Dos listas en la interfaz del cliente:
  - `measVars`: niveles y caudales;
  - `controlVars`: bomba y válvulas.
- **Pantallas del HMI:**
  - «Pantalla de inicio»;
  - **«Niveles en los tanques»**, con vista de tendencias de «Nivel 1» y «Nivel 2»;
  - **«Flujos en el sistema»**: flujo de entrada, de enlace y de salida;
  - **«PID»**, con un VBScript que la referencia (`HmiRuntime.Screens("PID")`);
  - «Alarmas»;
  - «Recetas».
- **Más elementos:**
  - **registros de datos** «Data Log Fast» y «Data Log Slow», que separan las variables rápidas de las lentas;
  - un **VBScript que cambia `BackColor`** de pantallas: es el ejemplo de la Unidad VIII del curso aplicado al proyecto;
  - contenido web del panel (`WebContent.zip`, `SystemData.zip`).
- **No hay rastro de `PID_Compact`.** No se sabe si el PID corre en el PLC o si la pantalla solo muestra valores.

**Lo que no se puede saber sin TIA Portal:** la lógica del OB1, el período de sondeo de las listas, el modo de seguridad OPC UA (política y certificados), los parámetros del PID y la configuración de alarmas, recetas y registros.

## `OPC UA SMT`: el cliente programado paso a paso (TIA V20)
Es el siguiente paso después de `OPC_Multitank`. El nombre «SMT» probablemente quiere decir *sistema multitanque*.
- **Datos generales:** proyecto en **TIA Portal V20**. CPU S7-1500 **1511C-1 PN** (`6ES7 511-1CK00-0AB0`). Direcciones 192.168.0.1, .20 y .241. Se conecta a los mismos nodos del gemelo.
- **Diferencia con `OPC_Multitank`:** en lugar de la «interfaz de cliente» configurada, aquí cada paso es una instrucción en su propio segmento, con comentarios en español:
  1. `OPC_UA_Connect`: «Conecta con el servidor OPC UA».
  2. `OPC_UA_NamespaceGetIndexList`: «Consulta el espacio de nombres».
  3. `OPC_UA_NodeGetHandleList` dos veces: «Obtener los nodos de lectura» y «Obtener los nodos de escritura». El comentario explica que el bloque obtiene los objetos para manejar los nodos y que se activa con `REQ`.
  4. `OPC_UA_ReadList`: «Lectura de nodos».
  5. `OPC_UA_WriteList`: escribe los mandos.
- **Arranque:** usa `FirstScan`, `AlwaysTRUE` y `AlwaysFALSE` para disparar la secuencia.
- **Seguridad:** aparecen las políticas `Basic256` y `Basic256Sha256`; no se sabe cuál quedó activa.
- **Lo que enseña:** cada instrucción es **asíncrona** (`REQ`, `DONE`, `BUSY`, `ERROR`), y cada paso necesita lo que entrega el anterior: el *handle* de conexión, los índices del espacio de nombres y los *handles* de los nodos. Por eso un cliente en PLC es una **máquina de estados**, no una llamada. Le falta lo que sí tiene el ejemplo de Siemens: vigilar la conexión, reconectar y liberar los *handles*.

## Lo que enseñan
1. **La progresión completa:** el ejemplo de Siemens como referencia, la interfaz de cliente configurada (`OPC_Multitank`, `twoTank`) y el cliente programado paso a paso (`OPC UA SMT`).
2. **El cliente OPC UA desde un PLC industrial.** El wiki tenía el servidor del gemelo ([[dt-multitanque-gemelo-digital]]) y clientes en Python y UaExpert ([[practicas-opcua-prosys-uaexpert]], [[ejemplo-mes-multitanque]]). Aquí el cliente es un **S7-1500**: la arquitectura de una planta real. El proyecto final de M8 ([[proyecto-final-m8-integrador]]) monta esa misma cadena.
3. **El índice del espacio de nombres no se fija a mano.** `OPC_UA_NamespaceGetIndexList` lo resuelve por URI en cada conexión. El HMI guarda los nodos como `ns=0;s=…` y el gemelo los publica en `ns=1`: justamente la diferencia que un índice fijo haría fallar. Es la misma trampa de NodeId registrada en [[ejemplo-mes-multitanque]].
4. **Elegir la CPU por las funciones de comunicación.** Pasar de la 1214C a la 1512C muestra que la plataforma se decide también por el protocolo, no solo por las E/S.
5. **Un HMI de proceso completo:** tendencias, flujos, PID, alarmas, recetas y registros rápido y lento. Es el temario de los módulos 4 y 6 del [[programa-plc-scada-siemens-rockwell]], sobre el multitanque del laboratorio.

## Conexión con la tesis
Este PLC **escribe** mandos en el gemelo (`controlVars`), así que forma un lazo bidireccional: es un gemelo digital, no una sombra. Una **sombra digital** como la de SynchroCity se quedaría solo con `measVars`, en una sola dirección del físico al virtual. Ver [[m8-aplicada-a-synchrocity-opcua]].

El ejemplo de Siemens aporta dos ideas para la sombra:
- un **modelo de información con tipos** hecho con SiOME (intersección, fase, conteo, calidad) es mejor que publicar variables sueltas;
- `ConnectionGetStatus` y los códigos `Uncertain` corresponden a la **calidad del dato** que SynchroCity tiene que reportar.

## Pendiente
- Abrir los proyectos en TIA Portal (V15.1 o V20, según el caso) para ver el OB1, las listas y la seguridad OPC UA.
- Probar el cliente contra el gemelo del multitanque o contra el servidor Prosys del laboratorio.

---
tipo: entidad
modulo: [M8]
tags: [tia-portal, s7-1500, opc-ua, cliente-opcua, open62541, multitanque, wincc, hmi, tendencias, gemelo-digital]
fecha_creacion: 2026-12-03
fecha_actualizacion: 2026-12-03
fuentes: 2
estado: activo
---

# Proyectos TIA del multitanque: un PLC S7-1500 como cliente OPC UA

Son dos proyectos de TIA Portal V15.1 en los que **un PLC Siemens se conecta como cliente OPC UA al multitanque**. Los nodos son exactamente los del servidor open62541 de [[dt-multitanque-gemelo-digital]]:

- el objeto `MultiTanque`;
- las mediciones `NivelTanque1/2` y `CaudalEntrada/Intermedio/Salida`;
- los mandos `CtrlBomba` y `CtrlPValve/CtrlSValve/CtrlBValve`.

Son de [[luis-ismael-minchala]]: en los archivos aparecen el usuario «Ismael» y su PC `DESKTOP-QQT551I`. Las fechas son posteriores a los TP de [[practicas-tia-portal-wincc-s7-1200]]. No consta si formaban parte de ese curso; por el tema, parecen trabajo propio para el laboratorio.

**Fuentes** en `Automatizacion/laboratorio/Projects/`:

| Carpeta | Fechas | Contenido |
|---|---|---|
| `OPC_Multitank/` (`.ap15_1`) | 4–5-sep-2025 | Cliente OPC UA mínimo |
| `twoTank/` (`.ap15_1`) | 16-jul → 5-sep-2025 | El mismo cliente con un HMI completo |
| `twoTank.backup/` | 21-ago-2025 | 4 copias automáticas de TIA del mismo día; no se revisaron |
| `twoTanks/` (`.ap15_1`) | 16-jul-2025 | Proyecto **casi vacío** (sin equipos ni programa); sirvió como referencia «en blanco» para filtrar el texto de los otros |

**Método.** No se abrieron en TIA Portal. Se extrajo el texto legible de `System/PEData.plf` y, en `twoTank`, de la compilación del HMI (`IM/HMI/C/1`). Se quitó lo que también aparece en `twoTanks` y en el TP1.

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

## Lo que enseñan
1. **El cliente OPC UA desde un PLC industrial.** El wiki tenía el servidor del gemelo ([[dt-multitanque-gemelo-digital]]) y clientes en Python y UaExpert ([[practicas-opcua-prosys-uaexpert]], [[ejemplo-mes-multitanque]]). Aquí el cliente es un **S7-1500**: la arquitectura de una planta real. El proyecto final de M8 ([[proyecto-final-m8-integrador]]) monta esa misma cadena.
2. **El índice del espacio de nombres no se fija a mano.** `OPC_UA_NamespaceGetIndexList` lo resuelve por URI en cada conexión. El HMI guarda los nodos como `ns=0;s=…` y el gemelo los publica en `ns=1`: justamente la diferencia que un índice fijo haría fallar. Es la misma trampa de NodeId registrada en [[ejemplo-mes-multitanque]].
3. **Elegir la CPU por las funciones de comunicación.** Pasar de la 1214C a la 1512C muestra que la plataforma se decide también por el protocolo, no solo por las E/S.
4. **Un HMI de proceso completo:** tendencias, flujos, PID, alarmas, recetas y registros rápido y lento. Es el temario de los módulos 4 y 6 del [[programa-plc-scada-siemens-rockwell]], sobre el multitanque del laboratorio.

## Conexión con la tesis
Este PLC **escribe** mandos en el gemelo (`controlVars`), así que forma un lazo bidireccional: es un gemelo digital, no una sombra. Una **sombra digital** como la de SynchroCity se quedaría solo con `measVars`, en una sola dirección del físico al virtual. Ver [[m8-aplicada-a-synchrocity-opcua]].

## Pendiente
- Abrir los proyectos en TIA Portal V15.1 o posterior para ver el OB1, las listas y la seguridad OPC UA.
- Probar el cliente contra el gemelo del multitanque o contra el servidor Prosys del laboratorio.

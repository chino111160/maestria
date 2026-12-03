---
tipo: entidad
modulo: [M8]
tags: [gemelo-digital, shadow, opcua, multitanque, godot, open62541, laboratorio]
fecha_creacion: 2026-10-29
fecha_actualizacion: 2026-10-29
fuentes: 1
estado: activo
---

# DT_Multitanque — gemelo digital y cliente "Shadow" (análisis estático)

Carpeta `M8_Informatica Industrial/OPC UA/DT_Multitanque/` (182 MB). **Solo se analizó por dentro (cadenas, imágenes, cabeceras del `.rar`); no se ejecutó nada.** Binarios de terceros sin firmar; autor visible en las rutas de compilación: otra persona (carpeta de "Unidad de Integración", 10mo), no el usuario.

## Qué contiene
| Archivo | Qué es |
|---|---|
| `DTSistemaMultitanque.exe` (+ `.console.exe`, `bin/libprobando.dll`, `miextension…dll`, `libopen62541.dll`) | **Gemelo digital**: app 3D en Godot 4.3 ("8vaVersionDTMultitanque") que **simula** el multitanque y publica un **servidor** OPC UA ("DT - MultiTanque Server"). Servidor solo con política None y acceso anónimo (se ve en `images/add_server.png`). |
| `4.6.rar` → `Tankatwin.exe/.pck` + `libopcuaconnector.dll` + `controller…dll` | Versión **más reciente** (mayo 2026) con **dos modos**: scripts `Server_*` (gemelo) y `Cliente_*` / `Cliente_Shadow` (cliente OPC UA con lecturas, escrituras y suscripciones sobre open62541). |
| `images/` | Capturas: el twin en ejecución, UaExpert contra el servidor del twin, "Add Server". |

## Datos útiles
- NodeIds de texto en `ns=1` (`ns=1;s=MultiTanque`, variables hijas): `CtrlBomba`, `CtrlPValve`, `CtrlSValve`, `CtrlBValve`, `NivelTanque1/2`, `CaudalEntrada/Intermedio/Salida`, `Remote` y **`EscalaTiempo`** (descrita en el conector como "solo gemelo digital"). **No hay `State`**, así que el MES de [[entidades/ejemplo-mes-multitanque]] no encaja sin cambios.
- Alturas máximas del twin: **H1 = 30 cm, H2 = 13 cm**. El modelo propio de la práctica 3 supone 50 cm; con el twin real conviene un `setpoint` bajo 30.
- El `CaudalIntermedio` se describe como "(Estimado)": en el sistema real no se mide.
- Tanto el twin como el conector escriben un **CSV** (`Hora actual, Tiempo de Simulacion, CtrlBomba…CaudalIntermedio`): fuente posible de datos para el informe de la práctica 3.

## Corrección tras ejecutarlo el usuario (2026-10-30)
Al abrir `DTSistemaMultitanque.console.exe` (el lanzador; la app real es `DTSistemaMultitanque.exe`) el usuario mandó capturas y se revisó su registro en `%APPDATA%\Godotpp_userdata\8vaVersionDTMultitanque\logs\godot.log`:
- La app **tiene los dos modos** en la misma DLL: *Modo Servidor* (twin: `start_opcua_server`, mensaje "Servidor OPC-UA arrancado") y *Modo Cliente* (`opcua_connect`, `opcua_escribir_double/bool`, suscripciones). Hay botones `BotonServidor` / `BotonCliente` en la interfaz (no se localizó cómo se muestran).
- **Arranca en modo cliente y se conecta sola a `opc.tcp://10.21.162.10:4840`**, que según el manual de la práctica 3 es el **sistema real del laboratorio** (un solo cliente). Desde casa falla ("Conexion fallida") y la app sigue registrando ceros. **Esto corrige lo escrito arriba:** el `.exe` *sí* sirve para el sistema real (modo cliente), no solo para simular.
- Por eso no abre ningún puerto: no está en modo servidor, así que no se pueden mandar mandos al gemelo hasta que se cambie a *Modo Servidor*.
- Registra CSV en `C:\LogsGodot\ModoCliente\<fecha>.csv` (una fila por segundo; cabecera `Hora actual, Tiempo de Simulacion, CtrlBomba…CaudalIntermedio`); sirve como evidencia para el informe.
- **Precaución en el laboratorio:** al abrirla en la red del laboratorio conectará sola al sistema real. Si el modo cliente permite escribir mandos desde el tablero 3D, podría mover el equipo; no confirmado.

## ¿Sirve para el sistema real del laboratorio? (versión inicial, ver corrección arriba)
- El `DTSistemaMultitanque.exe` **no**: es un simulador; no se conecta a nada físico. Sí sirve para probar en casa los programas de la práctica 3 contra un servidor con la estructura real.
- `Tankatwin` (modo cliente/Shadow) es el **candidato** para conectarse a un servidor externo, pero no está comprobado cómo recibe la dirección ni si en ese modo puede **escribir** mandos al equipo (el conector importa funciones de escritura).
- Ninguno es un controlador: el ON/OFF de la práctica 3 sigue siendo el programa propio.

Relacionadas: [[entidades/practicas-opcua-prosys-uaexpert]], [[sintesis/m8-aplicada-a-synchrocity-opcua]] (el modo "Shadow" ilustra el concepto de sombra: solo lectura físico→virtual).

El **modelo físico por dentro** del mismo equipo, con código abierto en Python, C, Arduino, Linux de tiempo real y PLECS RT Box, está en [[tankatwin-simulator-tiempo-real]] (Taller RT 2026). Ojo: sus parámetros de MATLAB y de código no coinciden.

Un **PLC S7-1500 como cliente OPC UA** de este mismo servidor (los mismos nodos `MultiTanque`, `NivelTanque1/2`, `Ctrl*`), con un HMI TP900 de tendencias, PID y alarmas, está en [[proyectos-tia-multitanque-opcua]] (proyectos TIA de Minchala, 2025).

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

## ¿Sirve para el sistema real del laboratorio?
- El `DTSistemaMultitanque.exe` **no**: es un simulador; no se conecta a nada físico. Sí sirve para probar en casa los programas de la práctica 3 contra un servidor con la estructura real.
- `Tankatwin` (modo cliente/Shadow) es el **candidato** para conectarse a un servidor externo, pero no está comprobado cómo recibe la dirección ni si en ese modo puede **escribir** mandos al equipo (el conector importa funciones de escritura).
- Ninguno es un controlador: el ON/OFF de la práctica 3 sigue siendo el programa propio.

Relacionadas: [[entidades/practicas-opcua-prosys-uaexpert]], [[sintesis/m8-aplicada-a-synchrocity-opcua]] (el modo "Shadow" ilustra el concepto de sombra: solo lectura físico→virtual).

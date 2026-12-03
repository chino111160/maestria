---
tipo: entidad
modulo: [M8]
tags: [tia-portal, wincc, hmi, scada, s7-1200, siemens, alarmas, isa-18-2, recetas, usuarios, vbscript, sql-server, odbc, trabajo-practico]
fecha_creacion: 2026-12-03
fecha_actualizacion: 2026-12-03
fuentes: 5
estado: activo
---

# Prácticas de TIA Portal y WinCC sobre S7-1200 (TP1, TP3, TP6; 2025)

Es una serie de trabajos prácticos («TP») sobre automatización Siemens que [[luis-ismael-minchala]], el profesor de M7, entregó **como alumno** de un curso de TIA Portal y WinCC organizado por unidades: el TP6 dice «Trabajo práctico de la Unidad 6 · Alumno: Luis Ismael Minchala Avila». Lo más probable es que el curso sea el de **eLearning Total** (en línea, por unidades). Es una inferencia: su material de la Unidad VIII está en la misma carpeta y se guardó el 17-ago-2025, el mismo día que el TP6 y la última edición del TP1 (ver abajo). **No son trabajos del usuario ni de la maestría**, y no consta cómo llegaron al vault.

Están en `Automatizacion/laboratorio/Projects/`:

| Archivo | Fecha | Estado en el wiki |
|---|---|---|
| `TP3.docx` | 16-jul-2025 | ingerido (abajo) |
| `TP6.docx` / `TP6.pdf` | 17-ago-2025 | ingerido (abajo) |
| `TP1/` (proyecto TIA Portal V15.1, `TP1.ap15_1`) | 16-jul a 17-ago-2025 | ingerido (abajo), sin abrir en TIA |
| `lecs/VIII/` (2 PDF, material del curso, no una entrega) | 17-ago-2025 (creados en may/jun-2024) | ingerido (abajo) |
| `Project1/` y `explorer_v1/` (TIA V15.1) | 25-jun y 7-jul-2025 | revisados: **vacíos**. `Project1` solo tiene una PC station sin configurar; `explorer_v1`, una 1214C (FW V4.2, 192.168.0.1) con el OB1 y la tabla de variables por defecto. Parecen los primeros pasos del curso; no hay nada que ingerir |

## TP3: Sistemas HMI/SCADA con WinCC y TIA Portal
Es un informe corto: un resumen, 5 capturas y una conclusión de un párrafo. El proceso emulado es la **marcha y el paro de un motor**.

- **Arquitectura.** Una red PROFINET 192.168.0.0/24 con tres equipos:
  - PLC **CPU 1214C** (.1);
  - panel **TP900 Comfort** (.2);
  - **PC station con WinCC Runtime Advanced** (.3).

  Es decir, un HMI local y un puesto SCADA sobre el mismo PLC.
- **Programa del PLC.** Un renglón de marcha/paro con autorretención: `"START"` (%M0.0, contacto NA) en paralelo con `"MOTOR"` (%Q0.0), en serie con `"STOP"` (%M0.1, contacto NC), hacia la bobina `"MOTOR"`.
- **HMI.**
  - Pantalla de inicio.
  - Pantalla «MOTOR CONTROL» con botones START y STOP, un círculo rojo (parado) o verde (en marcha) y un texto de estado.
  - Barra de navegación con botones DB, CONFIG, USERS y MANUAL CONTROL. **Sus pantallas no se muestran.**

**Observaciones técnicas** (criterios del programa de estudio de PLC y SCADA):
1. **El paro existe solo en el HMI.** `STOP` es una marca que escribe la pantalla. Si se pierde la comunicación con el motor en marcha, nada lo detiene. En una instalación real hace falta un paro físico NC cableado a una entrada, el contacto del térmico y, si aplica, un paro de emergencia por relé de seguridad.
2. **El contacto NC de `STOP` es correcto aquí,** porque la marca vale 0 en reposo. Con un pulsador de paro físico, que es NC en el campo y se lee 1 en reposo, el programa usaría un contacto **NA**. Es la confusión clásica del módulo 3.
3. **Colores.** Rojo y verde para el estado normal es la convención clásica de Siemens. Con criterio ISA-101, el estado normal iría en tonos neutros y el color se reservaría para lo anormal (módulo 6).

## TP6: gestión de alarmas en el HMI (Unidad 6)
Informe de 6 págs. con 15 capturas: configuración de red, del PLC y del HMI, programa y estados del panel en simulación. El proyecto se llama `TP6_Alarmas`.

- **Arquitectura.** CPU 1214C DC/DC/DC `PLC_Control` (192.168.0.1) y TP900 Comfort `Panel_Control` (192.168.0.2) en PROFINET, sin PC SCADA.
- **Programa del PLC.** 10 fallas simuladas `f1`…`f10` (marcas de M25 y M26). Cada una es un segmento con una caja **`SR`** que enclava la falla en un bit de `DB_ALARMAS_MENSAJES` (`DBX4.0`…`DBX5.1`). La marca `"Reset"` (%M25.0) va a todas las entradas `R1`.
- **Avisos HMI.** 10 **avisos de bit** sobre la WORD `DB_ALARMAS_MENSAJES_Alarmas`, con textos de diagnóstico (por ejemplo «Falla en el motor. Revisar conexiones eléctricas»; «La lectura del sensor es distinta a la del estimador»).
  - **Categoría «Errors»** (avisos 1, 2, 5, 7 y 10): exigen acuse.
  - **Categoría «Warnings»** (3, 4, 6, 8 y 9): no lo exigen.
- **Pantallas.** Inicio, con el indicador de alarma minimizado; **alarmas activas**, con un visor de avisos y el botón «Restablecer alarmas»; e **histórico de alarmas**.
- **Secuencia documentada:**
  1. Se activan las 10 fallas: 10 avisos en estado **E** (entrante).
  2. Se restablece en el PLC: los Warnings desaparecen y los 5 Errors quedan en estado **ES** (la condición se fue, pero falta el acuse).
  3. Se acusa: la lista de activas queda vacía.

  El histórico conserva todo, y además los **avisos de sistema**: conexión con 192.168.0.1, cambio a modo online, importación de usuarios y licencia de WinCC Sm@rtServer no disponible.

**Lo que enseña:**
1. **ISA-18.2 en un panel real.** Distingue *restablecer* (en el PLC: quitar la condición) de *acusar* (en el HMI: el operador confirma que la vio). El estado «ES» es el estado «retornada sin acusar» (`RTN_NO_REC`) del ejemplo `u10_alarmas.py` del programa de PLC y SCADA.
2. **La trampa big-endian en los bits de alarma.** Los avisos se disparan con los bits **8–15 y 0–1** de la WORD, no con los 0–9. En S7 el byte de dirección más baja (`DBB4`) es el **byte alto** de la palabra. Por eso `DBX4.6` es el bit 14 (aviso 7) y `DBX5.0` es el bit 0 (aviso 9). Numerar los bits «en orden» desde el byte 4 conecta mal todas las alarmas. Es el mismo solapamiento de memoria que muestra `u06_s7_memoria.py`.
3. **Botón de restablecer bien configurado.** Usa el evento «Pulsar» con **ActivarBitMientrasTeclaPulsada**, que pone `Reset` en 1 solo mientras se pulsa. Con «ActivarBit», el reset quedaría enclavado y bloquearía las alarmas nuevas.
4. **`SR` de Siemens = prioridad al reset.** En la caja `SR` de TIA (entradas `S` y `R1`) domina el reset; en `RS` (`R` y `S1`) domina el set. La regla es que gana la entrada marcada con «1». Es **al revés** de los bloques IEC 61131-3 del mismo nombre. Aquí el `SR` es el correcto: con la falla todavía presente, el reset la borra un ciclo, pero el `S` la vuelve a enclavar en el siguiente.

## TP1: el proyecto TIA de base (motor, recetas y usuarios)
No es un informe: es la **carpeta del proyecto de TIA Portal V15.1** (`TP1.ap15_1`, unos 19 MB binarios). No se abrió en TIA Portal. Lo que sigue sale del texto legible de la base del proyecto (`System/PEData.plf`), de la compilación de los dos HMI (`IM/HMI/C/0` y `C/1`, con sus `DownloadTask.xml`) y de `XRef/XRef.db`.

- **Es el proyecto del TP3.** Tiene los mismos equipos: CPU 1214C DC/DC/DC (`6ES7 214-1AG40-0XB0`, en 192.168.0.1), un TP900 Comfort (`HMI_1`) y una PC station con WinCC RT Advanced. También las mismas variables (`START` %M0.0, `STOP` %M0.1, `MOTOR` %Q0.0, `MOTOR_STATUS`) y las mismas pantallas («MOTOR CONTROL», USERS, CONFIG, MANUAL CONTROL). El panel se compiló el 16-jul-2025, la fecha del informe del TP3. Las pantallas dicen «Designed by Luis Ismael Minchala».
- **Recetas** (solo en la PC station). El PLC tiene un DB `DB_Drinks` para la receta «Drink»: `Water` es REAL y `Sugar`, `Flavor` y `Color` son INT. Después se añadieron `Extract`, `Arom` y `Preservative`: quedan dos versiones de la interfaz del DB, de 4 y de 7 campos. En WinCC hay un visor de recetas con registros (uno se llama «Apple juice») y las funciones de importar y exportar a `C:\Recipes`. La descarga incluye la licencia «WinCC Recipes for RT Advanced». La PC station se compiló el 6/7-ago-2025.
- **Usuarios.** Administración de usuarios en runtime (grupo Administrator y vista de usuarios) y botones con autorización. Es lo que había detrás de la pantalla USERS del TP3. No se revisaron usuarios ni contraseñas.
- **Otros.** Un botón «Close SCADA» y un `DB_WWW`, el DB que usa el servidor web del S7-1200 para páginas web propias. Solo consta su nombre.
- **Fechas.** El proyecto se guardó por última vez el 17-ago-2025, el mismo día del TP6. Parece que en él se fue acumulando el trabajo de varias unidades. El TP6 es un proyecto aparte (`TP6_Alarmas`) que no está en el vault.

**Lo que no se puede saber sin TIA Portal:** la lógica completa del OB1, cómo se transfieren las recetas entre el HMI y el PLC, y qué pedía la unidad, porque no hay informe.

**Lo que enseña:**
1. **Una receta es un DB con una estructura fija.** Cada registro es un juego de valores para esos campos. Si se agrega un campo, como pasó aquí, cambian el DB y la receta del HMI, y hay que recompilar y descargar los dos. Los registros guardados con la estructura vieja quedan desalineados: eso es lo que resuelven la exportación y la importación.
2. **Las recetas son producción por lotes** (ISA-88 en pequeño): la misma línea hace «Apple juice» u otro producto cambiando solo los parámetros. Va con las sesiones 10 y 11 del programa de PLC y SCADA.
3. **Usuarios y autorizaciones** en el SCADA: quién puede cambiar una receta o mandar el motor en manual. Es la parte operativa de la seguridad (ver [[seguridad-en-redes-ot]]).

## Unidad VIII: scripting y bases de datos (material del curso)
Son dos PDF con la marca «ELEARNING TOTAL», «Unidad VIII · Scripting y BBDD». Según los metadatos los hizo Julieta Ona, en mayo y junio de 2024. No son entregas de Minchala, sino el material que recibió.

**1. «Introducción y uso de scripts para controlar y modificar animaciones y gráficos»** (13 diapositivas):
- **Qué es el *runtime scripting*** en WinCC: automatizar tareas, responder a eventos, transformar datos, cambiar la interfaz y comunicarse con bases de datos o ERP.
- **Vocabulario de Siemens:** las *funciones de sistema* vienen con WinCC; las *funciones definidas por el usuario* son los VBScript del editor «Scripts».
- **Dos ejemplos en VBScript**, disparados por el evento «Hacer clic» de un botón en una pantalla de la PC station (WinCC RT Advanced):
  - `HmiRuntime.Screens("Prueba_script").BackColor = vbYellow` cambia el fondo de la pantalla;
  - `Set objCircle = HmiRuntime.Screens("Prueba_script").ScreenItems("Círculo_1")` y luego `objCircle.Width = 88` agrandan un círculo.
- **Lista de scripts del proyecto de la unidad**, visible en una captura: `buscar_motor`, `conectar_bd`, `insertar_motor`, `modificar_motor`, `guardar_excel` y `color_circulo`. Delata el ejercicio: un **CRUD de motores contra una base de datos** y una exportación a Excel. Ese código no aparece en los PDF.
- Errata: la diapositiva 2 dice «Unidad VII».

**2. «Uso de scripts para interactuar con una base de datos externa»** (8 págs.):
- Teoría general de bases de datos y SQL, con SQL Server como ejemplo.
- La integración con WinCC en cuatro pasos: conexión, variables, almacenamiento y tareas de registro con frecuencia o condición.
- Una **fuente de datos ODBC** (`Database_1`) creada en el panel de control de Windows.
- **Está incompleto:** el índice promete la configuración en WinCC Advanced y la lectura y escritura desde la aplicación, pero el PDF termina en la lista de operaciones SQL.
- **Ojo:** el ejemplo apunta a la instancia `\WINCCPLUS`, que es la de **WinCC Professional**. WinCC Advanced no tiene un archivador SQL nativo: se escribe por ODBC/ADO desde VBScript. El texto mezcla las dos versiones, como la documentación de Siemens de la que parece salir.

**Lo que enseña:**
1. **Del SCADA a la base de datos** es el escalón SCADA → MES/ERP de la [[piramide-cim-y-modelo-purdue]]. Es lo que el proyecto final de M8 hace con OPC UA y API ([[proyecto-final-m8-integrador]]).
2. Un histórico de proceso en SQL es **la materia prima para la IA** (M4): por esa puerta los datos del PLC llegan a un análisis o a un modelo.
3. **Riesgo:** las credenciales de la base de datos dentro de un VBScript del HMI, y un HMI que escribe directo en la base, son un problema clásico de seguridad OT ([[seguridad-en-redes-ot]]).

## Uso en el vault
El TP3 es un **ejemplo resuelto de la sesión 7** del [[programa-plc-scada-siemens-rockwell]] (módulo 4: PID_Compact y WinCC sobre S7-1200), el TP6 lo es de la **sesión 10** (alarmas, módulo 6) y el TP1 aporta las recetas y los usuarios de las sesiones 10 y 11. Para reproducir el TP3:
1. Crear un proyecto TIA Portal con la 1214C, el TP900 y la PC station.
2. Programar el renglón.
3. Configurar los botones del HMI para que escriban `START` y `STOP` mientras se mantienen pulsados.
4. Probar con PLCSIM y la simulación del panel.
5. **Agregar el paro físico de la observación 1.**

Conecta también con [[taller-6-plc-fisicos]] (M8), donde se programaron PLC reales. Los proyectos posteriores del mismo autor sobre el multitanque, con un S7-1500 como cliente OPC UA, están en [[proyectos-tia-multitanque-opcua]].

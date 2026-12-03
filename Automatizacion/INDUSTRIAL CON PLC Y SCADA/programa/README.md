# Programa de estudio: Automatización, instrumentación y control industrial con PLC y SCADA (Siemens y Rockwell)

Este programa de estudio y práctica se construyó a partir del **contenido técnico** del folleto [`../INDUSTRIAL CON PLC Y SCADA.pdf`](../INDUSTRIAL%20CON%20PLC%20Y%20SCADA.pdf): 18 páginas, de las cuales las 3–14 traen el temario de 12 unidades. El resto del folleto (docentes, certificados, precios y medios de pago) no se usa aquí.

**Datos del programa según el folleto:**
- Especialización internacional de GEM EDUCA.
- **Inicio: lunes 7 de diciembre**, clases **lunes y miércoles**. La hora publicada para Panamá es de 20:00 a 22:00, que equivale a la hora de Ecuador.
- **1 mes y medio**, **120 horas académicas**.

El folleto no reparte las horas entre clase en vivo y trabajo propio. Este plan supone **13 sesiones** (26 h en vivo) más el estudio propio de cada módulo.

## Cómo está construido

Los 12 temas del folleto se agrupan en **6 módulos**, según los bloques del propio folleto. Cada módulo es un documento con:
- **teoría por tema**, en el orden del temario;
- **ejemplos ejecutados**: `build.py` corre el código de cada ejemplo y pega su **salida real** en el documento;
- una conexión con la maestría, ejercicios propuestos y una lista de comprobación.

| Módulo | Unidades del folleto | Documento | Ejemplos |
|---|---|---|---|
| 1 Instrumentación y automatización | U1 Fundamentos · U2 Variables, sensores y actuadores | [Modulo_1_Instrumentacion_y_senales.md](Modulo_1_Instrumentacion_y_senales.md) | 2 |
| 2 Procesos y control | U3 Eléctricos, procesos y P&ID · U4 Control PID | [Modulo_2_Procesos_y_control_PID.md](Modulo_2_Procesos_y_control_PID.md) | 3 |
| 3 Programación con PLC | U5 PLC, IEC 61131-3 y Ladder | [Modulo_3_PLC_y_Ladder.md](Modulo_3_PLC_y_Ladder.md) | 2 |
| 4 Siemens | U6 S7-1200 y TIA Portal · U7 Señales, PID_Compact y WinCC | [Modulo_4_Siemens_S7-1200_TIA_Portal.md](Modulo_4_Siemens_S7-1200_TIA_Portal.md) | 2 |
| 5 Rockwell | U8 Logix y Studio 5000 · U9 PIDE y FactoryTalk | [Modulo_5_Rockwell_Logix_FactoryTalk.md](Modulo_5_Rockwell_Logix_FactoryTalk.md) | 2 |
| 6 SCADA, redes e Industria 4.0 | U10 SCADA · U11 Redes · U12 Integración 4.0 + proyecto integrador | [Modulo_6_SCADA_redes_e_Industria_4_0.md](Modulo_6_SCADA_redes_e_Industria_4_0.md) | 5 |

**Versión Word:** [Programa_PLC_SCADA.docx](Programa_PLC_SCADA.docx) reúne una presentación con el calendario y los 6 módulos, con índice, ecuaciones, código, salidas y figuras (66 págs.). Se regenera con `exportar_docx.py` (pandoc vía `pypandoc`, el mismo método del Word de Gemelos Digitales). Al abrirlo, Word pregunta si actualiza el índice: responder «Sí».

**Planta guía:** un tanque de agua con bomba y variador, válvula de salida, calentador, transmisores de nivel, temperatura y caudal, e interruptores de nivel. La misma planta recorre los 6 módulos: primero se instrumenta, luego se controla, se programa en Siemens y en Rockwell, y al final se supervisa y se conecta.

**Qué es real y qué es simulado:**
- Los ejemplos en Python (`plc.py` y los scripts de cada módulo) **emulan** el comportamiento de las instrucciones y de la planta.
- El ejemplo de Modbus usa **sockets TCP reales** en 127.0.0.1.
- Los listados en **SCL y Ladder** de los módulos 4 y 5 son esquemas para escribir en TIA Portal o Studio 5000. **No se han probado** contra una CPU, PLCSIM ni Logix Echo.

## Calendario tentativo (13 sesiones, lunes y miércoles)

El folleto no dice si hay clases en las semanas de Navidad y Año Nuevo. Si no las hay, el calendario se corre una semana.

| Sesión | Fecha | Módulo | Unidad del folleto | Entregable de estudio propio |
|---|---|---|---|---|
| 1 | lun 7-dic | 1 | U1 Fundamentos | Lista de instrumentos y E/S de una planta propia |
| 2 | mié 9-dic | 1 | U2 Señales y sensores | Hoja de escalamiento con diagnóstico NAMUR |
| 3 | lun 14-dic | 2 | U3 Mando eléctrico y P&ID | Mando de arranque directo y estrella-triángulo |
| 4 | mié 16-dic | 2 | U4 Control y PID | Modelo FOPDT + dos sintonías comparadas |
| 5 | lun 21-dic | 3 | U5 PLC y Ladder | Secuencia del mezclador como máquina de estados |
| 6 | mié 23-dic | 4 | U6 Siemens: programación | Proyecto TIA probado en PLCSIM |
| 7 | lun 28-dic | 4 | U7 Siemens: PID y WinCC | PID_Compact de nivel + pantalla HMI |
| 8 | mié 30-dic | 5 | U8 Rockwell: programación | Mezclador en Logix |
| 9 | lun 4-ene | 5 | U9 Rockwell: PIDE y FactoryTalk | PID convertido + pantalla FactoryTalk View |
| 10 | mié 6-ene | 6 | U10 SCADA | Filosofía de alarmas + histórico |
| 11 | lun 11-ene | 6 | U11 Redes industriales | Mapa Modbus + esquema de red |
| 12 | mié 13-ene | 6 | U12 Industria 4.0 | Arquitectura de datos con OPC UA/MQTT |
| 13 | lun 18-ene | 6 | Proyecto integrador | Defensa del integrador (R1–R8) |

**Rutina por sesión:**
1. **Antes de clase:** leer la teoría del tema en el documento del módulo (30–45 min).
2. **Después de clase:** ejecutar y **modificar** el ejemplo, resolver uno o dos ejercicios propuestos y reproducir en TIA Portal o Studio 5000 lo visto (2–3 h).
3. **Al cerrar cada módulo:** marcar su lista de comprobación.

## Software

| Herramienta | Para qué | Nota |
|---|---|---|
| TIA Portal (STEP 7 + WinCC) + S7-PLCSIM | módulos 3, 4 y 6 | los instaladores ya están en `Automatizacion/laboratorio/`; requieren licencia (de prueba o de la universidad) |
| Studio 5000 Logix Designer + FactoryTalk View + Logix Echo | módulo 5 | software con licencia: depende de lo que provea el curso |
| Python 3 con `numpy` y `matplotlib` | ejemplos de este programa | sin otras dependencias |
| UaExpert, un cliente Modbus (p. ej. QModMaster), Wireshark | módulo 6 | gratuitos |

## Estructura de archivos

```
programa/
  README.md                 este índice y el calendario
  Modulo_1…6_*.md           documentos generados (teoría + código + salida real)
  _plantillas/modulo1…6.md  fuentes de los documentos (marcadores {{run:…}} y {{fig:…}})
  build.py                  ejecuta los ejemplos y genera los documentos
  exportar_docx.py          une los 6 módulos en Programa_PLC_SCADA.docx
  Programa_PLC_SCADA.docx   versión Word completa
  plc.py                    biblioteca: señales, instrucciones IEC y Logix, procesos, PID,
                            alarmas ISA-18.2, compresión de históricos, Modbus TCP
  modulo1/ … modulo6/       scripts de los ejemplos (uno o más por unidad)
  figs/                     figuras generadas por los ejemplos
```

## Cómo ejecutar

Desde la carpeta `programa/` (PowerShell). Este equipo ya tiene un entorno con numpy y matplotlib en `Gemelo Digital/.venv`:

```powershell
$py = "C:\Users\chino\Documents\maestria\Gemelo Digital\.venv\Scripts\python.exe"
$env:PYTHONPATH = "."
& $py modulo6\u11_modbus.py        # un ejemplo
& $py build.py 2                   # regenera solo el documento del módulo 2
& $py build.py                     # regenera los 6 documentos
& $py exportar_docx.py             # regenera el Word (después de build.py)
```

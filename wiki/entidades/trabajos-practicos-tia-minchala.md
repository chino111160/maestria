---
tipo: entidad
modulo: [M8]
tags: [tia-portal, wincc, hmi, scada, s7-1200, siemens, alarmas, isa-18-2, trabajo-practico]
fecha_creacion: 2026-12-03
fecha_actualizacion: 2026-12-03
fuentes: 2
estado: activo
---

# Trabajos prácticos de TIA Portal y WinCC (Ismael Minchala, 2025)

Es una serie de trabajos prácticos («TP») sobre automatización Siemens que [[luis-ismael-minchala]], el profesor de M7, entregó **como alumno** de un curso de TIA Portal y WinCC organizado por unidades: el TP6 dice «Trabajo práctico de la Unidad 6 · Alumno: Luis Ismael Minchala Avila». No consta qué curso es. **No son trabajos del usuario ni de la maestría**, y no consta cómo llegaron al vault.

Están en `Automatizacion/laboratorio/Projects/`:

| Archivo | Fecha | Estado en el wiki |
|---|---|---|
| `TP3.docx` | 16-jul-2025 | ingerido (abajo) |
| `TP6.docx` / `TP6.pdf` | 17-ago-2025 | ingerido (abajo) |
| `TP1/` (proyecto TIA Portal V15.1, `TP1.ap15_1`) | 6-ago-2025 | sin revisar |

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

## Uso en el vault
El TP3 es un **ejemplo resuelto de la sesión 7** del [[programa-plc-scada-siemens-rockwell]] (módulo 4: PID_Compact y WinCC sobre S7-1200), y el TP6 lo es de la **sesión 10** (alarmas, módulo 6). Para reproducir el TP3:
1. Crear un proyecto TIA Portal con la 1214C, el TP900 y la PC station.
2. Programar el renglón.
3. Configurar los botones del HMI para que escriban `START` y `STOP` mientras se mantienen pulsados.
4. Probar con PLCSIM y la simulación del panel.
5. **Agregar el paro físico de la observación 1.**

Conecta también con [[taller-6-plc-fisicos]] (M8), donde se programaron PLC reales.

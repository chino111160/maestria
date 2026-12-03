---
tipo: entidad
modulo: [M8]
tags: [tia-portal, wincc, hmi, scada, s7-1200, siemens, trabajo-practico]
fecha_creacion: 2026-12-03
fecha_actualizacion: 2026-12-03
fuentes: 1
estado: activo
---

# Trabajos prácticos de TIA Portal y WinCC (Ismael Minchala, 2025)

Es una serie de trabajos prácticos («TP») sobre automatización Siemens hechos por [[luis-ismael-minchala]], el profesor de M7. **No son trabajos del usuario ni de la maestría**, y no consta cómo llegaron al vault.

Están en `Automatizacion/laboratorio/Projects/`:

| Archivo | Fecha | Estado en el wiki |
|---|---|---|
| `TP3.docx` | 16-jul-2025 | ingerido (abajo) |
| `TP6.docx` / `TP6.pdf` | 17-ago-2025 | pendiente |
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

## Uso en el vault
Es un **ejemplo resuelto de la sesión 7** del [[programa-plc-scada-siemens-rockwell]] (módulo 4: PID_Compact y WinCC sobre S7-1200). Para reproducirlo:
1. Crear un proyecto TIA Portal con la 1214C, el TP900 y la PC station.
2. Programar el renglón.
3. Configurar los botones del HMI para que escriban `START` y `STOP` mientras se mantienen pulsados.
4. Probar con PLCSIM y la simulación del panel.
5. **Agregar el paro físico de la observación 1.**

Conecta también con [[taller-6-plc-fisicos]] (M8), donde se programaron PLC reales.

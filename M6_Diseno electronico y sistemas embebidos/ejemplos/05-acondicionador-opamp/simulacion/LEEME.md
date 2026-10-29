# Simulación del ejemplo 05 (fuera de Altium)

Netlist SPICE del acondicionador inversor, extraído de `../Sheet5.SchDoc` (mismas
referencias y nets), más un macromodelo lineal del TL072.

| Archivo | Qué es |
|---|---|
| `05-opamp-inversor.cir` | Netlist con `.OP`, `.AC` (1 Hz–10 MHz) y `.TRAN` (10 ms). Corre tal cual en ngspice o LTspice |
| `TL072_macro.lib` | Subcircuito `TL072` (GBW 3 MHz, Aol 106 dB, Rout 100 Ω), lineal y sin saturación |
| `simular.py` | Solver nodal mínimo que lee el `.cir` y genera lo siguiente (`python simular.py`) |
| `resultados.md`, `bode.png`, `transitorio.png` | Resultados: ganancia 20 dB, fL = 159 Hz, fH = 270 kHz, desfase −171° a 1 kHz; coinciden con el cálculo teórico |

## Qué falta (requiere la interfaz de Altium)

La simulación **dentro de Altium** y el **ActiveBOM** no se pueden crear editando archivos, porque el modelo
y la configuración de análisis viven en estructuras internas de Altium. Pasos para hacerlo:

1. Abrir `05-acondicionador-opamp.PrjPcb` ▸ `Sheet5.SchDoc`.
2. Doble clic en U1 ▸ *Add ▸ Simulation ▸ Model type: Spice Subcircuit*, archivo `TL072_macro.lib`, modelo `TL072`.
   Mapa de pines (orden del subcircuito → pin del símbolo): `1 IN+`→3, `2 IN−`→2, `3 V+`→8, `4 V−`→4, `5 OUT`→1.
3. Colocar una fuente `VSIN` (0 V offset, 100 mV, 1 kHz, AC Magnitude 1) entre `IN` y `GND`, y una `VSRC`
   de 5 V entre `VCC` y `GND` (*Place ▸ Simulation Generic Components*). Los conectores J1–J3 no tienen modelo.
4. *Design ▸ Simulate ▸ Mixed Sim*: Operating Point, Transient (0–10 ms) y AC Small Signal (1 Hz–10 MHz,
   20 pts/década). Señales: `IN`, `OUTA`, `OUT`, `VREF`.
5. Comparar con `resultados.md`. Después quitar las fuentes de prueba.
6. ActiveBOM: *Project ▸ Add New to Project ▸ ActiveBOM* y comprobar los 11 componentes.

## Nota de diseño

El TL072 se especifica para una alimentación total de unos 7 V o más (verificar en la hoja de datos de TI); con 5 V de una
sola alimentación y `VREF` = 2,5 V el rango de entrada en modo común y la excursión de salida quedan al borde o
fuera de especificación. El macromodelo no lo refleja. Para una placa real conviene un op-amp riel a riel de 5 V
(por ejemplo MCP6002 o TLV2372).

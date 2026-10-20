---
tipo: entidad
modulo: [M6]
tags: [altium, spice, simulacion, filtros, opamp, monte-carlo, practica-real]
fecha_creacion: 2026-10-19
fecha_actualizacion: 2026-10-19
fuentes: 1
estado: activo
---

# Práctica 4 — Simulación SPICE en Altium (rectificador, filtros RC y sumador con opamps)

Cuarta práctica real de M6 (tutor: [[juan-diego-belesaca]]), tras la [[practica-3-fuente-amplificador-microcontrolador]]. Enunciado: `M6_Diseno electronico y sistemas embebidos/guia paractica 4.pdf` (solo imagen). Pide dos esquemáticos con simulación (`Sheet1` y `Sumador`), los análisis OP, transitorio, FFT, AC, barrido de parámetros y Monte Carlo guardados como `.sdf` dentro del proyecto, un informe en formato paper con capturas y tabla teórico contra simulado, y un ZIP con el nombre del alumno.

El proyecto vive en **Altium 365** (espacio de trabajo «EFRAIN ALVARADO») con clon local en `Practicas/practica_4/P4_Simulacion/` (repositorio anidado, ignorado por el vault).

## Lo no obvio

- **Altium 26 no trae la librería de simulación genérica** (viene de la nube del espacio de trabajo). Se hicieron modelos propios embebidos en el `.SchDoc`: diodo (fuente B con la ecuación de Shockley, `Is=2,52 nA`, `n=1,752`), inversor lógico (fuente B con `u()`) y opamp de un polo como **subcircuito en archivo** `OPAMP_GBW.lib` (`A0=1e5`, valor del símbolo = GBW).
- **El verificador rechaza `LAPLACE` y las expresiones con llaves `{}` en la plantilla de netlist** (el simulador queda con el nodo en 0,67 V fijo, sin avisar bien). Lo que sí acepta: `Kind=General`, `SubKind=Spice Subcircuit`, `ModelDatafile0=<archivo.lib>` y registros `RECORD=47` con la asignación de pines.
- Los `.SchDoc` se generaron escribiendo el `FileHeader` OLE desde Python (`olefile` + `pythoncom.StgOpenStorage`). Las sondas y los análisis se hicieron con clics en el Simulation Dashboard.
- En el Dashboard, **Sweep y Monte Carlo no se activan a la vez** (el barrido anula el Monte Carlo si se deja activo), y las fuentes de 1 MHz con 50 ms generan archivos de 84 MB: se apagaron V2–V4 para el transitorio del rectificador.
- `1M` en SPICE es mili; las fuentes V2–V4 usan `1Meg`.

## Resultados (teórico → simulado)

| Dato | Teórico | Simulado |
|---|---|---|
| Rectificador, pico de `Vrec` | 10 − 0,7 V | 9,315 V |
| Inversor, umbral | 2,5 V | 2,47–2,53 V |
| RC pasa bajos `fc` (1 kΩ, 0,1 nF) | 1591,5 kHz | 1591,5 kHz, −45° |
| CR pasa altos `fc` (1 kΩ, 10 nF) | 15,915 kHz | 15,916 kHz, +45° |
| Pasa banda `fL` / `fH` | 15,9 kHz / 1591 kHz | 15,5 kHz / 1639 kHz (las etapas se cargan) |
| Sumador, ganancia DC (2 entradas de 1 V) | 2 (6,02 dB), invertida | 1,9999 |
| Sumador, `fH` = GBW/3 | 333,3 kHz | 332,7 kHz |
| `VoutOPER` (dos polos) | 303,8 kHz | 303 kHz |
| Barrido R8 = 50/100/200 kΩ | G = 1/2/4, BW = 500/333/200 kHz | idéntico |
| Monte Carlo, resistencias 5 % | — | G = 2,008 ± 0,041, fH = 332,5 ± 4,5 kHz |
| Monte Carlo, resistencias 1 % | — | G = 2,001 ± 0,008, fH = 333,2 ± 0,9 kHz |

El barrido de R* (R13) no cambia nada porque la salida del modelo es ideal; el informe lo explica como limitación.

## Conexión con automatización + IA

El sumador con GBW finito es el mismo compromiso ganancia–ancho de banda que limita un acondicionador de señal para un sensor ([[m6-diseno-electronico-sistemas-embebidos]]); el Monte Carlo es una versión pequeña de analizar sensibilidad a tolerancias antes de fabricar, útil para el hardware de [[synchrocity-algoritmos-m5]] si algún día hay una etapa analógica propia.

## Entregables

`entrega/informe_fuente/Informe_Practica4.tex` + PDF (IEEEtran, 5 págs.), `.sdf` en `P4_Simulacion/Simulation/`, ZIP `Alvarado_Efrain_Practica_4.zip`. El modelo del opamp usa ruta relativa (ModelDatafile0=OPAMP_GBW.lib, verificado en Altium). Pendiente: «Save to Server» en Altium 365 (lo hace el usuario).

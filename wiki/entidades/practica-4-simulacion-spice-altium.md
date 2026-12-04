---
tipo: entidad
modulo: [M6]
tags: [altium, spice, simulacion, filtros, opamp, monte-carlo, practica-real]
fecha_creacion: 2026-10-19
fecha_actualizacion: 2026-12-04
fuentes: 4
estado: activo
---

# Práctica 4 — Simulación SPICE en Altium (rectificador, filtros RC y sumador con opamps)

Cuarta práctica real de M6 (tutor: [[juan-diego-belesaca]]), tras la [[practica-3-fuente-amplificador-microcontrolador]]. Enunciado: `M6_Diseno electronico y sistemas embebidos/Practicas/practica_4/guia paractica 4.pdf` (solo imagen; la copia idéntica de la raíz de M6 está en `reciclaje/` desde el 2026-12-04). Pide dos esquemáticos con simulación (`Sheet1` y `Sumador`), los análisis OP, transitorio, FFT, AC, barrido de parámetros y Monte Carlo guardados como `.sdf` dentro del proyecto, un informe en formato paper con capturas y tabla teórico contra simulado, y un ZIP con el nombre del alumno.

> **Estado vigente (26-oct-2026):** la entrega es `Practicas/practica_4/Practica_4_genericos/` (proyecto con componentes genéricos) y `entrega_v3/` (informe simplificado de 4 págs. + ZIP). Las versiones 1 y 2 (`P4_Simulacion/`, `Practica_4/`, `entrega/`, `entrega_v2/`) se movieron a `reciclaje/` con su misma ruta; las secciones de abajo describen cómo se llegó hasta aquí.

La versión 1 vive en **Altium 365** (espacio de trabajo «EFRAIN ALVARADO», proyecto `P4_Simulacion`); su clon local, `Practicas/practica_4/P4_Simulacion/` (repositorio anidado), está ahora en `reciclaje/`.

## Lo no obvio

- **(Corregido en la versión 3: la librería genérica SÍ está instalada, ver abajo.)** En las versiones 1 y 2 se creyó que Altium 26 no la traía y se hicieron modelos propios embebidos en el `.SchDoc`: diodo (fuente B con la ecuación de Shockley, `Is=2,52 nA`, `n=1,752`), inversor lógico (fuente B con `u()`) y opamp de un polo como **subcircuito en archivo** `OPAMP_GBW.lib` (`A0=1e5`, valor del símbolo = GBW).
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

## Versión 2: modelos de fabricante (20-oct-2026)

Se rehizo la práctica en un proyecto local nuevo `Practicas/practica_4/Practica_4/` (los esquemáticos de la versión 1 y su ZIP quedan en `P4_Simulacion/` y `entrega/`). Entregable: `entrega_v2/Alvarado_Efrain_Practica_4.zip` (33 MB; el `.sdf` del barrido de R13 pesa 23 MB) y `entrega_v2/informe_fuente/` (IEEEtran, 6 págs.).

- **Los componentes de la nube del espacio de trabajo (diodo `1N4148WS-7-F`, `LM324AN`) traen solo símbolo y huella, no modelo de simulación** (el panel muestra «No Models» y el verificador marca «Missing component models»). La corrección a lo dicho antes: la librería de simulación no está ni local ni en la nube.
- Modelos descargados de los fabricantes (con permiso): Diodes Inc. `1N4148WS.spice.txt` (`diodes.com/design/tools/spice-models`; el enlace directo da 403, hay que sacar el href desde el navegador), TI `SGLM009` (LMx24, `ti.com/lit/zip/SGLM009`, subcircuito de 5 pines IN+ IN- VCC VEE OUT) y TI `SCLM231` (SN74HC04, subcircuito `Y A VCC AGND`, modelo de comportamiento escrito para TINA-TI; Altium lo acepta).
- **Altium solo acepta modelos con extensión `.lib`** (`.txt` da «Model file errors»). El archivo debe estar referenciado con `ModelDatafile0`; la ruta relativa solo funciona si ese es el único proyecto abierto (con dos proyectos abiertos Altium busca en la carpeta del otro). Las hojas se generaron con ruta absoluta y se pasaron a relativa editando el `FileHeader`.
- Las sondas se colocan con clic sobre el cable; el área de dibujo puede desplazarse unos píxeles tras reabrir las hojas, así que conviene mirar antes de hacer clic.

### Resultados con el LM324 real (cambia respecto a la versión 1)

| Dato | Modelo simple | LM324 (TI) |
|---|---|---|
| `Vout` en reposo | 0 V | 4,8 mV (offset) |
| Ganancia AC | 1,9999 | 1,9996 |
| `fH` AC | 332,7 kHz | 711,6 kHz (≈ GBW 2,1 MHz equivalente) |
| `Vout` pico, transitorio 40 µs | 0,61 V | 0,07 V |
| Pendiente máx. de la salida | ilimitada | 0,31 V/µs |

La causa de la salida de 0,07 V es el **slew rate**: una senoide de 1 V a 900 kHz pide 5,65 V/µs. El barrido AC (señal pequeña) no lo ve y el transitorio sí; conviene correr ambos. Monte Carlo (100 corridas): resistencias 5 % → G = 2,008 ± 0,041, fH = 709 ± 21 kHz; 1 % → G = 2,001 ± 0,008, fH = 711 ± 4 kHz. El inversor HC04 real entrega 4,87 V (no 5) y diodo con caída de 0,734 V (pico de `Vrec` 9,266 V).

## Versión 3 (26-oct-2026): componentes genéricos como entrega principal

La guía manda usar la librería *Simulation Generic Components*. **Sí viene con Altium**, solo que no está donde se buscó: `C:\ProgramData\Altium\Altium Designer {GUID}\Extensions\Mixed Simulation\Library\Simulation Generic Components.IntLib` (218 componentes). Se coloca desde el menú **Simulate » Place Simulation Generic Component**, que abre el panel Components en esa librería (se puede fijar con el alfiler). Los componentes usados: `Resistor`, `Capacitor`, `Diode` (modelo `diode`), `Digital Inverter` (compuerta digital, niveles 0/1 V), `OpAmp` (3 pines), `VSIN`, `VSRC`.

- **El `1Meg` del opamp genérico es la GANANCIA en lazo abierto (`GAIN`, subcircuito `IdealOpamp_3nodes`: `E1 Out 0 In+ In- {Gain}`), no un ancho de banda.** No tiene polo ni límite de velocidad, así que el AC del sumador es plano (0 dB, −180°, de 1 kHz a 100 MHz) y la carga R* no cambia nada. La guía menciona un ancho de banda ≈ GBW/3 que con este modelo no aparece.
- Diagramas de Bode: en el Dashboard, **AC Sweep » Output Expressions » ...** abre «Add Output Expression» con *Complex Functions* (Magnitude (dB), `PHASE(...)`); las expresiones se escriben `dB(v(red))` y `PHASE(v(red))` y cada una elige el gráfico (1 magnitud, 2 fase).
- Para que el AC del sumador mida solo Signal1→Vout, V5 lleva AC Magnitude = 1 y V6 = 0 (como pide la guía); con las dos en 1 se obtiene el doble.
- El inversor genérico lleva puentes analógico-digitales con umbrales 0 y 1 V: Vout pasa de 1 V a 0 V cuando Vrec supera ~0,94 V y vuelve a 1 V por debajo de ~0,08 V (no a 2,5 V como el HC04 real alimentado a 5 V).
- Las hojas se generaron copiando los registros de modelo de una hoja de prueba donde Altium colocó los componentes (`generic()` en `p4gen3.py`); luego se colocaron las sondas desde el menú Simulate.

### Resultados con componentes genéricos

| Dato | Teórico | Simulado |
|---|---|---|
| Pico de `Vrec` / caída del diodo | 10 V − ~0,7 V | 9,287 V / 0,713 V |
| RC pasa bajos `fc` / fase | 1591,5 kHz / −45° | 1591,5 kHz / −44,9° |
| CR pasa altos `fc` / fase | 15,915 kHz / +45° | 15,916 kHz / +45,1° |
| RC a 1 MHz (transitorio) | 0,8467, 32,14° | 0,8467, 32,1° (retardo 89,3 ns) |
| Pasa banda `fL` / `fH` / `f0` / BW | 15,9 / 1591,5 / 159,2 kHz | 15,46 / 1638,8 / 159,2 / 1623,3 kHz, pico −0,17 dB |
| Monte Carlo pasa banda (50 corridas, R 5 %, C 10 %) | — | `fH` = 1668 ± 53 kHz, pico −0,169 ± 0,008 dB |
| Sumador, error vs −(S1+S2) | 0 | 5,9 µV (pico 1,951 V) |
| Sumador AC (solo Signal1) | 1, −180° | 0,999997, −180°, plano |
| Barrido R8 = 50/100/200 kΩ | 0,5 / 1 / 2 | 0,5000 / 1,0000 / 2,0000 |
| Monte Carlo sumador (100 corridas, transitorio) | 1,951 V | 1 %: 1,952 ± 0,008 V; 5 %: 1,959 ± 0,040 V |

La versión de fabricante (LM324 real, etc.) queda como anexo comparativo. Entregable: `entrega_v3/Alvarado_Efrain_Practica_4.zip` (113 MB: los `.sdf` del Monte Carlo del sumador pesan 56 MB cada uno) y `entrega_v3/informe_fuente/` (IEEEtran). Proyecto en `Practica_4_genericos/`.

**Simplificación (26-oct):** a pedido del usuario («más simple y sencillo de acuerdo a mis conocimientos») el informe pasó de 6 a 4 págs.: lenguaje llano («voltaje», viñetas en vez de párrafos densos), menos tablas (solo corte de filtros y ganancia según R8), sin la FFT en tabla ni los detalles de la ventana, sin el anexo de modelos de fabricante (el LM324 real, con slew rate de 0,31 V/µs, solo se menciona en una frase de las conclusiones) y una sola referencia. El ZIP quedó sin anexo (solo informe, proyecto genérico, fuente LaTeX y LEEME). La carpeta `practica_4/` se redujo a la guía, `Practica_4_genericos/` y `entrega_v3/`; lo demás está en `reciclaje/` (registrado en `_manifiesto.tsv`).

### Subida a Altium 365 (26-oct-2026)

El proyecto principal está en el workspace «EFRAIN ALVARADO» como `Practica_4_genericos` (carpeta local `C:\Altium\Practica_4_genericos`, fuera del vault). Dos trampas:

- Un `.PrjPcb` creado copiando otro **hereda `ManagedProjectGUID`/`VaultGUID`/`ReleaseVaultName`** del proyecto original (aquí, `P4_Simulacion` v1). Altium cree entonces que ya está en la nube y «Save to Server» no hace nada, sin mensaje. Se arregla vaciando esos tres campos con el proyecto cerrado y reabriéndolo.
- Para un proyecto local el comando correcto es **clic derecho » Make Project Available Online…** (no «Save to Server»). Crea un repositorio git propio en la carpeta, de ahí que convenga que esté fuera del repo del vault. Sube también los `.sdf` (~150 MB).

---
tipo: entidad
modulo: [M6]
tags: [altium, integridad-de-potencia, pdn, power-analyzer, keysight, pcb, practica-real]
fecha_creacion: 2026-10-26
fecha_actualizacion: 2026-10-26
fuentes: 2
estado: activo
---

# Ejercicio: integridad de potencia DC con Power Analyzer by Keysight

Ejercicio de M6 (tutor [[juan-diego-belesaca]]) basado en `M6_.../Guia_Power Analyzer by Keysight.pdf` y aplicado a la placa de la [[practica-3-fuente-amplificador-microcontrolador]] (versión fiel, 2 capas). Entrega en `Practicas/Practica_Int_Potencia/` (informe de 3 págs., proyecto, capturas, reporte HTML). El proyecto está además en Altium 365 (espacio «EFRAIN ALVARADO») como `Practica_Int_Potencia`; copia de trabajo en `C:\Altium\Practica_Int_Potencia` (fuera del vault).

## Qué se hizo
Tools » Power Analyzer by Keysight crea `Practica_Int_Potencia.pdnaK`. La guía parte de 12 V → regulador → 5 V; esta placa tiene un puente (D2) que alimenta **dos reguladores en paralelo**, así que la jerarquía fue `DC1` (fuente D2 = 15 V supuestos) → cargas v2 (LM7812, VRM Linear) y v1 (LM7805) → redes hijas `+12` (U4, U5 LM386, 100 mA c/u) y `VCC` (U3 DAC0808 22 mA, U2 dsPIC 50 mA, U1A/U1B LM324 1 mA). Corrientes **estimadas**. Skip Ground desactivado.

## Resultados (25 °C → 85 °C)
| Red | Caída | Límite 5 % | A 85 °C |
|---|---|---|---|
| DC1 | 2,29 mV | 750 mV | 2,75 mV |
| +12 | 4,01 mV | 600 mV | 4,89 mV |
| VCC | 7,09 mV (peor pin: dsPIC U2, 4,993 V) | 250 mV | 8,72 mV |

Densidad máxima 4,11 mA/mil² frente a 64,5 de límite (15×); retorno GND ±0,4 mV (polígono). La caída sube 20–23 % a 85 °C, coherente con el coeficiente del cobre (~0,39 %/°C).

## Lo no obvio
- **Licencia:** la extensión pide «Request Trial» al pulsar Analyze (14 días, hasta el 9-nov-2026) y **hay que reiniciar Altium** para usarla. Tras reiniciar vuelve a pedir iniciar sesión (botón Sign In del diálogo; el navegador ya tenía sesión). Un puesto Professional quedó reservado por una sesión previa y hubo que liberarlo (Licenses » Release); mientras tanto Altium arrancaba en modo *Viewer*.
- Un proyecto copiado hereda los GUID de servidor del original: ver la trampa en [[practica-4-simulacion-spice-altium]]; aquí se vació `ManagedProjectGUID/VaultGUID/ReleaseVaultName` antes de «Make Project Available Online».
- Esta versión (1.0.45) **no tiene mapa térmico**: el efecto de la temperatura se ve repitiendo el análisis con Work Temperature 185 °F. El campo está en °F (el coeficiente 0,00386 es por °C en la práctica).
- Altium muestra la disipación de los reguladores sumando también la potencia de entrada (3,6 W y 1,85 W frente a 0,6 W y 0,74 W de (Vin−Vout)·I).
- El símbolo del dsPIC solo tiene un pin de alimentación (11), así que el análisis le carga los 50 mA y sale el peor caso.
- Operación por UI: los ajustes de VRM/cargas se hicieron con UI Automation y clics; los atajos de teclado y el scripting no alcanzan al Power Analyzer.

## Conexión con automatización + IA
La verificación de la alimentación (caída, densidad, temperatura) es el paso previo a cualquier tarjeta de adquisición o control; el mismo análisis se puede automatizar sobre variantes del diseño.

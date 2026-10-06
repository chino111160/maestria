---
tipo: entidad
modulo: [M6]
tags: [altium, esquematico, jerarquico, dspic, dac, lm386, lm324, practica-real]
fecha_creacion: 2026-10-05
fecha_actualizacion: 2026-10-05
fuentes: 3
estado: activo
---

# Práctica 3 — Rehacer en Altium tres hojas de un esquemático jerárquico (fuente, amplificador, microcontrolador)

Tercera práctica real de clase de M6 (tutor: [[juan-diego-belesaca]]), tras [[practica-1-fuente-dual-7805-7812]] y [[practica-2-shield-arduino-tps562201]]. **No hay enunciado**: el usuario solo tiene tres PDF exportados de Altium con las hojas de un proyecto de referencia y pidió «rehacer este esquemático en mi proyecto» (5-oct-2026). Cada hoja se recreó como `.SchDoc` dentro de `Practicas/practica_3/`, en el proyecto `practica_3.PrjPcb`.

## Fuentes

| PDF (`Practicas/practica_3/`) | Hoja original | Se rehízo como |
|---|---|---|
| `Sch_Prac3-Part1.pdf` | `fuente.SchDoc`, hoja 4 de 5, A3 | `Fuente_Sv_12v.SchDoc` (nombre elegido por el usuario) |
| `Sch_Prac3-Part2.pdf` | `Amplificador.SchDoc`, tamaño A, fecha 8/28/2024 | `Amplificador.SchDoc` |
| `Sch_Prac3-Part3.pdf` | `Microcontrolador.SchDoc` («Circuito Microcontrolado»), hoja 2 de 5, A3 | `Microcontrolador.SchDoc` |

El proyecto original es **jerárquico de 5 hojas**: los puertos con la marca `Gerarquico[2A]`, `[2B]`, `[3B]` apuntan a hojas hermanas (hoja superior y otras) que no se proporcionaron. En el bloque de título de la hoja 3 el diseñador original figura como Juan Diego Belesaca; en las hojas rehechas el autor es el propio usuario.

## Qué contiene cada hoja

**Fuente (Fuente_Sv_12v).** P2 (Header 2) → puente D2 (Bridge1) → C6 2200 µF; de ahí v1 (LM7805) y v2 (LM7812), cada uno con su capacitor de salida de 1 µF (C5, C7) y un indicador R28 1K + D3. Salidas hacia otras hojas por los puertos `VCC5`, `GND PS` y `VCC12`.

**Amplificador.** Dos canales idénticos de audio: entrada DAC1/DAC2 desde P1 (Header 3) → potenciómetro de 1K (R25/R27) → LM386N-1 (U4/U5) con la red R+C de ganancia entre los pines 1 y 8 (R24+C2 / R26+C4, 1K + 100 pF), +12 en el pin 6, GND en 2, 4 y 7, y carga de 1K en paralelo con el altavoz (R29/LS1, R30/LS2). Puertos `VCC_12` y `GND_2`.

**Microcontrolador.** dsPIC30F4011-20I/P (U2, 40 pines) con reset (R2 + S1), potenciómetro en AN0 (R1), LED de estado (R3 + D1) y un bus de 8 bits de datos DAC0–DAC7 hacia un **DAC0808LCN** (U3) cuya salida de corriente I0 alimenta un seguidor LM324 (U1A → puerto `DACA`). En paralelo, una **escalera R-2R de 10 bits** (R4–R13 de 20K, R14–R23 de 10K) alimentada por DACB0–DACB9 (los pines RD0–RD3 y RE0–RE5 del dsPIC) con un segundo seguidor (U1B → puerto `DACB`). Es decir, dos convertidores digital-analógico distintos (uno integrado y uno por resistencias) con la misma etapa de salida: el patrón básico de «sacar una consigna analógica desde un MCU» que luego usa cualquier lazo de control.

## Cómo se construyó (técnica reutilizable y sus límites)

Altium no se puede manejar por script desde aquí, así que los `.SchDoc` se **generaron escribiendo el contenedor OLE directamente** (mismo método que se usó para el `.PcbDoc` de la Práctica 2, ver [[practica-2-shield-arduino-tps562201]]): el flujo `FileHeader` es una lista de registros `|RECORD=n|clave=valor|…` donde cada registro lleva un `OwnerIndex` (índice del propietario − 1) y las coordenadas están en unidades de 10 mil. Se copiaron los bloques de componentes de [[practica-1-fuente-dual-7805-7812]] (`Sheet1.SchDoc`) y se convirtieron los símbolos de las librerías de Altium (`Miscellaneous Devices.IntLib`, `Miscellaneous Connectors.IntLib`, de las que se extrajo el `SchLib` comprimido con zlib) con sus pines binarios pasados a texto y, donde hizo falta, rotados o espejados. Lecciones aprendidas:

- Un símbolo copiado no se «rota» al cargar: el archivo guarda la geometría ya transformada, así que hay que rotar/espejar pines (los 2 bits bajos de `PinConglomerate`), líneas, polígonos y arcos uno por uno.
- Las polilíneas con 10 o más vértices (el zigzag de la resistencia) exigen desplazar también las claves `X10`, `Y10`…; un patrón que solo cubría `X1…X9` dejó una línea diagonal visible. Se detectó en pantalla y se corrigió.
- Un pin de tipo *Power* dibujado por mí salió naranja punteado y sin número; con tipo *Passive* se dibuja normal. Para mostrar el nombre del pin hace falta el bit `0x08` además de los bits de designador (`PinConglomerate` 58/56 en vez de 50/48).
- Una etiqueta de red fuera de la rejilla de 100 mil genera la advertencia *Off grid*.
- Sin renderizador de Altium, se validó con un script que reconstruye las redes (cables, junturas, etiquetas, puertos) y con un render con matplotlib; la verificación definitiva siempre la hizo la compilación en Altium (**Project → Compile PrjPcb**).

## Estado y límites

- Las tres hojas se abrieron en Altium, se añadieron al proyecto y **compilaron sin errores** (5-oct-2026, «Compile successful, no errors found»).
- Los símbolos del **LM386N-1, LM324N, DAC0808LCN y dsPIC30F4011** son propios (dibujados a mano, sin huella de PCB asociada) porque esas librerías no estaban en el equipo; eso genera seis avisos *Footprint … cannot be found*. Para llegar a PCB habría que asignar huellas o sustituirlos por los componentes de la librería de la clase.
- El LM324 está como dos componentes sueltos, U1A y U1B, no como dos partes de un mismo U1, para evitar designadores duplicados.
- En la hoja del microcontrolador los puertos `DACA`/`DACB` van en horizontal (en el original son verticales) y los buses son líneas sin nombre, como en el original; la conectividad real va por las etiquetas de red. Queda un aviso *Unconnected line* sobre el bus horizontal inferior, inofensivo.
- Los demás avisos (*Power-Object reduced to local level*, *Net has no driving source*) aparecen igual en el original y no afectan.
- Quedaron pendientes menores del usuario: guardar el proyecto y mover la etiqueta `DC1` de la fuente a la rejilla.

## Conexión con automatización + IA

Las tres hojas son la «capa física» de un lazo de control: alimentación (fuente 5 V/12 V), acondicionamiento y salida de señal (DAC + seguidor, etapa de potencia de audio) y el controlador (dsPIC) que corre los algoritmos vistos en M7/M8. La hoja 3 es el patrón que repite [[proyecto-serie-ejemplos-altium]] en su capstone: un MCU que lee una entrada analógica (AN0) y entrega una consigna analógica por DAC.

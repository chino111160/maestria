---
tipo: entidad
modulo: [M6]
tags: [altium, esquematico, jerarquico, dspic, dac, lm386, lm324, practica-real]
fecha_creacion: 2026-10-05
fecha_actualizacion: 2026-10-05
fuentes: 4
estado: activo
---

# Práctica 3 — Rehacer en Altium un proyecto jerárquico de 5 hojas (superior, fuente, amplificador, microcontrolador, tornillos)

Tercera práctica real de clase de M6 (tutor: [[juan-diego-belesaca]]), tras [[practica-1-fuente-dual-7805-7812]] y [[practica-2-shield-arduino-tps562201]]. **No hay enunciado**: el usuario solo tiene cuatro PDF exportados de Altium con las hojas de un proyecto de referencia y pidió «rehacer este esquemático en mi proyecto» (5-oct-2026). Cada hoja se recreó como `.SchDoc` dentro de `Practicas/practica_3/`, en el proyecto `practica_3.PrjPcb`. Las tres primeras hojas se hicieron en los pasos 1 a 3 y la jerarquía en un cuarto paso.

## Fuentes

| PDF (`Practicas/practica_3/`) | Hoja original | Se rehízo como |
|---|---|---|
| `Sch_Prac3-Part1.pdf` | `fuente.SchDoc`, hoja 4 de 5, A3 | `Fuente_Sv_12v.SchDoc` (nombre elegido por el usuario) |
| `Sch_Prac3-Part2.pdf` | `Amplificador.SchDoc`, tamaño A, fecha 8/28/2024 | `Amplificador.SchDoc` |
| `Sch_Prac3-Part3.pdf` | `Microcontrolador.SchDoc` («Circuito Microcontrolado»), hoja 2 de 5, A3 | `Circuito Microcontrolador.SchDoc` (el usuario lo renombró) |
| `Sch_Prac3-Part4.pdf` (5 págs.) | impresión del proyecto completo: hoja superior `Gerarquico.SchDoc`, las tres anteriores y `MontajeScrew.SchDoc` | `SCH_Padre.SchDoc` (hoja superior, nombre del usuario) y `MontajeScrew.SchDoc` |

El proyecto original es **jerárquico de 5 hojas**: los puertos con la marca `Gerarquico[2A]`, `[2B]`, `[3B]` apuntan a la hoja superior. Las páginas 2 a 4 de `Part4` son idénticas a las partes 1 a 3 (conservan la resistencia R*, ver más abajo). En el bloque de título de la hoja 3 el diseñador original figura como Juan Diego Belesaca; en las hojas rehechas el autor es el propio usuario.

## Qué contiene cada hoja

**Fuente (Fuente_Sv_12v).** P2 (Header 2) → puente D2 (Bridge1) → C6 2200 µF; de ahí v1 (LM7805) y v2 (LM7812), cada uno con su capacitor de salida de 1 µF (C5, C7) y un indicador R28 1K + D3. Salidas hacia otras hojas por los puertos `VCC5`, `GND PS` y `VCC12`.

**Amplificador.** Dos canales idénticos de audio: entrada DAC1/DAC2 desde P1 (Header 3) → potenciómetro de 1K (R25/R27) → LM386N-1 (U4/U5) con la red R+C de ganancia entre los pines 1 y 8 (R24+C2 / R26+C4, 1K + 100 pF), +12 en el pin 6, GND en 2, 4 y 7, y carga de 1K en paralelo con el altavoz (R29/LS1, R30/LS2). Puertos `VCC_12` y `GND_2`.

**Microcontrolador.** dsPIC30F4011-20I/P (U2, 40 pines) con reset (R2 + S1), potenciómetro en AN0 (R1), LED de estado (R3 + D1) y un bus de 8 bits de datos DAC0–DAC7 hacia un **DAC0808LCN** (U3) cuya salida de corriente I0 alimenta un seguidor LM324 (U1A → puerto `DACA`). En paralelo, una **escalera R-2R de 10 bits** (R4–R13 de 20K, R14–R23 de 10K) alimentada por DACB0–DACB9 (los pines RD0–RD3 y RE0–RE5 del dsPIC) con un segundo seguidor (U1B → puerto `DACB`). Es decir, dos convertidores digital-analógico distintos (uno integrado y uno por resistencias) con la misma etapa de salida: el patrón básico de «sacar una consigna analógica desde un MCU» que luego usa cualquier lazo de control.

**Decisión sobre R\*.** En el PDF original el pin 3 del dsPIC (DAC0) pasa por una resistencia de 25 Ω sin numerar («R\*», `Res1`, `25`) que las otras siete líneas DAC1–DAC7 no tienen. Parece un resto del diseño original, y por indicación del usuario (5-oct-2026) **se quitó**: DAC0 va directo al pin A1 del DAC0808, igual que las demás. Es la única diferencia de circuito respecto del PDF; si el profesor pide que coincida con el original, hay que volver a añadirla en serie en esa línea.

**Hoja superior (`SCH_Padre`).** Cuatro símbolos de hoja con sus entradas: Microcontrolador (DACA, DACB, VCC5_1, GND_1), Amplificador (DAC1, DAC2, GND_2, VCC_12), Fuente (VCC5, GND PS, VCC12) y Screws (GNDMount). Cables: DACA→DAC1, DACB→DAC2, VCC5_1→VCC5, VCC_12→VCC12 y un bus de GND que une GND_1, GND PS, GND_2 y GNDMount. Altium reconoció la jerarquía (el árbol del proyecto muestra `SCH_Padre` con las otras cuatro hojas dentro).

**Tornillos (`MontajeScrew`).** Cuatro componentes `MetricScrew` (PTH1–PTH4: dos círculos concéntricos y un pin) con el pin a GND, y el puerto `GNDMount` también a GND. Sirven para que los orificios de montaje de la placa queden en la red de tierra.

## Cómo se construyó (técnica reutilizable y sus límites)

Altium no se puede manejar por script desde aquí, así que los `.SchDoc` se **generaron escribiendo el contenedor OLE directamente** (mismo método que se usó para el `.PcbDoc` de la Práctica 2, ver [[practica-2-shield-arduino-tps562201]]): el flujo `FileHeader` es una lista de registros `|RECORD=n|clave=valor|…` donde cada registro lleva un `OwnerIndex` (índice del propietario − 1) y las coordenadas están en unidades de 10 mil. Se copiaron los bloques de componentes de [[practica-1-fuente-dual-7805-7812]] (`Sheet1.SchDoc`) y se convirtieron los símbolos de las librerías de Altium (`Miscellaneous Devices.IntLib`, `Miscellaneous Connectors.IntLib`, de las que se extrajo el `SchLib` comprimido con zlib) con sus pines binarios pasados a texto y, donde hizo falta, rotados o espejados. Lecciones aprendidas:

- Un símbolo copiado no se «rota» al cargar: el archivo guarda la geometría ya transformada, así que hay que rotar/espejar pines (los 2 bits bajos de `PinConglomerate`), líneas, polígonos y arcos uno por uno.
- Las polilíneas con 10 o más vértices (el zigzag de la resistencia) exigen desplazar también las claves `X10`, `Y10`…; un patrón que solo cubría `X1…X9` dejó una línea diagonal visible. Se detectó en pantalla y se corrigió.
- Un pin de tipo *Power* dibujado por mí salió naranja punteado y sin número; con tipo *Passive* se dibuja normal. Para mostrar el nombre del pin hace falta el bit `0x08` además de los bits de designador (`PinConglomerate` 58/56 en vez de 50/48).
- Una etiqueta de red fuera de la rejilla de 100 mil genera la advertencia *Off grid*.
- En una jerarquía, el tipo de E/S de los puertos y de las entradas de hoja importa: con los puertos `GND_2` y `VCC_12` del amplificador definidos como *Output*, junto a la salida de la fuente, la compilación dio dos errores (*Net GND PS / VCC12 contains multiple Output Sheet Entrys*). Se corrigieron poniendo como *Input* los puertos del amplificador (DAC1, DAC2, VCC_12, GND_2) y sus entradas en la hoja superior; así la fuente es la única salida de esas redes.
- Los símbolos de hoja (`RECORD=15`) y sus entradas (`RECORD=16`) escritos de memoria funcionaron a la primera: `DistanceFromTop` va en pasos de 100 mil (10 unidades) y `Side` 0/1/2/3 es izquierda/derecha/arriba/abajo.
- Sin renderizador de Altium, se validó con un script que reconstruye las redes (cables, junturas, etiquetas, puertos) y con un render con matplotlib; la verificación definitiva siempre la hizo la compilación en Altium (**Project → Compile PrjPcb**).

## Estado y límites

- Las cinco hojas se abrieron en Altium, se añadieron al proyecto y **compilan sin errores** (5-oct-2026). Las tres primeras dieron «Compile successful, no errors found»; al añadir la hoja superior aparecieron los dos errores de tipos de E/S descritos arriba, ya corregidos, y la lista de mensajes quedó solo con avisos.
- Los símbolos del **LM386N-1, LM324N, DAC0808LCN, dsPIC30F4011 y MetricScrew** son propios (dibujados a mano, sin huella de PCB asociada) porque esas librerías no estaban en el equipo; eso genera avisos *Footprint … cannot be found* (PTH1–4, U1A, U1B, U2, U3, U4, U5). Para llegar a PCB habría que asignar huellas o sustituirlos por los componentes de la librería de la clase.
- El LM324 está como dos componentes sueltos, U1A y U1B, no como dos partes de un mismo U1, para evitar designadores duplicados.
- En la hoja del microcontrolador los puertos `DACA`/`DACB` van en horizontal (en el original son verticales) y los buses son líneas sin nombre, como en el original; la conectividad real va por las etiquetas de red. Queda un aviso *Unconnected line* sobre el bus horizontal inferior, inofensivo.
- Los demás avisos (*Power-Object reduced to local level*, *Net has no driving source*) aparecen igual en el original y no afectan.
- Quedaron pendientes menores del usuario: guardar el proyecto y mover la etiqueta `DC1` de la fuente a la rejilla. Además, `practica_3.PrjPcb` guardado antes del renombrado todavía listaba `Microcontrolador.SchDoc`; al guardar de nuevo desde Altium las rutas quedan al día.

## Conexión con automatización + IA

Las hojas son la «capa física» de un lazo de control: alimentación (fuente 5 V/12 V), acondicionamiento y salida de señal (DAC + seguidor, etapa de potencia de audio) y el controlador (dsPIC) que corre los algoritmos vistos en M7/M8. La hoja 3 es el patrón que repite [[proyecto-serie-ejemplos-altium]] en su capstone: un MCU que lee una entrada analógica (AN0) y entrega una consigna analógica por DAC.

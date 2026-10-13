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
- Los símbolos del **LM386N-1, LM324N, DAC0808LCN, dsPIC30F4011 y MetricScrew** son propios (dibujados a mano, sin huella de PCB asociada) porque esas librerías no estaban en el equipo; eso generaba avisos *Footprint … cannot be found* (PTH1–4, U1A, U1B, U2, U3, U4, U5); se resolvió asignándoles huellas propias (ver «Fase PCB»).
- El LM324 está como dos componentes sueltos, U1A y U1B, no como dos partes de un mismo U1, para evitar designadores duplicados.
- En la hoja del microcontrolador los puertos `DACA`/`DACB` van en horizontal (en el original son verticales) y los buses son líneas sin nombre, como en el original; la conectividad real va por las etiquetas de red. Queda un aviso *Unconnected line* sobre el bus horizontal inferior, inofensivo.
- Los demás avisos (*Power-Object reduced to local level*, *Net has no driving source*) aparecen igual en el original y no afectan.
- Quedaron pendientes menores del usuario: guardar el proyecto y mover la etiqueta `DC1` de la fuente a la rejilla. Además, `practica_3.PrjPcb` guardado antes del renombrado todavía listaba `Microcontrolador.SchDoc`; al guardar de nuevo desde Altium las rutas quedan al día.

## Fase PCB (8-oct-2026)

Se hizo el PCB de la **versión fiel** (la de la carpeta `practica_3/`; la variante `corregido/` queda pendiente). Esta vez sí se pudo manejar el Altium abierto: un script DelphiScript lanzado con `X2.EXE -RScriptingSystem:RunScript(ProjectName=…|ProcName=…)` se ejecuta dentro de la instancia en marcha. Flujo y hallazgos:

1. **Contorno**: instalado desde `BoardShape.dxf` escribiendo `Board6/Data` (150 × 104,8 mm, esquina inferior izquierda en 1000,1000 mil, arcos reales, desviación máx. 0,002 mm).
2. **Librería `practica_3.PcbLib`** (17 huellas): las estándar se copiaron intactas de las IntLib de [[practica-1-fuente-dual-7805-7812]] (hubo que añadirles `PrimitiveGuids` y `UniqueIDPrimitiveInformation` porque vienen en formato antiguo) y se generaron `DIP-40` (600 mil) y `MOUNT_M3` (taladro 3,2 mm, corona 6 mm). Altium la aceptó a la primera.
3. **Huellas en el esquema**: LM386→`DIP-8`, LM324 (U1A/U1B)→`DIP-14`, dsPIC→`DIP-40`, DAC0808→`DIP-16`, tornillos→`MOUNT_M3`. Lección: añadir el modelo por API (`AddSchImplementation` + `AddDataFileLink`) dejó el enlace a un archivo vacío y el ECO fallaba al ejecutar (*Done* en rojo, sin mensaje); funcionó escribir en el `.SchDoc` los registros mínimos del profesor (`RECORD=44` + `45` con `MODELNAME`/`MODELTYPE=PCBLIB`, más `46` y `48`), sin enlace a archivo. D2 y P2 venían con *usar la librería del componente* bloqueado y daban *Footprint Not Found*; se les quitó ese bloqueo.
4. **Colocación**: optimizador de recocido simulado (longitud de cableado + contorno + separaciones + orificios, 150 000 iteraciones × 4 semillas) → 55 componentes sin solapes; script `Comp.Rotation` + `MoveToXY` para aplicarla. Orificios M3 (local, mm): (12,26), (12,79), (140,19), (140,86).
5. **Reglas**: ancho 10 mil general; 20 mil preferido (10–40) para GND, VCC, +12, DC1, AC1/AC2 y las redes de altavoz. Hole Size máx. 130 mil (los M3 de 3,2 mm superaban los 100 mil por defecto); desactivadas *Silk To Silk* y *Silk To Solder Mask*. Ensanchar a 40 mil **después** de rutear provocó 400 violaciones: las reglas hay que fijarlas antes de rutear.
6. **Ruteo y DRC**: Situs «Default 2 Layer Board», 113/113 conexiones; DRC con 0 violaciones.

**Variante `corregido/` (misma fecha).** Se repitió el flujo en `corregido/practica_3_corregida.PrjPcb` con su propio `practica_3_corregida.PcbLib` (19 huellas: añade `HDR1X5` para el conector ICSP P3 y `RB5-10.5`). 73 componentes. Con las 12 electrolíticas en `RB7.6-15` (17 × 15 mm) el contorno no alcanzaba y el optimizador dejaba solapes; se pasaron a `RB5-10.5` (5 mm entre patas, 10,6 mm) todas menos C6 (2200 µF). El `U6` (ICL7660) usa `DIP-8`. Reglas igual que en la versión fiel más la red `VEE` (−5 V) con ancho 20 mil. Ruteo 150/150 y DRC con 0 violaciones.

**Variante `corregido/` en 4 capas (12-oct-2026, a pedido del usuario: «tres capas: 5V, 12V y GND»).** Apilado `Top / GND_Plane / PWR_Plane / Bottom`: un plano completo de GND y un plano interno de potencia **partido**, con la mayor parte en 5 V (red `VCC`) y una región en +12 (la de los consumidores de 12 V: `v2`, `C7`, `U4`, `U5`). Se eligió 4 capas en vez de 5 porque un apilado impar es poco habitual de fabricar. Cómo se hizo: `Board.LayerStack_V7.InsertLayer(eV6_InternalPlane1/2)` crea los planos (con `MasterLayerStack.CreateLayer(...)` el script se pausaba); `NetName` y `Name` se fijan sobre la capa por `MasterLayerStack`; la región +12 se define dibujando 4 líneas cerradas sobre la capa del plano (Altium la reconoce como `SplitPlane`) y su red se asigna por el diálogo *Split Plane* (por script no hay API; se manejó con UI Automation). Antes se repitió la colocación con un término que agrupa los pads +12 en una zona compacta sin pads de 5 V dentro. El ruteo pasó de 150 a 90 conexiones (los planos absorben GND, 5 V y 12 V) y el DRC sigue en 0. `VEE` (−5 V) queda como pista ancha en las capas de señal.

**Paquete de entrega (12-oct-2026).** `Practicas/practica_3/entrega/Alvarado_Efrain_Practica_3.zip` (1,8 MB) y la carpeta homónima: `01_version_fiel/` y `02_version_corregida/` (cada una con el proyecto Altium abrible, un PDF de 7 páginas con las 5 hojas + impresión del PCB + reporte del apilado, la lista de materiales en CSV y el reporte DRC), más `BoardShape.dxf` y un `LEEME.txt`. Los PDF salen del **Smart PDF** de Altium: al lanzar `WorkspaceManager:ExportToPDF` por script, el asistente crea un `.OutJob` con esquemas, PCB y BOM; se genera pulsando «Generate content». Para la versión fiel se copió el `.OutJob` de la corregida cambiando los nombres. Dos trampas: mientras el asistente está colgado en «Generating: BOM» deja un `.pdf` de 17 bytes y el motor de scripts ocupado; y la `.BomDoc` sin guardar (ruta relativa, en rojo) impide generar la BOM de Altium, así que la lista de materiales la produje yo leyendo los `.SchDoc` (mismas líneas que la BOM de Altium: 22 en la fiel y 32 en la corregida). La BOM no lleva números de parte ni proveedor.

**Cierre según `Guia_Practica3.pdf` (12-oct-2026).** La guía (tutor Ing. Juan Diego Belesaca) pide PCB de **2 capas** con polígono de GND en la inferior, espesor ~1,6 mm, las reglas de la Tabla 1 y el informe en formato paper; por eso la **entrega es la versión fiel** y la variante corregida (4 capas) queda como extra fuera del ZIP. En la fiel se aplicó: dieléctrico 59,2 mil (62 mil total, editado en `Board6/Data`), anchos por red (señales 0,254/0,3/0,5 mm; VCC mín. 0,5/pref. 0,8; +12/DC1/AC y GND 0,8/1,0; parlantes mín. 0,8), vías 0,8/0,4 mm, agujeros 0,3–3,2 mm, `PolygonConnect` Relief de 4 conductores de 0,5 mm en GND, contorno copiado a Keep-Out, polígono de GND en la inferior y una nueva colocación con zonas por etapa (micro / amplificador / fuente) y conectores atraídos al borde. Ruteo 81/81, DRC 0 en las 17 reglas activas, 55 componentes en la capa superior, conectores a 2,3–4,0 mm del borde, cobre de pistas a ≥3,6 mm. Informe: `entrega/Informe_Practica_3.pdf` (IEEEtran, 4 páginas) con fuente LaTeX en el ZIP.

Lecciones del cierre: (1) un polígono vertido **antes** de rutear pisa las pistas nuevas y el DRC marca más de 250 violaciones; hay que re-verter (`Poly.Rebuild` sobre todos los polígonos) después de rutear. (2) Crear el polígono por script exige `TPolySegment`, `SetState_PointCount` y `SetState_Segments` con 5 segmentos (el último repite el primero); `PolygonType`/`PourOver` como propiedades directas no existen y dejan el motor en pausa. (3) La regla `Board Outline Clearance` quedó con 0,5 mm (`Gap` es legible), pero el reporte del DRC muestra «Board Clearance Constraint (Gap=0mil)», así que la distancia al borde se comprobó por geometría. (4) Las hojas de la versión fiel se renombraron a los nombres de la guía (`Gerarquico.SchDoc`, `fuente.SchDoc`, `Microcontrolador.SchDoc`; `Amplificador` y `MontajeScrew` ya coincidían): con el proyecto **cerrado** en Altium se reescribieron en el padre los textos de los símbolos de hoja (registro 33) y las referencias cruzadas `SCH_Padre[2B]` de los hijos, y las rutas del `.PrjPcb`; al reabrir, compiló sin errores y el ECO dio «No Differences». La ruta jerárquica interna de los componentes en el `.PcbDoc` conserva `SCH_Padre\…` (metadato sin efecto). La variante `corregido/` conserva los nombres antiguos. (5) Altium se reinició solo durante la sesión (proceso nuevo): tras un reinicio hay que actualizar el PID que usan las utilidades de UI Automation.

Trampas del scripting de Altium: una constante llamada `OUT` es palabra reservada (el script no corre y no avisa); un error de compilación o de propiedad inexistente **deja el motor en pausa** y toda ejecución posterior da «Another script executing now» hasta usar *Run → Stop* (Ctrl+F3; el atajo por teclado no llegaba, hubo que hacer clic en el menú); cada lanzamiento fallido deja un proceso `X2.EXE` secundario colgado que también bloquea; `Rule.Priority` no es accesible por script (se resolvió acotando el ámbito de la regla general con `Not (...)`); `IServerDocument.DoFileSave` solo guarda si el documento figura como modificado.

## Conexión con automatización + IA

Las hojas son la «capa física» de un lazo de control: alimentación (fuente 5 V/12 V), acondicionamiento y salida de señal (DAC + seguidor, etapa de potencia de audio) y el controlador (dsPIC) que corre los algoritmos vistos en M7/M8. La hoja 3 es el patrón que repite [[proyecto-serie-ejemplos-altium]] en su capstone: un MCU que lee una entrada analógica (AN0) y entrega una consigna analógica por DAC.

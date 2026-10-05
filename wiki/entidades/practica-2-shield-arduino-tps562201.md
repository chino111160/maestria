---
tipo: entidad
modulo: [M6]
tags: [altium, pcb, arduino, buck-converter, practica-real]
fecha_creacion: 2026-09-29
fecha_actualizacion: 2026-10-05
fuentes: 1
estado: activo
---

# Práctica 2 — Placa de protección (shield) para Arduino Uno con regulador buck

Segunda práctica real de clase de M6 (tutor: [[juan-diego-belesaca]]), distinta de la serie propia de [[proyecto-serie-ejemplos-altium|8 ejemplos]]. Fuente: [`M6_Diseno electronico y sistemas embebidos/Practicas/practica_2/Guia Practica 2 (Actualizada).pdf`](<../../M6_Diseno electronico y sistemas embebidos/Practicas/practica_2/Guia Practica 2 (Actualizada).pdf>) — 4 páginas, versión 2 de la guía (existe también `practica 2.pdf`, confirmado por metadatos del PDF que es solo una copia impresa/rasterizada de la misma guía hecha por el propio usuario, no una versión distinta del profesor).

## Qué pide la práctica

Diseñar un shield para Arduino Uno R3: entrada 12 V CC → regulador buck a 5 V (alimenta al Arduino) + banco de 2 LED de alta potencia (≥10 W c/u) alimentados directo del riel de 12 V, sin resistencia limitadora. Placa de 2600×2100 mil con un borde derecho saliente hasta 2700 mil (ver «Contorno final»), componentes solo en capa superior, entregable en formato paper IEEE (misma guía de informes que [[practica-1-fuente-dual-7805-7812]]).

## Documento de cálculos

[`BOM_y_calculos_practica2.md`](<../../M6_Diseno electronico y sistemas embebidos/Practicas/practica_2/BOM_y_calculos_practica2.md>) — mismo formato riguroso que la Práctica 1, con valores verificados contra datasheets reales (no inventados):

- **U1 — TPS562201DDCT** (TI, buck síncrono SOT-23-6): verificado que Rfbt=56.2k/Rfbb=10k da Vout=5.08V con el VFB=768mV real del datasheet, y que L1=3.3µH coincide con la tabla de referencia oficial de TI para 5V.
- **D1/D2 — Cree XLamp MK-R** (`MKRAWT-00-0000-0D00H40E2`): datasheet real da corriente de prueba 700mA, Vf típica 11.7V/máx 14V, corriente máx. absoluta 1250mA. Riesgo documentado: sin resistencia serie, la corriente real depende de la tolerancia de Vf de cada LED — es diseño intencional de la guía, no un error.
- **L1 — Murata DFE252012PD-3R3M=P2**: 1.7A nominal / 2.3A saturación, muy por encima de lo que realmente pasa por ahí (solo alimenta al Arduino vía el buck, no los LED).
- Presupuesto de corriente del riel de 12V, verificación del cable 16AWG, anchos de pista IPC-2221.

## Contorno de placa — técnica de calibración por píxeles (reutilizable)

El dibujo acotado de la página 2 de la guía es un escaneo rasterizado (no vectorial), con cotas pequeñas ilegibles a simple vista. En vez de leerlas a ojo (alto riesgo de error en un ajuste mecánico crítico — tiene que encastrar en un Arduino real), se resolvió así:

1. Se identificó que las cotas de la guía (740, 940, 1640, 1800, 2500...) coinciden exactamente con las del dibujo de referencia estándar de la comunidad Arduino (Matthew Beckler, *"Arduino Uno R3 - Standard Mechanical Component"*, basado en el layout oficial de arduino.cc) — confirmando que el shield deriva de ese estándar, con el mismo borde derecho (parte media saliente hasta 2700 mil, como en el Arduino real) pero recortado a 2600 mil en las zonas superior e inferior.
2. Se renderizó la página del PDF a 600 DPI (`pdftoppm`) y se midieron los píxeles con Python (`Pillow`/`numpy`): clustering de los pines (dots rojos/verdes) por fila, y calibración cruzada contra las 4 perforaciones de montaje marcadas con coordenadas explícitas en el dibujo de Beckler.
3. Resultado verificado con doble chequeo matemático: la cadena de cotas del borde derecho (100+500+100+1350+50 = 2100) cierra exactamente con la altura total, y las posiciones de pines calculadas coinciden al mil con las etiquetas legibles de la guía (740, 940, 1640, 1800, 2000, 2500...).

**Contorno final (corregido el 5-oct-2026)**, octágono, origen en la esquina inferior izquierda: `(0,0)→(2600,0)→(2600,50)→(2700,150)→(2700,1500)→(2600,1600)→(2600,2100)→(0,2100)→(0,0)`. Es un rectángulo de 2600×2100 mil con el borde derecho saliente hasta 2700 mil entre y=150 e y=1500, unido por dos diagonales de 100 mil; las cotas del borde derecho (500+100+1350+100+50) suman 2100.

**Corrección importante**: el primer contorno que se dibujó el 27-sep era un hexágono con dos chaflanes en las esquinas derechas, `(0,0)→(0,2100)→(2500,2100)→(2600,2000)→(2600,50)→(2500,0)`. Estaba mal: se había leído la cota «100.00» de arriba a la derecha como un chaflán, cuando en el dibujo de la guía la esquina superior derecha es recta. El error se detectó el 5-oct comparando la placa en Altium con el PDF, y se resolvió ampliando el PDF a 600 DPI y recortando las dos esquinas derechas, no a ojo. Lección: la verificación por suma de cotas (que sí cerraba) no detecta una cota mal interpretada; hay que comparar la forma completa con el dibujo.

**Posiciones de los 4 headers** (footprints estándar `HDR1X8`/`HDR1X6`/`HDR1X10` de `Miscellaneous Connectors.IntLib`, pin 1 en cada coordenada, 100mil pitch, 0° rotación):

| Header | Pines | Pin 1 (X,Y) mil | Borde |
|---|---|---|---|
| J1 (POWER) | 8 | (1100, 100) | inferior |
| J2 (ANALOG) | 6 | (2000, 100) | inferior |
| J3 (DIGITAL alto) | 10 | (740, 2000) | superior |
| J4 (DIGITAL bajo) | 8 | (1800, 2000) | superior |

Importar el contorno se logró generando un DXF válido con la librería Python `ezdxf` (un DXF escrito a mano resultó inválido para el importador de Altium — le faltaban secciones obligatorias) e importándolo vía `File → Import → DXF/DWG`, seleccionando unidad "Mils" y origen (0,0).

**Cómo se aplicó la corrección del 5-oct.** Redefinir el contorno dentro de Altium resultó engorroso (el DXF nuevo se mezclaba con las líneas viejas de la capa Mechanical 1, que además estaban bloqueadas; `Find Similar Objects` dejó la máscara de resaltado activa; `Define Board Shape from Selected Objects` no tiene efecto si no hay nada seleccionado). Se resolvió editando el archivo `.PcbDoc` directamente, que es un contenedor OLE (formato COM «structured storage»): el contorno es un registro de texto `VX0..VYn` dentro de `Board6/Data` y las pistas están en `Tracks6/Data` (registro de 49 bytes por pista, capa 57 = Mechanical 1, coordenadas en décimas de mil). Con `olefile` para leer y `pywin32` (`StgOpenStorage`) para escribir, se reemplazó el bloque de vértices y se eliminaron las 6 pistas viejas, ajustando el contador de `Tracks6/Header`. Se trabajó siempre sobre una copia y se comprobó que los demás 107 flujos del archivo quedaban idénticos. Altium abrió el archivo sin quejas. Técnica útil, pero solo viable con Altium cerrado y copia de respaldo.

## Estado del PCB y del esquemático (al 5-oct-2026 — práctica prácticamente terminada)

Nota de proceso: el contorno, los headers J1-J4 y la colocación inicial de U1/L1 se hicieron en la sesión de chat "M6_Diseno electronico y sistemas embebidos" (27-sep). El resto del trabajo (esquemático completo, ruteo, DRC, BOM, informe) se hizo en una sesión distinta ("M6_Diseno electronico y sistemas embebidos (fork)", 28-sep) — ambas sesiones trabajan sobre los mismos archivos reales del proyecto en disco, así que el estado de abajo refleja lo que hay efectivamente en `entrega/`, reconciliado entre las dos sesiones el 29-sep.

- ✅ Contorno de la placa, J1-J4, esquemático completo (U1, L1, D1/D2, Cin/Cbst/Cout, Rfbt/Rfbb, P1) conectado según la guía.
- ✅ PCB ruteado. DRC final sobre el contorno corregido (`Design Rule Check - Practica_2.drc`, 5-oct 13:46): **0 violaciones eléctricas** (clearance, cortocircuitos, sin rutear, ancho de pista, antenas de red — todo en cero). Quedan 4 violaciones cosméticas de silk-to-solder-mask en los pads de Rfbb/Rfbt (8.491mil vs. 10mil requerido, nada eléctrico).
- ✅ Vistas 2D/3D (`vistas 2 y 3D.docx`), BOM (`bom_Practica_2.BomDoc`, `materiales_Practica_2.xlsx`), ZIP de entrega (`subir_ENOVA/Alvarado_Efrain_Practica_2_Proyecto_Altium.zip`).
- ✅ Informe técnico en Word, formato IEEE a dos columnas (`entrega/Alvarado_Efrain_Practica_2.docx`): resumen, introducción, marco teórico, metodología (cálculos reales verificados), resultados (capturas, BOM, DRC), conclusiones con 3 limitaciones. Revisado el 5-oct contra el `.PcbDoc` real y corregido: la versión del 28-sep afirmaba cosas que el PCB no cumple (dos clases de ancho de 30 mil, vías por la capa inferior). El PCB real tiene las 112 pistas en la capa superior, de 10 mil, con una sola regla de ancho de 10 mil, y no tiene vías (`Vias6` vacío). Las limitaciones documentadas ahora son: (1) LEDs sin resistencia limitadora (intencional en la guía); (2) footprints genéricos no solo en L1 y LEDs sino también en capacitores (`RAD-0.3`), resistencias (`AXIAL-0.4`) y P1 (`HDR1X2`), cuando la guía pide SMD; (3) tronco de 12 V (≈1,9 A) con pistas de 10 mil, que según IPC-2221 necesitaría ≈29 mil (con 10 mil, ≈57 °C de elevación; las ramas de LED de ≈0,95 A suben ≈12 °C y están bien).
- 🟡 Pendiente del lado del usuario: exportar el `.docx` a PDF (`Alvarado_Efrain_Practica_2.pdf`, la automatización de Word desde Claude Code falló dos veces — exportación manual) y confirmar la fecha de entrega con el profesor.

Si el usuario quiere cerrar la limitación de ancho de pista, la corrección es en Altium (clase de red de potencia ≥30 mil, volver a ejecutar el DRC y guardar); después hay que regenerar el ZIP de entrega.

**Entrega (5-oct):** ZIP regenerado en `subir_ENOVA/` con el `.PcbDoc` final y el DRC del 5-oct dentro de `Project Outputs for Practica_2/` (26 archivos; se excluyeron el informe, que va aparte como PDF, y el DXF viejo con el contorno equivocado); el ZIP anterior quedó en `practica_2/_respaldo/`. Informe actualizado con las capturas 2D/3D nuevas y el texto corregido; la versión del 28-sep queda como `Alvarado_Efrain_Practica_2_anterior.docx`. Se borró la carpeta duplicada `practica_21` (copia no versionada de la bifurcación de sesión). Aún pendiente del usuario: exportar el informe a PDF, decidir si retoma la Fig. 1 con la placa completa, y confirmar la fecha con el profesor.

## Restricción técnica y método de trabajo

Igual que con el resto de M6 (ver [[proyecto-serie-ejemplos-altium]]): los archivos de Altium son binarios propietarios, editables solo dentro de Altium Designer — el trabajo real de captura/ruteo lo hace el usuario en la aplicación, con guía paso a paso y verificación por captura de pantalla en cada paso desde esta sesión. Manufacturer Part Search (base de datos en la nube de Altium) resultó el método más confiable para conseguir componentes reales (símbolo + footprint juntos, con MPN verificable) — mejor que SnapEDA, que bloqueó el acceso con un chequeo anti-bot de Cloudflare persistente.

## Ver también

[[practica-1-fuente-dual-7805-7812]], [[proyecto-serie-ejemplos-altium]], [[flujo-de-diseno-electronico]]

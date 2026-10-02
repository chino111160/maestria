# Práctica 2 — Placa de protección (shield) para Arduino Uno: regulador + banco de LEDs
BOM y cálculos de dimensionamiento (guía: `Guia Practica 2 (Actualizada).pdf`)

## 1. Datos de partida y supuestos

| Dato | Valor | Origen |
|---|---|---|
| Entrada | 12 V CC, cable 16 AWG | Guía de la práctica |
| Salida regulada | 5 V CC hacia el Arduino Uno | Guía de la práctica |
| Banco de LED | 2× Cree XLamp MK-R, en paralelo, alimentados **directo del riel de 12 V** (no pasan por el buck) | Esquemático de guía, pág. 3 |
| Eficiencia mínima exigida | 90 % | Guía de la práctica |
| Capa de componentes | Solo superior (top) | Guía de la práctica |
| Espesor de placa | ≈62 mil (estándar 1,6 mm) | Guía de la práctica |
| Convertidor recomendado | TPS562201 (buck síncrono, D-CAP2, 4,5–17 V in, hasta 2 A, 580 kHz) | [1] |
| Frecuencia de conmutación | 580 kHz (fija, D-CAP2) | [1] |

Supuesto de diseño: el consumo del Arduino Uno + lo que este a su vez entregue por sus propios headers de 5 V se estima en **≤300 mA** (un Arduino Uno standalone consume ~50 mA; 300 mA deja margen generoso para un shield adicional conectado encima). Este valor es una hipótesis razonable, no un dato medido — conviene confirmarlo si en tu caso hay más carga sobre el 5 V del Arduino.

## 2. BOM (valores de la guía, footprints por conseguir)

| Ítem | Cant. | Designador | Descripción | N.º de parte | Encapsulado / fuente de footprint |
|---|---|---|---|---|---|
| 1 | 1 | Cin | Cerámico 10 µF, 25 V | TMK316AB7106MLHT | 1206, SnapEDA/Taiyo Yuden |
| 2 | 1 | Cbst | Cerámico 100 nF, 25 V | C0805S104K5RACTU | 0805, SnapEDA/KEMET |
| 3 | 1 | Cout | Cerámico 22 µF, 25 V | 875075861003 | 1210 típico, verificar en Wurth/distribuidor |
| 4 | 1 | L1 | Inductor 3,3 µH, wirewound blindado | DFE252012PD-3R3M=P2 | 1008 (2520 métrico), Murata — footprint en snapeda.com |
| 5 | 1 | Rfbt | Resistor SMD 56,2 kΩ, 1 % | RK73H2BLTD5622F | 0805 |
| 6 | 1 | Rfbb | Resistor SMD 10 kΩ, 1 % | CRGCQ0805J10K | 0805 |
| 7 | 2 | D1, D2 | LED de alta potencia, blanco frío 5700K | MKRAWT-00-0000-0D00H40E2 | Cree XLamp MK-R — footprint oficial en downloads.cree-led.com o SnapEDA |
| 8 | 2 | J1, J4 | Header 8 pines, 2,54 mm | SSQ-108-03-G-S | THT, Samtec — SnapEDA (existe página confirmada para variantes SSQ/SSW-108) |
| 9 | 1 | J2 | Header 6 pines, 2,54 mm | SSW-106-02-G-S | THT, Samtec — SnapEDA |
| 10 | 1 | J3 | Header 10 pines, 2,54 mm | SSW-110-03-G-S | THT, Samtec — SnapEDA |
| 11 | 1 | P1 | Terminal header verde THP, 2 vías | 691305340002 | 5,08 mm — mismo tipo que V1/CN1/CN2 de la Práctica 1, podés reusar footprint de `Miscellaneous Connectors.IntLib` |
| 12 | 1 | U1 | Convertidor buck síncrono | TPS562201DDCR | SOT-23-6 — footprint oficial en el producto de TI (Ultra Librarian) |

Notas del BOM: **Rfbt/Rfbb no son un valor arbitrario** — están calculados por el profesor para dar 5 V de salida exacta (verificado en la sección 3.1). No los cambies sin recalcular. Cin/Cbst/Cout y las resistencias son genéricos SMD, reusables de `Miscellaneous Devices.IntLib` (ya la tenés de la Práctica 1) si el footprint estándar de la librería coincide con el encapsulado real.

## 3. Cálculos

### 3.1 Verificación del divisor de realimentación (¿realmente da 5 V?)

El TPS562201 regula fijando su pin VFB a su tensión de referencia interna. Del datasheet [1]: **VFB = 768 mV típica** (749 mV mín., 787 mV máx., en modo de conducción continua).

```
Vout = VFB · (1 + Rfbt/Rfbb) = 0,768 V · (1 + 56,2 kΩ/10 kΩ) = 0,768 · 6,62 = 5,08 V
```

Con el mínimo y máximo de VFB: 4,96 V – 5,21 V. **Cumple el objetivo de 5 V** dentro de un ±2,5 % — consistente con la precisión del 2 % que especifica el datasheet a 25 °C.

Además, el propio datasheet de TI trae una tabla de valores recomendados de R1/R2/L1 por tensión de salida, y para **Vout = 5 V especifica L1 = 3,3 µH** — exactamente el valor que pide la guía. Esto confirma que el circuito de guía no es un ejemplo genérico: es el diseño de referencia oficial de TI para 5 V adaptado a esta práctica.

### 3.2 Corriente y potencia de cada LED (a 12 V, sin resistencia serie)

**Punto importante para tu informe**: el esquemático de guía alimenta D1 y D2 **directo del riel de 12 V, sin resistencia limitadora**. Esto es intencional (el objetivo es medir/usar la curva I-V del propio LED como referencia), pero significa que la corriente real depende fuertemente de la tolerancia de fabricación del LED y de qué tan preciso sea tu riel de 12 V — no hay nada que la limite activamente.

Datos verificados del datasheet Cree XLamp MK-R [2] para el bin H4 (el de tu part number):

| Parámetro | Valor |
|---|---|
| Corriente de prueba (bin) | 700 mA @ Tj = 85 °C |
| Vf típica a 700 mA | 11,7 V |
| Vf máxima a 700 mA | 14,0 V |
| Corriente máxima absoluta | 1250 mA |
| Resistencia térmica unión-punto de soldadura | 0,6 °C/W |
| Temperatura máxima de unión | 150 °C |
| Coeficiente de temperatura de Vf | −8 mV/°C |

Leyendo la gráfica de corriente de la guía (pág. 2) en el entorno de 12 V de entrada, la corriente aproximada por LED ronda **0,9–1,0 A** (lectura aproximada de la curva — hacé zoom sobre el PDF vos mismo para el valor exacto que vas a citar en el informe, no confíes en mi lectura de una imagen de baja resolución para el número final).

```
P_LED ≈ 12 V × 0,95 A ≈ 11,4 W    →  cumple "al menos 10 W" ✔
```

**Riesgo a documentar en tu informe**: con Vf típica de 11,7 V y el riel a exactamente 12 V, el LED opera bastante por encima de su punto de prueba de 700 mA — el margen hasta el máximo absoluto de 1250 mA es real pero no enorme. Si el Vf de tu LED específico sale hacia el extremo bajo de la distribución de bin, la corriente puede acercarse al límite. Esto es una limitación de diseño legítima para mencionar en la sección de Conclusiones (el propio formato de informe lo pide).

### 3.3 Presupuesto de corriente del riel de 12 V

```
I_LED(total) = 2 × 0,95 A ≈ 1,9 A   (banco de 2 LEDs en paralelo)
I_buck,in   ≈ (Vout·Iout)/(Vin·η) = (5·0,3)/(12·0,90) ≈ 0,14 A   (carga Arduino ≤300 mA, η≥90%)

I_VIN(total) ≈ 1,9 + 0,14 ≈ 2,04 A
```

Verificación del cable de entrada: 16 AWG tiene una ampacidad típica (chasis, aire libre) del orden de 3,7–6 A según la tabla que se use — **2,04 A queda cómodo dentro del margen**, tal como especifica la guía.

### 3.4 Verificación del inductor L1

Del datasheet Murata [3]: DFE252012PD-3R3M=P2 → **corriente nominal 1,7 A, corriente de saturación 2,3 A**.

La corriente que realmente pasa por L1 es la del buck (alimenta solo al Arduino vía 5 V), **no** la de los LEDs — estimada en 3.3 en ≈0,3 A de salida. Con esa carga liviana, 1,7 A / 2,3 A de margen del inductor sobra ampliamente. Ojo: si en tu aplicación conectás algo que consuma más corriente por el 5 V del Arduino (un shield adicional, un sensor con motor, etc.), recalculá contra el límite de 1,7 A del inductor — **no** contra los 2 A máximos que soporta el TPS562201, porque el inductor es la restricción más estricta de las dos.

### 3.5 Eficiencia (requisito ≥90 %)

El datasheet trae una curva de eficiencia específica para **Vout = 5 V, L = 3,3 µH** (Figura 5-13) — exactamente tu configuración. Para convertidores de esta familia (D-CAP2, Vin=12V→Vout=5V) la eficiencia típica en el rango de carga media (0,1–0,5 A, que es tu caso con el Arduino) suele ubicarse alrededor del 88–93 % según ese tipo de curva — **léela en la gráfica real del datasheet [1] antes de afirmar un número exacto en tu informe**; no reportes una cifra que no verificaste directamente en la Figura 5-13.

### 3.6 Ancho de pista IPC-2221 (capa externa, cobre 1 oz)

Fórmula IPC-2221 para capa externa: `I = k · ΔT^0,44 · A^0,725`, con `k = 0,048` (mil, A, °C), resolviendo para el área `A` y convirtiendo a ancho con espesor de 1 oz = 1,378 mil.

Para ΔT = 10 °C (criterio conservador, igual que en los ejemplos de M6):

| Tramo | Corriente | Área requerida | Ancho mínimo |
|---|---|---|---|
| Cada rama de LED (D1 o D2 individual) | ≈0,95 A | ≈15,6 mil² | ≈11,3 mil |
| Tronco común de +12 V antes de dividir a D1/D2 | ≈1,9 A | ≈37,9 mil² | ≈27,5 mil |
| VIN de entrada (todo el consumo) | ≈2,0 A | ≈40,3 mil² | ≈29,3 mil |
| Salida del buck (5 V, Arduino) | ≈0,3 A | ≈3,4 mil² | ≈2,5 mil (usar el mínimo de fabricación, no este valor) |

Recomendación práctica: rutear el tronco de 12 V y las ramas de LED con **30–40 mil** (margen sobre el mínimo calculado, igual criterio que en el ejemplo 08 de M6), y todo lo demás con el ancho mínimo por defecto de tu clase de red genérica.

## 4. Resumen de verificación

| Comprobación | Resultado | Estado |
|---|---|---|
| Vout del buck ≈ 5 V | 5,08 V (rango 4,96–5,21 V) | Cumple |
| L1 = 3,3 µH coincide con la tabla de referencia de TI para 5 V | Sí | Cumple |
| Potencia por LED ≥ 10 W | ≈11,4 W (lectura aproximada de la gráfica) | Cumple, con poco margen — confirmar lectura exacta |
| Corriente por LED ≤ máximo absoluto (1250 mA) | ≈900–1000 mA estimados | Cumple, margen ajustado |
| Corriente por L1 ≤ nominal (1,7 A) | ≈0,3 A (solo alimenta al Arduino) | Cumple con margen amplio |
| Cable 16 AWG soporta I_VIN total | 2,04 A vs. ~3,7–6 A típico | Cumple |
| Eficiencia ≥ 90 % | Pendiente de leer la Figura 5-13 del datasheet directamente | **Verificar antes de entregar** |
| Ancho de pista del tronco de 12 V y ramas de LED | ≥30 mil recomendado (mínimo IPC calculado: 27,5 mil) | Pendiente de aplicar en el layout |

**Limitaciones a documentar en el informe**: (1) los LEDs se alimentan sin resistencia serie, por lo que la corriente real depende de la tolerancia de Vf de cada unidad — es un diseño intencional de la guía, no un error, pero merece mención. (2) La eficiencia del 90 % se cita del datasheet pero debe confirmarse leyendo la curva real a tu punto de carga específico, no asumirse.

## 5. Referencias

[1] Texas Instruments, "TPS562201, TPS562208 4.5-V to 17-V Input, 2-A Synchronous Step-Down Voltage Regulator," datasheet, 2024. https://www.ti.com/lit/gpn/tps562201
[2] Cree LED (Wolfspeed), "XLamp MK-R LEDs," product family data sheet, rev. CLD-DS60. https://downloads.cree-led.com/files/ds/x/XLamp-MKR.pdf
[3] Murata Electronics, "DFE252012PD-3R3M=P2," datasheet. https://www.digikey.com/en/products/detail/murata-electronics/DFE252012PD-3R3M-P2/9815906
[4] SnapEDA (SnapMagic Search), footprints/símbolos de conectores Samtec serie SSQ/SSW-108. https://www.snapeda.com/parts/SSQ-108-03-G-S/Samtec%20Inc./view-part/

# Práctica 1 — Fuente de alimentación 110 VAC → 5 VDC y 12 VDC
BOM y cálculos de dimensionamiento (esquemático `en_clase_v2/Sheet1.SchDoc`)

## 1. Datos de partida y supuestos

| Dato | Valor | Origen |
|---|---|---|
| Red | 110 VAC nominal, 60 Hz, tolerancia ±10 % (99–121 V) | Guía de la práctica |
| Transformador | Hammond 166J14: primario 115 V, secundario 14 V (toma central), 1 A, 14 VA | [4] |
| Caída del puente | V_F = 1,0 V por elemento (DB107: 0,98 V a 1 A) | [2] |
| Carga de diseño | I₅ = 0,25 A, I₁₂ = 0,25 A → I_dc = 0,50 A (incluye los LED) | Supuesto de diseño |
| Condensador de filtro | C1 = 2200 µF (tolerancia −20 % → 1760 µF) | BOM |
| Reguladores | L7805C: V_I = 7–25 V; L7812C: V_I = 14,5–27 V (regulación garantizada); V_I máx = 35 V; R_thJC = 5 °C/W, R_thJA = 50 °C/W (TO-220) | [1] |
| Ambiente térmico | T_a = 40 °C, T_j objetivo ≤ 125 °C (máx. del dispositivo 150 °C), R_thCS = 1 °C/W | Supuesto de diseño |

Supuestos que no vienen de una hoja de datos: regulación en vacío del transformador +15 %, corriente RMS del secundario ≈ 1,8·I_dc (filtro capacitivo, puente de onda completa), rendimiento del transformador 70 %. La corriente de 0,50 A total se elige porque el transformador (1 A RMS) no admite más con filtro capacitivo.

## 2. BOM

| Ítem | Cant. | Designadores | Descripción | Fabricante | N.º de parte | Encapsulado real |
|---|---|---|---|---|---|---|
| 1 | 3 | V1, CN1, CN2 | Bornera para PCB, 2 pos., paso 5,08 mm, 400 V / 17,5 A | Phoenix Contact | 1715721 (MKDS 1,5/2-5,08) | THT 5,08 mm |
| 2 | 1 | SW1 | Interruptor SPST ON/OFF, apto red 250 VAC | Genérico (por elegir) | — | Panel / chasis |
| 3 | 1 | TR1 | Transformador 115 V / 14 V C.T., 1 A, 14 VA | Hammond | 166J14 | Chasis, 2 orificios |
| 4 | 1 | BR1 | Puente rectificador 1 A / 1000 V | Rectron | DB107 | DIP-4 |
| 5 | 1 | C1 | Electrolítico 2200 µF, 25 V | Nichicon | UVR1E222MHD | Radial Ø12,5×25 mm, paso 5 mm |
| 6 | 2 | C2, C4 | Electrolítico 10 µF, 63 V | Nichicon | UVR1J100MDD | Radial Ø5×11 mm |
| 7 | 2 | C3, C5 | Cerámico 0,1 µF, 50 V, X7R | KEMET | C320C104K5R5TA | Radial, paso 2,54 mm |
| 8 | 1 | U1 | Regulador 5 V, 1,5 A | STMicroelectronics | L7805CV | TO-220 |
| 9 | 1 | U2 | Regulador 12 V, 1,5 A | STMicroelectronics | L7812CV | TO-220 |
| 10 | 1 | R1 | Resistencia 470 Ω, ¼ W, 5 % | Yageo | CFR-25JB-52-470R | Axial |
| 11 | 1 | R2 | Resistencia 1 kΩ, ¼ W, 5 % | Yageo | CFR-25JB-52-1K | Axial |
| 12 | 1 | D1 | LED rojo 5 mm | Kingbright | WP7113ID | T-1¾ (5 mm) |
| 13 | 1 | D2 | LED verde 5 mm | Kingbright | WP7113GD | T-1¾ (5 mm) |
| | **17** | | | | | |

Notas del BOM. Los footprints del esquemático son los de las librerías de Altium (por ejemplo `RB7.6-15` para los electrolíticos y `HDR1X2` para las borneras) y no coinciden con las piezas reales de la última columna; hay que ajustarlos antes de hacer PCB. Falta elegir el interruptor SW1. Los números de parte de los ítems 1 a 13 (salvo SW1) están verificados en el sitio del fabricante o de un distribuidor [1]–[8]; la corriente de rizado nominal de C1 no está verificada.

## 3. Cálculos

### 3.1 Tensión rectificada

Secundario para cada tensión de red (escalado desde 115 V / 14 V):

- V_s = 14 · V_red / 115
- V_pk = √2 · V_s
- V_dc,pk = V_pk − 2·V_F

| V_red | V_s (rms) | V_pk | V_dc,pk |
|---|---|---|---|
| 99 V | 12,05 V | 17,04 V | 15,04 V |
| 110 V | 13,39 V | 18,94 V | 16,94 V |
| 121 V | 14,73 V | 20,83 V | 18,83 V |

### 3.2 Rizado en C1

ΔV = I_dc / (2·f·C1) = 0,50 / (2 · 60 · 2200·10⁻⁶) = **1,89 V**  (con C1 −20 %: 2,37 V)

V_min = V_dc,pk − ΔV;  V_prom ≈ V_dc,pk − ΔV/2

| V_red | V_min | V_prom | V_min con C1 −20 % |
|---|---|---|---|
| 99 V | 13,15 V | 14,10 V | 12,68 V |
| 110 V | 15,04 V | 15,99 V | 14,57 V |
| 121 V | 16,94 V | 17,89 V | 16,46 V |

### 3.3 Margen de los reguladores

Se compara V_min con la entrada mínima con regulación garantizada [1]: 7 V (L7805C) y 14,5 V (L7812C).

| V_red | Margen U1 (≥ 7 V) | Margen U2 (≥ 14,5 V) | U2 con C1 −20 % |
|---|---|---|---|
| 99 V | +6,15 V | **−1,35 V** | −1,82 V |
| 110 V | +8,04 V | +0,54 V | +0,07 V |
| 121 V | +9,94 V | +2,44 V | +1,96 V |

A tensión nominal el 7812 regula con 0,54 V de margen. Con red −10 % (o con C1 en −20 %) pierde la regulación. El 7805 no tiene problema.

### 3.3.1 Cómo recuperar el margen

- Un secundario más alto: para que V_min(99 V) ≥ 14,5 V se necesita V_s(99 V) ≥ 13,0 V, es decir un secundario nominal ≥ **15,1 V** (en la práctica 16 V). Con 16 V y red 121 V en vacío la tensión en C1 sube a unos 26,0 V, por lo que C1 tendría que ser de 35 V.
- Subir C1 no sirve: para lo mismo con el transformador de 14 V harían falta unos 7700 µF.
- Bajar la corriente de carga total reduce ΔV y mejora el margen.

### 3.4 Disipación y disipador

P = (V_prom − V_out) · I_out

| V_red | P U1 (7805, 0,25 A) | P U2 (7812, 0,25 A) |
|---|---|---|
| 110 V | (15,99 − 5)·0,25 = **2,75 W** | (15,99 − 12)·0,25 = **1,00 W** |
| 121 V | 3,22 W | 1,47 W |

Temperatura de unión al aire libre (T_a = 40 °C, R_thJA = 50 °C/W): T_j = T_a + P·R_thJA.

| | 110 V | 121 V | Conclusión |
|---|---|---|---|
| U1 | 177 °C | 201 °C | **Supera 150 °C: necesita disipador** |
| U2 | 90 °C | 114 °C | Cumple sin disipador (con poco margen a 121 V) |

Disipador para U1 (caso 121 V): R_th total ≤ (125 − 40)/3,22 = 26,4 °C/W → R_thSA ≤ 26,4 − R_thJC − R_thCS = 26,4 − 5 − 1 = **20,4 °C/W** (con 110 V: 24,9 °C/W). Para U2, de ser necesario, R_thSA ≤ 51,8 °C/W.

Rendimiento del tramo lineal (110 V): P_out = 5·0,25 + 12·0,25 = 4,25 W; P_in,dc = 15,99 · 0,50 = 8,0 W; η ≈ **53 %**; los reguladores disipan 3,75 W.

### 3.5 Transformador

I_sec,rms ≈ 1,8 · I_dc = 0,90 A → **90 %** de la corriente nominal (1 A).
S = V_s · I_sec,rms = 14 · 0,90 = 12,6 VA → **90 %** de 14 VA.
I_prim ≈ S / (η·V_red) = 12,6 / (0,7 · 110) ≈ 0,16 A.

Recomendación (no está en el esquema de la guía): fusible en el primario de 250 mA de acción retardada.

### 3.6 Puente rectificador (DB107)

- Corriente media por elemento: I_dc/2 = 0,25 A. Corriente de salida 0,50 A frente a 1,0 A nominal (50 %).
- Pico repetitivo estimado 5–8·I_dc = 2,5–4 A, muy por debajo de I_FSM = 50 A [2].
- Tensión inversa máxima ≈ 24 V frente a 1000 V.

### 3.7 Condensador C1

- Corriente de rizado: I_c,rms = √(I_sec,rms² − I_dc²) = √(0,90² − 0,50²) = **0,75 A**. Debe compararse con la corriente de rizado nominal del UVR1E222MHD (dato pendiente de verificar en la hoja de datos).
- Tensión máxima en vacío (red 121 V, regulación +15 %, 2×0,7 V de diodos): V_s = 16,94 V → V_pk = 23,96 V → V_dc,pk = **22,56 V = 90 %** de 25 V. Con red nominal 110 V: 20,38 V (82 %). El margen recomendado suele ser ≥ 20 %, así que el caso extremo queda ajustado. La guía especifica 25 V; con 35 V el margen sería amplio.
- Todas las tensiones quedan por debajo de los 35 V máximos de los reguladores.

### 3.8 Condensadores de los reguladores

Los valores de prueba del fabricante son C_I = 0,33 µF y C_O = 0,1 µF [1]. C3 y C5 (0,1 µF) cumplen la función de C_O. C2 y C4 (10 µF) mejoran la respuesta a cambios de carga. Con C1 a pocos centímetros de los reguladores no hace falta C_I adicional.

### 3.9 Resistencias de los LED

I = (V_out − V_F) / R

| | V_out | V_F | R | I | P_R |
|---|---|---|---|---|---|
| R1 / D1 (rojo) | 5 V | 1,9 V | 470 Ω | 6,6 mA (5,7 mA con V_F = 2,3 V) | 20 mW (8 % de ¼ W) |
| R2 / D2 (verde) | 12 V | 2,2 V | 1 kΩ | 9,8 mA | 96 mW (38 % de ¼ W) |

Con la tolerancia de los reguladores (5 V ±4 %, 12 V ±5 %) las corrientes varían en 6,2–7,0 mA y 9,2–10,4 mA. Ambas quedan muy por debajo de los límites de un LED de 5 mm. V_F del LED verde es típico a 10 mA [3]; el del rojo (1,9 V) viene de resultados de distribuidor y conviene confirmarlo en la hoja de datos.

## 4. Resumen de verificación

| Comprobación | Resultado | Estado |
|---|---|---|
| V_min de C1 ≥ 14,5 V (red nominal) | 15,04 V, margen 0,54 V | Cumple, ajustado |
| V_min de C1 ≥ 14,5 V (red −10 %) | 13,15 V | **No cumple** |
| V_dc,pk máx. ≤ 35 V (reguladores) | 22,56 V | Cumple |
| V_dc,pk máx. ≤ 25 V (C1) | 22,56 V (90 %) | Cumple con margen escaso |
| T_j de U1 al aire libre | 177–201 °C | **Necesita disipador ≤ 20 °C/W** |
| T_j de U2 al aire libre | 90–114 °C | Cumple |
| Corriente del secundario ≤ 1 A | 0,90 A (90 %) | Cumple |
| Puente: 0,50 A ≤ 1 A, I_FSM 50 A | 50 % de I_o | Cumple |
| Resistencias de los LED, P ≤ ¼ W | 20 mW y 96 mW | Cumple |

**Limitaciones y mejoras propuestas.** El diseño (secundario de 14 V, C1 de 2200 µF/25 V, tal como pide la guía) funciona a red nominal y carga de 0,50 A, pero no mantiene los 12 V con red baja. La mejora es un transformador de 16 V con C1 de 35 V, o reducir la carga total. El 7805 exige disipador.

## 5. Referencias

[1] STMicroelectronics, "L7800 series – Positive voltage regulators," datasheet. https://datasheet.octopart.com/L7805CV-STMicroelectronics-datasheet-61038.pdf
[2] Diodes Incorporated, "DB101–DB107, 1.0 A glass passivated bridge rectifier," DS21211. https://www.diodes.com/assets/Datasheets/products_inactive_data/ds21211_R5.pdf (comprobar contra la hoja del fabricante elegido, Rectron)
[3] Kingbright, "WP7113ID" y "WP7113GD," datasheets. https://www.kingbrightusa.com/images/catalog/SPEC/WP7113ID.pdf, https://www.kingbrightusa.com/images/catalog/SPEC/WP7113GD.pdf
[4] Hammond Manufacturing, "166J14 – Power transformer, low voltage." https://www.hammfg.com/part/166J14
[5] Phoenix Contact, "MKDS 1,5/2-5,08 – PCB terminal block, 1715721." https://www.phoenixcontact.com/en-us/products/printed-circuit-board-terminal-mkds-15-2-508-1715721 (los 400 V / 17,5 A son los de la variante MKDSN 1729128, de iguales datos eléctricos)
[6] Nichicon, "UVR1E222MHD" (RS Online) https://us.rs-online.com/product/nichicon/uvr1e222mhd/70187621/ y "UVR1J100MDD" (RS Components) https://africa.rsdelivers.com/product/nichicon/uvr1j100mdd/nichicon-10%CE%BCf-aluminium-electrolytic-capacitor-63v/5201056
[7] KEMET, "C320C104K5R5TA" (DigiKey). https://www.digikey.com/en/products/detail/kemet/C320C104K5R5TA/818040
[8] Yageo, "CFR-25JB-52-470R" y "CFR-25JB-52-1K" (DigiKey). https://www.digikey.com/en/products/detail/yageo/CFR-25JB-52-470R/2211, https://www.digikey.com/en/products/detail/yageo/CFR-25JB-52-1K/96

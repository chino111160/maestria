# Resultados de simulacion - Ejemplo 05

Generado por `simular.py` a partir de `05-opamp-inversor.cir` (TL072 = macromodelo
lineal `TL072_macro.lib`, GBW 3 MHz). Es un solver propio, no Altium/ngspice.

## .OP (punto de operacion)
| Nodo | Tension [V] | Esperado |
|---|---|---|
| VCC | 5.000 | 5.000 |
| VREF | 2.500 | 2.500 (divisor R1/R2) |
| INV (IN-) | 2.500 | 2.500 (cortocircuito virtual) |
| OUTA | 2.500 | 2.500 (Vref, sin senal) |
| C1B | 2.500 | 2.500 (C1 bloquea DC) |
| OUT (J2) | 0.000 | 0.000 (C4 bloquea DC) |

## .AC (barrido 1 Hz - 10 MHz)
| Parametro | Simulado | Teorico | Origen del teorico |
|---|---|---|---|
| Ganancia en banda media (10 kHz) | 20.00 dB (10.00 V/V) | 20.00 dB (10 V/V) | -R4/R3 |
| Frecuencia de corte inferior fL | 159.0 Hz | 159.2 Hz | 1/(2 pi R3 C1) |
| Frecuencia de corte superior fH | 270.1 kHz | 272.7 kHz | GBW/(1+R4/R3) |

## .TRAN (1 kHz, 100 mV pico, t = 5-10 ms)
| Parametro | Simulado | Teorico |
|---|---|---|
| Amplitud de OUT | 988.3 mV | 987.6 mV |
| Ganancia a 1 kHz | 9.88 V/V | 9.88 V/V |
| Desfase OUT vs IN | -171.1 grados | -171.0 grados |
| Valor medio de OUT | 0.15 mV | 0 mV |
| Valor medio de OUTA | 2.500 V | 2.500 V |
| Excursion de OUTA | 1.512 a 3.489 V | dentro de 0-5 V |

---
tipo: concepto
modulo: [M7]
tags: [rls, estimacion-recursiva, factor-de-olvido, simulink, tclab, lazo-cerrado]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-12-03
fuentes: 4
estado: activo
---

# Mínimos cuadrados recursivos (RLS)

Versión en línea de [[metodo-minimos-cuadrados]]: en vez de recalcular `θ̂` desde cero cada vez que llega un dato nuevo, se actualiza la estimación anterior — imprescindible para identificación en tiempo real / control adaptativo.

## Derivación (lema de inversión de matrices)

Partiendo de `P_k = (Φ_kᵀΦ_k)⁻¹` y aplicando el lema de inversión de matrices `(A+BCD)⁻¹ = A⁻¹ - A⁻¹B(C⁻¹+DA⁻¹B)⁻¹DA⁻¹`, se llega a la actualización recursiva de la covarianza y la ganancia:

```
K_{k+1} = P_k·φ_{k+1} / (1 + φ_{k+1}ᵀ·P_k·φ_{k+1})
θ̂_{k+1} = θ̂_k + K_{k+1}·(y_{k+1} - φ_{k+1}ᵀ·θ̂_k)
P_{k+1} = P_k - P_k·φ_{k+1}·φ_{k+1}ᵀ·P_k / (1 + φ_{k+1}ᵀ·P_k·φ_{k+1})
```

Es decir: **estimación nueva = estimación anterior + ganancia × error de predicción**. La ganancia `K` pondera cuánto confiar en el dato nuevo según la incertidumbre acumulada `P_k`.

## Factor de olvido (forgetting factor) λ∈(0,1]

Para dar más peso a los datos recientes (útil si el sistema varía lentamente en el tiempo):

```
P_{k+1} = (1/λ)·[P_k - K_{k+1}·φ_{k+1}ᵀ·P_k]
```

`λ=1` = memoria infinita (todos los datos pesan igual); `λ` más chico = memoria más corta, más capacidad de adaptación pero más sensible al ruido.

## Algoritmo (pseudocódigo)

1. Inicializar `θ̂_0`, `P_0`, `λ`.
2. Con cada dato nuevo: formar el regresor `φ_k = [-y_{k-1},...,-y_{k-na}, u_{k-1},...,u_{k-nb}]`.
3. Calcular ganancia `K_k`, actualizar `θ̂_k`, actualizar `P_k` (con `λ`).
4. Repetir.

## Variantes para ruido coloreado: RELS y RAML

Si el ruido no es blanco, ARX (`A(q⁻¹)y=B(q⁻¹)u+e`) da estimaciones **sesgadas**. Se extiende a un modelo ARMAX (`A(q⁻¹)y=B(q⁻¹)u+C(q⁻¹)e`):

- **RELS** (Recursive Extended LS): agrega los errores pasados `ε_{k-1},...,ε_{k-nc}` al regresor, calculados como `ε_k = y_k - φ_kᵀθ̂_{k-1}`.
- **RAML** (Recursive Approximate Maximum Likelihood): igual pero con `ε_k = y_k - φ_kᵀθ̂_k` (usa la estimación actualizada, no la anterior).

## Implementaciones resueltas en el vault

- `M7_Modelado e identificacion/choi3 simulaciones/minimos_recursivos.m`: **implementación completa y autocontenida** del algoritmo RLS con factor de olvido (`γ=0.8`) — genera datos sintéticos excitando 3 funciones de transferencia ARX(2,2) conocidas con una secuencia PRBS de 255 muestras (ver [[senales-de-excitacion-para-identificacion]]), corre RLS sobre ellas y grafica la convergencia de `a1,a2,b1,b2` hacia los valores verdaderos — buena demostración de que el algoritmo converge correctamente.
- `choi3 simulaciones/ler.m`: variante que hace LS por lotes primero y luego RLS a partir de ahí, leyendo datos de una prueba PRBS — **el código carga `data2.txt`, pero su propia cabecera y la carpeta usan `data.txt`** (63 filas con la PRBS y la respuesta de la primera planta); cambiar el nombre en la línea `load('data2.txt')` o copiar el archivo antes de reusar el script. Es la versión con la que se hizo el artículo de 2010 (fecha del 04/10/10 en la cabecera).

## El artículo del profesor (2010) y el código que lo reproduce

`choi3 simulaciones/Id_Min_cuadrados_recursivo.pdf` (5 págs.) es el reporte *«Identificación de procesos usando el método recursivo de mínimos cuadrados»* de Ismael Minchala (ITESM, cátedra Identificación de Procesos, ago-dic 2010, hecho en SCILAB). Es el artículo que la lámina 54 de `03_parametricModeling.pdf` pide reproducir («Try reproducing the results…»). Cuenta un experimento completo:

1. **Señal de excitación:** una PRBS generada con un registro de desplazamiento y compuertas XOR (figura de 5 bits; la usada tiene 6 bits, 63 muestras).
2. **Planta variante en el tiempo:** 765 muestras en tres tercios de 255, cada uno con otra planta de segundo orden sin retardo (`Ts=0.5`): `G1p=(0.6806z+0.4834)/(z²−0.7859z+0.3679)`, `G2p=(0.2642z+0.1353)/(z²−0.7358z+0.1353)` y `G3p=(0.9986z+0.83)/(z²+0.2222z+0.6065)`. Los datos salen de aplicar la PRBS con `filter`.
3. **Estimación:** modelo ARX(2,2) sin retardo; LS ponderado por lotes con las primeras `N=10` muestras y después la recursión, con pesos `w_k=(1−λ)λ^{N−k}` (el mismo de la sección de LS ponderado).
4. **Pruebas con distintos factores de olvido** `λ = 0.1, 0.5, 0.8, 0.98`: con `λ` pequeño converge rápido tras cada cambio de planta pero con grandes «sobreimpulsos» en los parámetros; con `λ` cerca de 1 converge lento y casi sin sobreimpulso, lo que conviene para control adaptativo porque no provoca cambios bruscos.
5. **Conclusiones del autor:** el RLS evita la desventaja del método por lotes (no ser recursivo), es de baja complejidad y alta confiabilidad con datos sin ruido, y conocer de antemano el número de coeficientes fue clave para la precisión; también destaca el uso de software libre. Referencias: Landau y Zito (*Digital Control Systems*) y apuntes de Favela (ITESM).

**Código que lo reproduce:** `minimos_recursivos.m` (MATLAB; en el artículo, `γ` es el `λ` de arriba) y `ler.m` (versión interactiva que pide `na`, `nb`, `d` y `γ`).

**Verificado (2026-10-09, copia en el scratchpad con solo `gama` cambiado):** en los cuatro casos el estimador converge a los coeficientes verdaderos de la primera planta (error 0.0000). Tras el cambio a `G2p` tarda 8 muestras en quedar a ±0.05 con `γ=0.1`, 13 con 0.5, 24 con 0.8 y 221 con 0.98; el máximo `|θ|` en los 30 pasos siguientes (sobreimpulso, porque los parámetros verdaderos no pasan de 0.74) baja de 2.02 y 1.99 a 1.18 y 0.79. Con `γ=0.98` al final del segundo tramo aún queda un error de 0.032. Esto coincide con la narración de las figuras 7–10 del artículo.

## Los dos modelos de Simulink de la carpeta (revisados el 2026-12-03)

Se leyeron descomprimiendo los `.slx` (ZIP con XML; el código del bloque MATLAB Function está en `simulink/stateflow/chart_N.xml`). No se ejecutaron.

### `lsr_motor_simulink.slx`: plantilla sin terminar (motor DC)

Es de Minchala (abr-2023, MATLAB R2022a).

- **Planta:** 20/(0.1s+1), con un retardo de transporte de 50 ms.
- **Lazo:** cerrado. El PI discreto se ajustó con el PID Tuner: Kp ≈ 0.0024, Ki ≈ 0.0966, Ts = 50 ms. La referencia es una constante de 100 y no hay saturación ni anti-windup.
- **Regresores:** tres retardos unitarios generan u(k−1), u(k−2) e y(k−1), que entran al bloque `LSR`.
- **El bloque `LSR` está sin implementar:**
  - devuelve su entrada (`y = u`);
  - `persistent theta = rand(1,3);` no es MATLAB válido (las variables persistentes se inicializan con `if isempty(...)`), así que **el modelo no compila**;
  - el factor de olvido es γ = 0.7, muy bajo; lo habitual es 0.95–0.99.
- **Lo que debería estimar.** Discretizando con retenedor de orden cero y T = 0.05 s, a = e^(−0.5) = 0.6065 y b = 20(1 − a) = 7.869. El retardo de 50 ms es justo una muestra, así que **y(k) = 0.6065·y(k−1) + 7.869·u(k−2)**. Para el orden [u(k−1), u(k−2), y(k−1)] el resultado esperado es **θ ≈ [0, 7.869, 0.6065]**: el coeficiente de u(k−1) debe salir casi 0, y eso sirve para comprobar que el retardo se modeló bien.
- **Riesgo de diseño: excitación en lazo cerrado.** Con referencia constante, la excitación desaparece al acabar el transitorio. Sin información nueva, el término P/γ hace crecer P sin freno (*windup* de la covarianza) y θ queda a merced del ruido. Con γ = 0.7 ocurre en pocas muestras. Remedios:
  - excitar la referencia con escalones o una PRBS (ver [[senales-de-excitacion-para-identificacion]]);
  - subir γ;
  - acotar la traza de P;
  - congelar la actualización cuando ψᵀPψ es muy pequeño.

### `singleHeater_modelsComparison.slx`: TCLab con cuatro modelos

El original es de TCLab/APMonitor (2017); Minchala lo modificó en abr-2025 (R2024b). Con un paso de 1 s y un *Real-Time Pacer*, compara a partir del mismo mando del calefactor (un deslizador, 50 %):

- un modelo lineal, 0.6/(120s+1) con retardo de 3 s y temperatura inicial de 23 °C;
- un modelo no lineal (`arduino_sim`);
- el equipo real (`arduino_lab1`);
- un estimador RLS.

**El RLS sí está implementado:**

```matlab
gamma = 0.9;  psi_k = [yk1 uk1 uk2]';
c = 1 + psi_k'*P*psi_k;
L = 1/(gamma*c) * P*psi_k;
theta = theta + L*(yk - psi_k'*theta);
P = (1 - L*psi_k')*P/gamma;     % <- error
y = psi_k'*theta;
```

Tiene dos problemas, que además son los **errores típicos** al pasar RLS a código:

1. **`1` en lugar de `eye(3)`.** `1 - L*psi_k'` resta elemento a elemento: da `ones(3) - Lψᵀ`, no `I - Lψᵀ`. P deja de ser simétrica y definida positiva, y lo esperable es que diverja. Corrección: `P = (eye(3) - L*psi_k')*P/gamma;`.
2. **Ganancia mal escalada.** Con factor de olvido, la forma correcta es **L = Pψ / (γ + ψᵀPψ)**. El código usa Pψ / (γ·(1 + ψᵀPψ)); las dos coinciden solo con γ = 1.

**Desajuste de orden y retardo.** Con un retardo de 3 s y Ts = 1 s, la entrada que de verdad influye es u(k−4). El regresor llega solo a u(k−2), salvo que el bloque `Delay` (etiquetado `u(t-2)`) tenga más pasos; su longitud no se pudo confirmar en el XML. Como referencia, el modelo lineal discretizado con retenedor de orden cero da a = e^(−1/120) ≈ 0.9917 y b = 0.6(1 − a) ≈ 0.0050 °C/%.

**Qué enseña.** Comparar modelos físicos, empíricos y adaptativos contra el equipo real es la pregunta central de M7. Con las dos correcciones de arriba, este modelo es un buen banco para ver cómo el RLS sigue la **no linealidad térmica**, que el modelo lineal fijo no captura.

## Fuentes

- [`M7_Modelado e identificacion/choi3 simulaciones/Id_Min_cuadrados_recursivo.pdf`](<../../M7_Modelado e identificacion/choi3 simulaciones/Id_Min_cuadrados_recursivo.pdf>) (artículo de Minchala, 2010)
- [`M7_Modelado e identificacion/03_parametricModeling.pdf`](<../../M7_Modelado e identificacion/03_parametricModeling.pdf>) (slides 16–43 y 54)
- [`choi3 simulaciones/lsr_motor_simulink.slx`](<../../M7_Modelado e identificacion/choi3 simulaciones/lsr_motor_simulink.slx>), [`singleHeater_modelsComparison.slx`](<../../M7_Modelado e identificacion/choi3 simulaciones/singleHeater_modelsComparison.slx>)
- [`choi3 simulaciones/minimos_recursivos.m`](<../../M7_Modelado e identificacion/choi3 simulaciones/minimos_recursivos.m>), [`ler.m`](<../../M7_Modelado e identificacion/choi3 simulaciones/ler.m>)

## Ver también

[[metodo-minimos-cuadrados]], [[senales-de-excitacion-para-identificacion]], [[ecuaciones-yule-walker]], [[proyecto-identificacion-valvula-control]] (candidato para re-identificar en línea con RLS en vez de solo gráficamente)

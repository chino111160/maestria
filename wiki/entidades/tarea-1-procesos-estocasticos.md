---
tipo: entidad
modulo: [M2]
tags: [probabilidad, bayes, binomial, teorema-del-limite-central, grandes-desviaciones, proceso-de-bernoulli, tarea, trabajo-entregado]
fecha_creacion: 2026-12-03
fecha_actualizacion: 2026-12-04
fuentes: 4
estado: archivado
---

# Tarea 1 de Procesos Estocásticos (febrero de 2026)

Es la primera tarea de M2, de [[luis-ismael-minchala]], fechada el 5-feb-2026. Tiene **cinco problemas básicos** de probabilidad y **dos extra de dificultad alta**. Se entregó escaneada en la plataforma.

**Fuentes** en `M2_Procesos Estocasticos/e-mails/Jupiter_proyectos/`. Se leyeron solo estos archivos, sin recorrer el entorno que hay en la carpeta.

| Archivo | Fecha | Qué es |
|---|---|---|
| `tarea1.pdf` | 5-feb-2026 | Enunciado (LaTeX, 2 págs.). `tarea1_09022026.pdf` era una copia idéntica (mismo MD5), retirada a `reciclaje/` el 2026-12-04 |
| `Procesos estocásticos_Tarea 1.pdf` / `.docx` | 9-feb-2026 | **Informe entregado** (Word, 7 págs.) |
| `Tarea1_Procesos_Estocasticos.ipynb` | 8-feb-2026 | Cuaderno con el nombre del estudiante; **nunca se ejecutó** (no tiene salidas) |
| `deepseek_python_20260206_dccb8b.py` | 6-feb-2026 | Script generado con DeepSeek, con los resultados numéricos |

## Problemas y verificación (2026-12-03)

Se recalculó todo en Python.

| # | Problema | Respuesta en las fuentes | Verificación |
|---|---|---|---|
| 1 | 4000 usuarios con la versión A, 5000 con la B, 3000 fallos, 1500 de ellos en B. ¿P(B \| fallo)? | 1500/3000 = **0.5** (Bayes, o directamente la definición de probabilidad condicional) | ✓ |
| 2 | Eventos disjuntos con P(A) = 1/4 y P(B) = 1/3. ¿P(A ∪ B)? | **7/12** | ✓ |
| 3 | 200 personas: 30 solo fútbol, 100 solo baloncesto, 70 ambos. ¿P(baloncesto \| fútbol)? | 70/100 = **0.7** | ✓ |
| 4 | Un dado lanzado 20 veces. ¿P(el 4 sale exactamente 7 veces)? | Binomial C(20,7)(1/6)⁷(5/6)¹³; el informe da **≈ 0.00126** | ✗ **El valor correcto es 0.02588** (≈ 20 veces más). El cuaderno (`binom.pmf`) y el script tienen la fórmula correcta; el error está solo en el número del Word |
| 5 | Pasajeros por taxi con pᵢ = 0.10, 0.25, 0.25, 0.15, 0.15, 0.05, 0.05. ¿P(X ≤ 3)? | **0.75** (suma acumulada) | ✓; el informe escribe «P(X < 3)» en la última línea, una errata |
| 6 | Xₖ uniformes en {1,…,6}, Sₙ = ΣXₖ. Expresión de P(Sₙ = 4n) y aproximación con el TLC | El informe solo define el TLC. El script trae la aproximación normal | Desarrollo abajo |
| 7 | Proceso de Bernoulli, T = primer éxito, N(m) = éxitos hasta m. Demostrar que no son independientes y calcular P(T > m \| N(m) = 0) | El cuaderno y el script dan **1**, sin demostración; el informe no lo resuelve | ✓ (el valor); demostración abajo |

### Problema 6, desarrollado

**Expresión exacta.** Se cuentan las formas de sumar 4n con n dados. Por inclusión-exclusión sobre los dados que superan 6:

P(Sₙ = 4n) = 6⁻ⁿ · Σⱼ (−1)ʲ · C(n, j) · C(4n − 6j − 1, n − 1)

La suma va hasta que 4n − 6j − 1 < n − 1.

**Aproximación normal (TLC local).** E[Sₙ] = 3.5n y Var[Sₙ] = 35n/12. El valor 4n está a 0.5n de la media, así que:

P(Sₙ = 4n) ≈ exp(−3n/70) / √(35πn/6)

| n | Exacta | TLC | TLC / exacta | Cramér / exacta |
|---|---|---|---|---|
| 1 | 0.1667 | 0.2238 | 1.34 | 1.38 |
| 5 | 0.08372 | 0.08432 | 1.007 | 1.033 |
| 20 | 0.02242 | 0.02217 | 0.989 | 1.008 |
| 100 | 3.172·10⁻⁴ | 3.215·10⁻⁴ | 1.014 | 1.002 |

**El matiz que falta en la tarea: es una gran desviación.** El punto 4n está a 0.5n/√(35n/12) ≈ 0.29√n desviaciones de la media: **se aleja con n**. Por eso la aproximación correcta no es la normal, sino la de **Cramér**, que usa la distribución reponderada exponencialmente para que su media sea 4:
- θ ≈ 0.1746;
- tasa I(4) = 4θ − ln M(θ) ≈ **0.04325**, donde M es la función generadora de momentos;
- varianza reponderada ≈ 2.759.

Con eso, P ≈ e^(−n·I) / √(2πn·2.759). El TLC usa en cambio el exponente 3/70 ≈ 0.04286. La diferencia parece mínima, pero **el error relativo crece exponencialmente**: con n = 1000 la aproximación normal ya sobreestima en torno al 45 %, mientras que la de Cramér acierta con un error del 0.2 % ya en n = 100.

### Problema 7, la demostración

{N(m) = 0} y {T > m} son **el mismo evento**: que los primeros m ensayos fallen. Por tanto:

- P(T > m | N(m) = 0) = **1**.
- No son independientes: P(T > m, N(m) = 0) = (1 − p)ᵐ, pero P(T > m)·P(N(m) = 0) = (1 − p)²ᵐ. Las dos coinciden solo si (1 − p)ᵐ ∈ {0, 1}, lo que no ocurre con p ∈ (0, 1) y m ≥ 1.

T es geométrica y N(m) es binomial(m, p): el tiempo de espera y el conteo **del mismo proceso** están ligados por {T > m} ⇔ {N(m) = 0}. Es la misma dualidad que hay entre los tiempos entre llegadas y el conteo de un proceso de Poisson.

## Lo que enseña

- **Revisar el número final contra el código.** La fórmula del problema 4 estaba bien en tres sitios, pero el valor que se entregó no salió de ninguno de ellos. Ejecutar el cuaderno antes de copiar el resultado lo habría evitado.
- **El TLC describe el centro, no las colas.** Para probabilidades de eventos raros, la herramienta es la teoría de grandes desviaciones (Cramér).

## Conexión con la tesis y con la maestría

- **Bayes (problema 1).** Es la versión mínima de la **fusión bayesiana** de SynchroCity (ver [[protocolo]]) y del clasificador de [[proyecto-clasificador-spam-naive-bayes]].
- **Llegadas de vehículos (problema 7).** El proceso de Bernoulli y su límite, el de Poisson, son el modelo estándar de llegadas a una intersección. La relación entre tiempo de espera y conteo es la que usa un controlador semafórico que decide por «tiempo sin detecciones» (*gap-out*).
- **Eventos raros (problema 6).** Una congestión extrema o una anomalía en la sombra están en la cola de la distribución, justo donde la aproximación normal se equivoca más. Enlaza con la detección de anomalías de [[practica-deteccion-anomalias-botnets-m5]].

## Ver también

[[m2-procesos-estocasticos]], [[fundamentos-de-probabilidad]], [[estadistica-descriptiva-y-momentos]]

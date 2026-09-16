---
tipo: concepto
modulo: [M3]
tags: [programacion-entera, branch-and-bound, plem, optimizacion]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Programación entera y modelado lógico (PLEM)

Capítulo 5 de M3 (profesor Santiago Torres, PhD; basado en Hillier & Lieberman cap. 11 y Taha). Fuente: un cuaderno de estudio interactivo propio ya elaborado (`Cuaderno de Estudio · Cap. 5...html`) — contenido excepcionalmente completo, se resume aquí en vez de reescribirlo desde cero.

## PL vs. PE vs. PLEM

Misma función objetivo/restricciones lineales; la diferencia es qué valores admiten las variables:

| Tipo | Exige | Ejemplo |
|---|---|---|
| **PL** (lineal) | Variables reales | 3.74 L de pintura |
| **PE** (entera) | Variables enteras | 4 máquinas |
| **PLEM** (entera mixta) | Algunas enteras, resto continuas | 4 máquinas + 3.74 L |

**Variable binaria**: `xj∈{0,1}` — modela decisiones sí/no. Un problema con todas las variables binarias es Programación Entera Binaria (PEB).

## Por qué no basta con redondear

El óptimo del relajamiento lineal (ignorando integralidad) **no es** el redondeo del óptimo entero — puede quedar lejos o incluso ser infactible. Ejemplo: relajamiento óptimo en `(5.5, 4.5)` con `f=34.5`; óptimo entero real `(5,4)` con `f=31` (no es el redondeo). En una variante del mismo problema el óptimo entero salta a `(0,8)`, completamente distinto del redondeo.

## Ejemplo prototipo: California Manufacturing Co.

Decisión de construir fábricas/almacenes en LA/SF con capital limitado — enseña a traducir un enunciado en palabras a un modelo PEB:

```
max Z = 9x1 + 5x2 + 6x3 + 4x4
s.a.  6x1+3x2+5x3+2x4 ≤ 10      (presupuesto)
      x3+x4 ≤ 1                 (a lo sumo un almacén)
      x3≤x1,  x4≤x2              (almacén condicionado a fábrica en esa ciudad)
      xj∈{0,1}
```

Óptimo (resuelto con Branch & Bound): `(1,1,0,0)`, `Z=14` — construir ambas fábricas, ningún almacén.

## Los 5 patrones de modelado lógico con binarias

Todo modelado avanzado con PEB combina estos "interruptores":

1. **Activación/desactivación (Big-M)**: `f(x) ≤ d + M·y`. Si `y=0` → restricción activa (`f(x)≤d`). Si `y=1` → `M` la vuelve irrelevante (desactivada). `M` debe ser suficientemente grande para desactivar sin ser tan enorme que dañe la estabilidad numérica del solver.
2. **Cumplir K de N restricciones**: cada restricción `i` obtiene su interruptor `yᵢ`; la ecuación contadora es `Σyᵢ = N-K` (se cuentan las *apagadas*, porque la suma solo puede sumar los `yᵢ=1`).
3. **Menú de valores discretos** (sin necesitar M): `f(x)=Σdᵢyᵢ` con `Σyᵢ=1` — la multiplicación por cero anula las opciones no elegidas.
4. **Costo fijo** (*fixed-charge*): candado `x ≤ M·y` acopla la binaria "¿arranco?" con la variable continua de producción; en minimización, el solver nunca paga `k` (el costo fijo) sin necesidad — `min Z = cx + ky`.
5. **Entera general → binaria**: cualquier entero `0≤x≤u` se escribe como suma de potencias de 2: `x=Σ2ⁱyᵢ` (igual que representación binaria en memoria) — así un modelo mixto se vuelve PEB puro, más fácil de ramificar (2 ramas por variable en vez de muchas).

## Branch & Bound

Con `n` binarias hay `2ⁿ` combinaciones — inviable por fuerza bruta para `n` grande. B&B poda ramas sin explorarlas, con 3 ingredientes:

- **Ramificación (branch)**: fijar una variable en 0 o en 1, generando dos subproblemas.
- **Acotamiento (bound)**: resolver el relajamiento PL de cada subproblema — su óptimo es una **cota superior** (para maximización, más permisivo que el problema entero).
- **Sondeo (fathoming)** — descartar una rama si: (1) su cota ≤ la mejor solución entera hallada hasta ahora (la *incumbente* `Z*`); (2) su relajamiento PL es infactible; (3) su óptimo PL ya es entero (candidata a nueva incumbente).

**Ejemplo completo trabajado** (California Mfg.): relajamiento completo da cota 16; se generan 6 subproblemas (SP1-SP6) ramificando en orden `x1,x2,x3,x4`; converge a la incumbente `Z*=14` en `(1,1,0,0)`, evitando explorar las 16 combinaciones (`2⁴`) por fuerza bruta.

## Ejercicios resueltos adicionales (ya en el material)

- **Selección de proyectos con presupuesto de capital** (5 proyectos, 3 años, $25M/año): óptimo = proyectos {1,2,3,4}, rendimiento `Z=$95M` (el proyecto 5 se descarta por romper el presupuesto del año 3 sin compensar en rendimiento).
- **Reparto de tareas del hogar** (Eve & Steven, asignación con restricciones de igualdad): `xij` binaria por persona-tarea, cada tarea a exactamente una persona, cada persona con exactamente 2 tareas — enumeración de las `C(4,2)=6` combinaciones, óptimo 18.4 h/semana.

## Fuentes

- [`M3 Matematicas Avanzadas/Cuaderno de Estudio · Cap. 5 — Programación Entera y Modelado Lógico (PLEM).html`](<../../M3 Matematicas Avanzadas/Cuaderno de Estudio · Cap. 5 — Programación Entera y Modelado Lógico (PLEM).html>)

## Ver también

[[algoritmos-metaheuristicos-optimizacion]], [m3-matematicas-avanzadas](../modulos/m3-matematicas-avanzadas.md)

---
tipo: concepto
modulo: [M3]
tags: [kkt, gradiente, newton, optimizacion-convexa]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 2
estado: activo
---

# Optimización no lineal y convexa

Capítulos 6-7 de M3: programación no lineal (gradiente, Newton, KKT, programación cuadrática) y su especialización a problemas convexos (donde óptimo local = óptimo global — ver también la definición formal de convexidad en [[fundamentos-de-optimizacion]]).

## Optimización no restringida

Condición necesaria (y suficiente si `f` es cóncava, para maximización): `∇f(x*)=0`. Con restricción de no negatividad `xⱼ≥0`, la condición se relaja para permitir que el óptimo esté en la frontera (`xⱼ*=0` con derivada negativa ahí).

## Búsqueda por gradiente (gradient ascent/descent)

1. Elegir tolerancia `ε` y punto inicial `x'`.
2. Calcular `∇f(x')` (dirección de máximo crecimiento).
3. Encontrar `t*` que maximice `f(x'+t·∇f(x'))` (búsqueda de línea).
4. Actualizar `x'=x'+t*·∇f(x')`; parar si `|∂f/∂xⱼ|≤ε` para toda `j`.

**Ejemplo trabajado**: `max f(x)=2x1x2+2x2-x1²-2x2²` (cóncava) converge en 3 iteraciones a `x*=(1,1)` — la trayectoria **zigzaguea** hacia el óptimo en vez de ir en línea recta (comportamiento típico del gradiente puro, motiva métodos de segundo orden como Newton).

## Método de Newton

Aproxima `f` por su expansión de Taylor de 2º orden (trunca después del término de la segunda derivada) y maximiza esa aproximación cuadrática exactamente en cada paso:

```
x' = x - [∇²f(x)]⁻¹·∇f(x)
```

con `∇²f(x)` la matriz Hessiana. Converge más rápido que el gradiente puro (evita el zigzagueo) pero requiere calcular e invertir la Hessiana en cada paso.

## Condiciones de Karush-Kuhn-Tucker (KKT)

Condiciones necesarias (y suficientes bajo ciertos supuestos, ej. convexidad) para optimalidad en programación no lineal **restringida** `max f(x)` s.a. `gᵢ(x)≤bᵢ`, `x≥0`:

1. **Estacionariedad**: `∂f/∂xⱼ - Σᵢ uᵢ·∂gᵢ/∂xⱼ = 0` en `x=x*`, para toda `j`.
2. **Complementariedad**: `xⱼ*·(∂f/∂xⱼ - Σᵢ uᵢ·∂gᵢ/∂xⱼ) = 0`.
3. **Factibilidad primal**: `gᵢ(x*) - bᵢ ≤ 0` para toda `i`.
4. **Complementariedad de holgura**: `uᵢ·[gᵢ(x*)-bᵢ] = 0` (el multiplicador `uᵢ` es cero si la restricción no está activa).
5. **No negatividad**: `xⱼ*≥0`, `uᵢ≥0`.

Ejemplo aplicado: `max f(x)=ln(x1+1)+x2` s.a. `2x1+x2≤3`, `x1,x2≥0`.

## Programación cuadrática (forma general no lineal)

```
max f(x) = cx + (1/2)xᵀQx    s.a. Ax≤b, x≥0
```

con `Q` simétrica (`qᵢⱼ=qⱼᵢ`). Ejemplo: `f(x1,x2)=15x1+30x2+4x1x2-2x1²-4x2²` s.a. `x1+2x2≤30` — se resuelve vía la función de Lagrange (ver también [[programacion-lineal-simplex-dualidad]] para la versión con `D` positiva definida).

## Optimización convexa (Cap. 7)

Un problema es **convexo** si minimiza (o maximiza el negativo de) una función convexa sobre un conjunto convexo — en ese caso **todo óptimo local es global**, la propiedad más valiosa de toda la teoría de optimización (ver la definición formal en [[fundamentos-de-optimizacion]]). Ejemplos de problemas convexos: **programación lineal**, **programación cuadrática** (con `Q` positiva semidefinida), y **regresión por mínimos cuadrados** (`min ‖Ax-b‖²` — conecta directo con [[metodo-minimos-cuadrados]] de M7: mínimos cuadrados es, formalmente, un caso particular de optimización convexa sin restricciones).

## Fuentes

- [`M3_Matematicas Avanzadas/Matemáticas Avanzadas_Cap6.pptx`](<../../M3_Matematicas Avanzadas/Matemáticas Avanzadas_Cap6.pptx>) (35 slides)
- [`M3_Matematicas Avanzadas/Matemáticas Avanzadas_Cap7.pptx`](<../../M3_Matematicas Avanzadas/Matemáticas Avanzadas_Cap7.pptx>) (22 slides)

## Ver también

[[fundamentos-de-optimizacion]], [[programacion-lineal-simplex-dualidad]], [[metodo-minimos-cuadrados]] (M7)

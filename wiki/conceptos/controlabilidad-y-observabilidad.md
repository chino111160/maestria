---
tipo: concepto
modulo: [M7]
tags: [controlabilidad, observabilidad, espacio-de-estados]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Controlabilidad y observabilidad

Dos propiedades estructurales de un sistema en [[espacio-de-estados]] que determinan qué es posible hacer con él: ¿se puede llevar a cualquier estado deseado con la entrada? ¿se puede reconstruir el estado interno a partir de lo que se mide en la salida?

## Controlabilidad

Un sistema es **completamente controlable** si es posible llevarlo desde cualquier estado inicial a cualquier estado deseado en un número finito de periodos, con una señal de control no acotada. Si alguna variable de estado es independiente de la señal de control, esa variable no se puede controlar y el sistema es no controlable.

**Matriz de controlabilidad**: `M = [H, GH, G²H, ..., Gⁿ⁻¹H]`. El sistema es controlable si y solo si `rank(M) = n` (n = orden del sistema).

**Ejemplo numérico (MATLAB `ctrb`)**: con `G=[-1 0; 0 -2]`, `H1=[2;3]` da `M1=[2 -2; 3 -6]`, `det(M1)=-6≠0` → `rank=2`, **controlable**. Con `H2=[2;0]` (el estado `x2` nunca recibe entrada), toda la segunda fila de `M2` se anula → `rank=1`, **no controlable** — pérdida de controlabilidad exactamente como predice el álgebra.

## Observabilidad

Un sistema es **completamente observable** si el estado inicial `x(0)` se puede determinar a partir de observar la salida `y(k)` durante un número finito de periodos. Es la propiedad que hace posible reconstruir estados no medibles — la base teórica de por qué [[../modulos/m7-modelado-identificacion|un observador o el filtro de Kalman]] pueden funcionar.

**Matriz de observabilidad**: `N = [C; CG; CG²; ...; CGⁿ⁻¹]`. El sistema es observable si y solo si `rank(N) = n`.

**Ejemplo numérico (MATLAB `obsv`)**: con `G=[-1 0; 0 -2]`, `C1=[1 5]` da `N1=[1 5; -1 -10]`, `det(N1)=-5≠0` → `rank=2`, **observable**. Con `C2=[1 0]` (la salida nunca "mira" `x2`), ambas filas de `N2` son proporcionales → `rank=1`, **no observable** — `x2(0)` no deja rastro en `y(k)`.

## Dualidad

Controlabilidad y observabilidad son duales: la estructura de la prueba (matriz apilada de potencias de `G`, rango completo) es idéntica, intercambiando `H↔Cᵀ`. Esto es consistente con que las formas canónicas controlable/observable de [[espacio-de-estados]] sean transpuestas entre sí.

## Por qué importa para control

Solo se puede diseñar un controlador por realimentación de estado (asignación de polos) si el sistema es controlable. Solo se puede construir un observador/estimador de estado (o usar el filtro de Kalman) si el sistema es observable. Estas dos pruebas son el primer chequeo antes de diseñar cualquier lazo de control en espacio de estados — relevante para el ejercicio de control de la sombra digital de tráfico SynchroCity de la tesis.

## Fuentes

- [`M7_Modelado e identificacion/04_StateSpace.pdf`](<../../M7_Modelado e identificacion/04_StateSpace.pdf>) (slides 28–41)

## Ver también

[[espacio-de-estados]], [[sintonia-pid]] (alternativa de control clásico, sin necesidad de controlabilidad/observabilidad formal), [[control-por-realimentacion-de-estados]] (la controlabilidad permite colocar polos y planificar la `u` de mínima energía hasta un estado dado; ejemplo RLC en [[practica-rlc-espacio-de-estados]])

# Enunciado del problema — Proyecto final (para el aula virtual, hito del 20-nov-2026)

**Plataforma:** A — EPC (DataLights) + NI myDAQ, bloque del motor DC.  **Grupo:** Efraín Alvarado y [nombre del compañero].

**Problema.** Una banda transportadora accionada por un motor DC necesita (i) una medición limpia de la velocidad para
regularla y (ii) una estimación de la carga mecánica, que no se mide (no hay sensor de par), para detectar atascos o
desgaste de rodamientos y programar mantenimiento. El único sensor es un encóder de 36 pulsos por vuelta: con Ts = 20 ms,
la resolución del conteo directo es de 8.7 rad/s. Se implementará en línea un filtro de Kalman sobre un modelo del motor
identificado con datos propios (PRBS en la región lineal, validación con registros distintos) y aumentado con una
perturbación de carga equivalente en la entrada, que estime la velocidad con mejor resolución que el conteo de pulsos y
la carga, y detecte la aplicación del freno de fricción (dos niveles de freno en un escenario de 60 s). Se evaluará con
RMSE contra una referencia fuera de línea (ángulo acumulado), NIS, blancura de la innovación, y comparación con la medición
cruda, una media móvil y el observador de Ackermann de la Práctica 4. Las extensiones para puntos adicionales se declararán
en el avance del 24-nov-2026.

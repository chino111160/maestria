---
tipo: estudio
tags: [pendientes]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-18
estado: activo
---

# Pendientes

Prácticas, exámenes, entregas y hitos de tesis con fecha conocida. Se actualiza al ingerir un enunciado (`Enunciado Practica-N.pdf`, `Enunciado Examen-*.pdf`) o al mencionar una fecha en conversación.

| Fecha | Módulo | Ítem | Estado |
|---|---|---|---|
| sin fecha en el material | M7 | **Assignment no. 1** (`02_LTI_systems.pdf`, slides 112–114): 9 ejercicios — (1) autocorrelación manual de una serie de temperaturas de reactor; (2) simular AR(2) y comparar ACF para N=70 vs N=200; (3) clasificar 2 sistemas (estable/causal/lineal/invariante/sin memoria); (4) respuesta al escalón por convolución de `h[n]=a⁻ⁿu[-n]`; (5) resolver una LCCDE de 2° orden; (6) periodicidad de 2 exponenciales complejas; (7) salida de un sistema LTI dado `H(e^jω)` con entrada seno; (8)-(9) transformada de Fourier de ventanas rectangular y coseno-realzada (Hann) | pendiente — confirmar fecha de entrega con el profesor |
| sin fecha en el material | M7 | **Activity no. 1** (`03_parametricModeling.pdf` slide 8): estimar un AR(p) por Yule-Walker sobre el dataset real `ar.txt`, calcular varianza/espectro, sintetizar la serie con condiciones iniciales iguales y distintas, analizar el error (estadística descriptiva, ACF, espectro) | **parcialmente resuelto** — `choi3 simulaciones/yuleWalker_fo.m`/`yuleWalker_so.m` implementan el método pero sobre datos sintéticos (`randn`), no sobre `ar.txt`. Falta re-ejecutar con el dataset real para cerrar la actividad tal como se pidió |
| sin fecha en el material | M7 | **Activity no. 2** (`03_parametricModeling.pdf` slides 26–27): ajustar `ŷ(t)=Σθᵢu0(t)ⁱ` a `y0=tan(u0·0.9π/2)` por LS para distintos `n`, validar con el error | **resuelto** — `choi3 simulaciones/idEx.m` |
| sin fecha en el material | M7 | **Assignment no. 2** (`03_parametricModeling.pdf` slide 55): (1) reportar Activity 1, (2) reportar Activity 2, (3) aplicar LS al dataset `valve.txt` con entrada escalón (5V) y entrada senoidal (2.5V amplitud, offset 5V, 0.1Hz) | **abierto** — (1) y (2) tienen resolución parcial/completa arriba, pero (3) no se ha hecho: el proyecto de válvula ([[proyecto-identificacion-valvula-control]]) usó identificación **gráfica**, no LS/ARX sobre `valve.txt` con esas dos entradas específicas |
| sin fecha en el material | M7 | **Class activity** (`06_Observers.pdf` slide 21): diseñar control por asignación de polos con observador de estado para un motor DC (`Ts=50ms`, `H·Gp(z)=(26.29z⁻¹+31.58z⁻²)/(1-1.245z⁻¹+0.3448z⁻²)`) | pendiente — no resuelto en el vault |
| sin fecha en el material | M7 | **Assignment `07_ModelValidation.pdf`** (slide 20): dividir `valve.txt` en 70/30 estimación/validación, reajustar ARX solo en estimación, reportar FIT en ambos conjuntos (simulación y predicción a un paso), graficar autocorrelación y correlación cruzada de residuos con bandas 95%, y si falla proponer un cambio estructural | **abierto** — depende de resolver primero el ítem 3 del Assignment no. 2 de arriba (ajustar LS/ARX a `valve.txt`), que tampoco está hecho. Es la tarea de cierre de todo el ciclo M7 (identificación→validación) |
| S2 del curso (fecha calendario no confirmada) | M8 | **Prueba U1** (cuestionario, cubre los 5 temas de la Unidad 1: redes industriales e I4.0, OT, modelo de madurez, pirámide CIM, control vs. datos) + **Informe L1** (formato IEEE doble columna, repositorio GitHub, rúbrica APE) | pendiente — cierra la Unidad 1 (20%+30% de la nota) |
| sin fecha en el material | M7 | Ejemplo de clase con EKF (`battmodel.m` + `ekf.m`, estado de carga de batería) referenciado en `05_Kalman_Filter.pdf` slide 27 | **archivos no presentes en el vault** — conseguir con el profesor o en la plataforma del curso antes de poder ejecutarlo |
| **urgente antes de sustentar** | Tesis | Con la v4 ([[../tesis/correcciones-protocolo]]): (1) **ejecutar la búsqueda PRISMA real (OE1)** y completar el diagrama/tabla del anexo, hoy plantilla; (2) verificar con EMOV-EP que SCATS opera en Cuenca; (3) confirmar HBEFA 4.2 en la versión de SUMO; (4) confirmar título/autores de la presentación DEET (`quito2025gemelos`) y los factores de impacto 6,8/2,7; (5) alinear póster y PPTX con v4 (siguen en v3, con Google Maps y "5 o más intersecciones"); (6) decidir con el director si se acepta el alcance de 2 intersecciones | pendiente |
| S1: jul–dic 2026 | Tesis | **OE1** (revisión sistemática PRISMA) y **OE2** (adquisición de datos + construcción del dataset Cuenca-ITS, ≥3,000 fotogramas anotados, CPE≤5%) — ver [[../tesis/cronograma]] | pendiente — protocolo firmado 13-jul-2026, S1 en curso |
| S2: ene–jun 2027 | Tesis | **OE3** (modelo de fusión bayesiana, MAPE≤15%) + inicio **OE4** (evaluación CSA) | pendiente |
| S3: jul–dic 2027 | Tesis | Cierre **OE4** (≥30 réplicas por escenario) + **OE5** (artículo Q1/Q2, ponencia, repositorio reproducible) | pendiente |

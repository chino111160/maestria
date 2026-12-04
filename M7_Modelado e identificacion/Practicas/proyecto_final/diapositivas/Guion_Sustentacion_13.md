# Guion corto de la sustentación (13 láminas, 15 min + 5 de preguntas)

Proyecto final M7 · jue 10-dic-2026, 10h30, despacho del docente.
Láminas: `Diapositivas_Kalman_Motor_Sustentacion.pdf` (versión corta en lenguaje sencillo). La versión larga de 17 láminas, la que se entregó, queda como respaldo.

| Lámina | Tiempo | Qué decir |
|---|---|---|
| Portada | 0:15 | Nombre y título. |
| 1. El problema | 1:00 | Si algo frena al motor, nadie mide esa carga; solo hay un encoder de 36 pulsos por vuelta. Pregunta: con los pulsos, ¿se puede saber la velocidad y la carga? |
| 2. El equipo | 1:00 | MATLAB, myDAQ y EPC. PWM de 50 ms por la salida digital; se cuentan los pulsos al final de cada periodo. Tierras unidas. |
| 3. Conocer al motor | 1:30 | No es lineal: modelo solo entre 25 % y 50 %. Se prendió y apagó al azar. La velocidad de ahora depende de la anterior y del voltaje. Acierta 83.8 % con datos nuevos. |
| 4. La carga como estado | 1:30 | El freno es como robarle voltaje (d). El filtro sigue ángulo, velocidad y carga. Se mide el ángulo. Es observable: con el ángulo se deduce la carga. |
| 5. Predecir y corregir | 1:30 | Predice, mide y corrige con la sorpresa. R medido (0.00606 rad²) y Q con criterio. Q grande copia la medición; Q pequeña suaviza pero llega tarde. K∞ confía mucho en la medición. |
| 6. Tiempo real | 1:00 | Cada 50 ms: voltaje, pulsos, predecir y corregir, guardar. Periodo 0.0500 ± 0.0004 s, cálculo 0.02 ms. |
| 7. Prueba de 60 s | 1:45 | Dos frenos a mano. Suave −0.165 (83 %), fuerte −0.233 (69 %). El filtro ve los dos y los distingue. **Mensaje principal.** |
| 8. ¿Y la velocidad? | 1:30 | Honesto: no mejora (1.93 contar pulsos contra 2.17 Kalman), porque llegan ~75 pulsos por periodo. Con freno gana a Ackermann (2.25 contra 2.87). Su valor es la carga. |
| 9. ¿Bien ajustado? | 1:15 | NIS ideal ≈ 1; dio 0.64: algo desconfiado. La sorpresa tiene un poco de patrón por el redondeo de los pulsos. |
| 10. Puntos adicionales | 2:00 | E1 detecta fallas (0.05 s encoder, 0.10–0.15 s freno, sin falsas alarmas). E2: error 62.8 → 14.3 rad/s; recuperación 8.0 → 1.2 s. E4: NIS 1.03. E7: ventana en vivo. |
| 11. Conclusiones | 1:00 | Lo logrado y las limitaciones, en una frase cada una. |
| ¿Preguntas? | — | Leer la frase final y abrir preguntas. |

**Total de exposición:** unos 15 minutos.

**Para las preguntas:** si piden detalle (barrido de Q, matrices del modelo, E4/E7), abrir la versión larga (`Diapositivas_Kalman_Motor.pdf`) o el informe. Plan B sin equipo: correr `pf_kalman_analisis.m`, `pf_extensiones_analisis.m` y `pf_extensiones_ventana.m` con los datos guardados, o mostrar `Video_Demostracion_Kalman_Motor.mp4`.

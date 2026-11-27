# Guion de la sustentación (15 min + 5 de preguntas)

Proyecto final M7 · Filtro de Kalman en el motor DC del EPC · jue 10-dic-2026, 10h30, en el despacho del docente (entrega en ENOVA: dom 29-nov-2026, 23:59).
Las láminas son las de `Diapositivas_Kalman_Motor.pdf` (versión en lenguaje sencillo, igual que el informe). Los tiempos suman 15 min.

## Antes de empezar
- La demostración en vivo depende de si el equipo se puede llevar al despacho del docente. Si no, se muestran las figuras y la ventana reproducida (`pf_extensiones_ventana.m`), y se dice claro que los datos se tomaron el 18-nov-2026 en el equipo real.
- Tener abiertos: el PDF de las láminas, el informe y MATLAB en la carpeta `proyecto_final/pf_kalman`.

## Lámina por lámina

| # | Lámina | Tiempo | Qué decir |
|---|--------|--------|-----------|
| 1 | Portada | 0:15 | Nombre, tema y que el proyecto es individual. |
| 2 | El problema | 1:45 | Banda transportadora: si algo se atasca, el motor hace más fuerza, pero no hay sensor de par; solo un encoder de 36 pulsos. Con 50 ms la resolución es 3.5 rad/s. Se estiman dos cosas: la velocidad y una carga equivalente *d*. Decisión: alarma de mantenimiento si *d* se mantiene alta. |
| 3 | El montaje | 1:00 | MATLAB → myDAQ → EPC. PWM por software de 50 ms en DIO1; el encoder entra al contador. Periodo logrado 0.0500 ± 0.0004 s. **Decir la desviación frente a la guía:** salida digital en vez de `ao0` y 50 ms en vez de 20 ms. |
| 4 | El modelo del motor | 1:15 | La curva estática no es una recta, por eso el modelo vale solo entre 25 % y 50 %. Secuencia al azar para identificar y otro registro distinto para validar. Modelo de primer orden, τ = 0.185 s. |
| 5 | ¿Sirve el modelo? | 1:15 | 83.8 % con datos nuevos. Los residuos no son blancos pero no dependen de la entrada. El segundo orden no mejora, por eso se queda el primero. |
| 6 | Agregar la carga al modelo | 1:30 | La carga es un cambio escondido en el voltaje (*d* negativo = freno), caminata aleatoria. Se mide el ángulo y no la velocidad para tener ruido blanco. Observable porque la ganancia estática no es cero: det = Ts²·a·(b0+b1). |
| 7 | Cuánto ruido hay y cuánto se equivoca el modelo | 1:30 | R medida a velocidad constante con segundas diferencias: 0.00606, 2.4 veces la cuantización, el resto es el *jitter* de lectura. Q con criterio: qx del residuo de la identificación y qd por el salto máximo de la carga. |
| 8 | Cuánto corrige el filtro (K∞) | 1:00 | K∞ = [0.909, 9.095, 0.0815]. Coincide con la del filtro en línea. Polos rápidos: el filtro confía mucho en la medición, por eso casi la copia. |
| 9 | Funcionando en tiempo real | 0:45 | Lazo propio, predicción y corrección explícitas. Cálculo de 0.02 ms (máx. 1.87 ms, 3.7 % del periodo). La réplica con los datos guardados da el mismo resultado. |
| 10 | La prueba de 60 s: la carga se ve | 1:15 | Dos frenos a distinto nivel: *d* = −0.165 (suave) y −0.233 (fuerte). Sin freno ≈ 0. **Es el resultado principal.** |
| 11 | ¿Y la velocidad? Comparación con otros métodos | 1:15 | Cruda, media móvil, Ackermann y Kalman. **Decir sin rodeos que el Kalman no mejora la velocidad cruda** (2.17 contra 1.93) y por qué: 75 pulsos por periodo y K∞ alta; además la referencia usa los mismos conteos. |
| 12 | ¿El filtro está bien ajustado? | 1:00 | NIS 0.64, fuera del rango [0.92, 1.08]: el filtro es algo desconfiado (Q grande). La sorpresa no es del todo blanca (r(1) = −0.29). Bajando Q diez veces el NIS pasa a 1.41. |
| 13 | Puntos adicionales | 0:45 | Prueba de 80 s con PI sobre la estimación y fallas aplicadas. E1: 0 falsas alarmas en 29 s, encoder en 0.05 s, freno en 0.10–0.15 s. |
| 14 | Control que se adapta a la falla (E2) | 0:45 | Encoder congelado: error 62.8 → 14.3 rad/s con reconfiguración. Actuador al 60 %: recuperación 8.0 → 1.2 s compensando con *d̂*. |
| 15 | Conclusiones | 0:45 | Tres ideas: la carga se ve; la velocidad no mejora y se sabe por qué; las extensiones funcionaron en el equipo. Limitaciones: zona 25–50 %, NIS fuera del rango, pruebas con falla una sola vez, ventana en vivo perturba el lazo. |

Respaldos (solo si preguntan): lámina de efecto de Q/R y lámina de E4/E7.

## Preguntas probables y cómo responder

**¿Qué pasa si Q es muy grande o muy pequeña respecto a R?**
Q grande (o R pequeña): el filtro confía en la medición y la copia, así que deja pasar el ruido y el NIS sale bajo. Q pequeña (o R grande): confía en el modelo, queda más suave pero reacciona tarde a los cambios y el NIS sube. En nuestros datos, Q×0.1 da NIS 1.41; Q×10 da 0.18.

**¿Por qué el sistema aumentado es observable?**
Porque el voltaje mueve la velocidad (ganancia estática distinta de cero). El determinante de la matriz de observabilidad es Ts²·a·(b0+b1); si b0+b1 fuera cero, la carga no se podría distinguir de la velocidad. Rango 3 de 3.

**¿Cómo sabe que el filtro es consistente?**
Con la innovación (la sorpresa): media cero, NIS cerca de 1 dentro del intervalo χ² y sin autocorrelación. Aquí la media es −0.001 rad, el NIS es 0.64 (fuera, por abajo) y hay algo de autocorrelación. Es decir, es *conservador*, no divergente.

**¿Por qué mide el ángulo y no la velocidad?**
La velocidad sale de restar conteos y su ruido queda enredado entre muestras vecinas (autocorrelación teórica −0.5). El ruido del ángulo es blanco, que es lo que supone el filtro.

**¿Por qué el filtro no mejora la velocidad?**
Con 50 ms llegan unos 75 pulsos por periodo y la velocidad cruda ya es buena; además K₁ ≈ 0.91, así que el filtro corrige casi todo con cada medición. La referencia usa los mismos conteos y favorece a la cruda. El objetivo de la guía de mejorar la resolución no se logró; el aporte es la carga.

**¿Por qué la referencia es válida fuera de línea y no en tiempo real?**
Usa muestras de antes y de después de cada instante (ventana centrada); en tiempo real solo se conoce el pasado.

**¿Por qué la carga es una caminata aleatoria?**
No se conoce su dinámica; así el filtro puede seguirla si cambia despacio, con qd fijada por el salto máximo esperado (0.4 en cuatro periodos).

**¿Cómo se obtuvo R y qué es el exceso?**
De 14 s a velocidad constante con segundas diferencias del ángulo: 0.00606 rad². La cuantización teórica es 0.00254; el exceso (×2.4) se debe a que el instante de lectura del contador varía unos 0.23 ms.

**¿Por qué primer orden y no segundo?**
El segundo orden baja el error de 21.5 a 21.1 pulsos/s y no mejora la validación (83.7 %); su segundo polo (−0.19) casi no influye. Se prefiere el modelo simple.

**¿Por qué salida digital y 50 ms en vez de `ao0` y 20 ms?**
La ruta analógica no dio lectura del encoder en la primera tentativa; la digital pasó todas las pruebas de vida. Con 50 ms hay mejor resolución (3.5 contra 8.7 rad/s) pero más retardo.

**¿Cómo distingue un freno de una falla del encoder?**
Con dos detectores CUSUM: el de la sorpresa dispara en una muestra si el ángulo deja de crecer de golpe (falla del encoder); el de la carga se mueve poco a poco con un freno. Mientras el encoder falla, el de carga se apaga.

**¿Qué limitaciones tiene la detección?**
Cada falla se probó una sola vez y 29 s sin falla dan una cota de falsas alarmas de unas 6 por minuto; la cifra es indicativa. Si el filtro no se reconfigura, la alarma de carga se activa por error (26 muestras).

**¿Por qué la ventana en vivo no se usó en las pruebas?**
Dibujarla cuesta unos 43 ms de un periodo de 50: con ella, 53 de 1600 periodos pasaron de 60 ms y hubo falsas alarmas del encoder. En un uso real debería correr en otro proceso.

**¿Qué haría con más tiempo?**
Repetir las pruebas con falla, afinar Q para meter el NIS en el rango, usar un tacómetro como verdad independiente, y un filtro no lineal con zona muerta y fricción (E3).

## Cifras que conviene saber de memoria
- Modelo: a = 0.7635, τ = 0.185 s, ajuste 83.8 % (80.2 % en identificación).
- R = 0.00606 rad² (×2.4 la cuantización) · qx = 4.78 · qd = 4.4×10⁻⁴.
- K∞ = [0.909, 9.095, 0.0815].
- Ts = 0.0500 ± 0.0004 s · cálculo 0.02 ms.
- Carga: −0.002 sin freno, −0.165 suave, −0.233 fuerte.
- RMSE: cruda 1.93 · Kalman 2.17 · NIS 0.64.
- E1: 0 falsas alarmas en 29 s · 0.05 s · 0.10–0.15 s. E2: 62.8 → 14.3 rad/s y 8.0 → 1.2 s. E4: NIS 1.03 contra 0.19.

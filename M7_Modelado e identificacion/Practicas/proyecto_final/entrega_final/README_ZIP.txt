PROYECTO FINAL - Modelado e Identificacion de Sistemas (MCIE, Cohorte IV, Universidad de Cuenca)
Estimar la velocidad y la carga de un motor DC con un filtro de Kalman aumentado en linea (EPC + NI myDAQ)
Autor: Efrain Adolfo Alvarado Plasencia - efrain.alvarado@ucuenca.edu.ec

De que se trata
  Se identifica un modelo del motor DC del EPC con datos propios, se le agrega la carga (freno) como un estado mas
  y se corre un filtro de Kalman en tiempo real cada 50 ms. Ademas se probaron en el equipo cuatro extensiones:
  E1 deteccion de fallas, E2 control tolerante a fallas, E4 filtro adaptativo y E7 ventana en vivo.
  Todos los datos (.mat) se midieron en el equipo real el 17 y 18 de noviembre de 2026; ninguno es simulado.

Requisitos
  - MATLAB R2026a (con esta version se probo todo). Control System Toolbox (obsv, dare). exportgraphics (R2020a o mas nuevo).
  - Los programas de ANALISIS no necesitan el equipo: leen los .mat incluidos.
  - Los programas de ADQUISICION si lo necesitan: Data Acquisition Toolbox, NI myDAQ y el entrenador EPC.

Carpetas
  modelos/     modelo del motor: adquisicion, analisis, datos y parametros.
  pf_kalman/   filtro de Kalman en linea, extensiones, sus analisis y datos.
  prueba/      pruebas de vida del montaje (motor apagado, velocidad variable, freno, todo junto).
  Cada carpeta crea sus figuras en una subcarpeta (figs_modelo, figs_kalman, figs_ext); se incluyen ya generadas.

Como regenerar todas las figuras SIN el equipo (en este orden)
  Abrir MATLAB, colocarse en la carpeta indicada y escribir el nombre del programa.
  1. Carpeta modelos/
       pf_modelo_analisis       curva estatica, modelo ARX de 1.er orden, validacion, residuos y comparacion de orden
  2. Carpeta pf_kalman/
       pf_kalman_analisis       temporizacion, R, referencia fuera de linea, comparacion de estimadores, NIS, blancura,
                                barrido de Q, carga estimada, observabilidad y K_inf
       pf_extensiones_analisis  E1, E2 y E4 (lee pf_extensiones_datos_corrida1.mat; E7 usa el registro con ventana)
       pf_extensiones_ventana   reproduce la ventana en vivo (E7) con pf_extensiones_datos_gui.mat

Que programa genera cada figura del informe
  Fig. 1  fig_curva_estatica.png            modelos/pf_modelo_analisis      -> modelos/figs_modelo/
  Fig. 2  fig_modelo_validacion.png         modelos/pf_modelo_analisis      -> modelos/figs_modelo/
  Fig. 3  fig_residuos_identificacion.png   modelos/pf_modelo_analisis      -> modelos/figs_modelo/
  Fig. 4  fig_kinf.png                      pf_kalman/pf_kalman_analisis    -> pf_kalman/figs_kalman/
  Fig. 5  fig_carga.png                     pf_kalman/pf_kalman_analisis    -> pf_kalman/figs_kalman/
  Fig. 6  fig_estimadores.png               pf_kalman/pf_kalman_analisis    -> pf_kalman/figs_kalman/
  Fig. 7  fig_consistencia.png              pf_kalman/pf_kalman_analisis    -> pf_kalman/figs_kalman/
  Fig. 8  e1_escenario.png                  pf_kalman/pf_extensiones_analisis -> pf_kalman/figs_ext/
  Fig. 9  e2a_encoder.png                   pf_kalman/pf_extensiones_analisis -> pf_kalman/figs_ext/
  Fig. 10 e2b_actuador.png                  pf_kalman/pf_extensiones_analisis -> pf_kalman/figs_ext/
  Fig. 11 e4_adaptativo.png                 pf_kalman/pf_extensiones_analisis -> pf_kalman/figs_ext/
  Fig. 12 e7_ventana.png                    pf_kalman/pf_extensiones_ventana  -> pf_kalman/figs_ext/
  Las tablas del informe salen de lo que imprimen esos mismos programas en la ventana de comandos.

Como se midieron los datos (SOLO con el equipo)
  Cableado: DIO 1 (port0/line1) -> MOTOR DC IN ; ENCODER MDC -> DIO 0 (entrada de ctr0, EdgeCount) ;
  DGND y AGND de la myDAQ -> GND del EPC. La fuente de 12 V del EPC se conecta al final (el programa lo pide)
  y se desconecta primero. Todos los programas dejan la salida en 0 al terminar, incluso ante un error.
  Orden:
  1. modelos/pf_modelo_adquisicion     curva estatica y dos secuencias al azar (identificacion y validacion) -> pf_modelo_datos.mat
  2. modelos/pf_modelo_analisis        crea pf_modelo_parametros.mat, que usan los programas de Kalman
  3. pf_kalman/pf_kalman_en_linea      14 s a velocidad constante y 60 s con dos frenos a mano -> pf_kalman_datos.mat
  4. pf_kalman/pf_extensiones_en_linea 14 s a velocidad constante y 80 s con PI y fallas -> pf_extensiones_datos.mat
  Los programas de adquisicion buscan pf_modelo_parametros.mat en su carpeta, en modelos/ o en ../modelos/.
  Nota sobre la ventana en vivo (E7): pf_extensiones_en_linea.m esta con usar_gui = true (la corrida de E7). La
  corrida limpia de E1, E2 y E4 se tomo con usar_gui = false, porque dibujar la ventana cuesta ~43 ms de un periodo de 50 ms.
  Para repetir E1, E2 y E4 hay que cambiarlo a false. Para analizar una corrida nueva, guardarla como
  pf_extensiones_datos_corrida1.mat (o cambiar el nombre en pf_extensiones_analisis).

Datos incluidos (.mat, medidos en el equipo)
  modelos/pf_modelo_datos.mat                  curva estatica y registros B (identificacion) y C (validacion) del modelo
  modelos/pf_modelo_parametros.mat             parametros del modelo (a, b0, b1, c, tau, K...) que crea pf_modelo_analisis
  pf_kalman/pf_kalman_datos.mat                escenario de 60 s del filtro en linea con dos frenos (suave y fuerte)
  pf_kalman/pf_extensiones_datos_corrida1.mat  escenario de 80 s de E1, E2 y E4 (ventana apagada)
  pf_kalman/pf_extensiones_datos_gui.mat       el mismo escenario con la ventana en vivo (E7)

Resultados que deben salir (para comparar)
  Modelo (modelos/):   a = 0.7635 ; tau = 0.185 s ; ajuste en simulacion libre 80.2 % (B) y 83.8 % (C, datos independientes) ;
                       residuos a 1 paso: Ljung-Box 136.1 (B) y 76.8 (C) contra 37.7 ; segundo orden: ajuste 83.7 % en C.
  Kalman (pf_kalman/): Ts 0.0500 +- 0.0004 s (maximo 0.055 s) ; calculo 0.02 ms (maximo 1.87 ms) ;
                       R = 0.00606 rad^2 (2.4 veces la cuantizacion 0.00254) ; rank(obsv) = 3 de 3 ;
                       K_inf = [0.9094 9.0951 0.0815] ; carga estimada: reposo -0.002, freno suave -0.165, freno fuerte -0.233 ;
                       RMSE (rad/s): cruda 1.93, media movil 2.14, Ackermann 2.00, Kalman 2.17 ; NIS 0.64 ; r(1) = -0.29.
  Extensiones:         0 falsas alarmas en 29 s ; encoder congelado detectado en 0.05 s ; freno en 0.10-0.15 s ;
                       encoder: RMSE 62.8 -> 14.3 rad/s ; actuador al 60 %: 8.0 -> 1.2 s para volver a +-5 rad/s ;
                       E4: NIS 1.03 (adaptativa) contra 0.19 (fija) ; ventana: 53 de 1600 periodos superan 60 ms.

Limitaciones (detalladas en el informe)
  Modelo valido solo entre 25 % y 50 % de ciclo de trabajo ; NIS fuera del rango y residuos no blancos ;
  referencia fuera de linea con los mismos conteos (sin tacometro) ; cada prueba con falla se hizo una sola vez ;
  la ventana en vivo perturba el periodo del lazo.

Uso de herramientas de IA generativa
  Se uso el asistente Claude (Anthropic) para apoyar la programacion en MATLAB y la redaccion; las mediciones y las
  decisiones de diseño fueron del autor (detalle en el anexo del informe).

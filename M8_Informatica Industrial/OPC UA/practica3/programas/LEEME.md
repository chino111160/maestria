# Práctica 3 — programas listos para el laboratorio

Control ON/OFF del nivel del tanque 1 con la válvula solenoide, por OPC UA. Corregido a partir de los
archivos de `../ejercicios/` (que no se tocaron) y alineado con el manual: órdenes de **0 a 1**, bomba /
válvula de bola / válvula proporcional en 1,0, nivel controlado con la **solenoide**, alturas en **cm**.

**Importante:** el `modelo_multitanque.py` es un modelo **propio y supuesto** (parámetros inventados,
no medidos). NO es el gemelo digital ni el sistema real. Los resultados de abajo son de pruebas en casa.

## Archivos

| Archivo | Para qué sirve |
|---|---|
| `multitanque_util.py` | Funciones comunes. Busca las variables **por nombre** dentro del objeto `MultiTanque`, así no importa si los NodeId son de texto (gemelo) o numéricos (`ns=1;i=100x`, sistema real) |
| `modelo_multitanque.py` | Modelo propio de dos tanques. Modo `servidor` (crea su propio servidor OPC UA) o `cliente` (anima las variables `NivelTanque1/2` de un servidor existente, como Prosys) |
| `controlador_onoff.py` | El controlador. Lee `NivelTanque1`, abre/cierra `CtrlSValve` con histéresis y guarda `control_onoff.csv` |
| `pruebas_en_casa/` | Registros y gráfica de las pruebas hechas |

## Uso en casa

```
pip install asyncua
python modelo_multitanque.py servidor                      (terminal 1)
python controlador_onoff.py --setpoint 20 --duracion 120   (terminal 2)
```
Puerto 14840: el 54840 del ejercicio original está reservado por Windows (`WinError 10013`).
Para probar con NodeId numéricos: `modelo_multitanque.py servidor --ids numericos`.
Contra Prosys: `modelo_multitanque.py cliente` y, en otra terminal,
`controlador_onoff.py --url opc.tcp://localhost:53530/OPCUA/SimulationServer --setpoint 15`.

## Uso en el laboratorio (no probado: no hay acceso desde casa)

1. Con UaExpert, comprobar el nombre del objeto y de las variables, y sus NodeId.
2. **Primero sin escribir:** `python controlador_onoff.py --url opc.tcp://IP:4840 --solo-lectura`
3. Si los nombres no coinciden: `--nodo CtrlSValve=ns=1;i=1003` (uno por variable) y/o `--objeto NombreReal`.
4. Ajustar `--setpoint` y `--histeresis` a las alturas reales (los valores por defecto, 20 y 1 cm, son del modelo propio).
5. Ejecutar de verdad: `... --setpoint X --confirmo-fuera-de-este-pc`. Antes, confirmar que **nadie más** está conectado al sistema real (el manual lo exige).
6. `Remote`: el programa solo lo **lee**. Si está en `False` no controla. Para ponerlo en `True` hay que pedirlo con `--habilitar-remote` (decisión suya).
7. Al terminar o con Ctrl+C, apaga la bomba y cierra la solenoide (`--no-apagar` lo evita).

## Resultados de las pruebas en casa (modelo propio y Prosys)

- **Modelo propio, setpoint 20 cm, histéresis 1 cm, 150 s:** el nivel del tanque 1 sube hasta ≈21 cm y después oscila entre **18,8 y 21,6 cm** con periodo de unos 16 s; 15 cambios de solenoide.
- **Con NodeId de texto y con numéricos:** las variables se encontraron por nombre en ambos casos.
- **Sobre Prosys, setpoint 10 cm:** el controlador actuó (bomba, válvulas y solenoide escritas; apagado al terminar), pero el nivel se quedó en 11,1 cm y la solenoide no cerró. **Es una propiedad de mi modelo:** con la solenoide abierta del todo el tanque 1 no baja de ≈11,1 cm (donde caudal de salida = caudal de entrada). Con este modelo el setpoint debe estar por encima de 11,1 cm.
- **Fuera de este PC sin confirmar:** el programa se negó a conectar, como se diseñó.
- Prosys quedó con sus valores iniciales después de la prueba.

## Diferencias con los archivos originales

| Original (`ejercicios/`) | Aquí |
|---|---|
| `localserver.py`: puerto 54840 (reservado, no arranca) | Puerto 14840 |
| `prosys.py`: NodeId 1009, 1013 y 1015 equivocados (falla siempre) | Variables por nombre |
| `ctrl.py`: leía `NivelTanque1` en el 1013 (= `CtrlSValve`), controlaba la bomba y no abría válvulas | Lee `NivelTanque1`, controla la solenoide y abre bomba y válvulas |
| Órdenes de 0 a 100 y niveles en m | Órdenes de 0 a 1 y niveles en cm |
| Sin protecciones | Confirmación fuera del PC, modo solo lectura, apagado al terminar |

## Lo que falta

- El **gemelo digital** y el **sistema real**: no se pudo llegar a ellos desde casa (el sistema real no responde por la red de este PC).
- Parámetros reales (alturas máximas, setpoint útil) y nombres/NodeId reales.
- Con eso, ejecutar y redactar el informe con **datos del laboratorio**.

## Resultados con el gemelo digital (30-oct-2026)

Probado contra `DTSistemaMultitanque.exe` en **Modo Servidor** (`opc.tcp://localhost:4840`, política None, acceso anónimo, nodos `ns=1;s=<nombre>`). El controlador encontró las variables por nombre sin cambios. Alturas máximas del gemelo: tanque 1 = 30 cm, tanque 2 = 13 cm. Datos en `pruebas_gemelo/` (CSV y `grafica_gemelo.png`).

| Corrida | Resultado |
|---|---|
| `--solo-lectura` | Conectó, vio 10 variables y no escribió nada |
| Setpoint 15 cm, histéresis 1, 120 s | El nivel subió ~0,17 cm/s hasta ~16,2 cm; la solenoide se abrió una vez y el nivel **se estabilizó en ~16 cm** (equilibrio: con la solenoide abierta, entrada ≈ salida) y nunca llegó a la banda inferior (14 cm) |
| Setpoint 20 cm, histéresis 1, 240 s | **Ciclo ON/OFF**: el nivel oscila entre **18,99 y 21,16 cm**; 5 cambios de solenoide, periodo entre aperturas de **85 y 89 s** |

- Con bomba y válvulas al máximo, el setpoint debe quedar **por encima del nivel de equilibrio** (~16 cm en este gemelo) para que el control cicle.
- El **tanque 2 sube hasta 14,3 cm** (la pantalla del gemelo marca un máximo de 13 cm) porque la solenoide aporta más de lo que saca la válvula de bola. En el sistema real habría que vigilarlo.
- Al terminar, el controlador apaga la bomba y cierra la solenoide; `CtrlBValve` queda en 1,0.
- Esto es el **gemelo**, no el sistema real (`10.21.162.10:4840`, solo desde el laboratorio): sirve para el informe de la práctica 3 solo en la parte del gemelo.

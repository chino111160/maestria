---
tipo: sintesis
modulo: [M5, M6, M7, M8]
tags: [gemelo-digital, synchrocity, iot, lorawan, mqtt, opcua, qubo, qaoa, coordinacion-semaforica, trabajo-futuro, sumo, identificacion, modbus, hil, plc]
fecha_creacion: 2026-12-05
fecha_actualizacion: 2026-12-06
fuentes: 5
estado: activo
---

# Gemelo digital como complemento de SynchroCity (IoT y computación cuántica)

Adelanto pedido por el usuario el 5-dic-2026. El documento completo está en `Gemelo Digital/gemelos-digitales-tesis/docs/Adelanto_GD_complemento_SynchroCity.md`. Se basa en dos fuentes:
- el protocolo vigente con Kitchenham, `sombra digital/Final/MCIE_corregido/protocolo_kitchenham/MCIE_Efrain_Alvarado_Final_4_corregido_kitchenham.pdf` (45 págs.);
- lo ya hecho en el vault.

Por la convención de carpetas, el gemelo de la tesis vive en `gemelos-digitales-tesis/` y **no cambia el alcance de la tesis**: SynchroCity sigue siendo una sombra digital unidireccional ([[../tesis/protocolo]]).

## Idea

El protocolo deja abierto el paso siguiente:
- la Fig. 4 dibuja el lazo gris «semáforo real (futuro GD)»;
- la introducción llama a cerrar el lazo «una extensión natural de la arquitectura».

El gemelo es ese paso. Consume lo que produce la tesis:
- OE3: q̂ᵢ, σᵢ y la degradación controlada;
- OE4: el SUMO calibrado y el MDP;
- OE5: los controladores comparados.

A eso agrega tres cosas:
1. **IoT**, para sensar más y para una actuación protegida;
2. un **supervisor de coordinación QUBO**, cada 15 min;
3. **cómputo cuántico** como uno de los resolvedores, comparado con honestidad.

## Arquitectura

Cuatro capas:
1. física e IoT;
2. sombra, que es SynchroCity y la tesis;
3. gemelo: el supervisor QUBO más los controladores locales Webster o RL;
4. actuación protegida.

El supervisor decide despacio y el lazo rápido queda en el controlador. Es la misma lección de [[mhs-mcp-e-iot-iiot]].

## IoT: qué agrega

- **Nodos LoRaWAN de conteo agregado** en los 3 nodos que la tesis estima por regresión: pasan a estar parcialmente observados y baja su σ. La cadena ya se probó en el L10 ([[../entidades/guia-lab-lorawan-chirpstack]]). LoRaWAN sirve para conteos cada 1 a 5 min, nunca para video ([[../entidades/zanella-2014-iot-smart-cities]]).
- **Sensores de calidad del aire**, como contraste de campo para HBEFA 4.2 ajustado a 2560 m. El protocolo condiciona a esa validación la reducción de CO₂.
- **Estado del controlador:** fase y plan. Es **el riesgo principal**, porque SCATS es propietario y depende de un convenio con la EMOV-EP.
- **Salud de las fuentes** mapeada a los StatusCode de OPC UA, como en el prototipo de [[m8-aplicada-a-synchrocity-opcua]].
- **Transporte:** árbol de tópicos MQTT `cuenca/sd/<nodo>/…`, `cuenca/iot/…`, `cuenca/ctrl/…` y `cuenca/gd/coordinacion/plan`. Este último es el único que escribe el gemelo, y es solo una recomendación.
- **Actuación protegida, fuera del algoritmo:**
  - verde de 5 a 90 s y todo rojo de 3 s, que son las restricciones del MDP del protocolo;
  - tope de cambios de plan con histéresis, la lección de la práctica 3 de M8;
  - vuelta al tiempo fijo con calidad Bad;
  - aprobación del operador;
  - bitácora encadenada con HMAC, del repositorio [[../entidades/repositorio-gemelos-digitales]].
- **Etapas:**
  - E0, modo sombra: solo recomienda;
  - E1, hardware en el lazo, en el banco de M8 ([[../entidades/taller-6-plc-fisicos]]);
  - E2, piloto supervisado, con convenio;
  - E3, lazo cerrado.
- **Firma de comandos:** con ML-DSA, que es criptografía **poscuántica** y no computación cuántica.

## Computación cuántica: qué papel tiene

- **Supervisor de coordinación.** Cada 15 min elige el plan o el desfase de cada semáforo. Se reemplazan los costos provisionales del paso 57 por costos de la fusión y de SUMO calibrado. El resolvedor es intercambiable:
  - programación entera, exacta: es la de producción;
  - corte mínimo, cuando no hay frustración;
  - recocido simulado;
  - QAOA o recocido cuántico, como banco experimental.

  Ver [[qubo-semaforico-qaoa]].
- **Puente original con la tesis: un QUBO robusto.** Usa los σᵢ de la fusión, con E[C] + λ·Var[C] o con escenarios muestreados. Un nodo en Bad se fija en el plan seguro.
- **Lectura honesta.** El OE1 ya incluye un estudio cuántico: Singh et al. 2021, estudio 11, recocido cuántico sobre un QUBO, con 23,65 % de mejora frente al ciclo fijo. Los pasos 55 a 57 muestran que, frente a una línea base clásica fuerte sobre el mismo QUBO, la ventaja desaparece a estas escalas: la programación entera resuelve los 375 semáforos en 0,4 s. Esa comparación justa es el aporte que se puede publicar.

## Qué se puede adelantar ya, con datos simulados

1. El contrato de datos sombra → gemelo: esquema de tópicos y modelo OPC UA.
2. El supervisor como servicio: MQTT → `qubo_red.py` → programación entera → MQTT.
3. El QUBO con costos de SUMO, en la subred de Miguel Vélez.
4. El banco de hardware en el lazo del laboratorio de M8.
5. Un nodo LoRaWAN de conteo o de calidad del aire.
6. Una herramienta MCP de recomendación sobre `sombra_mcp`.
7. El QUBO robusto con σ.

**Lo que espera a la tesis:** los costos reales (OE3), la calibración GEH (OE4), los controladores (OE5) y el convenio con la EMOV-EP.

## Avance: tareas 1 y 2 hechas (5-dic-2026)

En `Gemelo Digital/gemelos-digitales-tesis/fase7_gemelo/`, con datos simulados:
- **Contrato de datos v0.1** (`contrato/contrato.py` y 6 esquemas JSON). Tópicos `cuenca/sd/<nodo>/flujo` (q y σ por eje, calidad Good/Uncertain/Bad), `fuentes`, `iot/…/aire`, `ctrl/…/estado`, `gd/coordinacion/plan` (solo `tipo: "recomendacion"`) y `gd/estado` (latido con última voluntad). Usa un validador propio. **Corrección (5-dic):** se había dicho que el Control de aplicaciones bloqueaba `rpds-py`, la dependencia de `jsonschema`. La causa real era una rueda de `rpds-py` para Python 3.12 instalada en el venv de 3.14, y reinstalarla lo arregló.
- **Supervisor MQTT** (`supervisor.py`). Arma el QUBO importando `qubo_red.py` (no lo copia), lo resuelve por programación entera y publica. Reglas:
  - un nodo con calidad Bad o sin datos más allá del TTL queda fijado en su plan anterior;
  - histéresis del 2 %;
  - descarta lo que no cumple el contrato.
- **Topología** (`topologia.py`) reescrita desde el paso 57 y hecha determinista; ver la corrección en [[qubo-semaforico-qaoa]].
- **Pruebas:** 25 de 25 OK, la parte con MQTT en tres corridas seguidas.
  - Con flujos de referencia reproduce el paso 57: 67,0 → 58,7.
  - Un desvío fuerte cambia 15 planes con un 5,5 % de ahorro.
  - La degradación funciona.
  - La ciudad completa se resuelve en unos 1,2 s por ciclo.
  - La última voluntad `caido` llega en unos 0,2 s.
- **Broker propio:** contenedor `gd_mqtt` en el puerto 1885, para no tocar el `mi_mqtt` del L10 (1883).

## Avance: tareas 3 y 4 hechas (5-dic-2026)

**Tarea 3: QUBO con costos de SUMO** (`fase7_gemelo/sumo_costos/`). Los 53 coeficientes del QUBO se **identifican** desde SUMO, como en M7 ([[../conceptos/identificacion-de-sistemas]]): 240 combinaciones de planes al azar por 10 demandas, ajustadas por mínimos cuadrados, sobre la subred de Miguel Vélez sin calibrar.
- **Primero, medir el ruido.** Con 1200 veh/h la red se atasca de forma caótica y la confiabilidad entre demandas es −0,16, o sea que no hay nada que identificar. Con **600 veh/h** sube a 0,83.
- **El modelo identifica.** R² de validación cruzada 0,78, cerca del techo de 0,81. Los términos de pares aportan poco (el R² solo lineal es 0,755).
- **Los costos de Webster provisionales no sirven en esta red.** Su correlación con SUMO es ρ = −0,03 y su óptimo empeora un 6,9 %.
- **Validación con 10 demandas no vistas:** el óptimo del QUBO identificado mejora un 3,2 % frente a «todo en plan 0» (Wilcoxon p = 0,027). Pero **no le gana al mejor plan aislado de cada semáforo** (+3,8 %, sin diferencia entre ambos, p = 0,63). En esta red y con esta demanda, coordinar no agrega nada que se pueda medir.
- La «mejor combinación del muestreo» no se sostiene con demandas nuevas (−0,1 %): es sobreajuste por elegir el mínimo de promedios ruidosos.
- **Para la tesis:** el procedimiento ya está listo para repetirse con la red calibrada de OE4. Además es capaz de decir cuándo coordinar no rinde.

**Tarea 4: banco de hardware en el lazo E1** (`fase7_gemelo/banco_hil/`):
- **Controlador emulado** con esclavo Modbus TCP: 8 registros holding, como el Controllino del [[../entidades/taller-6-plc-fisicos|Taller 6]].
- **Guardia de borde:** es la única que escribe al controlador.
- **SUMO de planta** por TraCI.
- **Sketch del Controllino** con relés D0 a D5, **sin probar en placa**.
- **Protecciones de §3.3, en la guardia y también en el controlador** (defensa en profundidad):
  - verde de 5 a 90 s con ciclo de 90 s;
  - todo rojo de 3 s, vigilado por un monitor de fases que enclava el tiempo fijo;
  - tope de 4 cambios por hora y 900 s de permanencia;
  - tiempo fijo con datos viejos o Bad, o con el supervisor caído;
  - watchdog de 30 s en el controlador;
  - aprobación del operador por un tópico nuevo, `cuenca/op/<nodo>/aprobacion`;
  - bitácora encadenada con HMAC.
- **Pruebas: 33 de 33 OK**, en dos corridas. Incluyen el lazo completo con SUMO: 1200 s simulados en 60 s, con la secuencia fijo → plan 0 → fijo tras un flujo Bad y 3 s de todo rojo antes de cada verde.
- **Hallazgo.** Con el reloj acelerado, un sondeo lento no ve el todo rojo y produce una alarma falsa. Ahora la guardia exige un sondeo de 1 s de controlador como máximo. Es la misma lección de muestreo de [[../entidades/taller-6-plc-fisicos|E8/E10]].

## Avance: tareas 5 y 6 hechas (5-dic-2026)

**Tarea 5: nodo LoRaWAN de conteo agregado** (`fase7_gemelo/lora/`). Es la cadena del [[../entidades/laboratorio-l10-lora|L10]], con otra trama:
- **Tramas:** una de 9 B para el conteo por eje (FPort 10) y otra de 7 B para el aire (FPort 11). Las dos caben en los 11 B de DR0 de US915.
- **Tiempo en el aire:** 370,7 ms en SF10, bajo la permanencia de 400 ms. Coincide con la pasarela del banco del L10.
- **Codec JS de ChirpStack:** las pruebas lo comparan con Node contra el de Python.
- **Puente ChirpStack v4:** publica en un tópico nuevo, `cuenca/iot/<nodo>/conteo`. Detecta tramas perdidas por el salto de FCnt y una nueva unión OTAA, y avisa si los codecs no coinciden.
- **Nodo simulado** con el formato de ChirpStack v4.
- **Firmware RadioLib** a partir del nodo del Reto 2. Cuenta pulsos por eje con interrupciones y detecta un sensor pegado. **Compila (12,8 % de flash); sin probar en placa.**
- **Presupuesto de aire:** con ventana de 300 s son 107 s por día en DR0. Cabe en un ChirpStack propio, pero no en el uso justo de 30 s por día de una red pública. Lo confirma [[../entidades/zanella-2014-iot-smart-cities]]: conteos sí, video nunca.
- **Ilustración de σ:** con supuestos de Poisson y MAPE del 15 %, un conteo de 5 min podría bajar la σ de un nodo estimado en torno al 40 %. La cifra real la dirá la fusión de OE3.

**Tarea 6: herramienta MCP de recomendación** (`fase7_gemelo/mcp_gemelo/`). Es de solo lectura, como el `sombra_mcp` de [[mhs-mcp-e-iot-iiot]]. Lee los mensajes retenidos del broker del gemelo y nunca publica; una prueba revisa el código para confirmarlo. Tiene 6 herramientas: `estado_gemelo`, `plan_recomendado`, `explicar_plan`, `nodos_fijados`, `estado_controlador` y `observacion_iot`.
- **La explicación la calcula el supervisor** con el mismo modelo con que decide. Para cada nodo prueba cuánto subiría el costo si **solo** él cambiara, y lo separa en lo local (Webster) y en las ondas verdes. Así sabe si el plan es «local» o de «coordinación».
- Con los flujos de referencia, **11 de 16** semáforos de Miguel Vélez y **147 de 375** de la ciudad llevan su plan por coordinación. Es el desglose que el paso 57 solo daba en agregado.
- **Pruebas: 22 de 22**, en dos corridas. Incluyen un cliente MCP real por stdio con supervisor, sombra, nodo LoRa simulado y puente vivos. Las pruebas de las tareas 1 a 4 siguen pasando.
- No está registrado en Claude Code; el comando para hacerlo está en el README.

## Avance: tarea 7 hecha (6-dic-2026)

**QUBO robusto con las σ de la fusión** (`fase7_gemelo/robusto.py`, `experimento_robusto.py`). El costo esperado más λ·varianza exacto es **cúbico** (dos corredores que salen de un nodo comparten su flujo), así que cada término del QUBO se reemplaza por E[t] + λ·DE[t] en S escenarios de q̂ ± σ. Sigue siendo un QUBO y la programación entera lo resuelve exacto. Con números aleatorios comunes, el supervisor no cambia de plan por ruido de muestreo. `supervisor.py --robusto LAMBDA` lo usa y publica `criterio` y `costo_nominal`; el nodo Bad sigue fijado.
- **Con los flujos de referencia no cambia nada** en la subred: en 12 de 16 nodos los dos ejes tienen el mismo flujo y los costos empatan. El experimento usa factores aleatorios por eje.
- **Costo esperado (λ = 0):** el único criterio que no empeora. En la ciudad baja la media entre 0,02 y 0,25 % y el P95 hasta 0,37 %.
- **λ > 0:** recorta la cola (P95 −2,2 % en la subred con incertidumbre por eje) a cambio de subir la media (+0,13 a +0,64 %). **El voto por escenarios es peor** (+0,4 a +1,4 %).
- **Lectura honesta:** las ganancias (≤ 0,25 %) son mucho menores que las de coordinar (~5 %) y ocurren dentro del modelo provisional, que en la tarea 3 no predijo SUMO. Sirve cuando la incertidumbre es desigual entre ejes. Se repite con los costos de OE4.
- **Pruebas: 11 de 11**, y las de las tareas 2 a 6 siguen pasando.

## Avance: tarea 8 hecha (6-dic-2026)

**Puente OPC UA → contrato MQTT** (`fase7_gemelo/puente_opcua/`). Hasta la tarea 7 el supervisor solo había visto una sombra simulada por MQTT. Ahora un cliente lee la sombra como **servidor OPC UA**, que es la forma del prototipo de M8 ([[m8-aplicada-a-synchrocity-opcua]], `sombra_servidor.py`, sin modificarlo), y publica `cuenca/sd/<nodo>/flujo`: flujo fusionado × 60 → veh/h, `Incertidumbre` → σ, y el StatusCode de OPC UA → `Good`, `Uncertain` o `Bad`.
- **Solo lectura**, en las dos direcciones: el puente no escribe en OPC UA y se verifica que el servidor de M8 rechaza escrituras de un cliente (sombra unidireccional). Si el servidor cae o el dato envejece, **no publica** y el supervisor fija el nodo por falta de datos.
- **Pruebas: 16 de 16 en tres corridas**, con el servidor real de M8: al caer la cámara de la intersección 1 el nodo llega `Uncertain` con σ mayor y vuelve a `Good`; al matar el servidor, el supervisor fija los 3 nodos.
- **Límite principal:** la sombra de M8 da **un** flujo por intersección y el contrato pide dos ejes. El reparto por el flujo de referencia es una suposición y no ve un desvío de tráfico entre ejes, justo lo que hace cambiar de plan al supervisor. La sombra de la tesis tiene que entregar el flujo por acceso.
- **Hallazgo de librería:** `read_data_value` de asyncua lanza excepción ante calidad Bad (`BadNoData`); hay que leerlo con `raise_on_bad_status=False`, porque un Bad es un dato y no una caída.
- **Entorno:** Smart App Control pasó a bloquear el `python.exe` del `.venv` (CPython 3.14 de `uv`, sin firma). Se creó `.venv312` con el Python 3.12 instalado y con él pasan todas las suites (punta a punta, 22, 11, 28 y 16).

## Avance: tarea 9 hecha (6-dic-2026)

**Calibración de la histéresis del supervisor** (`fase7_gemelo/experimento_histeresis.py`). El adelanto no tenía tarea 9: se añadió esta porque el `--histeresis` por defecto (2 %) nunca se había medido. La histéresis es **global**: el supervisor solo cambia planes si el nuevo óptimo baja el costo al menos h % frente a mantener todo el plan anterior. Se simula un día de 96 ciclos con puntas, una «marea» entre ejes y el ruido de la fusión, y se compara cada h con un oráculo que optimiza con el flujo real.

- **Subred (16 nodos):** sin histéresis hay 6 a 13,5 cambios por nodo y día y 2 a 6 vaivenes (el plan cambia y vuelve al ciclo siguiente: ruido puro). Con 1–2 % los cambios bajan de 3 a 5 veces, los vaivenes casi desaparecen y el costo extra es de 0,34 % o menos; con ≥ 5 % se pierde de 1 a 2,6 %. **El 2 % queda bien.**
- **Ciudad (375 nodos, ruido 8 %):** la histéresis global filtra menos porque un nodo pesa poco en el total. Con 2 % siguen 1,2 cambios por nodo y día y el costo extra sube a 0,64 %; **0,5–1 % basta** para quitar los vaivenes con 0,2–0,3 %. Es una recomendación, no se cambió el supervisor; una histéresis por nodo escalaría mejor y no se estudió.
- **Límites:** todo dentro del modelo de costos provisional (que la tarea 3 mostró que no predice SUMO). El **costo real de un cambio de plan** (transición del controlador) no está medido: es lo que decide en el fondo cuánta histéresis conviene, y debe medirse en SUMO (OE4) o en el banco. 10 pruebas OK en `prueba_tarea9.py`, incluida la coincidencia ciclo a ciclo del experimento con `Supervisor.decidir`.

## Avance: tarea 10 hecha (6-dic-2026)

**Costo de cambiar de plan, medido en SUMO** (`fase7_gemelo/sumo_costos/transicion_plan.py`). El adelanto no tenía tarea 10: se añadió esta porque la tarea 9 dejó sin medir la penalidad por cambio de plan. `wsl_runner.py` conmuta de programa en plena simulación con las WAUT de SUMO (sin TraCI). En la subred sin calibrar, con 20 demandas pareadas y k = 1 a 12 cambios, **un cambio de plan no cuesta nada distinguible de cero**: el IC 95 % tiene cota superior de 0,017 veh·h por cambio y semáforo, en 15 casos con p > 0,05.

- **Qué implica para la histéresis (tarea 9):** la penalidad de equilibrio de 0,01 a 0,1 veh·h queda por encima de lo medido, así que la histéresis no se justifica por pérdida de tiempo de los vehículos sino por lo que el modelo no ve (desgaste del controlador, transiciones reales, coherencia entre vecinos). Si solo importa el costo medido, 0,5–1 % rinde igual o mejor que 2 %. El supervisor no cambió.
- **Es una cota inferior:** los dos planes tienen el mismo ciclo, las mismas fases y los mismos desfases, y SUMO no simula las transiciones de un controlador real. Hay que repetirlo con la red calibrada (OE4) o en el banco. 11 pruebas OK en `prueba_tarea10.py`, con controles de que las conmutaciones llegan a la simulación.

## Avance: tarea 11 hecha (6-dic-2026)

**El supervisor en lazo con SUMO** (`fase7_gemelo/sumo_costos/lazo_sumo.py`). El adelanto no tenía tarea 11: se añadió esta para responder la pregunta que dejaron las tareas 3 y 10, si el supervisor baja el costo medido en SUMO. Un «día» de 7200 s con nivel y marea (el eje dominante pasa de un eje al otro) se corre con plan fijo para medir flujos por ventana, el supervisor decide con ellos y una segunda pasada aplica esa agenda de planes con WAUT. 20 semillas pareadas.

- **Resultado: no baja el costo.** El supervisor queda igual que el plan fijo medio (+0,02 y +0,06 veh·h/h, p > 0,15) y peor que el mejor plan fijo (+4,9 %). El plan 0 fijo gana al plan 1 en las 20 semillas. Con información adelantada tampoco gana.
- **Lectura:** el límite no es el retraso ni el ruido de conteo sino que **el modelo de costos de Webster no predice el costo de SUMO**, como ya mostró la tarea 3. Lo que falta es un costo calibrado (OE4); el supervisor y la tubería quedan listos para recibirlo.
- **Hallazgo lateral:** el contrato solo admite ventanas de fusión de 60 o 300 s, mientras el supervisor decide cada 900 s; no se probó cómo se agregan. 16 pruebas OK en `prueba_tarea11.py`, incluida la coincidencia de la agenda con `Supervisor.decidir`.

## Avance: tarea 12 hecha (6-dic-2026)

**¿Falla la información o falla el modelo?** (`fase7_gemelo/sumo_costos/lazo_heuristica.py`). El adelanto no tenía tarea 12: se añadió para comprobar la inferencia de la tarea 11 (que el modelo de Webster era el culpable). En el mismo lazo con SUMO se probó una regla sin modelo de costos, «60 % del verde al eje con más flujo medido», y su contraria como control.

- **Falla el modelo:** la regla estática gana al plan de Webster con el mismo flujo medio en las 20 semillas (−4,5 %), y las reglas dinámicas bajan el costo −5 % a −6,5 % frente al supervisor con Webster. Coinciden solo en el 66 % de los planes.
- **Los planes sí importan:** el control (verde al eje menos cargado) es 11 % peor.
- **La parte dinámica casi no aporta:** con un ciclo de retraso la regla dinámica no mejora a la estática; solo la información adelantada (que no existe en tiempo real) gana un 1,2 %.
- **Implicación:** el QUBO sirve para la coordinación entre vecinos, pero con costos provisionales empeora lo que una regla de una línea hace bien; esa regla es la **línea base que un costo calibrado (OE4) debe superar**, y conviene incluirla en OE5. El supervisor no cambió. 11 pruebas OK en `prueba_tarea12.py`. Límite: la marea inventada de la tarea 11 favorece a una regla que sigue al eje dominante.

## Avance: tarea 13 hecha (6-dic-2026)

**¿Dónde falla Webster?** (`fase7_gemelo/sumo_costos/lazo_calibrar.py`). El adelanto no tenía tarea 13: se añadió para localizar el componente culpable que dejó la tarea 12. Se le puso un parámetro al peso de la coordinación entre vecinos (λ) y otro a las capacidades (κ), se calibraron en SUMO con 10 días y se validaron con otros 10.

- **El culpable es la coordinación:** con λ = 1 (el modelo actual) y con λ = 2 el costo es el mismo, porque los términos de onda verde dominan y alinean planes; con λ entre 0 y 0,25 baja.
- **Calibrado, el QUBO baja −4,6 % el costo de SUMO** frente al original en semillas no vistas (fijo y dinámico), y **alcanza a la regla del eje dominante sin superarla** (78 % de planes iguales). κ casi no importa.
- **Implicación:** el peso de 10 s por onda verde rota parece demasiado alto para esta red sin calibrar. Para que el QUBO valga la pena frente a la regla hace falta un modelo de coordinación cierto en SUMO (con desfases reales entre semáforos), no solo bajar λ; es trabajo de OE4. El supervisor no cambió. 12 pruebas OK en `prueba_tarea13.py`. Límite: un λ bajo puede ser correcto solo porque esta red no premia la onda verde.

## Avance: tarea 14 hecha (6-dic-2026)

**Sensibilidad a la marea de demanda** (`fase7_gemelo/sumo_costos/lazo_marea.py`). El adelanto no tenía tarea 14: se añadió para comprobar si las tareas 11 a 13 dependían de la marea inventada de amplitud 0,6. Se repitió el lazo con SUMO con marea 0, 0,3, 0,6 y 0,9 (20 semillas pareadas cada una; los costos absolutos no se comparan entre amplitudes porque cambia la cantidad de viajes).

- **Las conclusiones no dependen de la amplitud:** Webster original queda peor que la regla del eje dominante en las cuatro (3 a 5 %, p < 0,01), incluso sin marea; el QUBO calibrado de la tarea 13 no se distingue de la regla en ninguna; y la regla dinámica con un ciclo de retraso no mejora a la estática en ninguna, ni con marea 0,9.
- **Hallazgo:** el eje dominante de un semáforo cambia 1,10 veces por día sin marea y 1,39 con 0,9, así que casi todo el cambio viene del ruido de conteo de 900 s. Un plan fijo según el eje dominante del día es casi tan bueno como una regla dinámica con estos datos; solo la información adelantada (no disponible) gana entre 0,8 y 1,8 %.
- **Límite:** ahora es el modelo de demanda, no la amplitud (la marea solo mueve el origen entre dos ejes globales; una real tendría estructura por corredor). El supervisor no cambió. 12 pruebas OK en `prueba_tarea14.py`.

## Avance: tarea 15 hecha (6-dic-2026)

**Desfases de onda verde en la red de SUMO** (`fase7_gemelo/sumo_costos/lazo_ondas.py`). El adelanto no tenía tarea 15: se añadió porque la red de SUMO tenía los 16 semáforos con **desfase 0 y ciclo de 90 s** (todos arrancan a la vez, sin ninguna onda verde que romper), una causa probable de que la coordinación del QUBO sobrara en la tarea 13. Se calcularon desfases que alinean los 38 corredores con tiempo de recorrido d/v y se midió el costo en SUMO.

- **Los desfases valen entre 4 y 8 %**, pero dependen mucho de la velocidad de progresión: con 10 y 14 m/s empeoran el costo; con 6 m/s (elegida en 10 días de calibración, validada en otros 10) lo bajan en los cinco vectores de planes. La curva de v no es suave.
- **Con ondas verdes la coordinación del QUBO empieza a pagar:** el Webster original es el que más gana (−7,6 %) y su atraso frente a la regla del eje dominante pasa de +0,34 a +0,10 (ya no significativo). Pero no supera a la regla, y reforzar la coordinación (λ = 3) vuelve a empeorar.
- **Implicación para la tesis:** el costo de coordinación del OE4 debe incluir los desfases, y calibrar SUMO con tiempos de recorrido reales condiciona el resultado más que el criterio de coordinación. Un QUBO que decide planes sin decidir desfases deja sin tocar una parte grande del beneficio. El supervisor no cambió. 11 pruebas OK en `prueba_tarea15.py`. Límite: desfases con distancias en línea recta y una sola velocidad.

## Avance: tarea 16 hecha (6-dic-2026)

**Desfases con tiempos de recorrido medidos** (`fase7_gemelo/sumo_costos/lazo_tiempos.py`). El adelanto no tenía tarea 16: se añadió para quitar el parámetro de velocidad v de la tarea 15, que hubo que hallar barriendo en SUMO. Se midió en SUMO el tiempo medio de recorrido de cada arista (con los semáforos como están, desfases en 0), se calculó para cada uno de los 38 corredores el camino más rápido entre nodos con esos tiempos y se ajustaron los desfases como en la tarea 15.

- **Medir reemplaza al barrido:** la velocidad efectiva medida (5,2 a 5,5 m/s) cae donde la tarea 15 halló el óptimo (6), y los desfases rinden igual (−0,31 a −0,55 veh·h/h frente a desfases en 0; diferencia con v = 6 de ±0,04, no significativa) sin elegir v.
- **Volver a medir y reajustar no mejora:** «medido 2» queda peor que «medido 1» (+0,13 a +0,20). Basta una medición con desfases en 0.
- **Se mantiene la conclusión de la tarea 15:** con estos desfases el QUBO calibrado no se distingue de la regla del eje dominante y el Webster original queda unas décimas peor; la coordinación no supera a la regla.
- **Implicación para el OE4:** los desfases pueden salir de tiempos de recorrido medidos (SUMO calibrado o datos reales de Cuenca-ITS), con una sola medición, sin parámetro de velocidad; el tiempo que importa incluye las esperas. El supervisor no cambió. 13 pruebas OK en `prueba_tarea16.py`.

## Avance: tarea 17 hecha (6-dic-2026)

**Supervisor dinámico con ondas verdes** (`fase7_gemelo/sumo_costos/lazo_ondas_dinamico.py`). El adelanto no tenía tarea 17: se añadió para juntar las tareas 11 a 14 (lazo dinámico, sin onda verde posible) con las 15 y 16 (desfases, solo planes fijos). Se pusieron los desfases «medido 1» en la red y se repitió el día de 7200 s (marea 0,6) en las semillas no vistas 11 a 20; 10 pruebas OK.

- **Los desfases ayudan a todas las variantes** (−0,28 a −0,72 veh·h/h), también a las dinámicas.
- **La conclusión no cambia:** el QUBO calibrado dinámico queda +0,07 peor que la regla estática (p 0,026), el fijo no se distingue (+0,03, p 0,22) y el Webster original sigue peor (+0,10 y +0,18). Ser dinámico no ayuda: ni la regla con un ciclo de retraso (+0,02) ni la adelantada (−0,02) mejoran a la estática.
- **Límites:** red sin calibrar, demanda y marea simuladas, 10 semillas. Lo que falta sigue siendo un modelo de costos con desfases por eje y datos reales (OE3/OE4).

## Avance: tarea 18 hecha (6-dic-2026)

**Recalibrar la coordinación con ondas verdes** (`fase7_gemelo/sumo_costos/lazo_calibrar_ondas.py`). El adelanto no tenía tarea 18: se añadió para repetir la rejilla de λ y κ de la tarea 13 con los desfases de la tarea 16 en la red; 9 pruebas OK.

- **El mejor λ baja a 0** (con desfases en 0 era 0,25): el costo medio sube con λ en toda la rejilla (5,93 con 0; 6,09 con 1).
- **Con λ = 0 el QUBO produce los mismos planes que la regla del eje dominante** (costos idénticos, 6,063 en las semillas 11 a 20). Es decir, todo lo que el QUBO aporta sobre Webster se explica por quitar la coordinación, no por optimizarla.
- El calibrado de la tarea 13 queda +0,03 sobre la regla (p 0,22) y el Webster original +0,10 (p 0,009).
- **Implicación para el OE4:** el término de coordinación (Webster + 10 s por onda rota) no describe lo que SUMO mide, aun con ondas posibles. Falta un modelo que use los desfases por eje. Red sin calibrar, 10 semillas.

## Avance: tarea 19 hecha (6-dic-2026)

**Techo de un plan fijo** (`fase7_gemelo/sumo_costos/lazo_techo.py`). El adelanto no tenía tarea 19: se añadió para saber cuánto margen hay sobre la regla del eje dominante. Se busca el plan directamente en SUMO (descenso por coordenadas, sin modelo de costos) en la red con ondas verdes, con las semillas 1 a 10, y se valida en las 11 a 20; 7 pruebas OK.

- **Casi no hay margen:** el plan buscado (3 de 16 semáforos distintos de la regla) cuesta −0,7 % menos en semillas no vistas (p 0,065, no significativo). El QUBO calibrado de la tarea 13 queda +0,075 veh·h/h sobre ese techo (p 0,014).
- **Lectura:** elegir mejor el plan fijo por semáforo no es donde está la mejora; si la hay, está en los desfases, los ciclos o las fases (y en el modelo de demanda), lo que apunta al OE4.
- **Límites:** búsqueda local detenida a los 3 barridos (era una cota inferior del techo), red sin calibrar, 10 semillas.

## Avance: tarea 20 hecha (6-dic-2026)

**Techo de los desfases** (`fase7_gemelo/sumo_costos/lazo_techo_desfases.py`). El adelanto no tenía tarea 20: se añadió para ver si el margen que la tarea 19 no halló en los planes está en los desfases. Con los planes de la regla fijos, se buscan los desfases directamente en SUMO (descenso por coordenadas, pasos de ±15 s) desde los medidos de la tarea 16, con las semillas 1 a 10, y se valida en las 11 a 20; 7 pruebas OK.

- **Sí hay margen en los desfases:** los buscados bajan −3,8 % frente a los medidos (p 0,002) y −10 % frente a desfases en 0, unas cinco veces el margen de elegir el plan (tarea 19, −0,7 %).
- **Lectura:** los desfases medidos aprovechan casi dos tercios de lo que se puede ganar; el modelo de ondas deja el resto. Para el OE4, el cuello de botella es el modelo de coordinación con desfases, no la elección de planes.
- **Límites:** 16 parámetros ajustados a 10 semillas (validación en otras 10), un plan por semáforo, red sin calibrar, búsqueda local de 3 barridos.

## Avance: tarea 21 hecha (6-dic-2026)

**¿Sobreajuste de los desfases?** (`fase7_gemelo/sumo_costos/lazo_generaliza_desfases.py`). El adelanto no tenía tarea 21: se añadió para comprobar que los 16 desfases ajustados en la tarea 20 no estaban sobreajustados. Se probaron en las semillas 21 a 30 (con demanda base generada nueva) y mareas 0, 0,3, 0,6 y 0,9; 5 pruebas OK.

- **Generalizan:** bajan −6,3 a −6,9 % frente a los medidos en las cuatro mareas (p ≤ 0,003), sin pérdida frente a la validación de la tarea 20 (−3,8 %).
- **Lectura:** los desfases hallados capturan algo estructural de la red, no ruido de unas semillas. Refuerza que el margen está en los desfases y que un modelo de coordinación con desfases por eje es lo que falta (OE4).
- **Límites:** misma red y mismo generador de demanda (otras semillas, no otra demanda), planes de la regla fijos, red sin calibrar.

## Avance: tarea 22 hecha (6-dic-2026)

**¿Un modelo de ondas de dos parámetros cierra la brecha?** (`fase7_gemelo/sumo_costos/lazo_modelo_ondas.py`). El adelanto no tenía tarea 22: se añadió para ver si un modelo barato recupera el margen de los desfases que la búsqueda directa de la tarea 20 halló. Se mantiene el modelo de coseno con tiempos medidos y se le dan dos parámetros (un retraso común δ y el exponente del peso del corredor), elegidos con SUMO en las semillas 1 a 10 y validados en otras 20 con tres mareas; 6 pruebas OK.

- **No lo cierra:** el mejor par (δ = +10 s, peso¹) recupera solo el 17 a 33 % de la brecha entre los desfases medidos y el techo, y ninguna mejora es significativa; el techo de la tarea 20 sigue siendo mejor (p ≤ 0,005).
- **Superficie rugosa:** el costo no es monótono en δ, así que elegir el retraso con 10 semillas es frágil.
- **Lectura:** la desalineación coseno no describe bien cómo SUMO responde a los desfases; para el OE4, o una forma de costo distinta, o una búsqueda con simulador (que sí funciona, tareas 20 y 21).
- **Límites:** red sin calibrar, un plan por semáforo, 10 semillas por caso.

## Avance: tarea 23 hecha (6-dic-2026)

**Presupuesto de la búsqueda de desfases** (`fase7_gemelo/sumo_costos/lazo_presupuesto.py`). El adelanto no tenía tarea 23: se añadió para saber cuánta simulación necesita la búsqueda directa de la tarea 20. Se repitió con 2, 5 y 10 semillas y 1 a 3 barridos, y cada juego de desfases se validó en dos conjuntos de días no vistos (semillas 11 a 20 y 21 a 30); 6 pruebas OK.

- **Basta con poco:** 2 semillas y un barrido (64 corridas de SUMO) ya dan −3,8 y −3,9 % frente a los desfases medidos de la tarea 16; hasta 1000 corridas no mejoran de forma consistente (diferencia de 0,6 y 1,1 puntos entre el mejor y el peor).
- **Lectura:** la búsqueda con simulador es barata y una vía realista para el OE4 mientras el modelo de coordinación no mejore (tarea 22).
- **Límites:** misma red y generador de demanda, un plan por semáforo, red sin calibrar, solo marea 0,6; se contaron corridas, no tiempo de reloj.

## Avance: tarea 24 hecha (6-dic-2026)

**Búsqueda alterna de planes y desfases** (`fase7_gemelo/sumo_costos/lazo_alternar.py`). El adelanto no tenía tarea 24: se añadió para ver si, con los desfases de la tarea 20 ya puestos, los planes ganan margen (plan y desfase interactúan). Se buscó de nuevo el plan de cada semáforo con SUMO (semillas 1 a 10) y después se reajustaron los desfases; validación en las semillas 11 a 20 y 21 a 30; 8 pruebas OK.

- **Los planes siguen sin margen:** cambia 1 de 16 semáforos y el costo de calibración baja solo −0,3 %; en días no vistos queda −0,057 (p 0,18) y +0,004 (p 0,78) frente a la regla. Reajustar los desfases después tampoco aporta.
- **Lectura:** la regla del eje dominante es un plan casi óptimo también con los desfases afinados; todo el margen que queda en esta red está en los desfases.
- **Límites:** una sola alternancia, búsqueda local, un plan fijo por semáforo, red sin calibrar, 10 semillas por conjunto.

## Avance: tarea 25 hecha (6-dic-2026)

**Supervisor dinámico con los desfases afinados** (`fase7_gemelo/sumo_costos/lazo_dinamico_techo.py`). El adelanto no tenía tarea 25: se añadió para repetir el lazo dinámico de la tarea 17 con los desfases de la tarea 20 (en las semillas 11 a 20 y 21 a 30, marea 0,6); 8 pruebas OK.

- **El beneficio de los desfases se conserva** en las 9 variantes, también las dinámicas (−0,20 a −0,39 veh·h/h, p < 0,01).
- **Ser dinámico sigue sin ganar:** el Webster dinámico queda por encima de la regla estática; la regla con un ciclo de retraso da −0,044 y +0,041 según el conjunto (sin patrón); la información adelantada, que no existe en tiempo real, gana 2 % o menos y solo en un conjunto.
- **Lectura:** en esta red el valor está en los desfases, no en cambiar planes durante el día.
- **Límites:** los desfases se ajustaron a un plan fijo y no se reajustan con cada cambio; red sin calibrar, demanda y marea simuladas, 10 semillas por conjunto.

## Avance: tarea 26 hecha (6-dic-2026)

**Desfases con otro nivel de demanda** (`fase7_gemelo/sumo_costos/lazo_nivel.py`). El adelanto no tenía tarea 26: se añadió para probar los desfases de la tarea 20 con 900 y 400 veh/h de demanda base (hasta ahora siempre 600; la tarea 21 solo cambió la marea). Se generó demanda base nueva (semillas 31 a 50) y se compararon desfases en 0, medidos, los de la tarea 20 trasladados y unos rebuscados con presupuesto mínimo; 9 pruebas OK.

- **Se trasladan bien:** los de la tarea 20, sin tocar, conservan −4,7 y −4,9 % frente a los medidos (−11 % frente a desfases en 0) en ambos niveles.
- **No hace falta repetir la búsqueda:** volver a buscarlos con 2 semillas no los mejora (+0,06 a +0,07).
- **Lectura:** los desfases hallados son propiedad de la red (geometría y tiempos de recorrido), no del nivel de demanda.
- **Límites:** planes fijos de la regla de 600 veh/h, unos pocos teleports, red sin calibrar, demanda simulada.

## Avance: tarea 27 hecha (6-dic-2026)

**Longitud del ciclo** (`fase7_gemelo/sumo_costos/lazo_ciclo.py`). El adelanto no tenía tarea 27: se añadió para repetir el efecto de los desfases con ciclos de 60 y 120 s (hasta ahora siempre 90 s, que es también el supuesto del costo de Webster), reescalando las fases de verde de cada semáforo y conservando amarillos y reparto; 9 pruebas OK.

- **Los desfases buscados siguen valiendo con los tres ciclos** (−5,7 a −10,8 % frente a desfases en 0); el modelo de ondas por sí solo ya no es significativo con 60 y 120 s.
- **El ciclo de 90 s no es el mejor en esta red:** 60 s cuesta 6 % menos (con desfases buscados) y 120 s, 12 % más, con 600 veh/h de demanda.
- **Implicación para el OE4:** el supuesto de ciclo de 90 s del modelo de costos debería ser un parámetro a calibrar, no una constante.
- **Límites:** 6 s de amarillos y despeje fijos, sin peatones ni verdes mínimos (a 60 s algunas fases quedan en ~20 s), un solo nivel de demanda, planes fijos. Un primer reescalado equivocado (asumía 4 fases 40/60 en todos) se detectó porque el control a 90 s no reproducía la tarea 16, se corrigió y esos resultados se descartaron.

## Avance: tarea 28 hecha (6-dic-2026)

**Ciclo óptimo según la demanda** (`fase7_gemelo/sumo_costos/lazo_ciclo_nivel.py`). El adelanto no tenía tarea 28: se añadió para ver si el ciclo de 60 s de la tarea 27 depende del nivel de demanda (la teoría dice que el óptimo crece con la carga). Ciclos de 45, 60, 90 y 120 s con 400 y 900 veh/h, desfases buscados en cada combinación, validación en 8 semillas por nivel; 9 pruebas OK.

- **El mejor ciclo crece con la demanda:** 45 s con 400 veh/h, 60 s con 600 (tarea 27) y con 900; con 900 veh/h la diferencia entre 45 y 60 s no es significativa.
- **Pero siempre queda por debajo de 90 s:** el ciclo de 90 s cuesta 0,4 a 0,8 veh·h/h más que el mejor en los tres niveles, y 120 s es aún peor.
- **Implicación para el OE4:** el ciclo es un parámetro del modelo de costos que se calibra con la carga; no una constante de 90 s.
- **Límites:** amarillos y despejes fijos, sin peatones ni verdes mínimos (a 45 s las fases de verde bajan de unos 16 s), planes fijos, red sin calibrar, demanda simulada.

## Avance: tarea 29 hecha (6-dic-2026)

**La escalera completa** (`fase7_gemelo/sumo_costos/lazo_escalera.py`). El adelanto no tenía tarea 29: se añadió para juntar en una sola comparación acumulada los ingredientes medidos por separado en las tareas 11 a 28 (plan de la regla, desfases medidos, desfases buscados, ciclo ajustado), con 400, 600 y 900 veh/h; 8 pruebas OK.

- **Suman −17 a −19 %** frente a la línea base ingenua (plan 0, ciclo de 90 s, desfases en 0): −18,7 % con 400 veh/h, −17,0 % con 600 y −18,2 % con 900.
- **El plan de la regla no aporta nada** frente al plan 0 (con la marea el eje dominante cambia y un plan fijo no gana); los desfases medidos aportan unos −0,33 a −0,58 veh·h/h, los buscados −0,11 a −0,29 más, y el ciclo es el peldaño mayor en 400 y 900 veh/h.
- **Lectura para el OE4:** el valor de la coordinación en esta red está en los desfases y el ciclo, no en elegir planes ni en un modelo de costos de Webster/QUBO.
- **Límites:** el ciclo se eligió en la tarea 28 mirando los mismos días de validación en 400 y 900 veh/h (posible sesgo de selección pequeño), sin peatones ni verdes mínimos, planes fijos, red sin calibrar, demanda simulada.

## Avance: tarea 30 hecha (6-dic-2026)

**Autoajuste a ciegas** (`fase7_gemelo/sumo_costos/lazo_autoajuste.py`). El adelanto no tenía tarea 30: se añadió para quitar el sesgo de selección de la tarea 29 (el ciclo se había escogido mirando los mismos días de validación). En dos niveles de demanda que nunca se habían usado (500 y 750 veh/h, demanda base nueva), con 3 semillas de búsqueda: para cada ciclo candidato (45, 60, 90, 120 s) se afinan los desfases en SUMO, se elige el ciclo de menor costo y se valida en 7 semillas distintas; 12 pruebas OK.

- **Funciona sin supervisión:** elige el mismo ciclo que habría elegido la validación (45 s en ambos niveles) y baja −20,0 y −19,0 % frente a plan 0, ciclo de 90 s y desfases en 0; también supera a buscar solo desfases con 90 s (−0,58 y −0,69 veh·h/h).
- **El orden de los ciclos con 3 semillas coincide con el de 7.**
- **Límite importante:** el óptimo está en el borde de la rejilla (45 s, el más corto probado) y el orden es monótono, así que la elección es fácil y no prueba que el procedimiento sepa escoger un óptimo interior; 45 s puede ser demasiado corto con peatones o verdes mínimos (no modelados).
- **Otros límites:** un reparto por semáforo y plan fijo, red sin calibrar, demanda simulada.

## Avance: tarea 31 hecha (6-dic-2026)

**¿Hay un óptimo interior del ciclo?** (`fase7_gemelo/sumo_costos/lazo_ciclo_corto.py`). El adelanto no tenía tarea 31: se añadió para atender el límite de la tarea 30 (el mejor ciclo estaba en el borde de la rejilla, 45 s). Se amplió la rejilla a 25, 30, 36, 45, 60 y 90 s en 500 y 750 veh/h y se calculó el verde mínimo de los movimientos principales de cada ciclo; 12 pruebas OK.

- **Sin restricción no hay óptimo interior claro:** por debajo de 45 s la curva se aplana (mejora menor de 4 %); en SUMO, sin peatones ni verdes mínimos, acortar el ciclo casi siempre ayuda.
- **Con verde mínimo de 15 s** (supuesto mío) solo son factibles 60 y 90 s (45 s deja 12,7 s): se elige 60 s y la mejora frente a la línea base (plan 0, 90 s, desfases en 0) es −15,6 y −14,9 %, y 60 s sigue superando a 90 s.
- **Lectura:** el beneficio del ciclo es real, pero el ciclo «óptimo» de SUMO no es creíble por sí solo; el gemelo debe recibir el verde mínimo como parámetro y buscar dentro de lo factible. La mejora esperada baja de 19-20 % a ~15 %.
- **Límites:** umbral de 15 s supuesto, SUMO sin peatones, un reparto por semáforo y plan fijo, red sin calibrar, demanda simulada.

## Avance: tarea 32 hecha (6-dic-2026)

**Empaquetar el autoajuste** (`fase7_gemelo/autoajuste.py`, `sumo_costos/autoajuste_sumo.py`, `prueba_tarea32.py`). El adelanto no tenía tarea 32; se añadió para convertir el procedimiento de las tareas 29 a 31, repartido en scripts de experimento, en un módulo reutilizable.

- **Diseño:** `autoajuste.py` es Python puro, sin SUMO: `afinar_desfases` (descenso por coordenadas con pasos de ciclo/6), `autoajustar` (repite por ciclo candidato, descarta los que no cumplen el verde mínimo y elige el de menor costo) y `guardar_programa`. El adaptador `autoajuste_sumo.py` le pasa SUMO como función de evaluación.
- **Salida:** `datos/programa_coordinacion.json`, una **recomendación** (`escribe_al_controlador: false`): el gemelo propone ciclo y desfases, no toca ningún controlador.
- **Verificación:** 19 pruebas sintéticas (nunca empeora, 1 + 2N evaluaciones por barrido, determinista, dentro de [0, ciclo), parámetros inválidos, ningún ciclo factible) y 22 con `--sumo`: a 500 veh/h con verde mínimo de 15 s reproduce los costos de la tarea 30 (4,502 / 4,695 / 5,123 / 5,730), descarta 45 s y elige 60 s con 132 evaluaciones y 16 desfases. No hay `resultados_tarea32.json`: no hay experimento nuevo.
- **Límites:** los de las tareas 29 a 31 (umbral de 15 s supuesto, SUMO sin peatones, plan fijo por semáforo, red sin calibrar, demanda simulada); no probado contra un controlador real.

## Avance: tarea 33 hecha (6-dic-2026)

**¿Cuánto dura la recomendación si cambia la demanda?** (`fase7_gemelo/sumo_costos/lazo_vigencia.py`). El adelanto no tenía tarea 33; se añadió para probar la vigencia de la recomendación de la tarea 32. Se afinaron los desfases a 500 veh/h (ciclo 60 s, 33 evaluaciones) y se aplicaron sin reafinar a 400, 500, 600, 750 y 900 veh/h (7 semillas de validación por nivel).

- **Resultado:** el programa conserva −13 a −16 % frente a la línea base (plan 0, 90 s, desfases en 0) en todo el rango (p ≤ 0,003).
- **Reafinar:** solo gana de forma significativa a 600 veh/h (+2,2 %, p 0,017); a 900 veh/h gana +3,4 % sin significancia, y a 400 y 750 el programa viejo es igual o mejor.
- **Lectura:** dentro de ±50 % de la demanda de afinado no hace falta reafinar con cada cambio; basta reafinar de vez en cuando o al salir de ese rango.
- **Pruebas:** 17 OK. **Límites:** un solo programa de partida, ciclo fijo de 60 s, solo cambia el nivel (no el patrón direccional ni incidentes), red sin calibrar, demanda simulada.

## Avance: tarea 34 hecha (6-dic-2026)

**¿Y si cambia el patrón direccional?** (`fase7_gemelo/sumo_costos/lazo_marea.py`). El adelanto no tenía tarea 34; se añadió para atender el límite de la tarea 33 (solo cambiaba el nivel de demanda). Se afinaron los desfases con marea 0,6 (500 veh/h, ciclo 60 s, mismas 33 evaluaciones) y se aplicaron sin reafinar a mareas 0, 0,3, 0,6 y 0,9 (7 semillas de validación cada una).

- **Resultado:** el programa conserva −15,6 a −16,0 % frente a la línea base con todas las mareas (p < 0,001) y siempre supera a los desfases del modelo sin búsqueda.
- **Reafinar no ayuda:** con 3 semillas queda peor que el programa viejo a marea 0 y 0,3 (p 0,008 y 0,006) y empatado a 0,9; indica sobreajuste de una búsqueda corta.
- **Lectura:** los desfases afinados con una marea intermedia generalizan bien; reafinar exige más semillas o validación.
- **Pruebas:** 17 OK; control: a marea 0,6 reproduce la tarea 33. **Límites:** un solo programa y nivel, marea sintética que no cambia orígenes y destinos, plan fijo, red sin calibrar, demanda simulada.

## Avance: tarea 35 hecha (6-dic-2026) — cierre de la serie

**Validación de extremo a extremo** (`fase7_gemelo/sumo_costos/validar_programa.py`). El adelanto no tenía tarea 35; se añadió como cierre: se lee el archivo `programa_coordinacion.json` que emite el autoajuste (tarea 32) y se aplica a 10 días nuevos (semillas 11 a 20, 600 veh/h).

- **Resultado:** costo 5,449 frente a 6,471 de la línea base (−15,8 %, IC 95 % −1,26 a −0,79 veh·h/h, p < 0,001); gana en las 10 semillas. La regla a 90 s sin desfases queda en 6,463 (−0,1 %): el margen viene del ciclo y los desfases, no de los planes.
- **Lectura:** el entregable de la serie funciona de punta a punta y confirma el orden de −15 % anticipado en las tareas 31, 33 y 34.
- **Pruebas:** 8 OK. **Límites:** los de toda la serie (red sin calibrar, demanda simulada, plan fijo por semáforo, sin peatones, umbral de 15 s supuesto, sin probar contra un controlador real).

## Calendario y límites

- **Calendario:**
  - E1 y E2 de la tesis: ritmo bajo, con las tareas 1 a 35;
  - E3 (ago a dic-2027): pausa, porque la prioridad es la defensa;
  - 2028: costos reales, un piloto si hay convenio y un artículo propio.
- **Límites:** todo es simulado hasta que avance la tesis. Sin acceso al controlador, el gemelo se queda en E0 y E1. No se promete ventaja cuántica.

Relacionadas: [[../tesis/cronograma]], [[../tesis/interfaz-web]], [[../entidades/proyecto-cuantica]], [[../entidades/red-osm-cuenca]], [[../conceptos/mqtt-publicar-suscribir]], [[../conceptos/industria-4-0]].

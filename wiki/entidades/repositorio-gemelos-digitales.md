---
tipo: entidad
modulo: [M4, M5, M7, M8]
tags: [gemelo-digital, tesis-antecedente, vision, yolo, fusion, kalman, control-semaforico, webster, fuzzy, dqn, sumo, dashboard, iota, criptografia-poscuantica, qubo]
fecha_creacion: 2026-12-04
fecha_actualizacion: 2026-12-06
fuentes: 2
estado: archivado
---

# Repositorio `gemelos-digitales` (etapa «Gemelo Digital» de la tesis)

Proyecto de código de la etapa en que la tesis se planteaba como **gemelo digital**, de mayo a octubre de 2026: «Gemelos digitales para una movilidad urbana sostenible en Cuenca, Ecuador». Hoy la tesis es [[../tesis/protocolo|SynchroCity]], una sombra digital unidireccional (ver [[../tesis/bitacora]]). Por la convención de términos de `CLAUDE.md`, este proyecto queda en `Gemelo Digital/` como antecedente y como aplicación general. Por eso el estado es «archivado»: no es la línea activa de la tesis.

- **Ubicación:** `Gemelo Digital/gemelos-digitales-tesis/` (antes `Gemelo Digital/gemelos-digitales/` y, antes aún, `Documents\gemelos-digitales\`). Por la convención de carpetas del 5-dic-2026, aquí va todo lo del gemelo digital de la tesis: además del código, los protocolos de referencia, `cronograma presentacion.pdf`, el prototipo de dashboard de mayo y el borrador de junio. El curso de Escuela Global y su programa quedan fuera, en `Gemelo Digital/`. Tiene su propio repositorio, **`chino111160/gemelos-digitales-tesis` (privado, creado el 5-dic-2026)**. El remoto anterior, `chino111160/gemelos-digitales`, ya no existía en GitHub; el historial local (15 commits) se revisó y no contiene la cédula ni el teléfono. El repo principal lo ignora (`.gitignore`), igual que los demás proyectos con repositorio propio. Su `.venv` ocupa 1,1 GB.
- **Fuentes:** el código y los README del proyecto, y el inventario `Gemelo Digital/gemelos-digitales-tesis/gemelos-digitales_contenido.docx` del 4-dic-2026. El Word se regenera con `docs/generar_contenido_docx.js` (Node y el paquete `docx`; el uso está en la cabecera del script). Ese Word incluye una sección 8 de computación cuántica (ver más abajo).
- **Datos casi todos sintéticos:** los conteos, Google Traffic y los históricos de la EMOV-EP son simulados. Los resultados salen de un simulador interno en Python, no de SUMO. Sirven para probar el flujo de trabajo, **no son resultados de la tesis**.

## Estructura (una carpeta por objetivo del protocolo de entonces)

| Fase | Qué hay |
|---|---|
| 1. Estado del arte | Solo el README: plan PRISMA simplificado. El OE1 vigente vive en el submódulo SLR ([[slr-articulo-oe1]]). |
| 2. Visión | YOLOv8 y ByteTrack, conteo por línea virtual y exportador a series de tiempo. Solo hay un conteo de prueba generado. |
| 3. Fusión | ETL de tres fuentes (dos de ellas simuladas) y [[../conceptos/filtro-de-kalman\|filtro de Kalman]] 1D por intersección. La tesis actual usa [[../conceptos/fusion-bayesiana-de-datos\|fusión bayesiana]]. |
| 4. Control | Webster dinámico (recalcula cada 60 s), Gap-Fuzzy de Mamdani (25 reglas, *gap-out* de 2 s) y DQN (6→256→256→4, tres recompensas). La línea base es un ciclo fijo de 90 s. |
| 5. SUMO | Una intersección genérica escrita a mano, no la red de Cuenca (esa está en [[red-osm-cuenca]]). 9 escenarios × 5 semillas, co-simulación con [[../conceptos/sumo-traci\|TraCI]] y un respaldo interno, y estadística (IC95, Shapiro-Wilk, ANOVA o Kruskal-Wallis, Tukey). |
| 6. Integración | Núcleo del gemelo, API Flask con Socket.IO en `127.0.0.1:5000`, dashboard (el mismo diseño de `Gemelo Digital/gemelos-digitales-tesis/prototipo_dashboard_2026-05/`), cuadro de mando integral con 4 perspectivas, reporte PDF y auditoría. |
| Pruebas | 11 pruebas unitarias; todas pasan (4-dic-2026). |

**Auditoría con IOTA:**
- Es un registro local al que solo se pueden agregar entradas, con HMAC y hash encadenado por lote de conteos, sin flujos ni identificadores.
- Prepara un «sobre de anclaje» para IOTA Testnet, pero **nunca lo envía**, así que hoy la inmutabilidad es solo local.
- La criptografía poscuántica (`pq_benchmark.py`, firmas ML-DSA-65 de FIPS 204) **no es computación cuántica**: resiste ataques cuánticos y no acelera nada.

## Resultados guardados (simulador interno, 10 réplicas)

- **Escenarios bajo y medio:** Gap-Fuzzy reduce el retraso un 71 % frente al tiempo fijo, Webster entre 41 % y 50 % y DQN entre 24 % y 65 %.
- **Escenarios alto y muy alto:** la intersección está sobresaturada y ningún controlador mejora (diferencias de −1 % a +3 %).
- El README pide 30 réplicas y el experimento guardado usa 10.

## Computación cuántica: sección 8 del Word y pasos 54 a 57 de `cuantica/`

La sección 8 del Word plantea, a partir de [[proyecto-cuantica]], la coordinación de una red de N intersecciones con Kᵢ planes como QUBO, Ising y QAOA. Es solo documentación: no se trasladó código al repositorio, que controla una sola intersección. **Esa sección se actualizó el mismo 4-dic con los pasos 54 a 57:**
- 8.5 recoge ahora los cinco experimentos;
- 8.6 corrige la afirmación de que «QAOA no mejora al subir p» (era un problema de escala del costo);
- se propone el QUBO resuelto con métodos clásicos como posible nivel supervisor. El desarrollo y los experimentos están en [[../sintesis/qubo-semaforico-qaoa]]: constructor general, frustración y escalado, optimizadores de QAOA y topología real de Cuenca. La conclusión es que los métodos clásicos sobre el mismo QUBO bastan y no hay evidencia de ventaja cuántica.

## Fase 7: gemelo complementario (desde el 5-dic-2026)

`fase7_gemelo/` contiene el contrato de datos sombra → gemelo, el supervisor de coordinación QUBO por MQTT, una sombra simulada y las pruebas. El plan está en `docs/Adelanto_GD_complemento_SynchroCity.md`. Ver [[../sintesis/gemelo-digital-complemento-synchrocity]]. Es código nuevo de este repositorio: importa `cuantica/elementos/qubo_red.py` desde el vault y no lo copia.

Tareas 3 y 4 (5-dic-2026):
- `sumo_costos/`: QUBO identificado desde SUMO en la subred de Miguel Vélez; las demandas se regeneran con `preparar_red.sh` y no se versionan.
- `banco_hil/`: controlador emulado con Modbus TCP, guardia de borde, bitácora HMAC, SUMO de planta por TraCI y sketch del Controllino; 33 pruebas OK.

El contrato suma el tópico de aprobación del operador. Commit 9a66f74, sin push.

Tareas 5 y 6 (5-dic-2026):
- `lora/`: tramas, codec de ChirpStack, puente, nodo simulado y firmware de conteo.
- `mcp_gemelo/`: servidor MCP de solo lectura.
- `prueba_tareas_5_6.py`: 22 pruebas OK.

El supervisor publica además la explicación de cada plan, y el contrato suma los tópicos `conteo` y `explicacion`. Commit e92a977.

Tarea 7 (6-dic-2026): `robusto.py` y `experimento_robusto.py` (QUBO con costo esperado o robusto según las σ), `prueba_tarea7.py` con 11 pruebas OK y `supervisor.py --robusto`. Commit 5bea90d, subido.

Tarea 8 (6-dic-2026): `puente_opcua/` (puente OPC UA → contrato MQTT con la sombra de M8) y `prueba_tarea8.py` con 16 pruebas OK. Además hay una maqueta interactiva de la consola en `maqueta/SynchroCity_gemelo_maqueta.html` (commit f23d064) y un venv nuevo `.venv312` (Python 3.12) porque Smart App Control bloquea el `.venv` de 3.14.

Tarea 9 (6-dic-2026): `experimento_histeresis.py` y `prueba_tarea9.py` (10 pruebas OK) calibran la histéresis global del supervisor en un día simulado. Resultado: 2 % sirve para la subred; para los 375 semáforos conviene 0,5–1 %. Datos en `datos/resultados_tarea9.json` y `resultados_tarea9_ciudad.json`.

Tarea 10 (6-dic-2026): `sumo_costos/transicion_plan.py` y `prueba_tarea10.py` (11 pruebas OK) miden en SUMO, con WAUT, el costo de cambiar de plan: indistinguible de cero (≤ 0,017 veh·h por cambio y semáforo), como cota inferior. `wsl_runner.py` ganó la opción `conmuta`. Datos en `datos/resultados_tarea10.json`.

Tarea 11 (6-dic-2026): `sumo_costos/lazo_sumo.py` y `prueba_tarea11.py` (16 pruebas OK) ponen al supervisor a decidir por ventanas sobre una demanda que cambia en el día y miden el costo en SUMO: no baja el costo frente al plan fijo medio, y es 4,9 % peor que el mejor plan fijo, porque el modelo de Webster no predice SUMO. `wsl_runner.py` ganó `agenda` (planes por ventana) y `edgedata` (flujos por acceso). Datos en `datos/resultados_tarea11.json`.

Tarea 12 (6-dic-2026): `sumo_costos/lazo_heuristica.py` y `prueba_tarea12.py` (11 pruebas OK) comparan en el lazo con SUMO una regla sin modelo («60 % del verde al eje con más flujo») con el supervisor de Webster: la regla gana 4,5 % y su contraria pierde 11 %, así que falla el modelo de costos y no la información. Datos en `datos/resultados_tarea12.json`.

Tarea 13 (6-dic-2026): `sumo_costos/lazo_calibrar.py` y `prueba_tarea13.py` (12 pruebas OK) calibran contra SUMO el peso de la coordinación (λ) y las capacidades (κ) del QUBO, con validación en semillas no vistas: λ = 0,25 baja el costo −4,6 % frente al modelo original y alcanza a la regla del eje dominante sin superarla. Datos en `datos/resultados_tarea13.json`.

Tarea 14 (6-dic-2026): `sumo_costos/lazo_marea.py` y `prueba_tarea14.py` (12 pruebas OK) repiten el lazo con SUMO con marea de amplitud 0, 0,3, 0,6 y 0,9: las conclusiones de las tareas 11 a 13 no dependen de ella (Webster original pierde 3 a 5 % contra la regla del eje dominante en todas). Datos en `datos/resultados_tarea14.json`.

Tarea 15 (6-dic-2026): `sumo_costos/lazo_ondas.py` y `prueba_tarea15.py` (11 pruebas OK) dan a la red de SUMO desfases de onda verde (antes todos en 0): bajan el costo −4 a −8 % con v = 6 m/s y lo empeoran con 10 y 14 m/s; con ellos, la coordinación del QUBO alcanza a la regla del eje dominante sin superarla. Datos en `datos/resultados_tarea15.json`.

Tarea 16 (6-dic-2026): `sumo_costos/lazo_tiempos.py` y `prueba_tarea16.py` (13 pruebas OK) calculan los desfases de onda verde con tiempos de recorrido medidos en SUMO en lugar de una velocidad supuesta: rinden igual que los de la tarea 15 (v = 6 hallada barriendo). `wsl_runner.py` ganó la salida `tt` (tiempo de recorrido por arista). Datos en `datos/resultados_tarea16.json`.

Tarea 17 (6-dic-2026): `sumo_costos/lazo_ondas_dinamico.py` y `prueba_tarea17.py` (10 pruebas OK) repiten el lazo dinámico con los desfases de la tarea 16 en la red: todas las variantes bajan (−0,28 a −0,72 veh·h/h) pero ninguna supera a la regla estática del eje dominante.

Tarea 18 (6-dic-2026): `sumo_costos/lazo_calibrar_ondas.py` y `prueba_tarea18.py` (9 pruebas OK) recalibran λ y κ con ondas verdes en la red: el mejor λ baja a 0 y el QUBO sin coordinación coincide con la regla del eje dominante.

Tarea 19 (6-dic-2026): `sumo_costos/lazo_techo.py` y `prueba_tarea19.py` (7 pruebas OK) buscan el plan fijo directamente en SUMO: mejora solo −0,7 % sobre la regla del eje dominante (p 0,065), así que casi no hay margen en elegir mejor el plan.

Tarea 20 (6-dic-2026): `sumo_costos/lazo_techo_desfases.py` y `prueba_tarea20.py` (7 pruebas OK) buscan los desfases directamente en SUMO: bajan −3,8 % frente a los medidos de la tarea 16 (p 0,002), unas cinco veces el margen de elegir el plan.

Tarea 21 (6-dic-2026): `sumo_costos/lazo_generaliza_desfases.py` y `prueba_tarea21.py` (5 pruebas OK) prueban los desfases de la tarea 20 en semillas 21 a 30 y cuatro mareas: bajan −6,3 a −6,9 % frente a los medidos, sin señal de sobreajuste.

Tarea 22 (6-dic-2026): `sumo_costos/lazo_modelo_ondas.py` y `prueba_tarea22.py` (6 pruebas OK) prueban un modelo de ondas de dos parámetros (retraso y peso): cierra solo el 17 a 33 % de la brecha con el techo de la tarea 20 y sin significación.

Tarea 23 (6-dic-2026): `sumo_costos/lazo_presupuesto.py` y `prueba_tarea23.py` (6 pruebas OK) miden el presupuesto de la búsqueda de desfases: con 2 semillas y un barrido (64 corridas) ya se logra −3,8 a −3,9 % frente a los medidos; más simulación no mejora de forma consistente.

Tarea 24 (6-dic-2026): `sumo_costos/lazo_alternar.py` y `prueba_tarea24.py` (8 pruebas OK) alternan la búsqueda de planes y de desfases: con los desfases afinados los planes siguen sin margen (cambia 1 de 16 semáforos, sin significación).

Tarea 25 (6-dic-2026): `sumo_costos/lazo_dinamico_techo.py` y `prueba_tarea25.py` (8 pruebas OK) repiten el lazo dinámico con los desfases de la tarea 20: el beneficio de los desfases se conserva en todas las variantes, pero ser dinámico sigue sin ganar a la regla estática.

Tarea 26 (6-dic-2026): `sumo_costos/lazo_nivel.py` y `prueba_tarea26.py` (9 pruebas OK) prueban los desfases de la tarea 20 con 900 y 400 veh/h: se trasladan sin tocar (−4,7 a −4,9 % frente a los medidos) y rebuscarlos no los mejora.

Tarea 27 (6-dic-2026): `sumo_costos/lazo_ciclo.py` y `prueba_tarea27.py` (9 pruebas OK) repiten los desfases con ciclos de 60 y 120 s: valen con los tres ciclos, y el de 60 s cuesta 6 % menos que el de 90 s en esta red.

Tarea 28 (6-dic-2026): `sumo_costos/lazo_ciclo_nivel.py` y `prueba_tarea28.py` (9 pruebas OK) buscan el mejor ciclo según la demanda: crece con la carga (45 s con 400 veh/h, 60 s con 900) pero queda por debajo de 90 s en todos los niveles.

Tarea 29 (6-dic-2026): `sumo_costos/lazo_escalera.py` y `prueba_tarea29.py` (8 pruebas OK) juntan plan, desfases medidos, desfases buscados y ciclo ajustado: −17 a −19 % frente a plan 0 con ciclo de 90 s y desfases en 0; el plan de la regla no aporta nada.

Tarea 30 (6-dic-2026): `sumo_costos/lazo_autoajuste.py` y `prueba_tarea30.py` (12 pruebas OK) ejecutan el autoajuste de ciclo y desfases sin mirar la validación en niveles nuevos (500 y 750 veh/h): eligen el mismo ciclo que la validación (45 s) y bajan −19 a −20 %; el óptimo está en el borde de la rejilla.

Tarea 31 (6-dic-2026): `sumo_costos/lazo_ciclo_corto.py` y `prueba_tarea31.py` (12 pruebas OK) amplían los ciclos a 25-90 s y exigen un verde mínimo de 15 s: sin restricción la curva se aplana (no hay óptimo interior claro); con restricción se elige 60 s y la mejora es −15 %.

Tarea 32 (6-dic-2026): `autoajuste.py` (módulo en Python puro), `sumo_costos/autoajuste_sumo.py` y `prueba_tarea32.py` (19 pruebas sintéticas, 22 con SUMO) empaquetan el autoajuste de ciclo y desfases y emiten `datos/programa_coordinacion.json` como recomendación (no escribe al controlador); a 500 veh/h con verde mínimo de 15 s elige 60 s y reproduce los costos de la tarea 30.

Tarea 33 (6-dic-2026): `sumo_costos/lazo_vigencia.py` y `prueba_tarea33.py` (17 pruebas OK) aplican sin reafinar el programa afinado a 500 veh/h a demandas de 400 a 900 veh/h: conserva −13 a −16 % frente a la línea base; reafinar solo gana de forma significativa a 600 veh/h (+2,2 %).

Tarea 34 (6-dic-2026): `sumo_costos/lazo_marea.py` y `prueba_tarea34.py` (17 pruebas OK) aplican sin reafinar el programa afinado con marea 0,6 a mareas de 0 a 0,9: conserva −15,6 a −16,0 %; reafinar con 3 semillas no ayuda (peor a marea 0 y 0,3).

Tarea 35 (6-dic-2026, cierre de la serie): `sumo_costos/validar_programa.py` y `prueba_tarea35.py` (8 pruebas OK) leen `datos/programa_coordinacion.json` y lo aplican a 10 días nuevos: −15,8 % frente a la línea base (p < 0,001), gana en las 10 semillas; la regla sola no aporta.

## Qué se reutiliza para SynchroCity

Lo más aprovechable es el andamiaje: los controladores, el generador de escenarios, el analizador estadístico, el servidor con WebSocket y el registro de auditoría que protege la privacidad. Cambian el enfoque (sombra digital, sin actuar sobre semáforos reales), la fusión, la estadística (Wilcoxon pareada con 30 réplicas o más), la red (Cuenca desde OSM) y la interfaz, que pasa a varios nodos ([[../tesis/interfaz-web]]).

## Pendientes del repositorio

- Hay trabajo sin commitear: el último commit es del 25-may-2026. Lo de octubre está solo en el disco: la auditoría, la prueba poscuántica, el cuadro de mando, las pruebas y `requirements-quantum.txt`.
- Hay que sacar de git `fase6_integracion/api/server.log`, que está versionado y cambia en cada ejecución.
- Las listas de estado de los README de cada fase siguen sin marcar.

## Ver también

[[programa-gemelos-digitales-escuela-global]] (el curso externo, otra aplicación de «gemelo digital»), [[digital-shadows-repositorio]] (la sombra digital del director), [[../tesis/estado-del-arte]]

---
tipo: sintesis
modulo: [M5, M6, M8]
tags: [gemelo-digital, synchrocity, iot, lorawan, mqtt, opcua, qubo, qaoa, coordinacion-semaforica, trabajo-futuro]
fecha_creacion: 2026-12-05
fecha_actualizacion: 2026-12-05
fuentes: 3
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
- **Contrato de datos v0.1** (`contrato/contrato.py` y 6 esquemas JSON). Tópicos `cuenca/sd/<nodo>/flujo` (q y σ por eje, calidad Good/Uncertain/Bad), `fuentes`, `iot/…/aire`, `ctrl/…/estado`, `gd/coordinacion/plan` (solo `tipo: "recomendacion"`) y `gd/estado` (latido con última voluntad). Usa un validador propio porque el Control de aplicaciones bloquea `rpds-py`, la dependencia de `jsonschema`.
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

## Calendario y límites

- **Calendario:**
  - E1 y E2 de la tesis: ritmo bajo, con las tareas 1 a 7;
  - E3 (ago a dic-2027): pausa, porque la prioridad es la defensa;
  - 2028: costos reales, un piloto si hay convenio y un artículo propio.
- **Límites:** todo es simulado hasta que avance la tesis. Sin acceso al controlador, el gemelo se queda en E0 y E1. No se promete ventaja cuántica.

Relacionadas: [[../tesis/cronograma]], [[../tesis/interfaz-web]], [[../entidades/proyecto-cuantica]], [[../entidades/red-osm-cuenca]], [[../conceptos/mqtt-publicar-suscribir]], [[../conceptos/industria-4-0]].

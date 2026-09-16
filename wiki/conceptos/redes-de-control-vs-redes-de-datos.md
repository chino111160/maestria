---
tipo: concepto
modulo: [M8]
tags: [determinismo, modbus, buses-de-campo]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Redes de control vs. redes de datos

Dos mundos con **contratos de servicio** distintos sobre la misma física (o infraestructuras separadas).

| Criterio | Red de control | Red de datos |
|---|---|---|
| Determinismo | Imprescindible: retardo acotado y conocido | No requerido: el retardo puede variar |
| Periodicidad | Tráfico cíclico y programado (lazos) | Esporádico, bajo demanda |
| Volumen/mensaje | Bajo: bits, medidas, consignas | Alto: archivos, transacciones (KB-GB) |
| Tolerancia a retardo/pérdida | Mínima: mensaje tardío = inútil | Alta: se reintenta y reordena |
| Consecuencia de fallo | **Física**: inestabilidad, riesgo, parada | **Informática**: reintento, reenvío |

## Determinismo ≠ rapidez

**Determinismo** significa que el tiempo máximo de entrega está acotado y se conoce de antemano — no significa "rápido", significa **predecible**. Analogía: tren con horario (control) vs. tráfico urbano (datos) — lo que importa es el **peor caso**, no el promedio.

## Por qué "subir el ancho de banda" no basta

Las redes de control optimizan la **latencia del peor caso** con mensajes mínimos; las redes de datos optimizan el **throughput total** con mensajes grandes y reintentos. Son objetivos de diseño distintos — más ancho de banda no convierte una red de datos en una red de control.

## El criterio decisivo: consecuencia del fallo

- Falla la red de control → el proceso queda sin gobierno: lazos abiertos, actuadores en estado incierto, alarmas que no llegan. Consecuencia **física**.
- Falla la red de datos → se reintenta la transacción, se reenvía el archivo, el usuario espera. Molesto pero **reversible**.

## Modelos de conexión, comparados (extiende [[redes-industriales-fundamentos]])

- **Maestro/esclavo** (Modbus RTU): el maestro pregunta, el esclavo solo habla cuando se le pregunta. Sin colisiones por construcción → ciclo del bus calculable → determinismo. Costo: si cae el maestro, el bus enmudece.
- **Publicador/suscriptor** (MQTT): desacopla productor y consumidor — bueno para alarmas/telemetría uno-a-muchos.
- **Fuente/sumidero**: flujo continuo hacia un colector (streaming hacia históricos).
- **Cliente/servidor**: mundo IT — el cliente inicia sesión y solicita.

**Los modelos industriales se organizan alrededor del dato y su ritmo; los modelos IT, alrededor de la sesión entre dos extremos.**

## Qué le exigimos a un bus de campo

Comportamiento en tiempo real (retardo acotado, incluso en el peor caso) · tráfico cíclico eficiente (sondeo/publicación periódica sin desperdicio) · robustez industrial (ruido, distancia, vibración, temperatura) · prioridad para eventos críticos (alarmas pasan primero) · diagnóstico y disponibilidad (detectar nodos caídos, degradar de forma segura) · costo y simplicidad por nodo.

## Síntesis

Red de control y red de datos **no compiten**: se especializan por nivel de la [[piramide-cim-y-modelo-purdue|pirámide CIM]] y se unen mediante pasarelas (gateways). Es exactamente el mapa de niveles+redes+equipos que documenta [[redes-industriales-fundamentos]].

## Fuentes

- [`M8 Informatica Industrial/Clase 2 - Piramide CIM y redes de control vs datos.pdf`](<../../M8 Informatica Industrial/Clase 2 - Piramide CIM y redes de control vs datos.pdf>) (bloque III)

## Ver también

[[piramide-cim-y-modelo-purdue]], [[redes-industriales-fundamentos]], [[banco-de-control-ot-lab]]

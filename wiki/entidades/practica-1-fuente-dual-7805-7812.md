---
tipo: entidad
modulo: [M6]
tags: [practica, fuente-lineal-regulada, 7805, 7812]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 2
estado: activo
---

# Práctica 1: fuente dual regulada 5V/12V (asignación de clase)

Tarea real de la asignatura (tutor: [[juan-diego-belesaca]]), distinta del ejemplo 03 de la [[proyecto-serie-ejemplos-altium|serie propia de ejemplos]] (que cubre el mismo tema con fines didácticos progresivos).

## Enunciado

Diseñar una fuente de alimentación con entrada 110 VAC y salida dual 5 VDC / 12 VDC, con componentes comerciales y conexiones de entrada/salida por borneras.

## Topología (según el esquemático de la guía)

```
110/240 VAC → interruptor ON/OFF → transformador (primario 240VAC, secundario 0-12VAC)
  → puente rectificador (BR1) → filtro C1 (2200µF/25V)
  → [7805: C2 10µF/63V + C3 0.1µF + R1 470Ω + LED rojo] → CN1 salida 5VDC
  → [7812: C4 10µF/63V + C5 0.1µF + R2 1kΩ + LED verde] → CN2 salida 12VDC
```

Dos reguladores lineales fijos (**LM7805** y **LM7812**, familia µA7800) en paralelo desde el mismo puente rectificador/filtro — cada salida con su propio capacitor de desacople, LED indicador con resistencia limitadora, y salida a bornera.

## Estado en el vault

`practica_1/Nueva carpeta/` tiene un proyecto Altium iniciado: `practica_1.PrjPcb`, `Sheet1.SchDoc`, `Practica_1.PcbDoc`, más librerías propias creadas (`Schlib1.SchLib`, `PcbLib1.PcbLib`, `LM7805T.IntLib`) — el esquemático parece estar en construcción/capturado, sin evidencia de avance de PCB completo en este vault. `practica_1/en clase/` tiene una copia del proyecto sin las librerías propias (probablemente el punto de partida dado en clase).

## Ver también

[[flujo-de-diseno-electronico]], [[proyecto-serie-ejemplos-altium]] (ejemplo 03, mismo tema con IPC-2221/análisis térmico), [[juan-diego-belesaca]]

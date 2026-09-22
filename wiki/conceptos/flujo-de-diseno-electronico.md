---
tipo: concepto
modulo: [M6]
tags: [pcb, altium, flujo-de-diseno]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Flujo de diseño electrónico (esquemático → hardware → software)

Marco conceptual de M6: cualquier producto electrónico se descompone en tres diseños que convergen en un producto/prototipo, a partir de una idea con objetivos y requerimientos:

1. **Diseño esquemático** — diagrama del circuito: qué componentes hay y cómo están conectados. Enfocado en mostrar la funcionalidad; no requiere ubicación física de componentes.
2. **Diseño hardware (PCB)** — implementación física de los conductores que conectan los componentes. Restricciones que no existen en el esquemático: tamaño de placa, resistencia de pistas delgadas, pads/vías/planos, y — crítico — **no se puede "modificar" una vez fabricado**.
3. **Diseño software** — programación del microcontrolador/sistema embebido que corre sobre el hardware.

## Diseño de PCB: conceptos clave

- **Montaje THT (Through-Hole Technology)**: pines insertados en agujeros perforados.
- **Montaje SMT (Surface-Mount Technology)**: componentes montados sobre la superficie (sin agujero).
- Términos: **pistas/tracks** (conductores), **capas/layers**.
- Consideraciones de diseño: tamaño/forma del dispositivo final, ubicación de agujeros de sujeción y puertos, forma/dimensión/altura de los encapsulados.

## Software EDA: Altium Designer

- Lanzado en 2005 por Protel (que se originó en 1985, compitiendo con OrCAD).
- Funcionalidades: PCB 3D, gestión de versiones, CoDesign con Fusion 365, gestión de componentes con fabricantes, diseño sistemático (jerárquico), BOM, exportación a distintos formatos.

Este flujo de 3 capas es exactamente el que sigue la [[proyecto-serie-ejemplos-altium|serie de 8 ejemplos progresivos de Altium]] del vault, y el mismo que exige la [[practica-1-fuente-dual-7805-7812|Práctica 1 de clase]].

## Fuentes

- [`M6_Diseno electronico y sistemas embebidos/Capitulo1.pdf`](<../../M6_Diseno electronico y sistemas embebidos/Capitulo1.pdf>)

## Ver también

[[sistemas-embebidos-soc-esp]], [[proyecto-serie-ejemplos-altium]], [[practica-1-fuente-dual-7805-7812]]

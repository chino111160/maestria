---
tipo: entidad
modulo: [M6]
tags: [altium, fusion, codiseno, ecad-mcad, mcad-codesigner, pcb, practica-real]
fecha_creacion: 2026-10-27
fecha_actualizacion: 2026-10-27
fuentes: 2
estado: activo
---

# Ejercicio: codiseño ECAD–MCAD con Altium y Fusion

Ejercicio de M6 (tutor [[juan-diego-belesaca]]) basado en `M6_.../Guia_PCB CoDesign con Altium y Fusion.pdf`, aplicado a la placa de la [[practica-2-shield-arduino-tps562201]] (`Practica_2_Final.PcbDoc`). Entrega en `Practicas/Practica_fusion/` (informe de 3 págs., proyecto, capturas, carcasa, scripts de Fusion). En la nube: proyecto `Practica_Fusion` en Altium 365 (EFRAIN ALVARADO) y documento `Practica_Fusion` en la cuenta Autodesk; copia de trabajo en `C:\Altium\Practica_Fusion`.

## Qué se hizo
Push (Altium) → Pull (Fusion) → tres cambios mecánicos con las herramientas «PCB Features» de la pestaña ALTIUM CODESIGNER (recorte de esquina, agujero M3 de 3,2 mm, inductor L1 movido 15 mm) → Push to ECAD → Pull en Altium (lista de 3 cambios) → DRC → Save to Server (Automatic Push) → Pull en Fusion → carcasa de dos piezas (74,6 × 59,35 × 20 mm, base con 4 soportes) con análisis de interferencia (0 con la carcasa) y holguras medidas.

## Resultados clave
- DRC tras el Pull: 12 violaciones; 8 eran por los cambios (L1: 4 eléctricas + 3 de serigrafía; agujero: 1 por la regla `HoleSize` de 100 mil). Se devolvió L1 cerca de su sitio y se subió `HoleSize` a 130 mil → quedan las 4 cosméticas previas (silk-to-solder en Rfbt/Rfbb).
- Solo 2 componentes llegan a Fusion con modelo 3D (U1 e inductor); el resto son huellas genéricas sin STEP, así que la interferencia solo cubre esos.

## Lo no obvio
- **Descargar el plugin:** en `altium.com/es/products/downloads` la tarjeta «MCAD CoDesigner Plugins» tiene un selector (SOLIDWORKS por defecto); hay que elegir **Autodesk Fusion** antes de pulsar Download, o baja otra cosa. El archivo es `AltiumCoDesignerFusion_3.16.0.11.exe` (~7 MB); Altium Designer en sí es `AltiumDesignerSetup_*.exe`. La descarga exige sesión en altium.com (la hace el usuario). El Marketplace de Autodesk no lo ofrece.
- **Instalación:** con Fusion cerrado; la carpeta resultante es `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns\Altium.Designer.Mechatronic.FusionAddIn…`. La pestaña ALTIUM CODESIGNER solo aparece dentro de un diseño abierto; el panel se abre en ALTIUM » Altium CoDesigner Panel y pide iniciar sesión (lo hace el usuario).
- **Lado Altium:** el panel MCAD CoDesigner ya viene (Extensions and Updates, v3.15). «Push to MCAD» pide un comentario y luego ofrece invitar a un ingeniero mecánico (se cancela).
- **Cutout en Fusion:** la herramienta de CoDesigner abre un diálogo Extruir; la distancia positiva iba hacia el lado equivocado de la placa, hubo que usar −10 mm y operación Cortar, y elegir el perfil interior (no el exterior en L).
- **Mover un componente no mueve el cobre:** el Pull en Altium deja pistas sueltas y hay que re-ejecutar el DRC.
- **Scripts de Fusion** (Python, carpeta `API\Scripts`, con `.manifest`) se ejecutan desde Utilidades » Scripts y complementos y escriben a un `.txt`; sirvieron para medir la placa, modelar la carcasa y calcular interferencias y distancias. `measureMinimumDistance` necesita los cuerpos de la ocurrencia (`occ.bRepBodies`), no los del componente original.
- Un script DelphiScript de Altium con un identificador inexistente (`eRule_HoleSize`) deja el motor en pausa; la regla se llama `HoleSize` (tipo 42) y se localiza iterando `eRuleObject`.

## Conexión con automatización + IA
Mismo patrón de [[ejercicio-integridad-potencia-power-analyzer]]: una verificación de ingeniería (aquí, ajuste mecánico) que se puede reproducir por scripts sobre cada variante del diseño.

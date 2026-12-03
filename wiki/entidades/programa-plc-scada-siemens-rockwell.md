---
tipo: entidad
modulo: [M7, M8]
tags: [plc, scada, siemens, rockwell, pid, modbus, opc-ua, alarmas, curso-externo, automatizacion]
fecha_creacion: 2026-12-03
fecha_actualizacion: 2026-12-03
fuentes: 1
estado: activo
---

# Programa «Automatización, instrumentación y control industrial con PLC y SCADA: Siemens & Rockwell» (GEM EDUCA)

Es una especialización externa a la maestría, con estas condiciones según el folleto:
- 1 mes y medio, 120 horas académicas, dos certificados (GEM EDUCA y el Colegio de Ingenieros del Perú).
- Clases lunes y miércoles de 20:00 a 22:00 (hora de Panamá, igual que la de Ecuador). **Inicio: lunes 7-dic-2026.**
- Docentes: dos ingenieros mecatrónicos, Luis Felipe Gómez Fernández y Dante Quiroz Vicente.

**Fuente:** `Automatizacion/INDUSTRIAL CON PLC Y SCADA/INDUSTRIAL CON PLC Y SCADA.pdf` (folleto de 18 págs.; el temario está en las págs. 3–14).

## Temario (12 unidades)
1. Fundamentos de instrumentación y automatización (arquitectura, niveles campo/control/supervisión).
2. Variables de proceso, sensores y actuadores (4–20 mA, 0–10 V, linealización y escalamiento).
3. Fundamentos eléctricos, procesos y P&ID (mando, protección, contactores, simbología ISA).
4. Control de procesos y PID (ON/OFF, acciones P, I y D, sintonía).
5. PLC y Ladder (ciclo de scan, IEC 61131-3, temporizadores, contadores, enclavamientos, secuencias).
6. Siemens S7-1200 con TIA Portal y S7-PLCSIM.
7. Siemens: escalamiento, PID en TIA Portal y HMI WinCC.
8. Rockwell: Allen-Bradley, tags y Ladder.
9. Rockwell: PID y FactoryTalk.
10. SCADA (alarmas, tendencias, históricos).
11. Redes industriales (PROFINET, EtherNet/IP, Modbus TCP, diagnóstico).
12. Integración 4.0 (IIoT, OPC UA, monitoreo remoto, datos para decidir).

## Programa de estudio propio (2026-12-03)
Está en `Automatizacion/INDUSTRIAL CON PLC Y SCADA/programa/` y sigue el mismo formato que el [[programa-gemelos-digitales-escuela-global]]:
- **6 documentos** (`Modulo_1…6_*.md`), que agrupan las 12 unidades según los bloques del folleto. Cada uno trae teoría por tema, ejemplos con **salida real** (los pega `build.py` desde 16 scripts), una conexión con la maestría, ejercicios y una lista de comprobación.
- **`plc.py`**, biblioteca didáctica:
  - escalamiento (NAMUR NE43, NORM_X/SCALE_X, SCP, Pt100 CVD, raíz de dP);
  - instrucciones IEC (TON, TOF, TP, CTU, R_TRIG, SR/RS) y Logix (TON, RTO, CTU con EN/TT/DN);
  - tanque y FOPDT, y un PID con antiwindup y derivada sobre la PV;
  - alarmas ISA-18.2, compresión de históricos por banda muerta y puerta giratoria;
  - servidor y cliente Modbus TCP reales sobre sockets.
- **Calendario tentativo de 13 sesiones** (7-dic → 18-ene) en el `README.md`. La sesión 13 es un **proyecto integrador R1–R8** con el tanque guía.
- **Versión Word** `Programa_PLC_SCADA.docx` (66 págs.: presentación con calendario + 6 módulos, índice, ecuaciones, código, salidas y figuras), generada con `exportar_docx.py` (pandoc vía pypandoc, igual que el Word de Gemelos Digitales).
- Los listados de SCL y Ladder (Siemens y Rockwell) son esquemas **sin probar** en CPU, PLCSIM ni Logix Echo.

**Resultados de los ejemplos que vale la pena recordar:**
- **Nivel, ON/OFF frente a PI.** Una histéresis de 5 cm causa 155 arranques/h; un PI con variador mantiene ±6 cm.
- **Sintonía.** ZN da 12 % de sobreimpulso y el menor IAE; Lambda no da sobreimpulso.
- **PWM con SSR.** Con período de 2 s el rizado queda por debajo de 1 °C; con 30 s llega a unos 6 °C.
- **Memoria S7.** Escribir `MW11` pisa a `MW10`. Sumar 0.1 un millón de veces en REAL da 1 % de error.
- **Unidades del PID.** Ti en minutos cargado como segundos multiplica el sobreimpulso por 10.
- **Alarmas.** Una alarma sin banda ni retardo se activa 351 veces/h; con ambas, 8.
- **Históricos.** La puerta giratoria comprime 1800×; la banda muerta, 53×.
- **Carga de red.** 128 equipos PROFINET a 1 ms no caben en 100 Mbit/s (152 %).
- **Integrador.** Campo → Modbus → SCADA → JSON de KPI. Muestra que la bomba está justa (743 s saturada).

## Relación con la maestría
- Cubre casi todo el temario práctico de [[m8-informatica-industrial]]: pirámide, Modbus, OPC UA, MQTT, SCADA. Su proyecto integrador se parece al [[proyecto-final-m8-integrador]] (ver [[guia-pf-m8-del-campo-al-erp]]).
- La parte de PID e identificación al escalón es la versión de planta de [[m7-modelado-identificacion]].
- Ejemplo resuelto para la sesión 7 (WinCC sobre S7-1200): el TP3 de [[practicas-tia-portal-wincc-s7-1200]], con un PLC 1214C, un panel TP900 y WinCC RT Advanced haciendo marcha/paro de un motor.
- Ejemplo real para las sesiones 6 y 10: el TP6 de la misma serie (10 alarmas de bit en WinCC). El módulo 4 lo usa para explicar los bits big-endian de una WORD y advierte que las cajas `SR`/`RS` de Siemens tienen la prioridad al revés que las IEC; el módulo 6 lo usa para los estados E, ES y acuse.
- Para la tesis, el SCADA con historian y calidad del dato es el análogo industrial de la sombra digital (solo lectura física → virtual).

## Estado
No consta si el usuario se inscribió. El programa sirve igual como guía de estudio autónoma. Coincide con el cierre de M7 (sustentación 10-dic) y con el proyecto final de M8.

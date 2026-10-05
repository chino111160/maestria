# Cuadro de Mando Integral — Tecnocyclo S.A.

Dashboard interactivo del Cuadro de Mando Integral (Balanced Scorecard) de la empresa
Tecnocyclo S.A., construido sobre el direccionamiento estratégico de la tesis
*"Direccionamiento Estratégico y Cuadro de Mando Integral aplicado en la empresa
Tecnocyclo S.A."* (Pablo Efraín Alvarado Cabrera, Universidad del Azuay, 2024).

Stack: **Python + Streamlit + Plotly + SQLite**.

---

## Puesta en marcha

```powershell
# 1. (opcional) entorno virtual
python -m venv .venv
.venv\Scripts\Activate.ps1

# 2. dependencias
pip install -r requirements.txt

# 3. base de datos (se crea sola la primera vez, pero puedes forzarla)
python crear_bd_cmi.py

# 4. ejecutar
streamlit run cmi_tecnocyclo.py
```

La app abre en `http://localhost:8501`.

---

## Páginas

| Página | Qué muestra |
|---|---|
| **Inicio** | Visión, misión, estrategia empresarial, fuerza impulsora, factores clave de éxito, valores y las cuatro perspectivas |
| **Tablero ejecutivo** | Avance global, semáforo por indicador, tendencia mensual de cada KPI, avance real vs. planificado, presupuesto y alertas |
| **Mapa estratégico** | Ilustración 6 de la tesis: los 7 objetivos y sus relaciones causa-efecto, coloreados por estado de cumplimiento |
| **Tablero de control** | Tabla 10 completa (tema crítico → asunto crítico → objetivo → KPI → estrategia → presupuesto) + plan estratégico y cronograma trimestral |
| **Corto plazo y POA** | Objetivos anuales (Tabla 12) y Plan Operativo Anual (Tabla 13) con cronograma mensual, recursos, responsables y presupuesto |
| **Gestión de mediciones** | Registrar, editar, importar por CSV, exportar o vaciar las series de datos |
| **Diagnóstico y parámetros** | Editar metas, líneas base, horizontes y presupuestos (recalcula todo el tablero), verificaciones de calidad de la base y auditoría de las fórmulas y consultas SQL |

---

## Los 7 objetivos estratégicos

| ID | Perspectiva | Indicador clave | Meta | Horizonte | Presupuesto |
|---|---|---|---|---|---|
| OE1 | Economía y finanzas | % de margen de rentabilidad | +10 % | 5 años | $ 9 000,00 |
| OE2 | Cliente y stakeholders | % de satisfacción del cliente | ≥ 80 % | 3 años | $ 3 500,00 |
| OE3 | Cliente y stakeholders | % de nuevos clientes | +30 % | 3 años | $ 2 500,00 |
| OE4 | Procesos internos | % de producto no conforme | < 10 % | 3 años | $ 15 000,00 |
| OE5 | Procesos internos | % de nuevos productos | +50 % | 3 años | $ 6 000,00 |
| OE6 | Procesos internos | Departamento de RSE implementado | 100 % | 3 años | $ 4 200,00 |
| OE7 | Aprendizaje y crecimiento | % de cumplimiento del plan de capacitación | ≥ 95 % | 3 años | $ 3 000,00 |

**Presupuesto del plan estratégico: $ 43 200,00** · **POA del primer año: $ 4 350,00**

---

## Semáforo

Cada indicador se compara contra el avance que **debería** tener a la fecha de corte
(interpolación lineal entre la línea base y la meta dentro de su horizonte):

- 🟢 **En meta** — ≥ 95 % de lo planificado a la fecha
- 🟡 **En riesgo** — entre 80 % y 95 %
- 🔴 **Fuera de meta** — < 80 %

Para el indicador de límite (producto no conforme) el criterio es mantenerse por debajo
del límite declarado.

---

## Datos

El **contenido estratégico** (objetivos, indicadores, metas, estrategias, presupuestos,
responsables, POA) proviene íntegramente de la tesis.

Las **mediciones mensuales** cargadas por defecto son una serie de demostración,
determinista, marcada con la observación `demo` en la base de datos. Sustitúyelas por
los datos reales desde la página *Gestión de mediciones* (formulario, editor de tabla o
importación CSV) o editando `cmi.db` directamente.

Dos líneas base son valores editables de referencia porque la tesis no las publica:
el margen de rentabilidad inicial (18 %) y el cumplimiento inicial del plan de
capacitación (70 %). Las demás salen del propio documento: 0,43 % de producto no conforme
(capítulo I) y 54 % de satisfacción del cliente (deducida del objetivo a corto plazo de +26 puntos).

### Inconsistencias de la tesis conservadas y señaladas

- **OE3**: la Tabla 12 fija 10 % de nuevos clientes para el primer año; el POA indica 8 %.
- **OE5**: la Tabla 8 y el tablero de control fijan 50 % de nuevos productos a tres años;
  la Tabla 12 menciona 40 %.

En ambos casos se conserva el valor del tablero de control y la app muestra el aviso.

---

## Estructura del proyecto

```
cmi_tecnocyclo.py     entrypoint de navegación + página de inicio
p_resumen.py          tablero ejecutivo
p_mapa.py             mapa estratégico
p_tablero.py          tablero de control, plan estratégico y presupuesto
p_poa.py              corto plazo y plan operativo anual
p_datos.py            gestión de mediciones
p_diagnostico.py      parámetros editables, diagnóstico de la base y fórmulas
comun.py              conexión, caché, paleta y componentes de gráfico
datos_cmi.py          todo el contenido estratégico de la tesis
crear_bd_cmi.py       DDL y población de cmi.db
cmi.db                base SQLite (5 tablas, 2 vistas, 3 índices)
```

Las metas, líneas base, horizontes y presupuestos que usa el cálculo se leen **siempre de
`cmi.db`**, nunca del código: editarlos en la página de diagnóstico recalcula el tablero
completo, y el botón «Restablecer los valores de la tesis» los devuelve al documento original.

## Modelo de datos

- `perspectivas` — las cuatro perspectivas del CMI y su nivel en el mapa
- `objetivos` — el tablero de control completo, una fila por objetivo estratégico
- `mediciones` — serie mensual por objetivo (`UNIQUE(objetivo_id, periodo)`)
- `relaciones` — aristas causa-efecto del mapa estratégico
- `poa` — acciones del plan operativo anual
- Vistas: `vw_ultima_medicion`, `vw_presupuesto_perspectiva`

---

## Accesibilidad

La paleta de las cuatro perspectivas fue validada para deficiencias de visión del color
(separación ΔE en protanopía, deuteranopía y tritanopía, y separación en visión normal)
en modo claro y oscuro. El estado de cumplimiento nunca se comunica sólo por color:
siempre va acompañado de icono, etiqueta de texto y porcentaje.

---

## Fuente

Alvarado Cabrera, P. E. (2024). *Direccionamiento Estratégico y Cuadro de Mando Integral
aplicado en la empresa Tecnocyclo S.A.* Trabajo de titulación, Universidad del Azuay,
Facultad de Ciencia y Tecnología, Escuela de Ingeniería de la Producción. Cuenca, Ecuador.

# sombra_mcp — servidor MCP de solo lectura sobre la sombra digital

Permite que un agente (Claude) consulte la sombra OPC UA de `../../M8_Informatica Industrial/OPC UA/sombradigital/sombra_servidor.py` (datos **simulados**).
No tiene ninguna herramienta de escritura. Cada valor llega con su calidad OPC UA (Good / Uncertain / Bad).

Herramientas: `listar_intersecciones`, `estado_interseccion(interseccion)`, `intersecciones_degradadas()`.

## Uso
```bash
python -m venv .venv && .venv/Scripts/python -m pip install mcp asyncua   # mcp >= 2 (MCPServer, antes FastMCP)
.venv/Scripts/python "../../M8_Informatica Industrial/OPC UA/sombradigital/sombra_servidor.py" --falla-camara 60 120          # terminal 1
.venv/Scripts/python prueba_cliente.py                                    # terminal 2: prueba end-to-end
```
Registro en Claude Code (confirmar sintaxis vigente): `claude mcp add sombra -- <ruta>/.venv/Scripts/python <ruta>/servidor_mcp.py`.
La URL del servidor OPC UA se cambia con la variable `SOMBRA_URL`.

## Probado
Sombra con la cámara caída: `estado_interseccion` devuelve `FlujoFusionado` como `UncertainSubNormal`,
visión `BadNoData`, incertidumbre ≈6,7 veh/min; `intersecciones_degradadas` lista la intersección 1.
No probado: registro dentro de Claude Code, servidor real DEET, seguridad/certificados.

## Pruebas adicionales (2026-11-02)
- Falla y recuperación de la cámara (ventana 8-16 s del servidor, muestreo continuo por MCP): Good → UncertainSubNormal (visión BadNoData, incertidumbre 2,7 → 6,7) → Good al terminar la ventana.
- Servidor OPC UA caído: la herramienta devuelve un error legible con la causa y qué hacer.
- Limitación: cada llamada abre y cierra una conexión OPC UA (~3 s por llamada). Para uso real convendría una conexión persistente (`lifespan`) o una suscripción.

## Prueba con un agente real (2026-11-02)
Claude Code 2.1.314 (binario de la extensión de VS Code, `claude -p`) con `--mcp-config` temporal y `--strict-mcp-config`, sin tocar los ajustes del usuario. Con la cámara caída, el agente llamó solo a las herramientas y respondió: Interseccion_01 degradada (2 fuentes, `UncertainSubNormal`), flujo fusionado ≈44,7 veh/min con incertidumbre ±6,66, visión `BadNoData`; recomendó cautela o plan de tiempo fijo y avisó de que los datos son simulados.
Para registrarlo de forma permanente: `claude mcp add sombra -- <ruta>/.venv/Scripts/python.exe <ruta>/servidor_mcp.py`.

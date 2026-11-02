"""Servidor MCP de SOLO LECTURA sobre la sombra digital OPC UA de SynchroCity (prototipo, datos simulados).

El agente (Claude) llama herramientas; este programa las traduce a lecturas OPC UA contra
`sombra_servidor.py`. No hay ninguna herramienta que escriba: la sombra es unidireccional
(fisico -> virtual) y el servidor OPC UA ademas rechaza escrituras.

Cada lectura devuelve el valor junto con el StatusCode OPC UA (Good / Uncertain / Bad), para que el
agente no presente como cierto un dato degradado.

    # terminal 1: la sombra simulada
    python "../../M8_Informatica Industrial/OPC UA/sombradigital/sombra_servidor.py" --falla-camara 60 120
    # terminal 2 (o registrado en Claude Code, ver LEEME.md)
    python servidor_mcp.py

Requiere: pip install mcp asyncua   (mcp >= 2: la clase se llama MCPServer, antes FastMCP)
"""
import os
from pathlib import Path
from contextlib import asynccontextmanager

from asyncua import Client
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

URL = os.environ.get("SOMBRA_URL", "opc.tcp://localhost:14850/synchrocity/")
# Seguridad opcional: SOMBRA_CERTS = carpeta con servidor.der y <SOMBRA_CLIENTE>.der/.pem (por defecto cliente_mcp).
CERTS = os.environ.get("SOMBRA_CERTS")
CLIENTE = os.environ.get("SOMBRA_CLIENTE", "cliente_mcp")
NS_URI = "http://synchrocity.ucuenca.edu.ec/sombra"
VARIABLES = ["FlujoFusionado_vehmin", "Incertidumbre_vehmin", "ConteoVision_vehmin",
             "FlujoExterno_vehmin", "FlujoHistorico_vehmin", "FuentesActivas", "Calidad"]
INTERSECCIONES = ["Interseccion_01", "Interseccion_02", "Interseccion_03"]

mcp = MCPServer(
    "sombra-synchrocity",
    instructions="Consulta de solo lectura de la sombra digital de trafico de SynchroCity. "
                 "Los datos del prototipo son SIMULADOS. Siempre menciona la calidad del dato.",
)


@asynccontextmanager
async def _opcua():
    cli = Client(URL, timeout=5)
    if CERTS:
        d = Path(CERTS)
        cli.application_uri = {"cliente_mcp": "urn:synchrocity:sombra:mcp"}.get(CLIENTE, f"urn:synchrocity:{CLIENTE}")  # = URI del certificado
        await cli.set_security_string(f"Basic256Sha256,SignAndEncrypt,{d/(CLIENTE+'.der')},{d/(CLIENTE+'.pem')},{d/'servidor.der'}")
    try:
        await cli.connect()
    except Exception as e:  # sin esto el agente solo ve "Error executing tool"
        raise ToolError(f"No se pudo conectar a la sombra OPC UA en {URL} ({type(e).__name__}). "
                        "Ejecuta sombra_servidor.py o revisa SOMBRA_URL.") from e
    try:
        yield cli, await cli.get_namespace_index(NS_URI)
    finally:
        await cli.disconnect()


async def _leer(nombre: str) -> dict:
    if nombre not in INTERSECCIONES:
        raise ToolError(f"Interseccion desconocida: {nombre!r}. Validas: {INTERSECCIONES}")
    out = {"interseccion": nombre, "origen": "simulado"}
    async with _opcua() as (cli, idx):
        for var in VARIABLES:
            nodo = cli.get_node(f"ns={idx};s=SynchroCity.{nombre}.{var}")
            # sin raise: un dato Uncertain/Bad es informacion valida para el agente, no un error
            dv = await nodo.read_data_value(raise_on_bad_status=False)
            out[var] = {"valor": dv.Value.Value if dv.Value else None,
                        "calidad_opcua": dv.StatusCode.name,
                        "hora_fuente": dv.SourceTimestamp.isoformat() if dv.SourceTimestamp else None}
    return out


@mcp.tool()
def listar_intersecciones() -> list[str]:
    """IDs de las intersecciones que publica la sombra digital."""
    return INTERSECCIONES


@mcp.tool()
async def estado_interseccion(interseccion: str) -> dict:
    """Estado actual de una interseccion: flujo fusionado (veh/min), incertidumbre, las tres fuentes
    (vision, externa, historica), fuentes activas y calidad OPC UA de cada valor."""
    return await _leer(interseccion)


@mcp.tool()
async def intersecciones_degradadas() -> list[dict]:
    """Intersecciones cuyo dato fusionado NO es Good (alguna fuente caida). Util para decidir si
    conviene fiarse del flujo fusionado o caer a un plan de tiempo fijo."""
    res = []
    for nombre in INTERSECCIONES:
        e = await _leer(nombre)
        f = e["FlujoFusionado_vehmin"]
        if f["calidad_opcua"] != "Good":
            res.append({"interseccion": nombre, "calidad_opcua": f["calidad_opcua"],
                        "fuentes_activas": e["FuentesActivas"]["valor"],
                        "incertidumbre_vehmin": e["Incertidumbre_vehmin"]["valor"]})
    return res


if __name__ == "__main__":
    mcp.run()  # stdio

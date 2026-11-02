"""Prueba end-to-end: abre servidor_mcp.py por stdio como lo haria un agente y llama sus herramientas.
Requiere que sombra_servidor.py este corriendo."""
import asyncio
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    params = StdioServerParameters(command=sys.executable,
                                   args=[str(Path(__file__).with_name("servidor_mcp.py"))])
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            print("herramientas:", [t.name for t in (await s.list_tools()).tools])
            for nombre, args in [("listar_intersecciones", {}),
                                 ("estado_interseccion", {"interseccion": "Interseccion_01"}),
                                 ("intersecciones_degradadas", {}),
                                 ("estado_interseccion", {"interseccion": "Nada"})]:
                res = await s.call_tool(nombre, args)
                print(f"\n== {nombre} {args} (error={res.is_error})")
                for c in res.content:
                    print(getattr(c, "text", c))


asyncio.run(main())

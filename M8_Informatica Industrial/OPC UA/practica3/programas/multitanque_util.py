"""Practica 3 (OPC UA, sistema multitanque): funciones comunes.

La guia dice que el gemelo digital publica NodeId de tipo texto y que el sistema real usa numericos
(ns=1;i=100x). Para no depender de ellos, las variables se buscan por NOMBRE dentro del objeto
MultiTanque (carpeta Objects). Si algun nombre no coincide, se puede indicar su NodeId a mano.
"""
import re
from urllib.parse import urlparse

from asyncua import Client, ua

# Variables del sistema segun la guia (R: lectura, W: escritura).
CONTROL = ["CtrlBomba", "CtrlPValve", "CtrlSValve", "CtrlBValve"]            # W
NIVELES = ["NivelTanque1", "NivelTanque2"]                                    # R
CAUDALES = ["CaudalEntrada", "CaudalIntermedio", "CaudalSalida"]              # R
OTRAS = ["Remote"]
OBLIGATORIAS = CONTROL + NIVELES
CANON = {n.lower(): n for n in CONTROL + NIVELES + CAUDALES + OTRAS}
CANON["ctrlbbalve"] = "CtrlBValve"   # el manual escribe a veces CtrlBBalve


def es_local(url: str) -> bool:
    host = urlparse(url).hostname or ""
    return host in ("localhost", "127.0.0.1", "::1")


def parsear_nodos(textos):
    """['CtrlBomba=ns=1;i=1001', ...] -> {'CtrlBomba': 'ns=1;i=1001'}"""
    d = {}
    for t in textos or []:
        nombre, _, nid = t.partition("=")
        if not nid:
            raise ValueError(f"Formato incorrecto: {t!r}; use NOMBRE=NodeId")
        d[CANON.get(nombre.lower(), nombre)] = nid
    return d


async def buscar_variables(client: Client, objeto="MultiTanque", manuales=None):
    """Devuelve {nombre: nodo}. Busca por BrowseName bajo Objects; 'manuales' tiene prioridad."""
    hijos = await client.nodes.objects.get_children()
    nombres, obj = [], None
    for h in hijos:
        n = (await h.read_browse_name()).Name
        nombres.append(n)
        if n.lower() == objeto.lower():
            obj = h
    encontrados = {}
    if obj is not None:
        for v in await obj.get_children():
            n = (await v.read_browse_name()).Name
            if n.lower() in CANON:
                encontrados[CANON[n.lower()]] = v
    elif not manuales:
        raise RuntimeError(f"No hay un objeto '{objeto}' en Objects. Objetos disponibles: {nombres}")
    for nombre, nid in (manuales or {}).items():
        encontrados[nombre] = client.get_node(nid)
    faltan = [n for n in OBLIGATORIAS if n not in encontrados]
    if faltan:
        raise RuntimeError(f"Faltan variables: {faltan}. Indiquelas con --nodo NOMBRE=NodeId")
    return encontrados


async def escribir_double(nodo, valor):
    await nodo.write_value(ua.DataValue(ua.Variant(float(valor), ua.VariantType.Double)))


async def escribir_bool(nodo, valor):
    await nodo.write_value(ua.DataValue(ua.Variant(bool(valor), ua.VariantType.Boolean)))


def sin_ruta(url: str) -> str:
    return re.sub(r"^opc\.tcp://", "", url)

"""Prototipo de la sombra digital de SynchroCity como servidor OPC UA (DATOS SIMULADOS).

Publica, por interseccion, el flujo vehicular (veh/min) de tres fuentes y el flujo fusionado.
Todas las variables son de SOLO LECTURA para los clientes: la sombra es unidireccional
(fisico -> virtual); nadie desde afuera puede escribirle ordenes. Es la diferencia con la Practica 3
(gemelo bidireccional, donde el cliente escribe CtrlSValve).

Las "fuentes" son numeros inventados (ver fusion.SIGMA): una verdad con forma de onda mas ruido.
NO son aforos de Cuenca. Sirven para probar la arquitectura, no para sacar conclusiones de trafico.

    python sombra_servidor.py                                   # 3 intersecciones, puerto 14850
    python sombra_servidor.py --falla-camara 60 120             # camara de la interseccion 1 cae entre t=60 y 120 s
    python sombra_servidor.py --falla-externo 150 200
    python sombra_servidor.py --certs <dir>                      # solo Basic256Sha256+SignAndEncrypt, clientes confiables

Requiere: pip install asyncua
"""
import argparse
import asyncio
import datetime
import math
import random
import time
from pathlib import Path

from asyncua import Server, ua
from asyncua.crypto.truststore import TrustStore
from asyncua.crypto.validator import CertificateValidator, CertificateValidatorOptions

from fusion import SIGMA, calidad, fusionar

INTERSECCIONES = [  # nombre, flujo base, amplitud, desfase (valores inventados)
    ("Interseccion_01", 40.0, 15.0, 0.0),
    ("Interseccion_02", 30.0, 10.0, 1.5),
    ("Interseccion_03", 25.0, 8.0, 3.0),
]
PERIODO_ONDA = 120.0   # s: la "hora pico" se repite cada 2 minutos para que la demo sea corta


def verdad(t, base, amp, fase):
    return base + amp * math.sin(2 * math.pi * t / PERIODO_ONDA + fase)


def en_ventana(t, ventana):
    return ventana is not None and ventana[0] <= t < ventana[1]


async def main(args):
    srv = Server()
    await srv.init()
    srv.set_endpoint(f"opc.tcp://0.0.0.0:{args.puerto}/synchrocity/")
    srv.set_server_name("SynchroCity - sombra digital (prototipo con datos simulados)")
    if args.certs:   # seguridad opcional: solo Basic256Sha256 + SignAndEncrypt, solo clientes con certificado confiado
        d = Path(args.certs)
        srv.set_application_uri("urn:synchrocity:sombra:servidor")   # debe coincidir con la URI del certificado
        srv.set_security_policy([ua.SecurityPolicyType.Basic256Sha256_SignAndEncrypt])
        await srv.load_certificate(d / "servidor.der")
        await srv.load_private_key(d / "servidor.pem")
        confiados = TrustStore([d / "confiados"], [])
        await confiados.load()   # sin esto la lista queda vacia y se rechaza a todos
        srv.set_certificate_validator(CertificateValidator(
            CertificateValidatorOptions.TIME_RANGE | CertificateValidatorOptions.URI | CertificateValidatorOptions.PEER_CLIENT
            | CertificateValidatorOptions.TRUSTED, confiados))
    idx = await srv.register_namespace("http://synchrocity.ucuenca.edu.ec/sombra")
    raiz = await srv.nodes.objects.add_object(idx, "SynchroCity")

    nodos = {}
    for nombre, *_ in INTERSECCIONES:
        obj = await raiz.add_object(idx, nombre)
        n = {}
        spec = [("ConteoVision_vehmin", 0.0), ("FlujoExterno_vehmin", 0.0), ("FlujoHistorico_vehmin", 0.0),
                ("FlujoFusionado_vehmin", 0.0), ("Incertidumbre_vehmin", 0.0),
                ("PesoVision", 0.0), ("PesoExterno", 0.0), ("PesoHistorico", 0.0)]
        for var, ini in spec:
            n[var] = await obj.add_variable(ua.NodeId(f"SynchroCity.{nombre}.{var}", idx),
                                            ua.QualifiedName(var, idx), ini, ua.VariantType.Double)
        n["FuentesActivas"] = await obj.add_variable(ua.NodeId(f"SynchroCity.{nombre}.FuentesActivas", idx),
                                                     ua.QualifiedName("FuentesActivas", idx), 0, ua.VariantType.Int32)
        n["Calidad"] = await obj.add_variable(ua.NodeId(f"SynchroCity.{nombre}.Calidad", idx),
                                              ua.QualifiedName("Calidad", idx), "SIN_DATOS", ua.VariantType.String)
        nodos[nombre] = n   # (no se llama set_writable(): los clientes solo pueden leer)

    ventanas = {"vision": tuple(args.falla_camara) if args.falla_camara else None,
                "externo": tuple(args.falla_externo) if args.falla_externo else None}
    rng = random.Random(args.semilla)
    t0 = time.monotonic()

    async with srv:
        print(f"Sombra digital simulada en opc.tcp://localhost:{args.puerto}/synchrocity/  (solo lectura)")
        print("Fallas programadas (solo Interseccion_01):", ventanas)
        while True:
            t = time.monotonic() - t0
            for k, (nombre, base, amp, fase) in enumerate(INTERSECCIONES):
                q_real = verdad(t, base, amp, fase)
                medidas = {
                    "vision": q_real + rng.gauss(0, SIGMA["vision"]),
                    "externo": q_real + rng.gauss(0, SIGMA["externo"]),
                    "historico": base + rng.gauss(0, SIGMA["historico"]),   # el historico no sigue el pico exacto
                }
                if k == 0:                                                   # fallas simuladas
                    if en_ventana(t, ventanas["vision"]):
                        medidas["vision"] = None
                    if en_ventana(t, ventanas["externo"]):
                        medidas["externo"] = None
                q, sigma, pesos, n_fuentes = fusionar(medidas)
                n = nodos[nombre]

                async def poner(var, valor, tipo=ua.VariantType.Double, estado=None):
                    dv = ua.DataValue(ua.Variant(valor, tipo))
                    dv.SourceTimestamp = datetime.datetime.now(datetime.timezone.utc)
                    if estado is not None:
                        dv.StatusCode = ua.StatusCode(estado)
                    await n[var].write_value(dv)

                # Calidad OPC UA: Good con las 3 fuentes, Uncertain si hay degradacion, Bad sin datos.
                estado = (ua.StatusCodes.Good if n_fuentes == 3 else
                          ua.StatusCodes.UncertainSubNormal if n_fuentes > 0 else ua.StatusCodes.BadNoData)
                for var, clave in (("ConteoVision_vehmin", "vision"), ("FlujoExterno_vehmin", "externo"),
                                   ("FlujoHistorico_vehmin", "historico")):
                    v = medidas[clave]
                    await poner(var, float(v) if v is not None else 0.0,
                                estado=None if v is not None else ua.StatusCodes.BadNoData)
                await poner("FlujoFusionado_vehmin", float(q) if q is not None else 0.0, estado=estado)
                await poner("Incertidumbre_vehmin", float(sigma) if sigma is not None else 0.0)
                for var, clave in (("PesoVision", "vision"), ("PesoExterno", "externo"), ("PesoHistorico", "historico")):
                    await poner(var, float(pesos.get(clave, 0.0)))
                await poner("FuentesActivas", n_fuentes, ua.VariantType.Int32)
                await poner("Calidad", calidad(n_fuentes), ua.VariantType.String)
            await asyncio.sleep(args.dt)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--puerto", type=int, default=14850)
    p.add_argument("--dt", type=float, default=1.0, help="periodo de actualizacion (s)")
    p.add_argument("--semilla", type=int, default=7)
    p.add_argument("--falla-camara", type=float, nargs=2, metavar=("DESDE", "HASTA"))
    p.add_argument("--certs", metavar="DIR", help="activa seguridad: DIR con servidor.der/.pem y confiados/")
    p.add_argument("--falla-externo", type=float, nargs=2, metavar=("DESDE", "HASTA"))
    try:
        asyncio.run(main(p.parse_args()))
    except KeyboardInterrupt:
        print("\nServidor detenido.")

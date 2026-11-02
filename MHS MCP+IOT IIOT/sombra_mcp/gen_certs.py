"""Genera certificados DE PRUEBA para probar la seguridad OPC UA (Basic256Sha256 + SignAndEncrypt).
Crea en certs/: servidor, cliente_mcp (confiable) e intruso (no confiable), cada uno con .pem (clave) y .der (cert);
y certs/confiados/ con solo el certificado del cliente_mcp. Las claves NO se versionan (ver .gitignore).

    python gen_certs.py
"""
import asyncio
from pathlib import Path
import shutil

from asyncua.crypto.cert_gen import setup_self_signed_certificate
from cryptography.x509.oid import ExtendedKeyUsageOID as EKU

RAIZ = Path(__file__).with_name("certs")
APPS = {  # nombre: (app_uri, usos)
    "servidor": ("urn:synchrocity:sombra:servidor", [EKU.SERVER_AUTH, EKU.CLIENT_AUTH]),
    "cliente_mcp": ("urn:synchrocity:sombra:mcp", [EKU.CLIENT_AUTH]),
    "intruso": ("urn:synchrocity:intruso", [EKU.CLIENT_AUTH]),
}


async def main():
    RAIZ.mkdir(exist_ok=True)
    for nombre, (uri, usos) in APPS.items():
        await setup_self_signed_certificate(RAIZ / f"{nombre}.pem", RAIZ / f"{nombre}.der", uri,
                                            "localhost", usos, {"organizationName": "SynchroCity-PRUEBA"})
    conf = RAIZ / "confiados"
    conf.mkdir(exist_ok=True)
    for f in conf.glob("*"):
        f.unlink()
    shutil.copy(RAIZ / "cliente_mcp.der", conf / "cliente_mcp.der")
    print("Certificados de prueba en", RAIZ)


asyncio.run(main())

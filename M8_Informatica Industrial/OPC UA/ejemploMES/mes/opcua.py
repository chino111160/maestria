from dataclasses import dataclass

from asyncua import Client, ua
from asyncua.crypto.security_policies import SecurityPolicyBasic256Sha256

from .config import Settings
from .models import State


@dataclass(frozen=True)
class Outcome:
    state: State
    detail: str


async def configured_client(settings: Settings) -> Client:
    client = Client(settings.opcua_endpoint, timeout=settings.opcua_timeout)
    client.application_uri = settings.opcua_application_uri
    if settings.opcua_security:
        await client.set_security(
            SecurityPolicyBasic256Sha256,
            certificate=str(settings.opcua_client_certificate),
            private_key=str(settings.opcua_client_private_key),
            server_certificate=str(settings.opcua_server_certificate),
            mode=ua.MessageSecurityMode.SignAndEncrypt,
        )
    if settings.opcua_username:
        client.set_user(settings.opcua_username)
        if settings.opcua_password:
            client.set_password(settings.opcua_password.get_secret_value())
    return client


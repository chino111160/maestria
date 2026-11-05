from pathlib import Path
from urllib.parse import urlparse

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from .multitank_contract import MULTITANK_NODE_IDS


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_path: Path = Path("data/mes.sqlite3")
    redis_url: str = "redis://localhost:6379/0"
    api_key: SecretStr = SecretStr("demo-change-me")
    cell_name: str = "multitanque"
    dispatch_interval: float = Field(default=2, ge=0.5, le=60)
    opcua_endpoint: str = "opc.tcp://LABCONTROL-GGG:53530/OPCUA/SimulationServer"
    multitank_node_ids: dict[str, str] = Field(default_factory=lambda: dict(MULTITANK_NODE_IDS))
    multitank_readback_tolerance: float = Field(default=0.00001, gt=0, le=0.001)
    opcua_timeout: float = Field(default=5, gt=0, le=60)
    job_timeout: float = Field(default=120, ge=1, le=86400)
    poll_interval: float = Field(default=0.25, ge=0.02, le=10)
    opcua_username: str | None = None
    opcua_password: SecretStr | None = None
    opcua_security: bool = False
    opcua_client_certificate: Path | None = None
    opcua_client_private_key: Path | None = None
    opcua_server_certificate: Path | None = None
    opcua_application_uri: str = "urn:mes:client"

    @model_validator(mode="after")
    def validate_config(self):
        endpoint = urlparse(self.opcua_endpoint)
        if endpoint.scheme != "opc.tcp" or not endpoint.hostname:
            raise ValueError("OPCUA_ENDPOINT debe ser una URL opc.tcp válida")
        if endpoint.username or endpoint.password:
            raise ValueError("Use OPCUA_USERNAME/PASSWORD, no credenciales en la URL")
        if len(self.api_key.get_secret_value()) < 12:
            raise ValueError("API_KEY debe tener al menos 12 caracteres")
        if self.opcua_security and not all((
            self.opcua_client_certificate, self.opcua_client_private_key,
            self.opcua_server_certificate,
        )):
            raise ValueError("La seguridad OPC UA requiere certificado, clave y certificado del servidor")
        if self.opcua_username and not self.opcua_security:
            raise ValueError("Las credenciales OPC UA requieren OPCUA_SECURITY=true")
        if self.opcua_password and not self.opcua_username:
            raise ValueError("OPCUA_PASSWORD requiere OPCUA_USERNAME")
        if set(self.multitank_node_ids) != set(MULTITANK_NODE_IDS):
            raise ValueError("MULTITANK_NODE_IDS debe contener los ocho campos del multitanque")
        if len(set(self.multitank_node_ids.values())) != len(MULTITANK_NODE_IDS):
            raise ValueError("Los NodeIds del multitanque deben ser distintos")
        return self


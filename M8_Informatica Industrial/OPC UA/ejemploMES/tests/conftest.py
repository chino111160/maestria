import pytest
from fastapi.testclient import TestClient

from mes.api import create_app
from mes.config import Settings
from mes.db import Store


@pytest.fixture
def settings(tmp_path):
    return Settings(_env_file=None, database_path=tmp_path / "mes.sqlite3",
                    api_key="test-key-at-least-12", poll_interval=0.03,
                    redis_url="redis://127.0.0.1:1/0", opcua_timeout=1)


@pytest.fixture
def store(settings):
    store = Store(settings.database_path)
    store.initialize()
    return store


@pytest.fixture
def client(settings):
    with TestClient(create_app(settings)) as client:
        client.headers["X-API-Key"] = settings.api_key.get_secret_value()
        yield client


@pytest.fixture
def job_payload():
    return {"recipe": "niveles-t1", "quantity": 1, "program": {"steps": [{
        "name": "Aplicar mandos", "commands": {"CtrlBomba": 0.5, "CtrlBValve": 0.0,
            "CtrlPValve": 0.0, "CtrlSValve": 0.0},
        "until": {"variable": "NivelTanque1", "operator": "gte", "value": 20.0},
        "timeout_seconds": 10}]}}


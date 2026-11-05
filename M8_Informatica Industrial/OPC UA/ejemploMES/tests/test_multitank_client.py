from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from asyncua import ua

from mes import multitank
from mes.models import State
from mes.multitank_contract import ACTUATORS, MULTITANK_NODE_IDS


def readings(**updates):
    return {"CtrlBomba": 0.0, "CtrlBValve": 1.0, "CtrlPValve": 0.0,
            "CtrlSValve": 1.0, "NivelTanque1": 0.0, "NivelTanque2": 0.0,
            "Remote": True, "State": "IDLE", **updates}


def commands(value=0.5):
    return {name: value for name in ACTUATORS}


def job(final=None, timeout=0.1):
    return {"id": str(uuid4()), "program": {
        "steps": [{"name": "Aplicar mandos", "commands": commands(),
                   "until": {"variable": "NivelTanque1", "operator": "gte", "value": 20.0,
                             "stable_seconds": 0}, "timeout_seconds": timeout}],
        "final_commands": final}}


@pytest.fixture
def client_connection(monkeypatch):
    client = MagicMock()
    client.__aenter__ = AsyncMock(return_value=client)
    client.__aexit__ = AsyncMock(return_value=False)
    nodes = {name: SimpleNamespace(write_value=AsyncMock()) for name in MULTITANK_NODE_IDS}
    monkeypatch.setattr(multitank, "configured_client", AsyncMock(return_value=client))
    monkeypatch.setattr(multitank, "multitank_nodes", AsyncMock(return_value=nodes))
    monkeypatch.setattr(multitank, "command_types", AsyncMock(
        return_value={name: ua.VariantType.Double for name in ACTUATORS}))
    return client, nodes


async def test_exactly_requested_commands_without_implicit_stop(settings, monkeypatch, client_connection):
    _, nodes = client_connection
    before = readings()
    after = readings(**commands(), NivelTanque1=20.0, State="BUSY")
    monkeypatch.setattr(multitank, "live_values", AsyncMock(side_effect=[before] * 5 + [after, after]))
    result = await multitank.execute_multitank_job(job(), settings)
    assert result.state == State.SUCCEEDED
    for name in ACTUATORS:
        nodes[name].write_value.assert_awaited_once()
        assert nodes[name].write_value.await_args.args[0].Value == 0.5
    for name in ("Remote", "State", "NivelTanque1", "NivelTanque2"):
        nodes[name].write_value.assert_not_awaited()


async def test_final_commands_only_when_requested(settings, monkeypatch, client_connection):
    _, nodes = client_connection
    before = readings()
    active = readings(**commands(), NivelTanque1=20.0, State="BUSY")
    final = commands(0)
    final["CtrlSValve"] = 1.0
    done = readings(**final, NivelTanque1=20.0)
    values = [before] * 5 + [active, active] + [active] * 4 + [done]
    monkeypatch.setattr(multitank, "live_values", AsyncMock(side_effect=values))
    assert (await multitank.execute_multitank_job(job(final), settings)).state == State.SUCCEEDED
    for name in ACTUATORS:
        assert [call.args[0].Value for call in nodes[name].write_value.await_args_list] == [0.5, final[name]]


@pytest.mark.parametrize("changes", [{"Remote": False}, {"State": "FAIL"}, {"State": "MAINTENANCE"},
                                     {"State": None}, {"NivelTanque1": 101.0}])
async def test_preflight_blocks_commands(settings, monkeypatch, client_connection, changes):
    _, nodes = client_connection
    async def checked_read(*args):
        values = readings(**changes)
        for name, value in values.items():
            if not multitank.valid_channel(name, value):
                raise multitank.ControlAbort(f"Valor inválido: {name}")
        return values
    monkeypatch.setattr(multitank, "live_values", checked_read)
    assert (await multitank.execute_multitank_job(job(), settings)).state == State.UNCERTAIN
    for node in nodes.values():
        node.write_value.assert_not_awaited()


async def test_level_timeout_never_invents_cleanup_commands(settings, monkeypatch, client_connection):
    _, nodes = client_connection
    before = readings()
    active = readings(**commands())
    responses = [before] * 5
    async def read(*args):
        return responses.pop(0) if responses else active
    monkeypatch.setattr(multitank, "live_values", read)
    result = await multitank.execute_multitank_job(job(timeout=0.04), settings)
    assert result.state == State.UNCERTAIN and "Timeout" in result.detail
    for name in ACTUATORS:
        nodes[name].write_value.assert_awaited_once()
        assert nodes[name].write_value.await_args.args[0].Value == 0.5


async def test_lost_write_response_is_not_retried(settings, monkeypatch, client_connection):
    _, nodes = client_connection
    monkeypatch.setattr(multitank, "live_values", AsyncMock(return_value=readings()))
    nodes["CtrlBomba"].write_value.side_effect = ConnectionError("lost response")
    assert (await multitank.execute_multitank_job(job(), settings)).state == State.UNCERTAIN
    nodes["CtrlBomba"].write_value.assert_awaited_once()
    for name in ACTUATORS[1:]:
        nodes[name].write_value.assert_not_awaited()


async def test_snapshot_preserves_null_and_reports_double_state(settings, monkeypatch):
    client = MagicMock()
    client.__aenter__ = AsyncMock(return_value=client)
    client.__aexit__ = AsyncMock(return_value=False)
    nodes = {}
    data = []
    values = readings(State=None)
    for name in MULTITANK_NODE_IDS:
        kind = ua.VariantType.Boolean if name == "Remote" else ua.VariantType.Double
        nodes[name] = SimpleNamespace(read_data_type_as_variant_type=AsyncMock(return_value=kind),
                                      get_user_access_level=AsyncMock(return_value={ua.AccessLevel.CurrentRead}))
        data.append(ua.DataValue(ua.Variant(values[name], ua.VariantType.Null if values[name] is None else kind)))
    client.read_attributes = AsyncMock(return_value=data)
    monkeypatch.setattr(multitank, "configured_client", AsyncMock(return_value=client))
    monkeypatch.setattr(multitank, "multitank_nodes", AsyncMock(return_value=nodes))
    snapshot = await multitank.read_snapshot(settings)
    assert snapshot.variables["Remote"].valid is True
    state = snapshot.variables["State"]
    assert state.value is None and state.valid is False and state.data_type == "Double"


async def test_mismatched_node_name_is_rejected_before_commands(settings):
    client = MagicMock()
    node = SimpleNamespace(read_browse_name=AsyncMock(return_value=ua.QualifiedName("WrongName", 3)))
    client.get_node.return_value = node
    with pytest.raises(ValueError, match="no corresponde"):
        await multitank.multitank_nodes(client, settings)


def test_program_idempotency_and_node_catalog(client):
    payload = {"recipe": "niveles-t1", "steps": job()["program"]["steps"]}
    first = client.post("/multitank/jobs", json=payload, headers={"Idempotency-Key": "job-1"})
    assert first.status_code == 201
    assert client.post("/multitank/jobs", json=payload,
                       headers={"Idempotency-Key": "job-1"}).json()["id"] == first.json()["id"]
    payload["steps"][0]["until"]["value"] = 30.0
    assert client.post("/multitank/jobs", json=payload,
                       headers={"Idempotency-Key": "job-1"}).status_code == 409
    catalog = client.get("/multitank/variables").json()["variables"]
    assert {name: item["node_id"] for name, item in catalog.items()} == MULTITANK_NODE_IDS


@pytest.mark.parametrize("name,value", [("CtrlBomba", True), ("CtrlPValve", -0.1), ("CtrlSValve", 1.1)])
def test_invalid_commands_are_rejected(client, name, value):
    payload = {"steps": job()["program"]["steps"]}
    payload["steps"][0]["commands"][name] = value
    assert client.post("/multitank/jobs", json=payload).status_code == 422

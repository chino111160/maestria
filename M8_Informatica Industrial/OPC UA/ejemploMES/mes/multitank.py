"""OPC UA adapter for the eight MultiTanque channels."""
import math
import asyncio
import time
from datetime import datetime, timezone

from asyncua import Client, ua
from pydantic import BaseModel, ConfigDict

from .config import Settings
from .multitank_contract import ACTUATORS, LEVELS
from .opcua import configured_client
from .opcua import Outcome
from .models import State
from .multitank_models import TankProgram


class VariableReading(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)
    node_id: str
    data_type: str
    value: bool | int | float | str | None
    value_type: str
    quality: str
    valid: bool
    writable: bool
    source_timestamp: datetime | None
    server_timestamp: datetime | None


class TankSnapshot(BaseModel):
    sampled_at: datetime
    variables: dict[str, VariableReading]


def node_catalog(settings: Settings):
    return {
        name: {"node_id": node_id, "path": f"MultiTanque/{name}",
               "role": ("actuator" if name in ACTUATORS else "level" if name in LEVELS
                        else "mode" if name == "Remote" else "status")}
        for name, node_id in settings.multitank_node_ids.items()
    }


async def multitank_nodes(client: Client, settings: Settings):
    nodes = {name: client.get_node(node_id) for name, node_id in settings.multitank_node_ids.items()}
    for name, node in nodes.items():
        if (await node.read_browse_name()).Name != name:
            raise ValueError(f"El NodeId configurado no corresponde a {name}")
    return nodes


def scalar_value(value):
    if value is None or type(value) not in (bool, int, float, str):
        return None
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def valid_channel(name, value):
    if name in ACTUATORS or name in LEVELS:
        return (type(value) in (int, float) and math.isfinite(value)
                and 0 <= value <= (1 if name in ACTUATORS else 100))
    if name == "Remote":
        return type(value) is bool
    return type(value) is str and value.strip().upper() in {"IDLE", "BUSY", "FAIL", "MAINTENANCE"}


async def read_snapshot(settings: Settings) -> TankSnapshot:
    client = await configured_client(settings)
    async with client:
        nodes = await multitank_nodes(client, settings)
        # A diagnostic snapshot preserves null/bad values instead of inventing zero.
        values = await client.read_attributes(list(nodes.values()), ua.AttributeIds.Value)
        readings = {}
        for (name, node), data in zip(nodes.items(), values, strict=True):
            kind = await node.read_data_type_as_variant_type()
            value = scalar_value(data.Value.Value if data.Value else None)
            readings[name] = VariableReading(
                node_id=settings.multitank_node_ids[name], data_type=kind.name,
                value=value, value_type=data.Value.VariantType.name if data.Value else "Null",
                quality=data.StatusCode.name,
                valid=data.StatusCode.is_good() and valid_channel(name, value),
                writable=ua.AccessLevel.CurrentWrite in await node.get_user_access_level(),
                source_timestamp=data.SourceTimestamp, server_timestamp=data.ServerTimestamp,
            )
        return TankSnapshot(sampled_at=datetime.now(timezone.utc), variables=readings)


class ControlAbort(Exception):
    """A local, observed control condition requires operator review."""


async def live_values(client, nodes):
    data = await client.read_attributes(list(nodes.values()), ua.AttributeIds.Value)
    values = {}
    for name, item in zip(nodes, data, strict=True):
        if not item.StatusCode.is_good():
            raise ControlAbort(f"Calidad OPC UA inválida: {name}")
        value = scalar_value(item.Value.Value if item.Value else None)
        if not valid_channel(name, value):
            raise ControlAbort(f"Valor sin inicializar, fuera de rango o inválido: {name}")
        values[name] = value
    return values


def check_mode(values, *, idle=False):
    if values["Remote"] is not True:
        raise ControlAbort("Remote no está habilitado; el MES no lo cambia automáticamente")
    state = values["State"].strip().upper()
    allowed = {"IDLE"} if idle else {"IDLE", "BUSY"}
    if state not in allowed:
        raise ControlAbort(f"State={state}; ejecución bloqueada")


def controls_match(values, commands, tolerance):
    return all(math.isclose(values[name], commands[name], rel_tol=0, abs_tol=tolerance)
               for name in ACTUATORS)


async def command_types(nodes, settings):
    result = {}
    for name, node in nodes.items():
        kind = await node.read_data_type_as_variant_type()
        if name in ACTUATORS:
            if ua.AccessLevel.CurrentWrite not in await node.get_user_access_level():
                raise ControlAbort(f"Actuador sin permiso de escritura: {name}")
            if kind not in (ua.VariantType.Float, ua.VariantType.Double):
                raise ControlAbort(f"Tipo de actuador incompatible: {name} ({kind.name})")
            result[name] = kind
        elif name in LEVELS and kind not in (ua.VariantType.Float, ua.VariantType.Double):
            raise ControlAbort(f"Tipo de nivel incompatible: {name} ({kind.name})")
        elif name == "Remote" and kind != ua.VariantType.Boolean:
            raise ControlAbort("Remote debe ser Boolean")
        elif name == "State" and kind != ua.VariantType.String:
            raise ControlAbort("State debe ser String")
    return result


async def write_commands(client, nodes, kinds, commands, settings):
    for name in ACTUATORS:
        # Check ownership of remote mode before every write, including pump start.
        values = await live_values(client, nodes)
        check_mode(values)
        await nodes[name].write_value(ua.Variant(commands[name], kinds[name]))
    values = await live_values(client, nodes)
    check_mode(values)
    if not controls_match(values, commands, settings.multitank_readback_tolerance):
        raise ControlAbort("Los mandos leídos no coinciden con los solicitados")


async def execute_multitank_job(job: dict, settings: Settings, progress=None) -> Outcome:
    if job.get("program") is None:
        return Outcome(State.FAILED, "Falta programa multitanque; crear mediante POST /multitank/jobs")
    try:
        program = TankProgram.model_validate(job["program"])
    except ValueError:
        return Outcome(State.FAILED, "Programa multitanque inválido")
    if sum(step.timeout_seconds for step in program.steps) > settings.job_timeout:
        return Outcome(State.FAILED, "Los tiempos del programa superan JOB_TIMEOUT")

    attempted = False
    try:
        client = await configured_client(settings)
        async with client:
            nodes = await multitank_nodes(client, settings)
            kinds = await command_types(nodes, settings)
            try:
                async with asyncio.timeout(settings.job_timeout):
                    values = await live_values(client, nodes)
                    check_mode(values, idle=True)
                    for index, step in enumerate(program.steps, 1):
                        if progress:
                            await asyncio.to_thread(progress, job["id"], f"Paso {index}: {step.name}")
                        commands = step.commands.model_dump()
                        attempted = True  # Lost write responses must never release the cell.
                        deadline = time.monotonic() + step.timeout_seconds
                        await write_commands(client, nodes, kinds, commands, settings)
                        stable_since = None
                        while True:
                            if time.monotonic() >= deadline:
                                raise ControlAbort(f"Timeout del paso {index}: {step.name}")
                            values = await live_values(client, nodes)
                            check_mode(values)
                            if not controls_match(values, commands, settings.multitank_readback_tolerance):
                                raise ControlAbort("Un mando cambió durante el paso")
                            actual = values[step.until.variable]
                            reached = actual >= step.until.value if step.until.operator == "gte" else actual <= step.until.value
                            now = time.monotonic()
                            if now >= deadline:
                                raise ControlAbort(f"Timeout del paso {index}: {step.name}")
                            if reached:
                                stable_since = now if stable_since is None else stable_since
                                if now - stable_since >= step.until.stable_seconds:
                                    break
                            else:
                                stable_since = None
                            await asyncio.sleep(settings.poll_interval)
                    if program.final_commands is not None:
                        if progress:
                            await asyncio.to_thread(progress, job["id"], "Enviando comandos finales del trabajo")
                        await write_commands(client, nodes, kinds, program.final_commands.model_dump(), settings)
                    return Outcome(State.SUCCEEDED, "Comandos solicitados y condiciones de nivel verificados")
            except (ControlAbort, TimeoutError) as exc:
                reason = str(exc) if isinstance(exc, ControlAbort) else "Timeout de ejecución"
                return Outcome(State.UNCERTAIN, reason)
    except ControlAbort as exc:
        return Outcome(State.UNCERTAIN, str(exc))
    except Exception as exc:
        return Outcome(State.UNCERTAIN if attempted else State.FAILED,
                       f"OPC UA multitanque: {type(exc).__name__}; " +
                       ("resultado físico desconocido; revisar mandos" if attempted else "sin mandos enviados"))


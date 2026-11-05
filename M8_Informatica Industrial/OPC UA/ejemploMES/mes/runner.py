import asyncio
import logging
from functools import partial

from .config import Settings
from .db import Store
from .models import State
from .multitank import execute_multitank_job

logger = logging.getLogger(__name__)


def run_next(settings: Settings, executor=None):
    store = Store(settings.database_path)
    store.initialize()
    job = store.claim_next()
    if job is None:
        return None
    logger.info("job=%s state=RUNNING", job["id"])
    if executor is None:
        executor = partial(execute_multitank_job, progress=store.progress)
    try:
        outcome = asyncio.run(executor(job, settings))
    except Exception as exc:
        # Unexpected application failure also leaves the cell blocked.
        store.finish(job["id"], State.UNCERTAIN, f"Fallo de ejecución: {type(exc).__name__}")
        logger.error("job=%s state=UNCERTAIN error=%s", job["id"], type(exc).__name__)
        return job["id"]
    # If persistence fails, RUNNING and cell ownership remain durable. No retry
    # of a physical command is ever triggered by this function.
    store.finish(job["id"], outcome.state, outcome.detail)
    logger.info("job=%s state=%s", job["id"], outcome.state)
    return job["id"]


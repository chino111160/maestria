from concurrent.futures import ThreadPoolExecutor

import pytest

from mes.db import Conflict, Store
from mes.models import JobCreate, Resolution, State
from mes.opcua import Outcome
from mes.runner import run_next


def create(store, recipe="A"):
    return store.create(JobCreate(recipe=recipe, quantity=1), None)[0]


def test_atomic_claim_fifo_and_duplicate_ticks(store):
    first, second = create(store), create(store)
    with ThreadPoolExecutor(max_workers=8) as pool:
        claims = list(pool.map(lambda _: store.claim_next(), range(8)))
    assert [job["id"] for job in claims if job] == [first["id"]]
    assert store.get(second["id"])["state"] == State.QUEUED
    store.finish(first["id"], State.SUCCEEDED)
    assert store.claim_next()["id"] == second["id"]
    with pytest.raises(Conflict):
        store.finish(first["id"], State.SUCCEEDED)


def test_running_owner_survives_process_restart(store):
    first, second = create(store), create(store)
    assert store.claim_next()["id"] == first["id"]
    restarted = Store(store.path)
    restarted.initialize()
    assert restarted.claim_next() is None
    assert restarted.get(second["id"])["state"] == State.QUEUED
    restarted.finish(first["id"], State.UNCERTAIN, "Recuperación offline")
    assert restarted.claim_next() is None
    restarted.resolve(first["id"], Resolution(outcome="FAILED", operator="test",
                      note="Celda inspeccionada y parada", cell_verified_idle=True))
    assert restarted.claim_next()["id"] == second["id"]


def test_uncertain_result_blocks_later_jobs(settings, store):
    first, second = create(store), create(store)
    calls = []

    async def timeout(job, settings):
        calls.append(job["id"])
        return Outcome(State.UNCERTAIN, "Conexión perdida tras enviar un mando")

    assert run_next(settings, timeout) == first["id"]
    assert run_next(settings, timeout) is None
    assert calls == [first["id"]]
    assert store.get(second["id"])["state"] == State.QUEUED


def test_unexpected_failure_blocks(settings, store):
    job = create(store)

    async def broken(job, settings):
        raise RuntimeError("secret-not-for-api")

    run_next(settings, broken)
    assert store.get(job["id"])["state"] == State.UNCERTAIN
    assert "secret-not-for-api" not in store.get(job["id"])["detail"]


def test_cancel_claim_race_has_single_winner(store):
    job = create(store)

    def cancel():
        try:
            return store.cancel(job["id"])
        except Conflict:
            return None

    with ThreadPoolExecutor(max_workers=2) as pool:
        claimed = pool.submit(store.claim_next)
        cancelled = pool.submit(cancel)
        outcomes = [claimed.result(), cancelled.result()]
    assert sum(x is not None for x in outcomes) == 1
    assert store.get(job["id"])["state"] in (State.RUNNING, State.CANCELLED)


def test_atomic_idempotency(store):
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda _: store.create(JobCreate(recipe="A", quantity=1), "same"), range(8)))
    assert len({job["id"] for job, _ in results}) == 1
    assert sum(created for _, created in results) == 1


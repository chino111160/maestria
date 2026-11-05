import pytest


def test_create_read_idempotency_and_events(client, job_payload):
    payload = job_payload
    first = client.post("/jobs", json=payload, headers={"Idempotency-Key": "order-1"})
    assert first.status_code == 201
    job = first.json()
    assert job["state"] == "QUEUED"
    assert first.headers["Location"] == f"/jobs/{job['id']}"
    again = client.post("/jobs", json=payload, headers={"Idempotency-Key": "order-1"})
    assert again.status_code == 200 and again.json()["id"] == job["id"]
    assert client.post("/jobs", json={**payload, "recipe": "otro-trabajo"},
                       headers={"Idempotency-Key": "order-1"}).status_code == 409
    assert client.get(f"/jobs/{job['id']}").json() == job
    assert len(client.get("/jobs").json()) == 1
    assert client.get(f"/jobs/{job['id']}/events").json()[0]["state"] == "QUEUED"
    assert client.get(f"/jobs?after={job['sequence']}").json() == []
    assert client.get("/jobs/00000000-0000-0000-0000-000000000000").status_code == 404


@pytest.mark.parametrize("body", [
    {"recipe": "", "quantity": 1}, {"recipe": "A", "quantity": 0},
    {"recipe": "A", "quantity": True}, {"recipe": "A", "quantity": "2"},
    {"recipe": "A", "quantity": 1, "node_id": "ns=2;s=anything"},
])
def test_validation(client, body):
    assert client.post("/jobs", json=body).status_code == 422


def test_auth_and_health(client):
    client.headers.pop("X-API-Key")
    assert client.get("/jobs").status_code == 401
    assert client.get("/health/live").status_code == 200


def test_broker_unavailable_still_persists(client, job_payload):
    assert client.get("/health/ready").status_code == 503
    created = client.post("/jobs", json=job_payload)
    assert created.status_code == 201
    assert client.get(f"/jobs/{created.json()['id']}").json()["state"] == "QUEUED"


def test_cancel_and_resolve_validation(client, store, job_payload):
    job = client.post("/jobs", json=job_payload).json()
    assert client.post(f"/jobs/{job['id']}/cancel").json()["state"] == "CANCELLED"
    assert client.post(f"/jobs/{job['id']}/cancel").status_code == 409
    job = client.post("/jobs", json={**job_payload, "recipe": "otro-trabajo"}).json()
    store.claim_next()
    resolution = {"outcome": "FAILED", "operator": "test", "note": "Inspección física completada", "cell_verified_idle": True}
    assert client.post(f"/jobs/{job['id']}/resolve", json=resolution).status_code == 409
    assert client.post(f"/jobs/{job['id']}/cancel").status_code == 409
    from mes.models import State
    store.finish(job["id"], State.UNCERTAIN, "Timeout")
    assert client.post(f"/jobs/{job['id']}/resolve",
                       json={**resolution, "cell_verified_idle": False}).status_code == 422
    assert client.post(f"/jobs/{job['id']}/resolve", json=resolution).json()["state"] == "FAILED"
    assert client.get("/cell").json()["state"] == "IDLE"


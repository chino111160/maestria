import secrets
import sqlite3
from contextlib import asynccontextmanager
from typing import Annotated
from uuid import UUID

from fastapi import Depends, FastAPI, Header, HTTPException, Query, Response
from fastapi.responses import JSONResponse
from fastapi.security import APIKeyHeader
from redis import Redis
from redis.exceptions import RedisError

from .config import Settings
from .db import Conflict, NotFound, Store
from .models import Event, Job, JobCreate, Resolution, State
from .multitank import TankSnapshot, node_catalog, read_snapshot
from .multitank_models import TankJobCreate, TankProgram


def create_app(settings: Settings | None = None) -> FastAPI:
    config = settings or Settings()
    store = Store(config.database_path)

    @asynccontextmanager
    async def lifespan(app):
        store.initialize()
        yield

    app = FastAPI(title="MES Multitanque", version="0.2.0", lifespan=lifespan,
                  description="API de una celda. Los trabajos se ejecutan en un worker separado.")
    key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

    def authorize(key: Annotated[str | None, Depends(key_header)]):
        if key is None or not secrets.compare_digest(key.encode(), config.api_key.get_secret_value().encode()):
            raise HTTPException(status_code=401, detail="X-API-Key inválida")

    protected = [Depends(authorize)]

    def validate_program(program: TankProgram | None, quantity=1):
        if program is None:
            raise HTTPException(422, "El multitanque requiere pasos; use POST /multitank/jobs")
        if quantity != 1:
            raise HTTPException(422, "quantity debe ser 1; los pasos se ejecutan una vez")
        if sum(step.timeout_seconds for step in program.steps) > config.job_timeout:
            raise HTTPException(422, "La suma de timeouts excede JOB_TIMEOUT")

    @app.exception_handler(NotFound)
    async def not_found(request, exc):
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(Conflict)
    async def conflict(request, exc):
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(sqlite3.OperationalError)
    async def database_error(request, exc):
        return JSONResponse(status_code=503, content={"detail": "SQLite no disponible; reintente con la misma Idempotency-Key"})

    @app.get("/health/live", tags=["health"])
    def live():
        return {"status": "ok"}

    @app.get("/health/ready", tags=["health"], dependencies=protected)
    def ready(response: Response):
        database_ok = False
        broker_ok = False
        try:
            store.cell()
            database_ok = True
        except sqlite3.Error:
            pass
        try:
            with Redis.from_url(config.redis_url, socket_connect_timeout=1, socket_timeout=1) as redis:
                broker_ok = bool(redis.ping())
        except RedisError:
            pass
        if not database_ok or not broker_ok:
            response.status_code = 503
        return {"database": database_ok, "broker": broker_ok}

    @app.post("/jobs", response_model=Job, status_code=201, tags=["jobs"], dependencies=protected)
    def create(request: JobCreate, response: Response,
               idempotency_key: Annotated[str | None, Header(min_length=1, max_length=128)] = None):
        validate_program(request.program, request.quantity)
        job, created = store.create(request, idempotency_key)
        response.status_code = 201 if created else 200
        response.headers["Location"] = f"/jobs/{job['id']}"
        # Intentionally no broker write here: Beat will pick the durable row.
        return job

    @app.get("/jobs", response_model=list[Job], tags=["jobs"], dependencies=protected)
    def list_jobs(state: State | None = None, after: Annotated[int, Query(ge=0)] = 0,
                  limit: Annotated[int, Query(ge=1, le=200)] = 50):
        return store.list(state, after, limit)

    @app.get("/jobs/{job_id}", response_model=Job, tags=["jobs"], dependencies=protected)
    def get_job(job_id: UUID):
        return store.get(str(job_id))

    @app.get("/jobs/{job_id}/events", response_model=list[Event], tags=["jobs"], dependencies=protected)
    def events(job_id: UUID, after: Annotated[int, Query(ge=0)] = 0,
               limit: Annotated[int, Query(ge=1, le=200)] = 100):
        return store.events(str(job_id), after, limit)

    @app.post("/jobs/{job_id}/cancel", response_model=Job, tags=["jobs"], dependencies=protected)
    def cancel(job_id: UUID):
        return store.cancel(str(job_id))

    @app.post("/jobs/{job_id}/resolve", response_model=Job, tags=["operations"], dependencies=protected)
    def resolve(job_id: UUID, request: Resolution):
        return store.resolve(str(job_id), request)

    @app.get("/cell", tags=["operations"], dependencies=protected)
    def cell():
        return {"name": config.cell_name, **store.cell()}

    @app.get("/multitank/variables", tags=["multitank"], dependencies=protected)
    def multitank_variables():
        return {"variables": node_catalog(config)}

    @app.post("/multitank/jobs", response_model=Job, status_code=201,
              tags=["multitank"], dependencies=protected)
    def create_multitank_job(request: TankJobCreate, response: Response,
                            idempotency_key: Annotated[str | None, Header(min_length=1, max_length=128)] = None):
        program = TankProgram(steps=request.steps, final_commands=request.final_commands)
        validate_program(program)
        job, created = store.create(JobCreate(recipe=request.recipe, quantity=1, program=program), idempotency_key)
        response.status_code = 201 if created else 200
        response.headers["Location"] = f"/jobs/{job['id']}"
        return job

    @app.get("/multitank/snapshot", response_model=TankSnapshot, tags=["multitank"], dependencies=protected)
    async def multitank_snapshot():
        try:
            return await read_snapshot(config)
        except Exception as exc:
            raise HTTPException(status_code=503,
                detail=f"No se pudo leer el multitanque: {type(exc).__name__}") from None

    return app


app = create_app()


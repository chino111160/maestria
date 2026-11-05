import sqlite3
import json
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from .models import JobCreate, Resolution, State


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


class NotFound(Exception):
    pass


class Conflict(Exception):
    pass


class Store:
    """Short transactions only: no network operations under a database lock.

    A persisted cell owner has no TTL: process loss must never allow an
    overlapping physical command. Every writer uses BEGIN IMMEDIATE.
    """

    def __init__(self, path: Path):
        self.path = path

    @contextmanager
    def connection(self, write=False):
        conn = sqlite3.connect(self.path, timeout=10, isolation_level=None)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("PRAGMA synchronous=FULL")
        try:
            if write:
                conn.execute("BEGIN IMMEDIATE")
            yield conn
            if write:
                conn.commit()
        except BaseException:
            if write:
                conn.rollback()
            raise
        finally:
            conn.close()

    def initialize(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connection() as conn:
            conn.execute("PRAGMA journal_mode=WAL")
        with self.connection(write=True) as conn:
            version = conn.execute("PRAGMA user_version").fetchone()[0]
            if version not in (0, 1, 2):
                raise RuntimeError("Versión de base de datos no compatible")
            conn.execute("""CREATE TABLE IF NOT EXISTS jobs (
                sequence INTEGER PRIMARY KEY AUTOINCREMENT,
                id TEXT NOT NULL UNIQUE,
                idempotency_key TEXT UNIQUE,
                recipe TEXT NOT NULL,
                quantity INTEGER NOT NULL CHECK(quantity > 0),
                state TEXT NOT NULL CHECK(state IN
                    ('QUEUED','RUNNING','SUCCEEDED','FAILED','UNCERTAIN','CANCELLED')),
                created_at TEXT NOT NULL,
                started_at TEXT,
                finished_at TEXT,
                detail TEXT
            )""")
            columns = {row["name"] for row in conn.execute("PRAGMA table_info(jobs)")}
            if "program" not in columns:
                conn.execute("ALTER TABLE jobs ADD COLUMN program TEXT")
            conn.execute("CREATE INDEX IF NOT EXISTS jobs_state_sequence ON jobs(state, sequence)")
            conn.execute("""CREATE TABLE IF NOT EXISTS cell (
                singleton INTEGER PRIMARY KEY CHECK(singleton = 1),
                active_job_id TEXT REFERENCES jobs(id)
            )""")
            conn.execute("INSERT OR IGNORE INTO cell(singleton) VALUES (1)")
            conn.execute("""CREATE TABLE IF NOT EXISTS events (
                sequence INTEGER PRIMARY KEY AUTOINCREMENT,
                job_id TEXT NOT NULL REFERENCES jobs(id),
                state TEXT NOT NULL,
                at TEXT NOT NULL,
                detail TEXT
            )""")
            conn.execute("CREATE INDEX IF NOT EXISTS events_job ON events(job_id, sequence)")
            conn.execute("PRAGMA user_version=2")

    @staticmethod
    def event(conn, job_id, state, detail=None):
        conn.execute("INSERT INTO events(job_id,state,at,detail) VALUES (?,?,?,?)",
                     (job_id, state, utcnow(), detail))

    @staticmethod
    def _get(conn, job_id):
        row = conn.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
        if row is None:
            raise NotFound("Trabajo no encontrado")
        # Never expose internal idempotency keys.
        result = {k: row[k] for k in row.keys() if k != "idempotency_key"}
        result["program"] = json.loads(result["program"]) if result["program"] else None
        return result

    def get(self, job_id):
        with self.connection() as conn:
            return self._get(conn, job_id)

    def create(self, request: JobCreate, key: str | None):
        program = (json.dumps(request.program.model_dump(mode="json"), sort_keys=True, separators=(",", ":"))
                   if request.program is not None else None)
        with self.connection(write=True) as conn:
            if key:
                row = conn.execute("SELECT id,recipe,quantity,program FROM jobs WHERE idempotency_key=?", (key,)).fetchone()
                if row:
                    if row["recipe"] != request.recipe or row["quantity"] != request.quantity or row["program"] != program:
                        raise Conflict("Idempotency-Key ya usada con otro contenido")
                    return self._get(conn, row["id"]), False
            job_id = str(uuid4())
            conn.execute("""INSERT INTO jobs(id,idempotency_key,recipe,quantity,state,created_at,program)
                VALUES (?,?,?,?,?,?,?)""",
                (job_id, key, request.recipe, request.quantity, State.QUEUED, utcnow(), program))
            self.event(conn, job_id, State.QUEUED)
            return self._get(conn, job_id), True

    def progress(self, job_id, detail):
        with self.connection(write=True) as conn:
            job = self._get(conn, job_id)
            if job["state"] != State.RUNNING:
                raise Conflict("El trabajo ya no está RUNNING")
            self.event(conn, job_id, State.RUNNING, detail)

    def list(self, state=None, after=0, limit=50):
        with self.connection() as conn:
            rows = conn.execute("""SELECT id FROM jobs WHERE sequence > ?
                AND (? IS NULL OR state=?) ORDER BY sequence LIMIT ?""",
                (after, state, state, limit)).fetchall()
            return [self._get(conn, row["id"]) for row in rows]

    def events(self, job_id, after=0, limit=100):
        with self.connection() as conn:
            self._get(conn, job_id)
            return [dict(row) for row in conn.execute(
                "SELECT * FROM events WHERE job_id=? AND sequence>? ORDER BY sequence LIMIT ?",
                (job_id, after, limit))]

    def cell(self):
        with self.connection() as conn:
            row = conn.execute("SELECT active_job_id FROM cell WHERE singleton=1").fetchone()
            job = self._get(conn, row[0]) if row[0] else None
            return {"active_job_id": row[0], "state": job["state"] if job else "IDLE"}

    def claim_next(self):
        with self.connection(write=True) as conn:
            if conn.execute("SELECT active_job_id FROM cell WHERE singleton=1").fetchone()[0]:
                return None
            row = conn.execute("SELECT id FROM jobs WHERE state='QUEUED' ORDER BY sequence LIMIT 1").fetchone()
            if row is None:
                return None
            job_id = row[0]
            conn.execute("UPDATE cell SET active_job_id=? WHERE singleton=1", (job_id,))
            conn.execute("UPDATE jobs SET state='RUNNING',started_at=? WHERE id=?", (utcnow(), job_id))
            self.event(conn, job_id, State.RUNNING)
            return self._get(conn, job_id)

    def finish(self, job_id, state: State, detail: str | None = None):
        if state not in (State.SUCCEEDED, State.FAILED, State.UNCERTAIN):
            raise ValueError("Transición de ejecución inválida")
        with self.connection(write=True) as conn:
            job = self._get(conn, job_id)
            owner = conn.execute("SELECT active_job_id FROM cell WHERE singleton=1").fetchone()[0]
            if job["state"] != State.RUNNING or owner != job_id:
                raise Conflict("El trabajo ya no es propietario de la celda")
            terminal_time = None if state == State.UNCERTAIN else utcnow()
            conn.execute("UPDATE jobs SET state=?,finished_at=?,detail=? WHERE id=?",
                         (state, terminal_time, detail, job_id))
            self.event(conn, job_id, state, detail)
            if state != State.UNCERTAIN:
                conn.execute("UPDATE cell SET active_job_id=NULL WHERE singleton=1")

    def cancel(self, job_id):
        with self.connection(write=True) as conn:
            job = self._get(conn, job_id)
            if job["state"] != State.QUEUED:
                raise Conflict("Solo se puede cancelar un trabajo QUEUED")
            conn.execute("UPDATE jobs SET state='CANCELLED',finished_at=? WHERE id=?", (utcnow(), job_id))
            self.event(conn, job_id, State.CANCELLED)
            return self._get(conn, job_id)

    def resolve(self, job_id, resolution: Resolution):
        with self.connection(write=True) as conn:
            job = self._get(conn, job_id)
            owner = conn.execute("SELECT active_job_id FROM cell WHERE singleton=1").fetchone()[0]
            if job["state"] != State.UNCERTAIN or owner != job_id:
                raise Conflict("Solo el trabajo UNCERTAIN que bloquea la celda admite resolución")
            detail = f"Resolución manual por {resolution.operator}: {resolution.note}"
            conn.execute("UPDATE jobs SET state=?,finished_at=?,detail=? WHERE id=?",
                         (resolution.outcome, utcnow(), detail, job_id))
            conn.execute("UPDATE cell SET active_job_id=NULL WHERE singleton=1")
            self.event(conn, job_id, resolution.outcome, detail)
            return self._get(conn, job_id)


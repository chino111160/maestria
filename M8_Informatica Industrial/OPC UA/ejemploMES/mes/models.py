from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from .multitank_models import TankProgram


class State(StrEnum):
    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    SUCCEEDED = "SUCCEEDED"
    FAILED = "FAILED"
    UNCERTAIN = "UNCERTAIN"
    CANCELLED = "CANCELLED"


class JobCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    recipe: str = Field(min_length=1, max_length=100, pattern=r"^[\w. -]+$")
    quantity: int = Field(strict=True, ge=1, le=1_000_000)
    program: TankProgram | None = None


class Job(BaseModel):
    id: str
    sequence: int
    recipe: str
    quantity: int
    state: State
    created_at: str
    started_at: str | None
    finished_at: str | None
    detail: str | None
    program: TankProgram | None = None


class Event(BaseModel):
    sequence: int
    job_id: str
    state: State
    at: str
    detail: str | None


class Resolution(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    outcome: Literal["SUCCEEDED", "FAILED"]
    operator: str = Field(min_length=1, max_length=100)
    note: str = Field(min_length=10, max_length=1000)
    cell_verified_idle: Literal[True]


"""Explicit commands in raw OPC UA units, with no inferred hydraulic recipe."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Commands(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    CtrlBomba: float = Field(strict=True, ge=0, le=1)
    CtrlBValve: float = Field(strict=True, ge=0, le=1)
    CtrlPValve: float = Field(strict=True, ge=0, le=1)
    CtrlSValve: float = Field(strict=True, ge=0, le=1)


class LevelCondition(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    variable: Literal["NivelTanque1", "NivelTanque2"]
    operator: Literal["gte", "lte"]
    value: float = Field(strict=True, ge=0, le=100)
    stable_seconds: float = Field(default=0.25, ge=0, le=60)


class TankStep(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, allow_inf_nan=False)
    name: str = Field(min_length=1, max_length=100)
    commands: Commands
    until: LevelCondition
    timeout_seconds: float = Field(default=30, gt=0, le=3600)

    @model_validator(mode="after")
    def stable_within_timeout(self):
        if self.until.stable_seconds >= self.timeout_seconds:
            raise ValueError("stable_seconds debe ser menor que timeout_seconds")
        return self


class TankProgram(BaseModel):
    model_config = ConfigDict(extra="forbid")
    steps: list[TankStep] = Field(min_length=1, max_length=30)
    final_commands: Commands | None = None


class TankJobCreate(TankProgram):
    recipe: str = Field(default="multitank", min_length=1, max_length=100, pattern=r"^[\w. -]+$")


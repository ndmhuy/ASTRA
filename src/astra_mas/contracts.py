"""Public ASTRA MAS inputs, LLM callback and per-run size policy."""

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any, Literal, TypedDict

from pydantic import BaseModel, ConfigDict, Field, StrictBytes

MIB = 1024 * 1024


class MasFile(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    filename: str = Field(min_length=1, max_length=240)
    data: StrictBytes = Field(min_length=1)


class MasInput(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    exam_type: str = Field(min_length=1, max_length=64)
    subject: str = Field(min_length=1, max_length=100)
    grade: int = Field(ge=1, le=12)
    instruction: str = ""
    matrix: MasFile | None = None
    materials: tuple[MasFile, ...] = ()


class MasLimits(BaseModel):
    """Per-run bounds. Native bounds can be tightened within the MAS intake profile."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    max_files: int = Field(default=10, ge=0, le=10)
    max_file_bytes: int = Field(default=8 * MIB, ge=1, le=8 * MIB)
    max_total_bytes: int = Field(default=16 * MIB, ge=1, le=16 * MIB)
    max_pages: int = Field(default=10, ge=0, le=10)
    max_images: int = Field(default=10, ge=0, le=10)
    max_source_chars: int = Field(default=30_000, ge=1, le=30_000)
    max_total_source_chars: int = Field(default=60_000, ge=1, le=60_000)
    max_instruction_chars: int = Field(default=20_000, ge=1, le=20_000)
    max_prompt_chars: int = Field(default=200_000, ge=1)
    max_reply_chars: int = Field(default=400_000, ge=1)
    max_plan_bytes: int = Field(default=4 * MIB, ge=1)
    max_run_seconds: float = Field(default=600, gt=0, allow_inf_nan=False)


@dataclass(frozen=True)
class MasPrompt:
    recipe: str
    system: str
    user: str
    images: tuple[bytes, ...] = ()


MasCompletion = Callable[[MasPrompt], Awaitable[str]]


class MasResult(TypedDict):
    schema_version: Literal["astra-mas-plan-v1"]
    state: Literal["ready", "blocked"]
    plan: dict[str, Any]
    gaps: list[dict[str, Any]]


class MasError(Exception):
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)

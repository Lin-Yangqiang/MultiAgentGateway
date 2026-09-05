"""Engine contract. The gateway depends only on this module; each engine implements it."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Awaitable, Callable, Literal

from agent_gateway.config import Settings
from agent_gateway.core.models import SessionInfo


# ---- normalized engine events (engine -> gateway) ----

@dataclass
class TextEvent:
    """Assistant text. `delta=True` appends; otherwise replaces the current text part."""
    text: str
    delta: bool = True


@dataclass
class ToolStartEvent:
    call_id: str
    name: str
    arguments: dict[str, Any] | str = field(default_factory=dict)
    title: str = ""


@dataclass
class ToolEndEvent:
    call_id: str
    name: str
    output: str = ""
    status: Literal["completed", "error"] = "completed"
    title: str = ""


@dataclass
class StepFinishEvent:
    """One LLM step ended. `reason` is 'tool-calls' when tools were requested, else 'stop'."""
    reason: str | None = None


@dataclass
class ErrorEvent:
    message: str
    data: dict[str, Any] | None = None


EngineEvent = TextEvent | ToolStartEvent | ToolEndEvent | StepFinishEvent | ErrorEvent
EventSink = Callable[[EngineEvent], Awaitable[None] | None]


class EngineError(Exception):
    """Upstream engine failure -> 502 BAD_GATEWAY."""


class EngineNotReady(Exception):
    """Engine still starting -> 503 SERVICE_UNAVAILABLE."""


class TurnAborted(Exception):
    """Turn was aborted by request or timeout."""


@dataclass
class TurnRequest:
    text: str
    model_id: str | None = None
    agent: str | None = None


class AgentEngine(ABC):
    id: str = "base"

    def __init__(self, settings: Settings):
        self.settings = settings

    async def start(self) -> None:
        """Spawn processes / warm up. Must return only when `is_ready()` would be True."""

    async def stop(self) -> None:
        """Release processes."""

    async def is_ready(self) -> bool:
        return True

    @abstractmethod
    async def create_session(self, session: SessionInfo) -> str:
        """Create the engine-side session bound to `session.directory`; return engine session id."""

    @abstractmethod
    async def delete_session(self, session: SessionInfo) -> None: ...

    @abstractmethod
    async def run_turn(self, session: SessionInfo, request: TurnRequest, emit: EventSink) -> None:
        """Run one full turn (LLM + tool loop). Emit normalized events; return when finished.
        Raise TurnAborted if aborted, EngineError on upstream failure."""

    @abstractmethod
    async def abort(self, session: SessionInfo) -> None: ...

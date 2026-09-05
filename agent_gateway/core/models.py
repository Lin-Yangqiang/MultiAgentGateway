from __future__ import annotations

import secrets
from datetime import datetime, timezone
from typing import Any, Literal

from pydantic import BaseModel, Field


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def new_id(prefix: str) -> str:
    return f"{prefix}_{secrets.token_hex(8)}"


class ToolCall(BaseModel):
    id: str
    name: str
    arguments: dict[str, Any] | str = Field(default_factory=dict)


class ToolState(BaseModel):
    status: Literal["running", "completed", "error"] = "running"
    title: str = ""
    input: dict[str, Any] | str | None = None
    output: str | None = None


class TextPart(BaseModel):
    type: Literal["text"] = "text"
    content: str = ""


class ToolPart(BaseModel):
    type: Literal["tool"] = "tool"
    tool: str
    callID: str
    state: ToolState = Field(default_factory=ToolState)


class StepFinishPart(BaseModel):
    type: Literal["step-finish"] = "step-finish"
    reason: str = "stop"


Part = TextPart | ToolPart | StepFinishPart


class MessageInfo(BaseModel):
    role: Literal["assistant"] = "assistant"
    finish: str | None = None
    engine: str | None = None


class Message(BaseModel):
    id: str
    role: Literal["user", "assistant", "tool"]
    content: str | None = ""
    created_at: str = Field(default_factory=now_iso)
    tool_calls: list[ToolCall] | None = None
    tool_call_id: str | None = None
    tool_name: str | None = None
    info: MessageInfo | None = None
    parts: list[Part] | None = None

    def to_api(self) -> dict[str, Any]:
        return self.model_dump(exclude_none=True)


class SessionInfo(BaseModel):
    id: str
    title: str
    directory: str
    created_at: str = Field(default_factory=now_iso)
    status: Literal["idle", "busy"] = "idle"
    engine_session_id: str | None = None

    def to_api(self, message_count: int | None = None) -> dict[str, Any]:
        data = {
            "id": self.id,
            "title": self.title,
            "directory": self.directory,
            "created_at": self.created_at,
            "status": self.status,
        }
        if message_count is not None:
            data["message_count"] = message_count
        return data


class ModelRef(BaseModel):
    providerID: str | None = None
    modelID: str | None = None

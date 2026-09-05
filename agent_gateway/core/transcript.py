"""Builds the gateway's unified message list from normalized engine events."""
from __future__ import annotations

from typing import Any

from agent_gateway.core.events import EventBus
from agent_gateway.core.models import (
    Message,
    MessageInfo,
    StepFinishPart,
    TextPart,
    ToolCall,
    ToolPart,
    ToolState,
    new_id,
)
from agent_gateway.engines.base import (
    EngineEvent,
    ErrorEvent,
    StepFinishEvent,
    TextEvent,
    ToolEndEvent,
    ToolStartEvent,
)


class Transcript:
    def __init__(self, session_id: str, engine_id: str, bus: EventBus):
        self.session_id = session_id
        self.engine_id = engine_id
        self.bus = bus
        self.messages: list[Message] = []
        self._current: Message | None = None
        self._tool_parts: dict[str, tuple[Message, ToolPart]] = {}

    # ---- public ----

    def add_user(self, text: str) -> Message:
        msg = Message(id=new_id("msg"), role="user", content=text)
        self.messages.append(msg)
        return msg

    def apply(self, event: EngineEvent) -> None:
        if isinstance(event, TextEvent):
            self._on_text(event)
        elif isinstance(event, ToolStartEvent):
            self._on_tool_start(event)
        elif isinstance(event, ToolEndEvent):
            self._on_tool_end(event)
        elif isinstance(event, StepFinishEvent):
            self._close_step(event.reason)
        elif isinstance(event, ErrorEvent):
            self._on_error(event)

    def finalize(self, finish: str = "stop") -> None:
        """Called when the turn ends. Guarantees the last message is an assistant with finish + step-finish."""
        for msg, part in self._tool_parts.values():
            if part.state.status == "running":
                part.state.status = "error"
                part.state.title = f"{part.tool} {finish}"
                self._emit_part(msg, part)
        if self._current is not None:
            self._close_step(finish)
        last = self.messages[-1] if self.messages else None
        if last is None or last.role != "assistant" or (last.info and last.info.finish != finish):
            self._ensure_current()
            self._close_step(finish)
        self._tool_parts.clear()

    def to_api(self) -> list[dict[str, Any]]:
        return [m.to_api() for m in self.messages]

    # ---- internals ----

    def _ensure_current(self) -> Message:
        if self._current is None:
            self._current = Message(
                id=new_id("msg"),
                role="assistant",
                content="",
                tool_calls=[],
                info=MessageInfo(engine=self.engine_id),
                parts=[],
            )
            self.messages.append(self._current)
        return self._current

    def _text_part(self, msg: Message) -> TextPart:
        for p in msg.parts or []:
            if isinstance(p, TextPart):
                return p
        part = TextPart()
        msg.parts.append(part)
        return part

    def _emit_part(self, msg: Message, part: Any) -> None:
        self.bus.emit(
            "message.part.updated",
            {"sessionID": self.session_id, "messageID": msg.id, "part": part.model_dump()},
        )

    def _on_text(self, ev: TextEvent) -> None:
        if not ev.text and ev.delta:
            return
        msg = self._ensure_current()
        part = self._text_part(msg)
        part.content = part.content + ev.text if ev.delta else ev.text
        msg.content = part.content
        self._emit_part(msg, part)

    def _on_tool_start(self, ev: ToolStartEvent) -> None:
        msg = self._ensure_current()
        msg.tool_calls.append(ToolCall(id=ev.call_id, name=ev.name, arguments=ev.arguments))
        part = ToolPart(
            tool=ev.name,
            callID=ev.call_id,
            state=ToolState(status="running", title=ev.title or f"{ev.name} running", input=ev.arguments),
        )
        msg.parts.append(part)
        self._tool_parts[ev.call_id] = (msg, part)
        self._emit_part(msg, part)

    def _on_tool_end(self, ev: ToolEndEvent) -> None:
        entry = self._tool_parts.get(ev.call_id)
        if entry is None:
            self._on_tool_start(ToolStartEvent(call_id=ev.call_id, name=ev.name))
            entry = self._tool_parts[ev.call_id]
        msg, part = entry
        part.state.status = ev.status
        part.state.title = ev.title or f"{ev.name} {ev.status}"
        part.state.output = ev.output
        self._emit_part(msg, part)
        self.messages.append(
            Message(
                id=new_id("msg"),
                role="tool",
                tool_call_id=ev.call_id,
                tool_name=ev.name,
                content=ev.output,
            )
        )

    def _close_step(self, reason: str | None) -> None:
        msg = self._current
        if msg is None:
            return
        finish = reason or ("tool-calls" if msg.tool_calls else "stop")
        msg.info.finish = finish
        if not msg.tool_calls:
            msg.tool_calls = None
        part = StepFinishPart(reason=finish)
        msg.parts.append(part)
        self._emit_part(msg, part)
        self._current = None

    def _on_error(self, ev: ErrorEvent) -> None:
        self.bus.emit(
            "session.error",
            {"sessionID": self.session_id, "error": {"message": ev.message, "data": ev.data or {}}},
        )

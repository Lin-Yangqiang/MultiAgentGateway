"""Scripted engine for tests and demos. No LLM involved."""
from __future__ import annotations

import asyncio

from agent_gateway.core.models import SessionInfo, new_id
from agent_gateway.engines.base import (
    AgentEngine,
    EventSink,
    StepFinishEvent,
    TextEvent,
    ToolEndEvent,
    ToolStartEvent,
    TurnAborted,
    TurnRequest,
)


class FakeEngine(AgentEngine):
    id = "fake"

    def __init__(self, settings):
        super().__init__(settings)
        self.step_delay = 0.01
        self._aborted: set[str] = set()

    async def create_session(self, session: SessionInfo) -> str:
        return new_id("fake")

    async def delete_session(self, session: SessionInfo) -> None:
        self._aborted.discard(session.id)

    async def run_turn(self, session: SessionInfo, request: TurnRequest, emit: EventSink) -> None:
        self._aborted.discard(session.id)
        text = request.text
        if text.startswith("sleep"):
            for _ in range(200):
                await asyncio.sleep(0.05)
                if session.id in self._aborted:
                    raise TurnAborted()
        if text.startswith("fail"):
            raise RuntimeError("scripted failure")

        call_id = new_id("call")
        await emit(TextEvent("Let me check the directory first."))
        await emit(ToolStartEvent(call_id=call_id, name="execute", arguments={"command": "dir"}, title="dir"))
        await emit(StepFinishEvent(reason="tool-calls"))
        await asyncio.sleep(self.step_delay)
        await emit(ToolEndEvent(call_id=call_id, name="execute", output=f"listing of {session.directory}"))
        await emit(TextEvent(f"Done. You said: {text}"))
        await emit(StepFinishEvent(reason="stop"))

    async def abort(self, session: SessionInfo) -> None:
        self._aborted.add(session.id)

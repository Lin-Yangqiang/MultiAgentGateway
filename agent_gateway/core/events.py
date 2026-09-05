from __future__ import annotations

import asyncio
import json
from typing import Any, AsyncIterator


class EventBus:
    """Fan-out of gateway events to all SSE subscribers."""

    def __init__(self) -> None:
        self._subscribers: set[asyncio.Queue[dict[str, Any]]] = set()
        self.history: list[dict[str, Any]] = []

    def emit(self, type_: str, properties: dict[str, Any] | None = None) -> dict[str, Any]:
        event = {"type": type_, "properties": properties or {}}
        self.history.append(event)
        for q in list(self._subscribers):
            q.put_nowait(event)
        return event

    async def subscribe(self) -> AsyncIterator[dict[str, Any]]:
        q: asyncio.Queue[dict[str, Any]] = asyncio.Queue()
        self._subscribers.add(q)
        try:
            while True:
                yield await q.get()
        finally:
            self._subscribers.discard(q)

    @staticmethod
    def format_sse(event: dict[str, Any]) -> str:
        return f"data: {json.dumps(event, ensure_ascii=False)}\n\n"

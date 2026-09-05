"""Engine built on the deepagents harness (LangGraph agent loop + filesystem/shell tools).

One compiled agent per session; conversation memory lives in a per-session MemorySaver
keyed by thread_id = session id. The gateway process is the runtime shell.
"""
from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass, field
from typing import Any

from agent_gateway.core.models import SessionInfo
from agent_gateway.core.prompts import office_system_prompt
from agent_gateway.engines.base import (
    AgentEngine,
    EngineError,
    EventSink,
    StepFinishEvent,
    TextEvent,
    ToolEndEvent,
    ToolStartEvent,
    TurnAborted,
    TurnRequest,
)

log = logging.getLogger("engine.deepagents")


@dataclass
class _SessionRuntime:
    checkpointer: Any
    backend: Any
    agent: Any = None
    model_id: str | None = None
    task: asyncio.Task | None = None
    seen_message_ids: set[str] = field(default_factory=set)
    aborted: bool = False


def _text_of(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        out = []
        for block in content:
            if isinstance(block, str):
                out.append(block)
            elif isinstance(block, dict) and block.get("type") == "text":
                out.append(block.get("text", ""))
        return "".join(out)
    return str(content) if content is not None else ""


def _title_of(name: str, args: dict[str, Any]) -> str:
    for key in ("command", "file_path", "path", "pattern", "description"):
        if key in args and isinstance(args[key], str):
            return f"{name}: {args[key][:120]}"
    return name


class DeepAgentsEngine(AgentEngine):
    id = "deepagents"

    def __init__(self, settings):
        super().__init__(settings)
        self._sessions: dict[str, _SessionRuntime] = {}
        self._ready = False

    async def start(self) -> None:
        # Import lazily so the gateway can start other engines without langchain installed.
        try:
            import deepagents  # noqa: F401
            import langchain_openai  # noqa: F401
        except ImportError as e:  # pragma: no cover
            raise EngineError(f"deepagents engine dependencies missing: {e}") from e
        self._ready = True

    async def stop(self) -> None:
        for rt in list(self._sessions.values()):
            if rt.task and not rt.task.done():
                rt.task.cancel()
        self._sessions.clear()
        self._ready = False

    async def is_ready(self) -> bool:
        return self._ready

    async def create_session(self, session: SessionInfo) -> str:
        from deepagents.backends import LocalShellBackend
        from langgraph.checkpoint.memory import MemorySaver

        backend = LocalShellBackend(
            root_dir=session.directory,
            virtual_mode=False,
            timeout=self.settings.shell_timeout_sec,
            inherit_env=True,
        )
        self._sessions[session.id] = _SessionRuntime(checkpointer=MemorySaver(), backend=backend)
        return session.id

    async def delete_session(self, session: SessionInfo) -> None:
        rt = self._sessions.pop(session.id, None)
        if rt and rt.task and not rt.task.done():
            rt.task.cancel()

    async def abort(self, session: SessionInfo) -> None:
        rt = self._sessions.get(session.id)
        if rt and rt.task and not rt.task.done():
            rt.aborted = True
            rt.task.cancel()

    # ---- turn execution ----

    def _build_agent(self, session: SessionInfo, rt: _SessionRuntime, model_id: str):
        from deepagents import create_deep_agent
        from langchain_openai import ChatOpenAI

        model = ChatOpenAI(
            model=model_id,
            base_url=self.settings.llm_base_url,
            api_key=self.settings.llm_api_key,
            timeout=300,
            max_retries=2,
        )
        return create_deep_agent(
            model=model,
            backend=rt.backend,
            system_prompt=office_system_prompt(session.directory),
            checkpointer=rt.checkpointer,
            name=f"gateway-{session.id}",
        )

    async def run_turn(self, session: SessionInfo, request: TurnRequest, emit: EventSink) -> None:
        from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

        rt = self._sessions.get(session.id)
        if rt is None:
            raise EngineError(f"unknown engine session {session.id}")
        model_id = request.model_id or self.settings.llm_model
        if rt.agent is None or rt.model_id != model_id:
            rt.agent = self._build_agent(session, rt, model_id)
            rt.model_id = model_id

        config = {"configurable": {"thread_id": session.id}, "recursion_limit": self.settings.recursion_limit}
        rt.task = asyncio.current_task()
        rt.aborted = False

        step_open = False
        try:
            async for update in rt.agent.astream(
                {"messages": [HumanMessage(content=request.text)]}, config=config, stream_mode="updates"
            ):
                if not isinstance(update, dict):
                    continue
                for node, node_update in update.items():
                    # middleware nodes (e.g. PatchToolCallsMiddleware) rewrite history; only the
                    # model and tools nodes produce new trajectory messages
                    if node not in ("model", "tools") or not isinstance(node_update, dict):
                        continue
                    for msg in node_update.get("messages") or []:
                        mid = getattr(msg, "id", None)
                        if mid and mid in rt.seen_message_ids:
                            continue
                        if mid:
                            rt.seen_message_ids.add(mid)
                        if isinstance(msg, AIMessage):
                            text = _text_of(msg.content)
                            if text:
                                await emit(TextEvent(text))
                            for call in msg.tool_calls or []:
                                args = call.get("args") or {}
                                await emit(
                                    ToolStartEvent(
                                        call_id=call.get("id") or "", name=call.get("name") or "tool",
                                        arguments=args, title=_title_of(call.get("name") or "tool", args),
                                    )
                                )
                            await emit(StepFinishEvent(reason="tool-calls" if msg.tool_calls else "stop"))
                            step_open = False
                        elif isinstance(msg, ToolMessage):
                            status = "error" if getattr(msg, "status", "success") == "error" else "completed"
                            await emit(
                                ToolEndEvent(
                                    call_id=msg.tool_call_id or "", name=msg.name or "tool",
                                    output=_text_of(msg.content), status=status,
                                )
                            )
                            step_open = True
        except asyncio.CancelledError:
            if rt.aborted:
                raise TurnAborted() from None
            raise
        finally:
            rt.task = None
        if step_open:
            await emit(StepFinishEvent(reason="stop"))

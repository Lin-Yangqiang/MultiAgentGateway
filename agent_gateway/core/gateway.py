"""Session management and turn orchestration. Engine-agnostic."""
from __future__ import annotations

import asyncio
import json
import logging
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from agent_gateway.config import Settings
from agent_gateway.core.events import EventBus
from agent_gateway.core.models import ModelRef, SessionInfo, new_id, now_iso
from agent_gateway.core.transcript import Transcript
from agent_gateway.engines.base import (
    AgentEngine,
    EngineError,
    EngineEvent,
    EngineNotReady,
    ErrorEvent,
    TurnAborted,
    TurnRequest,
)

log = logging.getLogger("gateway")


class SessionNotFound(Exception):
    pass


@dataclass
class SessionState:
    info: SessionInfo
    transcript: Transcript
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    current_task: asyncio.Task | None = None
    turns: list[dict[str, Any]] = field(default_factory=list)


class Gateway:
    def __init__(self, engine: AgentEngine, settings: Settings, bus: EventBus | None = None):
        self.engine = engine
        self.settings = settings
        self.bus = bus or EventBus()
        self.sessions: dict[str, SessionState] = {}
        self.ready = False
        self.start_error: str | None = None

    # ---- lifecycle ----

    async def start(self) -> None:
        try:
            await self.engine.start()
        except Exception as e:  # noqa: BLE001
            self.start_error = f"{type(e).__name__}: {e}"
            log.exception("engine '%s' failed to start; gateway stays 503", self.engine.id)
            return
        self.ready = True
        log.info("READY engine=%s", self.engine.id)

    async def stop(self) -> None:
        for state in list(self.sessions.values()):
            if state.current_task and not state.current_task.done():
                state.current_task.cancel()
        await self.engine.stop()

    def require_ready(self) -> None:
        if not self.ready:
            detail = f": {self.start_error}" if self.start_error else ""
            raise EngineNotReady(f"engine '{self.engine.id}' is not ready{detail}")

    # ---- sessions ----

    async def create_session(self, title: str | None, directory: str | None) -> SessionInfo:
        self.require_ready()
        directory_path = Path(directory) if directory else self.settings.default_directory
        directory_path = directory_path.expanduser().resolve()
        directory_path.mkdir(parents=True, exist_ok=True)
        info = SessionInfo(
            id=new_id("ses"),
            title=title or f"Session {now_iso()}",
            directory=str(directory_path),
        )
        try:
            info.engine_session_id = await self.engine.create_session(info)
        except EngineError:
            raise
        except Exception as e:  # noqa: BLE001
            raise EngineError(f"create_session failed: {e}") from e
        self.sessions[info.id] = SessionState(info=info, transcript=Transcript(info.id, self.engine.id, self.bus))
        self._emit_status(info)
        return info

    def get_session(self, session_id: str) -> SessionState:
        state = self.sessions.get(session_id)
        if state is None:
            raise SessionNotFound(session_id)
        return state

    async def delete_session(self, session_id: str) -> None:
        state = self.get_session(session_id)
        if state.current_task and not state.current_task.done():
            await self.abort(session_id)
        try:
            await self.engine.delete_session(state.info)
        except Exception as e:  # noqa: BLE001
            log.warning("engine delete_session failed for %s: %s", session_id, e)
        del self.sessions[session_id]

    def status_map(self) -> dict[str, dict[str, str]]:
        return {sid: {"type": s.info.status} for sid, s in self.sessions.items()}

    def messages(self, session_id: str) -> list[dict[str, Any]]:
        return self.get_session(session_id).transcript.to_api()

    # ---- turns ----

    def resolve_model_id(self, model: ModelRef | None) -> str:
        if model and model.modelID:
            if self.settings.honor_request_model:
                return model.modelID
            log.info("ignoring request model %s/%s (GATEWAY_HONOR_REQUEST_MODEL=0)", model.providerID, model.modelID)
        return self.settings.llm_model

    async def prompt(self, session_id: str, text: str, model: ModelRef | None, agent: str | None) -> None:
        """Blocks until the turn is complete. Serialized per session."""
        self.require_ready()
        state = self.get_session(session_id)
        async with state.lock:
            state.current_task = asyncio.current_task()
            try:
                await self._run_turn(state, text, self.resolve_model_id(model), agent)
            finally:
                state.current_task = None

    async def abort(self, session_id: str) -> bool:
        state = self.get_session(session_id)
        task = state.current_task
        if task is None or task.done():
            return False
        try:
            await self.engine.abort(state.info)
        except Exception as e:  # noqa: BLE001
            log.warning("engine abort failed, cancelling task: %s", e)
        # engines should return from run_turn on abort; cancel as a fallback
        await asyncio.sleep(0)
        if not task.done():
            task.cancel()
        return True

    async def _run_turn(self, state: SessionState, text: str, model_id: str, agent: str | None) -> None:
        info, transcript = state.info, state.transcript
        started = time.time()
        transcript.add_user(text)
        info.status = "busy"
        self._emit_status(info)
        finish = "stop"
        error: str | None = None

        async def emit(event: EngineEvent) -> None:
            transcript.apply(event)

        try:
            await asyncio.wait_for(
                self.engine.run_turn(info, TurnRequest(text=text, model_id=model_id, agent=agent), emit),
                timeout=self.settings.turn_timeout_sec,
            )
        except asyncio.TimeoutError:
            finish, error = "error", f"turn timed out after {self.settings.turn_timeout_sec}s"
            try:
                await self.engine.abort(info)
            except Exception:  # noqa: BLE001
                pass
            transcript.apply(ErrorEvent(message=error))
        except (TurnAborted, asyncio.CancelledError):
            finish, error = "aborted", "turn aborted"
        except Exception as e:  # noqa: BLE001
            finish, error = "error", f"{type(e).__name__}: {e}"
            log.exception("turn failed")
            transcript.apply(ErrorEvent(message=error))
        finally:
            transcript.finalize(finish)
            info.status = "idle"
            self._emit_status(info)
            self.bus.emit("session.idle", {"sessionID": info.id})
            state.turns.append(
                {"text": text, "model": model_id, "finish": finish, "error": error,
                 "started_at": started, "duration_sec": round(time.time() - started, 2)}
            )
            self._dump_run(state)

    # ---- helpers ----

    def _emit_status(self, info: SessionInfo) -> None:
        self.bus.emit("session.status", {"sessionID": info.id, "status": {"type": info.status}})

    def _dump_run(self, state: SessionState) -> None:
        try:
            self.settings.runs_dir.mkdir(parents=True, exist_ok=True)
            path = self.settings.runs_dir / f"{state.info.id}.json"
            payload = {
                "engine": self.engine.id,
                "session": state.info.model_dump(),
                "turns": state.turns,
                "messages": state.transcript.to_api(),
            }
            path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception as e:  # noqa: BLE001
            log.warning("failed to dump run: %s", e)

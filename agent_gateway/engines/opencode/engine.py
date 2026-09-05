"""Engine that drives a headless `opencode serve` instance over its HTTP + SSE API.

The gateway spawns opencode with a generated config (provider -> LLM_BASE_URL, permissions
auto-allowed, office instructions) unless OPENCODE_BASE_URL points at an existing server.
One opencode session per gateway session; every request carries ?directory=<session dir>.
"""
from __future__ import annotations

import asyncio
import json
import logging
import os
from pathlib import Path
from typing import Any

import httpx
from httpx_sse import aconnect_sse

from agent_gateway.core.models import SessionInfo
from agent_gateway.core.prompts import office_system_prompt
from agent_gateway.engines.base import (
    AgentEngine,
    EngineError,
    EngineNotReady,
    ErrorEvent,
    EventSink,
    StepFinishEvent,
    TextEvent,
    ToolEndEvent,
    ToolStartEvent,
    TurnAborted,
    TurnRequest,
)
from agent_gateway.runtime.process import ManagedProcess, find_git_bash, resolve_binary, wait_for_http

log = logging.getLogger("engine.opencode")
PROVIDER_ID = "gateway-llm"


class OpenCodeEngine(AgentEngine):
    id = "opencode"

    def __init__(self, settings):
        super().__init__(settings)
        self.base_url: str | None = settings.opencode_base_url
        self.proc: ManagedProcess | None = None
        self.client: httpx.AsyncClient | None = None
        self._ready = False
        self._aborting: set[str] = set()
        self.data_dir = Path(settings.data_dir) / "opencode"

    # ---- lifecycle ----

    async def start(self) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        if not self.base_url:
            port = self.settings.opencode_port
            self.base_url = f"http://127.0.0.1:{port}"
            env = self._build_env()
            args = [resolve_binary(self.settings.opencode_bin), "serve", "--port", str(port), "--hostname", "127.0.0.1",
                    "--print-logs", "--log-level", "INFO"]
            self.proc = ManagedProcess("opencode", args, env=env, cwd=str(self.data_dir))
            await self.proc.start()
        self.client = httpx.AsyncClient(base_url=self.base_url, timeout=httpx.Timeout(30, read=None))
        health = await wait_for_http(f"{self.base_url}/global/health", self.settings.engine_ready_timeout_sec, self.proc)
        log.info("opencode healthy at %s: %s", self.base_url, health)
        self._ready = True

    async def stop(self) -> None:
        self._ready = False
        if self.client:
            await self.client.aclose()
        if self.proc:
            await self.proc.stop()

    async def is_ready(self) -> bool:
        return self._ready and (self.proc is None or self.proc.running)

    def _build_env(self) -> dict[str, str]:
        instructions = self.data_dir / "GATEWAY_INSTRUCTIONS.md"
        instructions.write_text(office_system_prompt("<the session working directory>"), encoding="utf-8")
        config = {
            "$schema": "https://opencode.ai/config.json",
            "provider": {
                PROVIDER_ID: {
                    "npm": "@ai-sdk/openai-compatible",
                    "name": "Gateway LLM",
                    "options": {"baseURL": self.settings.llm_base_url, "apiKey": self.settings.llm_api_key},
                    "models": {
                        self.settings.llm_model: {
                            "name": self.settings.llm_model,
                            "tool_call": True,
                            "limit": {"context": 128000, "output": 16000},
                        }
                    },
                }
            },
            "model": f"{PROVIDER_ID}/{self.settings.llm_model}",
            "default_agent": self.settings.opencode_agent,
            "permission": {"*": "allow", "external_directory": "allow"},
            "instructions": [str(instructions).replace("\\", "/")],
            "share": "disabled",
            "autoupdate": False,
        }
        config_path = self.data_dir / "opencode.json"
        config_path.write_text(json.dumps(config, indent=2), encoding="utf-8")
        env = dict(os.environ)
        env["OPENCODE_CONFIG"] = str(config_path)
        env.setdefault("OPENCODE_DISABLE_AUTOUPDATE", "1")
        bash = find_git_bash()
        if bash:
            env["OPENCODE_GIT_BASH_PATH"] = bash
        else:
            log.warning("Git Bash not found; opencode's bash tool will not work on Windows")
        return env

    # ---- sessions ----

    def _params(self, session: SessionInfo) -> dict[str, str]:
        return {"directory": session.directory}

    async def _request(self, method: str, path: str, session: SessionInfo, **kwargs) -> httpx.Response:
        if not self.client:
            raise EngineNotReady("opencode not started")
        try:
            r = await self.client.request(method, path, params=self._params(session), **kwargs)
        except httpx.HTTPError as e:
            raise EngineError(f"opencode request failed: {e}") from e
        if r.status_code >= 400:
            raise EngineError(f"opencode {method} {path} -> {r.status_code}: {r.text[:300]}")
        return r

    async def create_session(self, session: SessionInfo) -> str:
        r = await self._request("POST", "/session", session, json={"title": session.title})
        return r.json()["id"]

    async def delete_session(self, session: SessionInfo) -> None:
        if session.engine_session_id:
            await self._request("DELETE", f"/session/{session.engine_session_id}", session)

    async def abort(self, session: SessionInfo) -> None:
        self._aborting.add(session.id)
        if session.engine_session_id:
            await self._request("POST", f"/session/{session.engine_session_id}/abort", session)

    # ---- turns ----

    async def run_turn(self, session: SessionInfo, request: TurnRequest, emit: EventSink) -> None:
        oc_sid = session.engine_session_id
        if not oc_sid:
            raise EngineError("session has no opencode session id")
        self._aborting.discard(session.id)
        turn = _TurnTracker(oc_sid, emit)
        connected = asyncio.Event()
        listener = asyncio.create_task(self._listen(session, turn, connected))
        try:
            try:
                await asyncio.wait_for(connected.wait(), 15)
            except asyncio.TimeoutError:
                raise EngineError("could not subscribe to opencode events") from None
            body = {
                "model": {"providerID": PROVIDER_ID, "modelID": request.model_id or self.settings.llm_model},
                "agent": request.agent or self.settings.opencode_agent,
                "parts": [{"type": "text", "text": request.text}],
            }
            await self._request("POST", f"/session/{oc_sid}/prompt_async", session, json=body)
            await self._wait_until_idle(session, turn, listener)
        finally:
            listener.cancel()
        if session.id in self._aborting:
            self._aborting.discard(session.id)
            raise TurnAborted()
        if turn.error:
            raise EngineError(turn.error)
        if not turn.saw_assistant:
            raise EngineError("opencode produced no assistant message (prompt rejected; see opencode logs)")

    async def _wait_until_idle(self, session: SessionInfo, turn: "_TurnTracker", listener: asyncio.Task) -> None:
        """Primary signal is session.idle on SSE; polling /session/status covers lost events and
        prompts opencode rejects without ever going busy."""
        idle_polls = 0
        while True:
            try:
                await asyncio.wait_for(turn.done.wait(), 1.5)
                return
            except asyncio.TimeoutError:
                pass
            if listener.done():
                exc = listener.exception() if not listener.cancelled() else None
                raise EngineError(f"opencode event stream closed: {exc}")
            try:
                status = (await self._request("GET", "/session/status", session)).json()
            except EngineError as e:
                log.warning("status poll failed: %s", e)
                continue
            busy = status.get(turn.oc_sid, {}).get("type") == "busy"
            if busy:
                turn.saw_busy = True
                idle_polls = 0
                continue
            idle_polls += 1
            if (turn.saw_busy and idle_polls >= 2) or idle_polls >= 4:
                log.info("session %s idle by polling (saw_busy=%s)", turn.oc_sid, turn.saw_busy)
                return

    async def _listen(self, session: SessionInfo, turn: "_TurnTracker", connected: asyncio.Event) -> None:
        assert self.client
        async with aconnect_sse(self.client, "GET", "/event", params=self._params(session), timeout=httpx.Timeout(None)) as source:
            async for sse in source.aiter_sse():
                if not sse.data:
                    continue
                event = json.loads(sse.data)
                if event.get("type") == "server.connected":
                    connected.set()
                    continue
                await turn.handle(event)


class _TurnTracker:
    """Translates opencode events for one session into normalized engine events."""

    def __init__(self, oc_sid: str, emit: EventSink):
        self.oc_sid = oc_sid
        self.emit = emit
        self.done = asyncio.Event()
        self.error: str | None = None
        self.saw_busy = False
        self.saw_assistant = False
        self._roles: dict[str, str] = {}
        self._tools_started: set[str] = set()
        self._tools_ended: set[str] = set()
        self._steps_finished: set[str] = set()

    async def handle(self, event: dict[str, Any]) -> None:
        t = event.get("type")
        props = event.get("properties") or {}
        sid = props.get("sessionID") or (props.get("info") or {}).get("sessionID") or (props.get("part") or {}).get("sessionID")
        if sid != self.oc_sid:
            return
        if t == "session.status":
            if (props.get("status") or {}).get("type") == "busy":
                self.saw_busy = True
        elif t == "session.idle":
            self.done.set()
        elif t == "session.error":
            err = props.get("error") or {}
            msg = err.get("data", {}).get("message") if isinstance(err.get("data"), dict) else None
            self.error = msg or err.get("message") or json.dumps(err)[:300]
            await self.emit(ErrorEvent(message=self.error, data=err if isinstance(err, dict) else None))
        elif t == "message.updated":
            info = props.get("info") or {}
            self._roles[info.get("id", "")] = info.get("role", "")
            if info.get("role") == "assistant":
                self.saw_assistant = True
                if info.get("error"):
                    err = info["error"]
                    self.error = (err.get("data") or {}).get("message") or err.get("name") or "assistant error"
        elif t == "message.part.updated":
            part = props.get("part") or {}
            if self._roles.get(part.get("messageID", "")) != "assistant":
                return
            await self._handle_part(part)

    async def _handle_part(self, part: dict[str, Any]) -> None:
        ptype = part.get("type")
        if ptype == "text":
            await self.emit(TextEvent(part.get("text") or "", delta=False))
        elif ptype == "tool":
            state = part.get("state") or {}
            call_id = part.get("callID") or part.get("id")
            name = part.get("tool") or "tool"
            status = state.get("status")
            if status == "pending":  # input is still empty at this point
                return
            if call_id not in self._tools_started:
                self._tools_started.add(call_id)
                await self.emit(ToolStartEvent(call_id=call_id, name=name, arguments=state.get("input") or {},
                                               title=state.get("title") or name))
            if status in ("completed", "error") and call_id not in self._tools_ended:
                self._tools_ended.add(call_id)
                output = state.get("output") if status == "completed" else (state.get("error") or state.get("output") or "")
                await self.emit(ToolEndEvent(call_id=call_id, name=name, output=str(output or ""), status=status,
                                             title=state.get("title") or ""))
        elif ptype == "step-finish":
            pid = part.get("id", "")
            if pid in self._steps_finished:
                return
            self._steps_finished.add(pid)
            await self.emit(StepFinishEvent(reason=part.get("reason")))

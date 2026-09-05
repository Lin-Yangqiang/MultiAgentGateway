"""Engine that runs one `pi --mode rpc` subprocess per session (JSONL over stdin/stdout).

pi keeps the conversation in memory for the lifetime of the process, so a gateway session maps
1:1 to a process started with cwd=session.directory. Config (models.json, settings.json) is
generated under GATEWAY_DATA_DIR/pi and injected via PI_CODING_AGENT_DIR.
"""
from __future__ import annotations

import asyncio
import json
import logging
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

from agent_gateway.core.models import SessionInfo
from agent_gateway.core.prompts import office_system_prompt
from agent_gateway.engines.base import (
    AgentEngine,
    EngineError,
    ErrorEvent,
    EventSink,
    StepFinishEvent,
    TextEvent,
    ToolEndEvent,
    ToolStartEvent,
    TurnAborted,
    TurnRequest,
)
from agent_gateway.runtime.process import find_git_bash, resolve_binary

log = logging.getLogger("engine.pi")
PROVIDER_ID = "gateway-llm"
DEFAULT_TOOLS = "read,bash,edit,write,ls,grep,find"


def _content_text(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")
    return ""


class PiProcess:
    """One pi RPC subprocess. Serializes commands and fans events out to the active turn."""

    def __init__(self, bin_path: str, args: list[str], cwd: str, env: dict[str, str]):
        self.bin_path = bin_path
        self.args = args
        self.cwd = cwd
        self.env = env
        self.proc: asyncio.subprocess.Process | None = None
        self.events: asyncio.Queue[dict[str, Any] | None] = asyncio.Queue()
        self._responses: dict[str, asyncio.Future] = {}
        self._seq = 0
        self._reader: asyncio.Task | None = None
        self._stderr_task: asyncio.Task | None = None
        self.stderr_tail: list[str] = []

    async def start(self) -> None:
        creationflags = subprocess.CREATE_NEW_PROCESS_GROUP if sys.platform == "win32" else 0
        self.proc = await asyncio.create_subprocess_exec(
            self.bin_path, *self.args, cwd=self.cwd, env=self.env,
            stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
            creationflags=creationflags,
        )
        self._reader = asyncio.create_task(self._read_stdout())
        self._stderr_task = asyncio.create_task(self._read_stderr())

    @property
    def running(self) -> bool:
        return self.proc is not None and self.proc.returncode is None

    async def _read_stdout(self) -> None:
        assert self.proc and self.proc.stdout
        while True:
            line = await self.proc.stdout.readline()
            if not line:
                break
            text = line.decode("utf-8", "replace").strip()
            if not text:
                continue
            try:
                msg = json.loads(text)
            except ValueError:
                log.debug("pi non-json stdout: %s", text[:200])
                continue
            if msg.get("type") == "response" and msg.get("id") in self._responses:
                fut = self._responses.pop(msg["id"])
                if not fut.done():
                    fut.set_result(msg)
                continue
            await self.events.put(msg)
        await self.events.put(None)
        for fut in self._responses.values():
            if not fut.done():
                fut.set_exception(EngineError("pi process exited"))

    async def _read_stderr(self) -> None:
        assert self.proc and self.proc.stderr
        while True:
            line = await self.proc.stderr.readline()
            if not line:
                break
            text = line.decode("utf-8", "replace").rstrip()
            self.stderr_tail = (self.stderr_tail + [text])[-20:]
            log.debug("pi stderr: %s", text)

    async def command(self, payload: dict[str, Any], timeout: float = 30) -> dict[str, Any]:
        if not self.running or not self.proc or not self.proc.stdin:
            raise EngineError("pi process is not running")
        self._seq += 1
        cid = f"c{self._seq}"
        payload = {"id": cid, **payload}
        fut: asyncio.Future = asyncio.get_running_loop().create_future()
        self._responses[cid] = fut
        self.proc.stdin.write((json.dumps(payload, ensure_ascii=False) + "\n").encode("utf-8"))
        await self.proc.stdin.drain()
        try:
            resp = await asyncio.wait_for(fut, timeout)
        except asyncio.TimeoutError:
            self._responses.pop(cid, None)
            raise EngineError(f"pi did not answer '{payload.get('type')}' within {timeout}s") from None
        if not resp.get("success", False):
            raise EngineError(f"pi {payload.get('type')} failed: {resp.get('error')}")
        return resp

    async def stop(self) -> None:
        if not self.proc:
            return
        if self.proc.returncode is None:
            try:
                if self.proc.stdin:
                    self.proc.stdin.close()
                if sys.platform == "win32":
                    subprocess.run(["taskkill", "/PID", str(self.proc.pid), "/T", "/F"], capture_output=True)
                else:
                    self.proc.terminate()
                await asyncio.wait_for(self.proc.wait(), 10)
            except (asyncio.TimeoutError, ProcessLookupError):
                self.proc.kill()
        for t in (self._reader, self._stderr_task):
            if t:
                t.cancel()


class PiEngine(AgentEngine):
    id = "pi"

    def __init__(self, settings):
        super().__init__(settings)
        self.data_dir = Path(settings.data_dir) / "pi"
        self.procs: dict[str, PiProcess] = {}
        self._aborting: set[str] = set()
        self._ready = False
        self.bin_path: str | None = None
        self.prompt_file = self.data_dir / "GATEWAY_INSTRUCTIONS.md"

    # ---- lifecycle ----

    async def start(self) -> None:
        self.bin_path = resolve_binary(self.settings.pi_bin)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        models = {
            "providers": {
                PROVIDER_ID: {
                    "baseUrl": self.settings.llm_base_url,
                    "api": "openai-completions",
                    "apiKey": self.settings.llm_api_key,
                    "models": [{"id": self.settings.llm_model, "contextWindow": 128000, "maxTokens": 16384}],
                }
            }
        }
        (self.data_dir / "models.json").write_text(json.dumps(models, indent=2), encoding="utf-8")
        settings_json: dict[str, Any] = {"quietStartup": True}
        bash = find_git_bash()
        if bash:
            settings_json["shellPath"] = bash.replace("\\", "/")
        else:
            log.warning("Git Bash not found; pi's bash tool will not work on Windows")
        (self.data_dir / "settings.json").write_text(json.dumps(settings_json, indent=2), encoding="utf-8")
        self.prompt_file.write_text(office_system_prompt("<the current working directory>"), encoding="utf-8")
        log.info("pi binary %s, config dir %s", self.bin_path, self.data_dir)
        self._ready = True

    async def stop(self) -> None:
        self._ready = False
        await asyncio.gather(*(p.stop() for p in self.procs.values()), return_exceptions=True)
        self.procs.clear()

    async def is_ready(self) -> bool:
        return self._ready

    # ---- sessions ----

    def _spawn_args(self, model_id: str) -> list[str]:
        return [
            "--mode", "rpc", "--provider", PROVIDER_ID, "--model", model_id,
            "--no-session", "--offline", "--no-extensions", "--no-skills", "--no-prompt-templates",
            "--no-context-files", "--no-themes", "--no-approve", "--thinking", "off",
            "--tools", DEFAULT_TOOLS, "--append-system-prompt", str(self.prompt_file),
        ]

    async def _spawn(self, session: SessionInfo, model_id: str) -> PiProcess:
        assert self.bin_path
        env = dict(os.environ)
        env["PI_CODING_AGENT_DIR"] = str(self.data_dir)
        env["PI_OFFLINE"] = "1"
        env["PI_SKIP_VERSION_CHECK"] = "1"
        proc = PiProcess(self.bin_path, self._spawn_args(model_id), cwd=session.directory, env=env)
        await proc.start()
        try:
            state = await proc.command({"type": "get_state"}, timeout=self.settings.engine_ready_timeout_sec)
        except EngineError as e:
            await proc.stop()
            raise EngineError(f"pi failed to start: {e}; stderr: {' | '.join(proc.stderr_tail)}") from e
        model = (state.get("data") or {}).get("model") or {}
        if model.get("id") != model_id:
            log.warning("pi session %s started with model %s (wanted %s)", session.id, model.get("id"), model_id)
        log.info("pi process for %s started (pid=%s, cwd=%s)", session.id, proc.proc.pid if proc.proc else "?", session.directory)
        return proc

    async def create_session(self, session: SessionInfo) -> str:
        self.procs[session.id] = await self._spawn(session, self.settings.llm_model)
        return f"pi-{session.id}"

    async def delete_session(self, session: SessionInfo) -> None:
        proc = self.procs.pop(session.id, None)
        if proc:
            await proc.stop()

    async def abort(self, session: SessionInfo) -> None:
        proc = self.procs.get(session.id)
        if proc and proc.running:
            self._aborting.add(session.id)
            await proc.command({"type": "abort"})

    # ---- turns ----

    async def run_turn(self, session: SessionInfo, request: TurnRequest, emit: EventSink) -> None:
        proc = self.procs.get(session.id)
        if proc is None or not proc.running:
            log.warning("pi process for %s missing/dead; respawning", session.id)
            proc = self.procs[session.id] = await self._spawn(session, request.model_id or self.settings.llm_model)
        self._aborting.discard(session.id)
        if request.model_id and request.model_id != self.settings.llm_model:
            await proc.command({"type": "set_model", "provider": PROVIDER_ID, "modelId": request.model_id})

        while not proc.events.empty():  # drop stale events from a previous (aborted) turn
            proc.events.get_nowait()
        await proc.command({"type": "prompt", "message": request.text})

        turn = _PiTurn(emit)
        while True:
            event = await proc.events.get()
            if event is None:
                raise EngineError(f"pi process exited mid-turn; stderr: {' | '.join(proc.stderr_tail)}")
            await turn.handle(event)
            if turn.settled:
                break
        if session.id in self._aborting:
            self._aborting.discard(session.id)
            raise TurnAborted()
        if turn.error:
            raise EngineError(turn.error)


class _PiTurn:
    def __init__(self, emit: EventSink):
        self.emit = emit
        self.settled = False
        self.error: str | None = None
        self._text_open = False

    async def handle(self, event: dict[str, Any]) -> None:
        t = event.get("type")
        if t == "message_update":
            ev = event.get("assistantMessageEvent") or {}
            if ev.get("type") == "text_delta" and ev.get("delta"):
                await self.emit(TextEvent(ev["delta"]))
        elif t == "message_end":
            msg = event.get("message") or {}
            if msg.get("role") != "assistant":
                return
            content = msg.get("content") or []
            # in case deltas were not streamed, make sure the full text is present
            full_text = _content_text(content)
            if full_text:
                await self.emit(TextEvent(full_text, delta=False))
            tool_calls = [c for c in content if isinstance(c, dict) and c.get("type") == "toolCall"]
            for c in tool_calls:
                args = c.get("arguments") or {}
                await self.emit(ToolStartEvent(call_id=c.get("id") or "", name=c.get("name") or "tool",
                                               arguments=args, title=_title(c.get("name") or "tool", args)))
            stop = msg.get("stopReason")
            if stop == "error":
                self.error = msg.get("errorMessage") or "pi reported an error"
                await self.emit(ErrorEvent(message=self.error))
            await self.emit(StepFinishEvent(reason="tool-calls" if tool_calls else "stop"))
        elif t == "tool_execution_end":
            result = event.get("result") or {}
            await self.emit(ToolEndEvent(
                call_id=event.get("toolCallId") or "", name=event.get("toolName") or "tool",
                output=_content_text(result.get("content")), status="error" if event.get("isError") else "completed",
            ))
        elif t == "agent_settled":
            self.settled = True
        elif t == "extension_error":
            log.warning("pi extension error: %s", event)


def _title(name: str, args: dict[str, Any]) -> str:
    for key in ("command", "path", "pattern"):
        if isinstance(args.get(key), str):
            return f"{name}: {args[key][:120]}"
    return name

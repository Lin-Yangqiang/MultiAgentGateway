from __future__ import annotations

import asyncio
import logging
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response, StreamingResponse
from pydantic import BaseModel, Field

from agent_gateway.core.events import EventBus
from agent_gateway.core.gateway import Gateway, SessionNotFound
from agent_gateway.core.models import ModelRef
from agent_gateway.engines.base import EngineError, EngineNotReady

log = logging.getLogger("gateway.api")

HEARTBEAT_SEC = 15


# ---- request schemas ----

class CreateSessionBody(BaseModel):
    title: str | None = None
    directory: str | None = None


class PromptPart(BaseModel):
    type: str = "text"
    text: str = ""


class PromptBody(BaseModel):
    parts: list[PromptPart] = Field(default_factory=list)
    model: ModelRef | None = None
    agent: str | None = None
    text: str | None = None  # convenience alias

    def joined_text(self) -> str:
        if self.text:
            return self.text
        return "\n".join(p.text for p in self.parts if p.type == "text" and p.text)


class QuestionReply(BaseModel):
    answers: list[list[str]] = Field(default_factory=list)


class PermissionReply(BaseModel):
    reply: str = "always"
    message: str | None = None


def error(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse(status_code=status, content={"code": code, "message": message})


def create_app(gateway: Gateway, start_engine: bool = True) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        task = asyncio.create_task(gateway.start()) if start_engine else None
        try:
            yield
        finally:
            if task and not task.done():
                task.cancel()
            await gateway.stop()

    app = FastAPI(title="Agent Gateway", lifespan=lifespan)
    app.state.gateway = gateway
    bus: EventBus = gateway.bus

    # ---- error handlers ----

    @app.exception_handler(SessionNotFound)
    async def _nf(_: Request, exc: SessionNotFound):
        return error(404, "NOT_FOUND", f"Session not found: {exc}")

    @app.exception_handler(EngineNotReady)
    async def _nr(_: Request, exc: EngineNotReady):
        return error(503, "SERVICE_UNAVAILABLE", str(exc))

    @app.exception_handler(EngineError)
    async def _eng(_: Request, exc: EngineError):
        return error(502, "BAD_GATEWAY", str(exc))

    @app.exception_handler(RequestValidationError)
    async def _val(_: Request, exc: RequestValidationError):
        return error(400, "VALIDATION_ERROR", "; ".join(f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in exc.errors()))

    @app.exception_handler(Exception)
    async def _any(_: Request, exc: Exception):
        log.exception("unhandled error")
        return error(500, "INTERNAL_ERROR", f"{type(exc).__name__}: {exc}")

    # ---- health ----

    @app.get("/health")
    async def health():
        status = "ok" if gateway.ready else ("error" if gateway.start_error else "starting")
        body = {"status": status, "engine": gateway.engine.id, "ready": gateway.ready}
        if gateway.start_error:
            body["error"] = gateway.start_error
        return body

    # ---- sessions ----

    @app.post("/session")
    async def create_session(body: CreateSessionBody):
        info = await gateway.create_session(body.title, body.directory)
        return info.to_api()

    @app.get("/session/status")
    async def session_status():
        return gateway.status_map()

    @app.get("/session/{session_id}")
    async def get_session(session_id: str):
        state = gateway.get_session(session_id)
        return state.info.to_api(message_count=len(state.transcript.messages))

    @app.delete("/session/{session_id}")
    async def delete_session(session_id: str):
        await gateway.delete_session(session_id)
        return {"ok": True}

    # ---- messages ----

    @app.post("/session/{session_id}/prompt_async", status_code=204)
    async def prompt_async(session_id: str, body: PromptBody):
        text = body.joined_text()
        if not text.strip():
            return error(400, "VALIDATION_ERROR", "parts[].text is required")
        gateway.get_session(session_id)
        await gateway.prompt(session_id, text, body.model, body.agent)
        return Response(status_code=204)

    @app.get("/session/{session_id}/message")
    async def get_messages(session_id: str):
        return gateway.messages(session_id)

    @app.post("/session/{session_id}/abort")
    @app.post("/session/{session_id}/stop")
    async def abort(session_id: str):
        await gateway.abort(session_id)
        return {"ok": True}

    # ---- interaction stubs: permissions auto-allowed, no questions asked ----

    @app.get("/question")
    async def questions() -> list[Any]:
        return []

    @app.post("/question/{request_id}/reply")
    async def question_reply(request_id: str, body: QuestionReply):
        return {"ok": True}

    @app.get("/permission")
    async def permissions() -> list[Any]:
        return []

    @app.post("/permission/{request_id}/reply")
    async def permission_reply(request_id: str, body: PermissionReply):
        return {"ok": True}

    # ---- SSE ----

    @app.get("/event")
    async def events():
        async def stream():
            yield EventBus.format_sse({"type": "server.connected", "properties": {"engine": gateway.engine.id}})
            sub = bus.subscribe()
            try:
                while True:
                    try:
                        event = await asyncio.wait_for(sub.__anext__(), timeout=HEARTBEAT_SEC)
                        yield EventBus.format_sse(event)
                    except asyncio.TimeoutError:
                        yield EventBus.format_sse({"type": "server.heartbeat", "properties": {}})
            finally:
                await sub.aclose()

        return StreamingResponse(
            stream(),
            media_type="text/event-stream; charset=utf-8",
            headers={"Cache-Control": "no-cache", "Connection": "keep-alive", "X-Accel-Buffering": "no"},
        )

    return app

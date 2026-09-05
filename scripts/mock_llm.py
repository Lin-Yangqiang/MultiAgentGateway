"""Mock OpenAI-compatible chat completions server for offline end-to-end tests.

Behaviour (per request, based on the conversation so far):
  1. last message is from the user  -> call one shell tool: write mock_output.txt in the cwd
  2. last message is a tool result   -> final text answer
Supports stream=true/false and /v1/models so opencode/pi/langchain can all talk to it.

Usage: python scripts/mock_llm.py --port 8099
Then:  LLM_BASE_URL=http://localhost:8099/v1 LLM_MODEL=mock LLM_API_KEY=sk-mock
"""
from __future__ import annotations

import argparse
import json
import time
import uuid
from typing import Any

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, StreamingResponse

app = FastAPI()
SHELL_TOOL_NAMES = ("execute", "bash", "shell", "run_command", "terminal")


def pick_shell_tool(tools: list[dict[str, Any]], slow: bool) -> tuple[str, dict[str, Any]] | None:
    by_name = {t.get("function", {}).get("name"): t.get("function", {}) for t in tools or []}
    # "slow" lets clients test abort/timeout: ping is the portable Windows sleep
    command = "ping -n 40 127.0.0.1 > nul" if slow else "echo mock-llm-output > mock_output.txt"
    for name in SHELL_TOOL_NAMES:
        if name in by_name:
            fn = by_name[name]
            props = (fn.get("parameters") or {}).get("properties") or {}
            args: dict[str, Any] = {}
            for key in ("command", "cmd"):
                if key in props:
                    args[key] = command
                    break
            if "description" in props:
                args["description"] = "write mock output file"
            return name, args
    return None


def plan(body: dict[str, Any]) -> tuple[str | None, list[dict[str, Any]]]:
    messages = body.get("messages") or []
    last = messages[-1] if messages else {}
    user_texts = [m.get("content") for m in messages if m.get("role") == "user"]
    user_text = user_texts[-1] if user_texts else ""
    if isinstance(user_text, list):
        user_text = " ".join(b.get("text", "") for b in user_text if isinstance(b, dict))
    if last.get("role") == "user":
        picked = pick_shell_tool(body.get("tools") or [], slow="slow" in str(user_text).lower())
        if picked:
            name, args = picked
            return None, [{"id": f"call_{uuid.uuid4().hex[:12]}", "type": "function",
                           "function": {"name": name, "arguments": json.dumps(args)}}]
        return f"[mock] no shell tool available; you said: {user_text}", []
    return f"[mock] Done. Created mock_output.txt in the working directory. You said: {user_text}", []


@app.get("/v1/models")
async def models():
    return {"object": "list", "data": [{"id": "mock", "object": "model", "owned_by": "mock"}]}


@app.post("/v1/chat/completions")
async def chat(request: Request):
    body = await request.json()
    text, tool_calls = plan(body)
    model = body.get("model", "mock")
    cid = f"chatcmpl-{uuid.uuid4().hex[:16]}"
    finish = "tool_calls" if tool_calls else "stop"
    usage = {"prompt_tokens": 10, "completion_tokens": 10, "total_tokens": 20}

    if not body.get("stream"):
        message: dict[str, Any] = {"role": "assistant", "content": text}
        if tool_calls:
            message["tool_calls"] = tool_calls
        return JSONResponse({
            "id": cid, "object": "chat.completion", "created": int(time.time()), "model": model,
            "choices": [{"index": 0, "message": message, "finish_reason": finish}], "usage": usage,
        })

    async def gen():
        def chunk(delta: dict[str, Any], finish_reason: str | None = None, **extra):
            return "data: " + json.dumps({
                "id": cid, "object": "chat.completion.chunk", "created": int(time.time()), "model": model,
                "choices": [{"index": 0, "delta": delta, "finish_reason": finish_reason}], **extra,
            }) + "\n\n"

        yield chunk({"role": "assistant", "content": ""})
        if text:
            for i in range(0, len(text), 12):
                yield chunk({"content": text[i:i + 12]})
        for idx, call in enumerate(tool_calls):
            yield chunk({"tool_calls": [{"index": idx, "id": call["id"], "type": "function",
                                         "function": {"name": call["function"]["name"], "arguments": ""}}]})
            yield chunk({"tool_calls": [{"index": idx, "function": {"arguments": call["function"]["arguments"]}}]})
        yield chunk({}, finish, usage=usage)
        yield "data: [DONE]\n\n"

    return StreamingResponse(gen(), media_type="text/event-stream")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--port", type=int, default=8099)
    args = p.parse_args()
    uvicorn.run(app, host="127.0.0.1", port=args.port, log_level="warning")

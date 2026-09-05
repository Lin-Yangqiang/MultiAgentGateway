from __future__ import annotations

import asyncio
import json

import pytest

from agent_gateway.engines.base import StepFinishEvent, TextEvent, ToolEndEvent, ToolStartEvent
from agent_gateway.core.events import EventBus
from agent_gateway.core.transcript import Transcript


async def create(client, tmp_path, title="t"):
    r = await client.post("/session", json={"title": title, "directory": str(tmp_path / "proj")})
    assert r.status_code == 200, r.text
    return r.json()


async def test_session_lifecycle(client, tmp_path):
    s = await create(client, tmp_path)
    assert s["status"] == "idle" and s["id"].startswith("ses_")
    assert (tmp_path / "proj").is_dir()

    r = await client.get(f"/session/{s['id']}")
    assert r.json()["message_count"] == 0

    r = await client.get("/session/status")
    assert r.json() == {s["id"]: {"type": "idle"}}

    r = await client.delete(f"/session/{s['id']}")
    assert r.json() == {"ok": True}
    r = await client.get(f"/session/{s['id']}")
    assert r.status_code == 404 and r.json()["code"] == "NOT_FOUND"


async def test_validation_error_format(client):
    r = await client.post("/session", content="not json", headers={"content-type": "application/json"})
    assert r.status_code == 400 and r.json()["code"] == "VALIDATION_ERROR"
    r = await client.post("/session/ses_x/prompt_async", json={"parts": [{"type": "text", "text": "hi"}]})
    assert r.status_code == 404


async def test_prompt_produces_complete_trajectory(client, gateway, tmp_path):
    s = await create(client, tmp_path)
    body = {"parts": [{"type": "text", "text": "hello"}], "model": {"providerID": "p", "modelID": "m"}}
    r = await client.post(f"/session/{s['id']}/prompt_async", json=body)
    assert r.status_code == 204

    msgs = (await client.get(f"/session/{s['id']}/message")).json()
    roles = [m["role"] for m in msgs]
    assert roles == ["user", "assistant", "tool", "assistant"]
    first = msgs[1]
    assert first["info"]["finish"] == "tool-calls"
    assert first["tool_calls"][0]["name"] == "execute"
    assert msgs[2]["tool_call_id"] == first["tool_calls"][0]["id"]
    last = msgs[-1]
    assert last["info"]["finish"] == "stop"
    assert any(p["type"] == "step-finish" for p in last["parts"])
    assert "hello" in last["content"]

    types = [e["type"] for e in gateway.bus.history]
    assert types[0] == "session.status"  # idle on create
    assert "message.part.updated" in types
    assert types[-2:] == ["session.status", "session.idle"]
    assert gateway.bus.history[-2]["properties"]["status"]["type"] == "idle"

    run_file = gateway.settings.runs_dir / f"{s['id']}.json"
    assert run_file.exists()
    dump = json.loads(run_file.read_text(encoding="utf-8"))
    assert dump["engine"] == "fake" and len(dump["messages"]) == 4


async def test_engine_failure_yields_error_event_and_finished_turn(client, gateway, tmp_path):
    s = await create(client, tmp_path)
    r = await client.post(f"/session/{s['id']}/prompt_async", json={"parts": [{"type": "text", "text": "fail now"}]})
    assert r.status_code == 204
    msgs = (await client.get(f"/session/{s['id']}/message")).json()
    assert msgs[-1]["role"] == "assistant" and msgs[-1]["info"]["finish"] == "error"
    assert any(e["type"] == "session.error" for e in gateway.bus.history)
    assert (await client.get("/session/status")).json()[s["id"]]["type"] == "idle"


async def test_abort_unblocks_prompt(client, gateway, tmp_path):
    s = await create(client, tmp_path)
    task = asyncio.create_task(
        client.post(f"/session/{s['id']}/prompt_async", json={"parts": [{"type": "text", "text": "sleep"}]})
    )
    for _ in range(50):
        await asyncio.sleep(0.02)
        if gateway.status_map()[s["id"]]["type"] == "busy":
            break
    assert gateway.status_map()[s["id"]]["type"] == "busy"
    r = await client.post(f"/session/{s['id']}/abort")
    assert r.json() == {"ok": True}
    resp = await asyncio.wait_for(task, 3)
    assert resp.status_code == 204
    assert gateway.status_map()[s["id"]]["type"] == "idle"
    msgs = (await client.get(f"/session/{s['id']}/message")).json()
    assert msgs[-1]["info"]["finish"] == "aborted"


async def test_turn_timeout(client, gateway, tmp_path):
    gateway.settings.turn_timeout_sec = 0.2
    s = await create(client, tmp_path)
    r = await client.post(f"/session/{s['id']}/prompt_async", json={"parts": [{"type": "text", "text": "sleep"}]})
    assert r.status_code == 204
    msgs = (await client.get(f"/session/{s['id']}/message")).json()
    assert msgs[-1]["info"]["finish"] == "error"


async def test_prompts_serialize_per_session(client, gateway, tmp_path):
    s = await create(client, tmp_path)
    gateway.engine.step_delay = 0.1
    t1 = asyncio.create_task(client.post(f"/session/{s['id']}/prompt_async", json={"parts": [{"type": "text", "text": "one"}]}))
    t2 = asyncio.create_task(client.post(f"/session/{s['id']}/prompt_async", json={"parts": [{"type": "text", "text": "two"}]}))
    r1, r2 = await asyncio.gather(t1, t2)
    assert r1.status_code == r2.status_code == 204
    msgs = (await client.get(f"/session/{s['id']}/message")).json()
    users = [m["content"] for m in msgs if m["role"] == "user"]
    assert sorted(users) == ["one", "two"]
    assert [m["role"] for m in msgs] == ["user", "assistant", "tool", "assistant"] * 2


async def test_interaction_stubs(client):
    assert (await client.get("/question")).json() == []
    assert (await client.get("/permission")).json() == []
    assert (await client.post("/question/req_1/reply", json={"answers": [["A"]]})).json() == {"ok": True}
    assert (await client.post("/permission/perm_1/reply", json={"reply": "always"})).json() == {"ok": True}


async def test_not_ready_returns_503(settings):
    from agent_gateway.api.app import create_app
    from agent_gateway.core.gateway import Gateway
    from agent_gateway.engines.fake import FakeEngine
    from httpx import ASGITransport, AsyncClient

    gw = Gateway(FakeEngine(settings), settings)  # never started
    app = create_app(gw, start_engine=False)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        r = await c.post("/session", json={"title": "x"})
        assert r.status_code == 503 and r.json()["code"] == "SERVICE_UNAVAILABLE"
        assert (await c.get("/health")).json()["ready"] is False


def test_transcript_handles_tool_end_after_step_finish():
    bus = EventBus()
    t = Transcript("ses_1", "x", bus)
    t.add_user("q")
    t.apply(ToolStartEvent(call_id="c1", name="bash", arguments={"command": "ls"}))
    t.apply(StepFinishEvent())
    t.apply(ToolEndEvent(call_id="c1", name="bash", output="ok"))
    t.apply(TextEvent("final"))
    t.finalize()
    api = t.to_api()
    assert [m["role"] for m in api] == ["user", "assistant", "tool", "assistant"]
    assert api[1]["info"]["finish"] == "tool-calls"
    assert api[1]["parts"][0]["state"]["status"] == "completed"
    assert api[3]["info"]["finish"] == "stop" and api[3]["content"] == "final"


def test_transcript_replace_text():
    t = Transcript("s", "x", EventBus())
    t.apply(TextEvent("hel", delta=False))
    t.apply(TextEvent("hello", delta=False))
    t.finalize()
    assert t.to_api()[0]["content"] == "hello"

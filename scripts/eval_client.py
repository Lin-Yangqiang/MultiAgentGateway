"""Simulates the judge: create session -> subscribe SSE -> prompt_async -> fetch messages -> save trajectory.

Usage:
  python scripts/eval_client.py --query "请在当前目录创建 hello.txt，内容为 hello"
  python scripts/eval_client.py --tasks tasks.json --directory D:/workspace/eval
"""
from __future__ import annotations

import argparse
import asyncio
import json
import sys
import time
from pathlib import Path

import httpx
from httpx_sse import aconnect_sse


async def listen_events(client: httpx.AsyncClient, base: str, session_id: str, done: asyncio.Event, log: list[dict]):
    try:
        async with aconnect_sse(client, "GET", f"{base}/event", timeout=None) as source:
            async for sse in source.aiter_sse():
                if not sse.data:
                    continue
                event = json.loads(sse.data)
                props = event.get("properties", {})
                if props.get("sessionID") not in (None, session_id) and event["type"] != "server.heartbeat":
                    continue
                log.append(event)
                t = event["type"]
                if t == "message.part.updated":
                    part = props["part"]
                    if part["type"] == "text":
                        print(f"  [text] {part['content'][-120:]!r}")
                    elif part["type"] == "tool":
                        print(f"  [tool] {part['tool']} {part['state']['status']}: {part['state'].get('title', '')}")
                    else:
                        print(f"  [{part['type']}] {part.get('reason', '')}")
                elif t in ("session.status", "session.idle", "session.error"):
                    print(f"  [{t}] {json.dumps(props, ensure_ascii=False)[:200]}")
                if done.is_set():
                    break
    except Exception as e:  # noqa: BLE001
        print(f"  [sse closed] {e}")


async def run_task(base: str, query: str, directory: str | None, task_id: str, out_dir: Path, model: dict | None) -> dict:
    async with httpx.AsyncClient(timeout=httpx.Timeout(None)) as client:
        r = await client.post(f"{base}/session", json={"title": task_id, "directory": directory})
        r.raise_for_status()
        session = r.json()
        sid = session["id"]
        print(f"[{task_id}] session {sid} dir={session.get('directory')}")

        done = asyncio.Event()
        events: list[dict] = []
        listener = asyncio.create_task(listen_events(client, base, sid, done, events))
        await asyncio.sleep(0.3)

        started = time.time()
        body = {"parts": [{"type": "text", "text": query}], "model": model or {"providerID": "eval", "modelID": "eval-model"}}
        r = await client.post(f"{base}/session/{sid}/prompt_async", json=body)
        elapsed = time.time() - started
        print(f"[{task_id}] prompt_async -> {r.status_code} in {elapsed:.1f}s")
        done.set()

        msgs = (await client.get(f"{base}/session/{sid}/message")).json()
        status = (await client.get(f"{base}/session/status")).json().get(sid)
        last = msgs[-1] if msgs else {}
        complete = (
            last.get("role") == "assistant"
            and last.get("info", {}).get("finish") == "stop"
            and any(p.get("type") == "step-finish" for p in last.get("parts", []))
        )
        print(f"[{task_id}] status={status} messages={len(msgs)} complete={complete}")
        print(f"[{task_id}] final answer:\n{(last.get('content') or '')[:1500]}\n")

        await client.delete(f"{base}/session/{sid}")
        listener.cancel()

        result = {
            "task_id": task_id, "query": query, "session": session, "status_code": r.status_code,
            "elapsed_sec": round(elapsed, 1), "complete": complete, "messages": msgs, "events": events,
        }
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / f"{task_id}.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        return result


async def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--base", default="http://localhost:6217")
    p.add_argument("--query")
    p.add_argument("--tasks", help="JSON file: list of tasks or {\"tasks\": [...]}")
    p.add_argument("--directory", help="working directory passed to POST /session")
    p.add_argument("--out", default="eval_results")
    args = p.parse_args()

    tasks: list[dict]
    if args.tasks:
        data = json.loads(Path(args.tasks).read_text(encoding="utf-8"))
        tasks = data["tasks"] if isinstance(data, dict) else data
    elif args.query:
        tasks = [{"task_id": "adhoc", "query": args.query}]
    else:
        p.error("--query or --tasks required")

    health = httpx.get(f"{args.base}/health", timeout=10).json()
    print(f"gateway health: {health}")
    out_dir = Path(args.out) / health.get("engine", "unknown")
    ok = 0
    for t in tasks:
        res = await run_task(args.base, t["query"], args.directory, t["task_id"], out_dir, None)
        ok += res["complete"]
    print(f"done: {ok}/{len(tasks)} complete. results in {out_dir}")
    return 0 if ok == len(tasks) else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))

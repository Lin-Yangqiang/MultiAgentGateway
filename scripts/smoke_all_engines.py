"""Starts the mock LLM, then boots the gateway once per engine and runs the same task through each.

  python scripts/smoke_all_engines.py                      # fake, deepagents, opencode, pi
  python scripts/smoke_all_engines.py --engines deepagents,pi
Exit code 0 iff every engine produced a complete trajectory.
"""
from __future__ import annotations

import argparse
import asyncio
import os
import subprocess
import sys
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable


def wait_http(url: str, timeout: float, proc: subprocess.Popen | None = None) -> dict:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if proc is not None and proc.poll() is not None:
            raise RuntimeError(f"process exited early rc={proc.returncode}")
        try:
            r = httpx.get(url, timeout=2)
            if r.status_code == 200 and r.json().get("ready", True):
                return r.json()
            if r.json().get("status") == "error":
                raise RuntimeError(r.json().get("error"))
        except httpx.HTTPError:
            pass
        time.sleep(0.5)
    raise TimeoutError(url)


def kill(proc: subprocess.Popen) -> None:
    if proc.poll() is None:
        if sys.platform == "win32":
            subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True)
        else:
            proc.terminate()
        proc.wait(10)


async def run_engine(engine: str, port: int, llm_port: int, workdir: Path, query: str) -> bool:
    env = dict(os.environ, LLM_BASE_URL=f"http://127.0.0.1:{llm_port}/v1", LLM_MODEL="mock", LLM_API_KEY="sk-mock",
               GATEWAY_RUNS_DIR=str(ROOT / "runs"))
    log = open(ROOT / ".tmp" / f"smoke_{engine}.log", "w", encoding="utf-8")
    gw = subprocess.Popen([PY, "-m", "agent_gateway", "--engine", engine, "--port", str(port)], cwd=ROOT, env=env,
                          stdout=log, stderr=subprocess.STDOUT)
    try:
        wait_http(f"http://127.0.0.1:{port}/health", 120, gw)
        from eval_client import run_task  # noqa: WPS433  (scripts/ on sys.path)

        (workdir / "mock_output.txt").unlink(missing_ok=True)
        res = await run_task(f"http://127.0.0.1:{port}", query, str(workdir), f"smoke_{engine}", ROOT / "eval_results", None)
        file_ok = engine == "fake" or (workdir / "mock_output.txt").exists()
        roles = [m["role"] for m in res["messages"]]
        ok = res["complete"] and file_ok and roles == ["user", "assistant", "tool", "assistant"]
        print(f"==> {engine}: complete={res['complete']} file={file_ok} roles={roles} -> {'PASS' if ok else 'FAIL'}\n")
        return ok
    except Exception as e:  # noqa: BLE001
        print(f"==> {engine}: FAIL ({e})\n")
        return False
    finally:
        kill(gw)
        log.close()


async def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--engines", default="fake,deepagents,opencode,pi")
    p.add_argument("--port", type=int, default=6299)
    p.add_argument("--llm-port", type=int, default=8099)
    p.add_argument("--workdir", default=str(ROOT / ".tmp" / "smoke_ws"))
    args = p.parse_args()
    sys.path.insert(0, str(ROOT / "scripts"))
    (ROOT / ".tmp").mkdir(exist_ok=True)
    workdir = Path(args.workdir)
    workdir.mkdir(parents=True, exist_ok=True)

    llm = subprocess.Popen([PY, str(ROOT / "scripts" / "mock_llm.py"), "--port", str(args.llm_port)], cwd=ROOT)
    results = {}
    try:
        wait_http(f"http://127.0.0.1:{args.llm_port}/v1/models", 30, llm)
        for engine in args.engines.split(","):
            results[engine] = await run_engine(engine.strip(), args.port, args.llm_port, workdir, "please create mock_output.txt")
    finally:
        kill(llm)
    print("summary:", results)
    return 0 if all(results.values()) else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))

"""Helpers for engines that run an external process: spawning, log piping, port/health probes."""
from __future__ import annotations

import asyncio
import logging
import os
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx

log = logging.getLogger("runtime")


def find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def resolve_binary(name: str) -> str:
    """Locate an executable; on Windows npm installs `foo.cmd` shims that subprocess needs spelled out."""
    if Path(name).exists():
        return str(Path(name))
    found = shutil.which(name)
    if found:
        return found
    if sys.platform == "win32":
        for candidate in (name + ".cmd", name + ".exe"):
            found = shutil.which(candidate)
            if found:
                return found
        npm_bin = Path(os.environ.get("APPDATA", "")) / "npm" / (name + ".cmd")
        if npm_bin.exists():
            return str(npm_bin)
    raise FileNotFoundError(f"executable '{name}' not found on PATH")


def find_git_bash() -> str | None:
    if sys.platform != "win32":
        return None
    for env_key in ("OPENCODE_GIT_BASH_PATH",):
        if os.environ.get(env_key) and Path(os.environ[env_key]).exists():
            return os.environ[env_key]
    git = shutil.which("git")
    candidates = []
    if git:
        root = Path(git).resolve().parent.parent
        candidates += [root / "bin" / "bash.exe", root / "usr" / "bin" / "bash.exe"]
    for drive in ("C:", "D:", "E:"):
        candidates += [
            Path(f"{drive}/Program Files/Git/bin/bash.exe"),
            Path(f"{drive}/Git/bin/bash.exe"),
            Path(f"{drive}/Software/Git/bin/bash.exe"),
        ]
    for c in candidates:
        if c.exists():
            return str(c)
    return None


class ManagedProcess:
    def __init__(self, name: str, args: list[str], env: dict[str, str] | None = None, cwd: str | None = None):
        self.name = name
        self.args = args
        self.env = env
        self.cwd = cwd
        self.proc: asyncio.subprocess.Process | None = None
        self._log_task: asyncio.Task | None = None

    async def start(self) -> None:
        log.info("[%s] spawning: %s", self.name, " ".join(self.args))
        creationflags = subprocess.CREATE_NEW_PROCESS_GROUP if sys.platform == "win32" else 0
        self.proc = await asyncio.create_subprocess_exec(
            *self.args,
            env=self.env,
            cwd=self.cwd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT,
            creationflags=creationflags,
        )
        self._log_task = asyncio.create_task(self._pipe_logs())

    async def _pipe_logs(self) -> None:
        assert self.proc and self.proc.stdout
        plog = logging.getLogger(f"proc.{self.name}")
        while True:
            line = await self.proc.stdout.readline()
            if not line:
                break
            plog.debug(line.decode("utf-8", "replace").rstrip())

    @property
    def running(self) -> bool:
        return self.proc is not None and self.proc.returncode is None

    async def stop(self) -> None:
        if not self.proc:
            return
        if self.proc.returncode is None:
            if sys.platform == "win32":
                subprocess.run(["taskkill", "/PID", str(self.proc.pid), "/T", "/F"], capture_output=True)
            else:
                self.proc.terminate()
            try:
                await asyncio.wait_for(self.proc.wait(), 10)
            except asyncio.TimeoutError:
                self.proc.kill()
        if self._log_task:
            self._log_task.cancel()
        log.info("[%s] stopped (rc=%s)", self.name, self.proc.returncode)


async def wait_for_http(url: str, timeout: float, proc: ManagedProcess | None = None, interval: float = 0.5) -> dict | None:
    deadline = time.time() + timeout
    async with httpx.AsyncClient(timeout=3) as client:
        while time.time() < deadline:
            if proc is not None and not proc.running:
                raise RuntimeError(f"{proc.name} exited with code {proc.proc.returncode if proc.proc else '?'}")
            try:
                r = await client.get(url)
                if r.status_code < 500:
                    try:
                        return r.json()
                    except ValueError:
                        return {}
            except httpx.HTTPError:
                pass
            await asyncio.sleep(interval)
    raise TimeoutError(f"{url} not healthy after {timeout}s")

from __future__ import annotations

from importlib import import_module
from typing import Callable

from agent_gateway.config import Settings
from agent_gateway.engines.base import AgentEngine

# engine id -> "module:ClassName". Adding an engine = one line here.
ENGINES: dict[str, str] = {
    "fake": "agent_gateway.engines.fake:FakeEngine",
    "deepagents": "agent_gateway.engines.deepagents_engine:DeepAgentsEngine",
    "opencode": "agent_gateway.engines.opencode.engine:OpenCodeEngine",
    "pi": "agent_gateway.engines.pi.engine:PiEngine",
}


def available_engines() -> list[str]:
    return sorted(ENGINES)


def create_engine(name: str, settings: Settings) -> AgentEngine:
    spec = ENGINES.get(name)
    if spec is None:
        raise ValueError(f"Unknown engine '{name}'. Available: {', '.join(available_engines())}")
    module_name, class_name = spec.split(":")
    cls: Callable[[Settings], AgentEngine] = getattr(import_module(module_name), class_name)
    return cls(settings)

from __future__ import annotations

from pathlib import Path

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    agent_engine: str = Field(default="deepagents", alias="AGENT_ENGINE")
    host: str = Field(default="localhost", alias="GATEWAY_HOST")
    port: int = Field(default=6217, alias="GATEWAY_PORT")

    llm_base_url: str = Field(
        default="https://api.openai.com/v1", validation_alias=AliasChoices("LLM_BASE_URL", "OPENAI_BASE_URL", "MODEL_BASE_URL")
    )
    llm_api_key: str = Field(default="sk-none", validation_alias=AliasChoices("LLM_API_KEY", "OPENAI_API_KEY", "MODEL_API_KEY"))
    llm_model: str = Field(default="gpt-4o", validation_alias=AliasChoices("LLM_MODEL", "OPENAI_MODEL", "MODEL_ID", "MODEL_NAME"))
    honor_request_model: bool = Field(default=False, alias="GATEWAY_HONOR_REQUEST_MODEL")

    turn_timeout_sec: float = Field(default=900, alias="TURN_TIMEOUT_SEC")
    default_directory: Path = Field(default=Path.cwd() / "workspace", alias="GATEWAY_DEFAULT_DIRECTORY")
    runs_dir: Path = Field(default=Path.cwd() / "runs", alias="GATEWAY_RUNS_DIR")
    data_dir: Path = Field(default=Path.cwd() / ".gateway", alias="GATEWAY_DATA_DIR")

    # deepagents engine
    shell_timeout_sec: int = Field(default=300, alias="DEEPAGENTS_SHELL_TIMEOUT_SEC")
    recursion_limit: int = Field(default=200, alias="DEEPAGENTS_RECURSION_LIMIT")

    # opencode engine
    opencode_bin: str = Field(default="opencode", alias="OPENCODE_BIN")
    opencode_base_url: str | None = Field(default=None, alias="OPENCODE_BASE_URL")
    opencode_port: int = Field(default=4096, alias="OPENCODE_PORT")
    opencode_agent: str = Field(default="build", alias="OPENCODE_AGENT")

    # pi engine
    pi_bin: str = Field(default="pi", alias="PI_BIN")

    engine_ready_timeout_sec: float = Field(default=90, alias="ENGINE_READY_TIMEOUT_SEC")


def load_settings(**overrides) -> Settings:
    return Settings(**{k: v for k, v in overrides.items() if v is not None})

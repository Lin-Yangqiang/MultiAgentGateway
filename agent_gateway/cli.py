from __future__ import annotations

import argparse
import logging
import os
import sys

import uvicorn
from dotenv import load_dotenv

from agent_gateway.api.app import create_app
from agent_gateway.config import load_settings
from agent_gateway.core.gateway import Gateway
from agent_gateway.engines.registry import available_engines, create_engine


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="agent-gateway", description="Agent Gateway with replaceable engines")
    p.add_argument("--engine", help=f"engine id ({', '.join(available_engines())}); default from AGENT_ENGINE env")
    p.add_argument("--port", type=int, help="listen port (default 6217)")
    p.add_argument("--host", help="listen host (default localhost)")
    p.add_argument("--log-level", default=os.environ.get("LOG_LEVEL", "INFO"))
    return p.parse_args(argv)


def build_app(engine_name: str | None = None, port: int | None = None, host: str | None = None):
    load_dotenv()
    settings = load_settings(AGENT_ENGINE=engine_name, GATEWAY_PORT=port, GATEWAY_HOST=host)
    engine = create_engine(settings.agent_engine, settings)
    gateway = Gateway(engine, settings)
    return create_app(gateway), settings


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    logging.basicConfig(
        level=args.log_level.upper(),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        stream=sys.stdout,
    )
    try:
        app, settings = build_app(args.engine, args.port, args.host)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    logging.getLogger("gateway").info(
        "starting gateway engine=%s host=%s port=%s model=%s", settings.agent_engine, settings.host, settings.port, settings.llm_model
    )
    uvicorn.run(app, host=settings.host, port=settings.port, log_level=args.log_level.lower(), access_log=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())

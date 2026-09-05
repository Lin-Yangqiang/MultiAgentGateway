from __future__ import annotations

import pytest
from httpx import ASGITransport, AsyncClient

from agent_gateway.api.app import create_app
from agent_gateway.config import Settings
from agent_gateway.core.gateway import Gateway
from agent_gateway.engines.fake import FakeEngine


@pytest.fixture
def settings(tmp_path):
    return Settings(
        AGENT_ENGINE="fake",
        GATEWAY_DEFAULT_DIRECTORY=tmp_path / "workspace",
        GATEWAY_RUNS_DIR=tmp_path / "runs",
        GATEWAY_DATA_DIR=tmp_path / "data",
        TURN_TIMEOUT_SEC=5,
        _env_file=None,
    )


@pytest.fixture
async def gateway(settings):
    gw = Gateway(FakeEngine(settings), settings)
    await gw.start()
    yield gw
    await gw.stop()


@pytest.fixture
async def client(gateway):
    app = create_app(gateway, start_engine=False)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c

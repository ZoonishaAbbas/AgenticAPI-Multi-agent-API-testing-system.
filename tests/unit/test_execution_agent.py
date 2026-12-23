
import pytest

from app.agents.execution_agent import TestExecutionAgent
from app.core.config import settings


class FakeResponse:
    status_code = 200
    encoding = "utf-8"

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        pass

    async def aiter_bytes(self):
        yield b'{"message": "success"}'


class FakeClient:
    def __init__(self, *args, **kwargs):
        pass

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        pass

    def stream(self, *args, **kwargs):
        return FakeResponse()


@pytest.mark.asyncio
async def test_successful_request(monkeypatch):
    monkeypatch.setattr(settings, "ALLOW_LOCAL_TESTING", True)

    monkeypatch.setattr(
        "app.agents.execution_agent.httpx.AsyncClient",
        FakeClient
    )

    agent = TestExecutionAgent()

    result = await agent.execute_test(
        base_url="http://localhost:8000",
        test_case={
            "name": "Test homepage",
            "method": "GET",
            "path": "/",
            "expected_status": 200
        }
    )

    assert result["passed"] is True
    assert result["status_code"] == 200
    assert result["response_body"] == '{"message": "success"}'


@pytest.mark.asyncio
async def test_invalid_http_method():
    agent = TestExecutionAgent()

    with pytest.raises(ValueError):
        await agent.execute_test(
            base_url="http://localhost:8000",
            test_case={"method": "TRACE", "path": "/"}
        )

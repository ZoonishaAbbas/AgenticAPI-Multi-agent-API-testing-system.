
import pytest

from app.agents.execution_agent import TestExecutionAgent
from app.core.config import settings


@pytest.mark.asyncio
async def test_rejects_unsupported_scheme():
    agent = TestExecutionAgent()

    with pytest.raises(ValueError):
        await agent.validate_url("ftp://example.com")


@pytest.mark.asyncio
async def test_rejects_credentials_in_url():
    agent = TestExecutionAgent()

    with pytest.raises(ValueError):
        await agent.validate_url("https://user:pass@example.com")


@pytest.mark.asyncio
async def test_blocks_localhost_when_disabled(monkeypatch):
    monkeypatch.setattr(settings, "ALLOW_LOCAL_TESTING", False)

    agent = TestExecutionAgent()

    with pytest.raises(ValueError):
        await agent.validate_url("http://localhost:8000")


@pytest.mark.asyncio
async def test_blocks_private_ip(monkeypatch):
    monkeypatch.setattr(settings, "ALLOW_LOCAL_TESTING", True)

    agent = TestExecutionAgent()

    with pytest.raises(ValueError):
        await agent.validate_url("http://192.168.1.10:8000")


@pytest.mark.asyncio
async def test_rejects_cloud_metadata_ip():
    agent = TestExecutionAgent()

    with pytest.raises(ValueError):
        await agent.validate_url("http://169.254.169.254/latest/meta-data/")


@pytest.mark.asyncio
async def test_rejects_private_ip():
    agent = TestExecutionAgent()

    with pytest.raises(ValueError):
        await agent.validate_url("http://10.0.0.1:8000")


@pytest.mark.asyncio
async def test_rejects_external_url_in_path():
    agent = TestExecutionAgent()

    with pytest.raises(ValueError):
        await agent.execute_test(
            "https://example.com",
            {
                "method": "GET",
                "path": "//evil.example.com/test"
            }
        )


@pytest.mark.asyncio
async def test_rejects_custom_host_header():
    agent = TestExecutionAgent()

    with pytest.raises(ValueError):
        await agent.execute_test(
            "https://example.com",
            {
                "method": "GET",
                "path": "/",
                "headers": {"Host": "evil.example.com"}
            }
        )

from app.agents.execution_agent import PinnedAsyncHTTPTransport


def test_transport_pins_validated_ip():
    transport = PinnedAsyncHTTPTransport(
        hostname="example.com",
        resolved_ip="93.184.216.34"
    )

    assert transport.hostname == "example.com"
    assert transport.resolved_ip == "93.184.216.34"

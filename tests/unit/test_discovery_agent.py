import pytest

from app.agents.discovery_agent import APIDiscoveryAgent


def test_extract_endpoints():
    agent = APIDiscoveryAgent.__new__(APIDiscoveryAgent)

    spec = {
        "info": {"title": "Demo API"},
        "paths": {
            "/users": {
                "get": {
                    "summary": "Get users",
                    "responses": {"200": {"description": "Success"}}
                },
                "post": {
                    "summary": "Create user",
                    "responses": {"201": {"description": "Created"}}
                }
            },
            "/users/{id}": {
                "delete": {
                    "summary": "Delete user"
                }
            }
        }
    }

    endpoints = agent.extract_endpoints(spec)

    assert len(endpoints) == 3
    assert endpoints[0]["method"] == "GET"
    assert endpoints[1]["method"] == "POST"
    assert endpoints[2]["path"] == "/users/{id}"
    assert endpoints[2]["method"] == "DELETE"


def test_empty_spec():
    agent = APIDiscoveryAgent.__new__(APIDiscoveryAgent)

    with pytest.raises(ValueError):
        import asyncio
        asyncio.run(agent.analyze({"paths": {}}))
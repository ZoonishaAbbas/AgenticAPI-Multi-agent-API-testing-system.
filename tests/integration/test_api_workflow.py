
import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_health_endpoint():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test"
    ) as client:

        response = await client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


@pytest.mark.asyncio
async def test_list_projects_endpoint():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test"
    ) as client:

        response = await client.get("/api/projects/")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.asyncio
async def test_list_test_runs_endpoint():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test"
    ) as client:

        response = await client.get("/api/test-runs/")

    assert response.status_code == 200
    assert isinstance(response.json(), list)

@pytest.mark.asyncio
async def test_create_project_endpoint():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test"
    ) as client:

        response = await client.post(
            "/api/projects/",
            json={
                "name": "Integration Test API",
                "base_url": "https://example.com",
                "openapi_spec": {
                    "openapi": "3.0.0",
                    "info": {
                        "title": "Integration Test API",
                        "version": "1.0.0"
                    },
                    "paths": {}
                }
            }
        )

    assert response.status_code == 201
    assert response.json()["name"] == "Integration Test API"

@pytest.mark.asyncio
async def test_get_project_endpoint():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test"
    ) as client:

        create_response = await client.post(
            "/api/projects/",
            json={
                "name": "Retrieval Test API",
                "base_url": "https://example.com",
                "openapi_spec": {
                    "openapi": "3.0.0",
                    "info": {
                        "title": "Retrieval Test API",
                        "version": "1.0.0"
                    },
                    "paths": {}
                }
            }
        )

        assert create_response.status_code == 201

        project_id = create_response.json()["id"]

        response = await client.get(
            f"/api/projects/{project_id}"
        )

    assert response.status_code == 200
    assert response.json()["id"] == project_id
    assert response.json()["name"] == "Retrieval Test API"

@pytest.mark.asyncio
async def test_get_nonexistent_project():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test"
    ) as client:

        response = await client.get("/api/projects/999999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Project not found"

@pytest.mark.asyncio
async def test_test_run_history_endpoint():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test"
    ) as client:

        response = await client.get("/api/test-runs/")

    assert response.status_code == 200
    assert isinstance(response.json(), list)

@pytest.mark.asyncio
async def test_get_nonexistent_test_run():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test"
    ) as client:

        response = await client.get("/api/test-runs/999999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Test run not found"

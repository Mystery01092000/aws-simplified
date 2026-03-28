import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_list_roles(client: AsyncClient, auth_headers, admin_role):
    response = await client.get("/api/v1/roles/", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert any(r["name"] == "admin" for r in data)


@pytest.mark.asyncio
async def test_create_role(client: AsyncClient, auth_headers):
    response = await client.post("/api/v1/roles/", headers=auth_headers, json={
        "name": "developer",
        "description": "Developer role",
        "aws_region": "eu-west-1",
        "permissions": {"can_deploy": True, "can_view_cost": True},
    })
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "developer"
    assert data["aws_region"] == "eu-west-1"


@pytest.mark.asyncio
async def test_create_duplicate_role(client: AsyncClient, auth_headers, admin_role):
    response = await client.post("/api/v1/roles/", headers=auth_headers, json={
        "name": "admin",
        "description": "Duplicate",
    })
    assert response.status_code == 409


@pytest.mark.asyncio
async def test_get_role(client: AsyncClient, auth_headers, admin_role):
    response = await client.get(f"/api/v1/roles/{admin_role.id}", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["name"] == "admin"


@pytest.mark.asyncio
async def test_update_role(client: AsyncClient, auth_headers, admin_role):
    response = await client.patch(
        f"/api/v1/roles/{admin_role.id}",
        headers=auth_headers,
        json={"description": "Updated description"},
    )
    assert response.status_code == 200
    assert response.json()["description"] == "Updated description"

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.role import Role
from app.models.user import User


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
async def developer_role(db: AsyncSession) -> Role:
    role = Role(
        name="developer",
        description="Developer role",
        allowed_services=["EC2", "S3", "RDS"],
        permissions={"can_deploy": True, "can_view_cost": True},
    )
    db.add(role)
    await db.flush()
    await db.refresh(role)
    return role


# ---------------------------------------------------------------------------
# Supported services
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_list_supported_services(client: AsyncClient, auth_headers):
    response = await client.get("/api/v1/admin/services", headers=auth_headers)
    assert response.status_code == 200
    services = response.json()
    assert isinstance(services, list)
    assert "EC2" in services
    assert "RDS" in services
    assert "LAMBDA" in services
    assert "S3" in services


# ---------------------------------------------------------------------------
# Admin role CRUD
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_admin_create_role_with_services(client: AsyncClient, auth_headers):
    response = await client.post("/api/v1/admin/roles", headers=auth_headers, json={
        "name": "data-engineer",
        "description": "Data team role",
        "allowed_services": ["S3", "DYNAMODB", "LAMBDA"],
        "aws_region": "us-east-1",
        "permissions": {"can_deploy": True, "can_view_cost": True},
    })
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "data-engineer"
    assert set(data["allowed_services"]) == {"S3", "DYNAMODB", "LAMBDA"}
    assert data["has_credentials"] is False


@pytest.mark.asyncio
async def test_admin_create_role_invalid_service(client: AsyncClient, auth_headers):
    response = await client.post("/api/v1/admin/roles", headers=auth_headers, json={
        "name": "bad-role",
        "allowed_services": ["FAKE_SERVICE"],
    })
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_admin_list_roles_includes_all(client: AsyncClient, auth_headers, admin_role, developer_role):
    response = await client.get("/api/v1/admin/roles", headers=auth_headers)
    assert response.status_code == 200
    names = [r["name"] for r in response.json()]
    assert "admin" in names
    assert "developer" in names


# ---------------------------------------------------------------------------
# Allowed services
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_set_allowed_services(client: AsyncClient, auth_headers, developer_role):
    response = await client.put(
        f"/api/v1/admin/roles/{developer_role.id}/allowed-services",
        headers=auth_headers,
        json=["EC2", "RDS", "LAMBDA", "S3"],
    )
    assert response.status_code == 200
    assert set(response.json()["allowed_services"]) == {"EC2", "RDS", "LAMBDA", "S3"}


@pytest.mark.asyncio
async def test_set_allowed_services_invalid(client: AsyncClient, auth_headers, developer_role):
    response = await client.put(
        f"/api/v1/admin/roles/{developer_role.id}/allowed-services",
        headers=auth_headers,
        json=["NOT_A_SERVICE"],
    )
    assert response.status_code == 422


# ---------------------------------------------------------------------------
# IAM policy generation
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_generate_iam_policy_for_role(client: AsyncClient, auth_headers, developer_role):
    response = await client.get(
        f"/api/v1/admin/roles/{developer_role.id}/iam-policy",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert "policy_document" in data
    assert "policy_json" in data
    assert "setup_steps" in data
    assert len(data["setup_steps"]) >= 5

    policy = data["policy_document"]
    assert policy["Version"] == "2012-10-17"
    assert len(policy["Statement"]) > 0

    # Should contain EC2 actions (developer_role has EC2 in allowed_services)
    all_actions = [a for stmt in policy["Statement"] for a in stmt["Action"]]
    assert any("ec2:" in a for a in all_actions)


@pytest.mark.asyncio
async def test_preview_iam_policy(client: AsyncClient, auth_headers):
    response = await client.post(
        "/api/v1/admin/roles/preview-iam-policy",
        headers=auth_headers,
        json=["EC2", "RDS"],
    )
    assert response.status_code == 200
    data = response.json()
    assert "policy_document" in data
    assert data["total_actions_granted"] > 0


@pytest.mark.asyncio
async def test_setup_steps_contain_cli(client: AsyncClient, auth_headers, developer_role):
    response = await client.get(
        f"/api/v1/admin/roles/{developer_role.id}/iam-policy",
        headers=auth_headers,
    )
    steps = response.json()["setup_steps"]
    cli_step = next((s for s in steps if s["method"] == "cli"), None)
    assert cli_step is not None
    assert "aws iam create-policy" in cli_step["description"]


# ---------------------------------------------------------------------------
# Credentials
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_update_credentials(client: AsyncClient, auth_headers, developer_role):
    response = await client.put(
        f"/api/v1/admin/roles/{developer_role.id}/credentials",
        headers=auth_headers,
        json={
            "aws_access_key": "AKIAIOSFODNN7EXAMPLE",
            "aws_secret_key": "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY",
            "aws_account_id": "123456789012",
            "aws_region": "us-east-1",
        },
    )
    assert response.status_code == 200
    # Secret key must NOT be returned
    data = response.json()
    assert "aws_credentials" not in data
    assert data["has_credentials"] is True


@pytest.mark.asyncio
async def test_update_credentials_invalid_access_key(client: AsyncClient, auth_headers, developer_role):
    response = await client.put(
        f"/api/v1/admin/roles/{developer_role.id}/credentials",
        headers=auth_headers,
        json={
            "aws_access_key": "BADKEY",
            "aws_secret_key": "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY",
        },
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_delete_credentials(client: AsyncClient, auth_headers, developer_role):
    # First set credentials
    await client.put(
        f"/api/v1/admin/roles/{developer_role.id}/credentials",
        headers=auth_headers,
        json={
            "aws_access_key": "AKIAIOSFODNN7EXAMPLE",
            "aws_secret_key": "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY",
        },
    )
    # Then delete
    response = await client.delete(
        f"/api/v1/admin/roles/{developer_role.id}/credentials",
        headers=auth_headers,
    )
    assert response.status_code == 204


# ---------------------------------------------------------------------------
# Running services
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_running_services_empty(client: AsyncClient, auth_headers, developer_role):
    response = await client.get(
        f"/api/v1/admin/roles/{developer_role.id}/running-services",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total_canvases"] == 0
    assert data["deployed_canvases"] == 0
    assert data["resource_summary"] == {}


# ---------------------------------------------------------------------------
# Admin overview
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_admin_overview(client: AsyncClient, auth_headers, admin_role, developer_role):
    response = await client.get("/api/v1/admin/overview", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "total_roles" in data
    assert "grand_total_monthly_cost_usd" in data
    assert isinstance(data["roles"], list)
    assert data["total_roles"] >= 2


# ---------------------------------------------------------------------------
# User role assignment
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_assign_user_role(client: AsyncClient, auth_headers, admin_user, developer_role):
    response = await client.patch(
        f"/api/v1/admin/users/{admin_user.id}/role",
        headers=auth_headers,
        params={"role_id": str(developer_role.id)},
    )
    assert response.status_code == 200
    assert response.json()["role_id"] == str(developer_role.id)

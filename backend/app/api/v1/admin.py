"""
Admin API — role management, IAM policy generation, running services overview.

All endpoints here require admin access (require_admin dependency).
"""

import uuid
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.models.role import Role
from app.models.user import User
from app.models.vpc_canvas import DeploymentLog, VpcCanvas
from app.schemas.role import (
    RoleCreate,
    RoleCredentialsUpdate,
    RoleResponse,
    RoleUpdate,
    SUPPORTED_SERVICES,
)
from app.services import iam_policy_service, state_bootstrap_service
from app.api.v1.deps import get_current_user, require_admin

router = APIRouter(prefix="/admin", tags=["admin"])


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

async def _get_role_or_404(role_id: uuid.UUID, db: AsyncSession) -> Role:
    role = await db.get(Role, role_id)
    if not role or not role.is_active:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")
    return role


# ---------------------------------------------------------------------------
# Supported services catalogue
# ---------------------------------------------------------------------------

@router.get("/services", response_model=list[str])
async def list_supported_services(
    _: User = Depends(get_current_user),
) -> list[str]:
    """Return all AWS service types supported by CloudForge."""
    return sorted(SUPPORTED_SERVICES)


# ---------------------------------------------------------------------------
# Role CRUD (admin-only, richer than the base /roles/ endpoints)
# ---------------------------------------------------------------------------

@router.get("/roles", response_model=list[RoleResponse])
async def admin_list_roles(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
) -> list[RoleResponse]:
    """List all roles including inactive ones. Admin only."""
    result = await db.execute(select(Role).order_by(Role.name))
    return [RoleResponse.from_orm_safe(r) for r in result.scalars().all()]


@router.post("/roles", response_model=RoleResponse, status_code=status.HTTP_201_CREATED)
async def admin_create_role(
    data: RoleCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
) -> RoleResponse:
    """
    Create a new role with specific allowed services.

    The frontend should follow up with GET /admin/roles/{id}/iam-policy
    to obtain the generated IAM policy and setup guide.
    """
    existing = await db.execute(select(Role).where(Role.name == data.name))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Role name already exists")

    role = Role(
        name=data.name,
        description=data.description,
        aws_account_id=data.aws_account_id,
        aws_region=data.aws_region,
        aws_credentials=_build_credentials_dict(data.aws_credentials) if data.aws_credentials else None,
        iam_policies=[p.model_dump() for p in data.iam_policies],
        allowed_services=data.allowed_services,
        permissions=data.permissions,
    )
    db.add(role)
    await db.flush()
    await db.refresh(role)
    return RoleResponse.from_orm_safe(role)


@router.patch("/roles/{role_id}", response_model=RoleResponse)
async def admin_update_role(
    role_id: uuid.UUID,
    data: RoleUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
) -> RoleResponse:
    role = await _get_role_or_404(role_id, db)
    update_data = data.model_dump(exclude_unset=True)

    if "iam_policies" in update_data and update_data["iam_policies"] is not None:
        update_data["iam_policies"] = [
            p.model_dump() if hasattr(p, "model_dump") else p
            for p in update_data["iam_policies"]
        ]
    if "aws_credentials" in update_data and update_data["aws_credentials"]:
        update_data["aws_credentials"] = _build_credentials_dict(update_data["aws_credentials"])

    for field, value in update_data.items():
        setattr(role, field, value)

    await db.flush()
    await db.refresh(role)
    return RoleResponse.from_orm_safe(role)


@router.delete("/roles/{role_id}", status_code=status.HTTP_204_NO_CONTENT)
async def admin_delete_role(
    role_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
) -> None:
    role = await _get_role_or_404(role_id, db)
    role.is_active = False
    await db.flush()


# ---------------------------------------------------------------------------
# Allowed services management
# ---------------------------------------------------------------------------

@router.get("/roles/{role_id}/allowed-services", response_model=list[str])
async def get_allowed_services(
    role_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
) -> list[str]:
    role = await _get_role_or_404(role_id, db)
    return role.allowed_services or []


@router.put("/roles/{role_id}/allowed-services", response_model=RoleResponse)
async def set_allowed_services(
    role_id: uuid.UUID,
    services: list[str],
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
) -> RoleResponse:
    """Replace the full list of allowed services for a role."""
    uppercased = [s.upper().replace("-", "_") for s in services]
    unknown = set(uppercased) - SUPPORTED_SERVICES
    if unknown:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Unsupported service types: {sorted(unknown)}",
        )

    role = await _get_role_or_404(role_id, db)
    role.allowed_services = uppercased
    await db.flush()
    await db.refresh(role)
    return RoleResponse.from_orm_safe(role)


# ---------------------------------------------------------------------------
# IAM policy generator
# ---------------------------------------------------------------------------

@router.get("/roles/{role_id}/iam-policy")
async def get_generated_iam_policy(
    role_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
) -> dict:
    """
    Generate an AWS IAM policy document for the role's allowed services.

    Returns:
    - policy_document: The JSON policy to create in AWS IAM
    - policy_json: Same, as a formatted string ready to copy-paste
    - setup_steps: Step-by-step guide (console + CLI) for creating the IAM user
    - summary: Human-readable summary of what access is being granted
    """
    role = await _get_role_or_404(role_id, db)
    services = role.allowed_services or []

    policy_doc = iam_policy_service.generate_iam_policy(services)
    setup_steps = iam_policy_service.generate_setup_steps(
        role_name=role.name,
        service_types=services,
        aws_account_id=role.aws_account_id,
    )

    # Count total actions granted
    total_actions = sum(len(stmt["Action"]) for stmt in policy_doc["Statement"])

    return {
        "role_id": str(role_id),
        "role_name": role.name,
        "allowed_services": services,
        "policy_document": policy_doc,
        "policy_json": iam_policy_service.generate_policy_json(services),
        "setup_steps": setup_steps,
        "summary": {
            "services_covered": len(services),
            "total_actions_granted": total_actions,
            "policy_name_suggestion": f"CloudForge-{role.name}-Policy",
            "user_name_suggestion": f"cloudforge-{role.name}-terraform",
        },
    }


@router.post("/roles/preview-iam-policy")
async def preview_iam_policy(
    services: list[str],
    _: User = Depends(require_admin),
) -> dict:
    """
    Preview the IAM policy for a given list of services WITHOUT saving.
    Useful for the 'Create Role' wizard — show the policy before creating the role.
    """
    uppercased = [s.upper().replace("-", "_") for s in services]
    unknown = set(uppercased) - SUPPORTED_SERVICES
    if unknown:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Unsupported service types: {sorted(unknown)}",
        )

    policy_doc = iam_policy_service.generate_iam_policy(uppercased)
    total_actions = sum(len(stmt["Action"]) for stmt in policy_doc["Statement"])

    return {
        "services": uppercased,
        "policy_document": policy_doc,
        "policy_json": iam_policy_service.generate_policy_json(uppercased),
        "total_actions_granted": total_actions,
    }


# ---------------------------------------------------------------------------
# Credentials management
# ---------------------------------------------------------------------------

@router.put("/roles/{role_id}/credentials", response_model=RoleResponse)
async def update_credentials(
    role_id: uuid.UUID,
    creds: RoleCredentialsUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
) -> RoleResponse:
    """
    Save or update AWS credentials for a role.

    Credentials are needed for Terraform to authenticate with AWS.
    ⚠️  In production, encrypt credentials at rest using KMS or Vault.
    """
    role = await _get_role_or_404(role_id, db)

    role.aws_credentials = {
        "access_key": creds.aws_access_key,
        "secret_key": creds.aws_secret_key,
        **({"role_arn": creds.aws_role_arn} if creds.aws_role_arn else {}),
    }
    if creds.aws_account_id:
        role.aws_account_id = creds.aws_account_id
    if creds.aws_region:
        role.aws_region = creds.aws_region

    await db.flush()
    await db.refresh(role)
    return RoleResponse.from_orm_safe(role)


@router.delete("/roles/{role_id}/credentials", status_code=status.HTTP_204_NO_CONTENT)
async def delete_credentials(
    role_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
) -> None:
    """Remove stored AWS credentials for a role."""
    role = await _get_role_or_404(role_id, db)
    role.aws_credentials = None
    await db.flush()


# ---------------------------------------------------------------------------
# Terraform remote state backend bootstrap
# ---------------------------------------------------------------------------

@router.post("/roles/{role_id}/setup-state-backend")
async def setup_state_backend(
    role_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
) -> dict:
    """
    Bootstrap the Terraform remote state backend for a role.

    Creates an S3 bucket and DynamoDB lock table in the role's AWS account
    using the role's stored credentials. After this call, all Terraform runs
    for this role will use the remote backend — state is no longer stored
    locally inside the container.

    Prerequisites:
    - Role must have AWS credentials configured (PUT /admin/roles/{id}/credentials)
    - The IAM user must have s3:CreateBucket, s3:PutBucketVersioning,
      s3:PutBucketEncryption, s3:PutPublicAccessBlock,
      dynamodb:CreateTable, dynamodb:DescribeTable permissions.

    Returns the bucket name and table name that were created/confirmed.
    """
    role = await _get_role_or_404(role_id, db)

    if not role.aws_credentials:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Role has no AWS credentials. Configure credentials first.",
        )

    try:
        result = state_bootstrap_service.bootstrap_state_backend(
            credentials=role.aws_credentials,
            aws_account_id=role.aws_account_id or "",
            region=role.aws_region,
        )
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"AWS setup failed: {exc}",
        ) from exc

    role.terraform_state_bucket = result["state_bucket"]
    role.terraform_lock_table = result["lock_table"]
    await db.flush()
    await db.refresh(role)

    return {
        "role_id": str(role_id),
        "role_name": role.name,
        "state_bucket": result["state_bucket"],
        "lock_table": result["lock_table"],
        "region": role.aws_region,
        "message": (
            "Remote state backend configured. Future terraform runs will store "
            f"state in s3://{result['state_bucket']}/cloudforge/<canvas_id>/terraform.tfstate"
        ),
    }


@router.get("/roles/{role_id}/state-backend")
async def get_state_backend(
    role_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
) -> dict:
    """Return the current remote state backend configuration for a role."""
    role = await _get_role_or_404(role_id, db)
    return {
        "role_id": str(role_id),
        "state_backend_configured": bool(role.terraform_state_bucket),
        "state_bucket": role.terraform_state_bucket,
        "lock_table": role.terraform_lock_table,
        "region": role.aws_region,
    }


# ---------------------------------------------------------------------------
# Running services — what each role has deployed
# ---------------------------------------------------------------------------

@router.get("/roles/{role_id}/running-services")
async def get_running_services(
    role_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
) -> dict:
    """
    Show all canvases and deployed resources under a role.

    Returns:
    - canvases: list of canvases with deployment status
    - resource_summary: count of each resource type
    - total_estimated_monthly_cost_usd: sum of all deployed canvas costs
    """
    role = await _get_role_or_404(role_id, db)

    # Load canvases for this role
    result = await db.execute(
        select(VpcCanvas)
        .where(VpcCanvas.role_id == role_id)
        .order_by(VpcCanvas.updated_at.desc())
    )
    canvases = result.scalars().all()

    # Load latest deployment log for each canvas
    canvas_data = []
    resource_counter: dict[str, int] = {}
    total_cost = 0.0

    for canvas in canvases:
        # Latest deployment
        dep_result = await db.execute(
            select(DeploymentLog)
            .where(DeploymentLog.canvas_id == canvas.id)
            .order_by(DeploymentLog.created_at.desc())
            .limit(1)
        )
        latest_dep = dep_result.scalar_one_or_none()

        # Count resources from canvas state
        nodes = (canvas.canvas_state or {}).get("nodes", [])
        resource_types: list[str] = []
        for node in nodes:
            rt = node.get("data", {}).get("resourceType", "")
            if rt and rt not in ("VPC", "SUBNET", "LABEL", "AZ", ""):
                resource_types.append(rt)
                resource_counter[rt] = resource_counter.get(rt, 0) + 1

        if canvas.is_deployed:
            total_cost += canvas.estimated_monthly_cost

        canvas_data.append({
            "id": str(canvas.id),
            "name": canvas.name,
            "aws_region": canvas.aws_region,
            "vpc_cidr": canvas.vpc_cidr,
            "is_deployed": canvas.is_deployed,
            "is_dirty": canvas.is_dirty,
            "last_deployed_at": canvas.last_deployed_at.isoformat() if canvas.last_deployed_at else None,
            "estimated_monthly_cost_usd": canvas.estimated_monthly_cost,
            "resource_count": len(resource_types),
            "resource_types": resource_types,
            "latest_deployment": {
                "id": str(latest_dep.id),
                "action": latest_dep.action,
                "status": latest_dep.status,
                "created_at": latest_dep.created_at.isoformat(),
            } if latest_dep else None,
        })

    return {
        "role_id": str(role_id),
        "role_name": role.name,
        "allowed_services": role.allowed_services or [],
        "canvases": canvas_data,
        "resource_summary": resource_counter,
        "total_canvases": len(canvases),
        "deployed_canvases": sum(1 for c in canvases if c.is_deployed),
        "total_estimated_monthly_cost_usd": round(total_cost, 4),
    }


# ---------------------------------------------------------------------------
# Admin overview — all roles + their running resources
# ---------------------------------------------------------------------------

@router.get("/overview")
async def admin_overview(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
) -> dict:
    """
    Admin dashboard data: all active roles with their resource and deployment summaries.
    """
    roles_result = await db.execute(select(Role).where(Role.is_active == True).order_by(Role.name))
    roles = roles_result.scalars().all()

    overview = []
    grand_total_cost = 0.0

    for role in roles:
        canvases_result = await db.execute(
            select(VpcCanvas).where(VpcCanvas.role_id == role.id)
        )
        canvases = canvases_result.scalars().all()

        deployed = [c for c in canvases if c.is_deployed]
        role_cost = sum(c.estimated_monthly_cost for c in deployed)
        grand_total_cost += role_cost

        resource_counter: dict[str, int] = {}
        for canvas in canvases:
            for node in (canvas.canvas_state or {}).get("nodes", []):
                rt = node.get("data", {}).get("resourceType", "")
                if rt and rt not in ("VPC", "SUBNET", "LABEL", "AZ", ""):
                    resource_counter[rt] = resource_counter.get(rt, 0) + 1

        overview.append({
            "role_id": str(role.id),
            "role_name": role.name,
            "description": role.description,
            "allowed_services": role.allowed_services or [],
            "aws_region": role.aws_region,
            "has_credentials": bool(role.aws_credentials),
            "total_canvases": len(canvases),
            "deployed_canvases": len(deployed),
            "estimated_monthly_cost_usd": round(role_cost, 4),
            "resource_summary": resource_counter,
        })

    # Count total users
    users_result = await db.execute(select(User))
    total_users = len(users_result.scalars().all())

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_roles": len(roles),
        "total_users": total_users,
        "grand_total_monthly_cost_usd": round(grand_total_cost, 4),
        "roles": overview,
    }


# ---------------------------------------------------------------------------
# Users under a role
# ---------------------------------------------------------------------------

@router.get("/roles/{role_id}/users")
async def get_role_users(
    role_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
) -> list[dict]:
    """List all users assigned to a role."""
    await _get_role_or_404(role_id, db)
    result = await db.execute(select(User).where(User.role_id == role_id))
    users = result.scalars().all()
    return [
        {
            "id": str(u.id),
            "email": u.email,
            "full_name": u.full_name,
            "is_active": u.is_active,
            "created_at": u.created_at.isoformat(),
        }
        for u in users
    ]


@router.patch("/users/{user_id}/role")
async def assign_user_role(
    user_id: uuid.UUID,
    role_id: uuid.UUID | None,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
) -> dict:
    """Assign or remove a role from a user. Pass null role_id to unassign."""
    user = await db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    if role_id is not None:
        role = await db.get(Role, role_id)
        if not role or not role.is_active:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")

    user.role_id = role_id
    await db.flush()
    await db.refresh(user)

    return {
        "user_id": str(user.id),
        "email": user.email,
        "role_id": str(user.role_id) if user.role_id else None,
    }


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def _build_credentials_dict(creds: dict[str, str] | None) -> dict | None:
    if not creds:
        return None
    return {
        "access_key": creds.get("access_key", ""),
        "secret_key": creds.get("secret_key", ""),
        **({"role_arn": creds["role_arn"]} if "role_arn" in creds else {}),
    }

import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.models.role import Role
from app.models.vpc_canvas import VpcCanvas
from app.schemas.canvas import CanvasCreate, CanvasUpdate, CanvasResponse
from app.api.v1.deps import get_current_user
from app.models.user import User

router = APIRouter(prefix="/canvases", tags=["canvas"])


def _check_service_allowlist(role: Role | None, canvas_state: dict) -> None:
    """Raise 403 if the canvas contains resource types not in role's allowed_services."""
    if not role:
        return
    allowed = set(role.allowed_services or [])
    if not allowed:
        return  # Empty = no restriction (admin)
    nodes = canvas_state.get("nodes", [])
    violations: list[str] = []
    for node in nodes:
        rt = node.get("data", {}).get("resourceType", "")
        if rt and rt not in ("VPC", "SUBNET", "LABEL", "AZ", "") and rt.upper() not in allowed:
            violations.append(rt)
    if violations:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Your role is not allowed to use these services: {sorted(set(violations))}. "
                   f"Allowed: {sorted(allowed)}",
        )


async def _get_canvas_for_user(
    canvas_id: uuid.UUID, user: User, db: AsyncSession
) -> VpcCanvas:
    result = await db.execute(
        select(VpcCanvas)
        .where(VpcCanvas.id == canvas_id, VpcCanvas.role_id == user.role_id)
    )
    canvas = result.scalar_one_or_none()
    if not canvas:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Canvas not found")
    return canvas


@router.get("/", response_model=list[CanvasResponse])
async def list_canvases(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[VpcCanvas]:
    if not current_user.role_id:
        return []
    result = await db.execute(
        select(VpcCanvas)
        .where(VpcCanvas.role_id == current_user.role_id)
        .order_by(VpcCanvas.updated_at.desc())
    )
    return list(result.scalars().all())


@router.post("/", response_model=CanvasResponse, status_code=status.HTTP_201_CREATED)
async def create_canvas(
    data: CanvasCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> VpcCanvas:
    if not current_user.role_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No role assigned")

    role = await db.get(Role, current_user.role_id)
    if data.canvas_state:
        _check_service_allowlist(role, data.canvas_state)

    canvas = VpcCanvas(
        name=data.name,
        description=data.description,
        role_id=current_user.role_id,
        aws_region=data.aws_region,
        vpc_cidr=data.vpc_cidr,
        canvas_state=data.canvas_state,
    )
    db.add(canvas)
    await db.flush()
    await db.refresh(canvas)
    return canvas


@router.get("/{canvas_id}", response_model=CanvasResponse)
async def get_canvas(
    canvas_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> VpcCanvas:
    return await _get_canvas_for_user(canvas_id, current_user, db)


@router.patch("/{canvas_id}", response_model=CanvasResponse)
async def update_canvas(
    canvas_id: uuid.UUID,
    data: CanvasUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> VpcCanvas:
    canvas = await _get_canvas_for_user(canvas_id, current_user, db)

    if data.canvas_state is not None:
        role = await db.get(Role, current_user.role_id) if current_user.role_id else None
        _check_service_allowlist(role, data.canvas_state)
        canvas.is_dirty = True

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(canvas, field, value)

    await db.flush()
    await db.refresh(canvas)
    return canvas


@router.delete("/{canvas_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_canvas(
    canvas_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    canvas = await _get_canvas_for_user(canvas_id, current_user, db)
    await db.delete(canvas)
    await db.flush()

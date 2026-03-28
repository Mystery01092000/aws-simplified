import uuid
from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect, status
from sqlalchemy.ext.asyncio import AsyncSession
import redis.asyncio as aioredis

from app.core.config import settings
from app.core.database import get_db
from app.models.vpc_canvas import DeploymentLog, VpcCanvas
from app.schemas.canvas import DeployRequest, DeployResponse, DeploymentLogResponse
from app.api.v1.canvas import _get_canvas_for_user
from app.api.v1.deps import get_current_user, require_deploy_permission
from app.models.user import User
from app.services import terraform_service
from app.services.cost_service import estimate_canvas_cost
from app.tasks.terraform_tasks import run_terraform_deploy

router = APIRouter(prefix="/deploy", tags=["deploy"])

CHANNEL_PREFIX = "deploy"


@router.post("/{canvas_id}", response_model=DeployResponse)
async def trigger_deploy(
    canvas_id: uuid.UUID,
    request: DeployRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_deploy_permission),
) -> DeployResponse:
    """Trigger a terraform action for a canvas. Returns deployment ID for WebSocket tracking."""
    request.validate_action()

    canvas: VpcCanvas = await _get_canvas_for_user(canvas_id, current_user, db)

    # Generate and cache the HCL preview before starting
    role = canvas.role if canvas.role else None
    credentials = role.aws_credentials if role else None
    hcl = terraform_service.generate_hcl(
        canvas_state=canvas.canvas_state,
        project_name=canvas.name,
        vpc_cidr=canvas.vpc_cidr,
        region=canvas.aws_region,
        aws_credentials=credentials,
    )
    canvas.terraform_hcl = hcl

    # Create deployment log entry
    deployment = DeploymentLog(
        canvas_id=canvas_id,
        action=request.action,
        status="pending",
        terraform_hcl=hcl,
        initiated_by_id=current_user.id,
    )
    db.add(deployment)
    await db.flush()
    await db.refresh(deployment)

    # Enqueue Celery task
    task = run_terraform_deploy.delay(
        str(deployment.id),
        str(canvas_id),
        request.action,
    )
    deployment.celery_task_id = task.id
    await db.flush()

    return DeployResponse(
        deployment_id=deployment.id,
        canvas_id=canvas_id,
        action=request.action,
        status="pending",
        celery_task_id=task.id,
    )


@router.get("/{canvas_id}/preview-hcl")
async def preview_hcl(
    canvas_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    """Generate and return Terraform HCL without deploying."""
    canvas: VpcCanvas = await _get_canvas_for_user(canvas_id, current_user, db)
    role = canvas.role
    credentials = role.aws_credentials if role else None

    hcl = terraform_service.generate_hcl(
        canvas_state=canvas.canvas_state,
        project_name=canvas.name,
        vpc_cidr=canvas.vpc_cidr,
        region=canvas.aws_region,
        aws_credentials=credentials,
    )
    canvas.terraform_hcl = hcl
    await db.flush()

    return {"canvas_id": str(canvas_id), "hcl": hcl}


@router.get("/{canvas_id}/history", response_model=list[DeploymentLogResponse])
async def deployment_history(
    canvas_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[DeploymentLog]:
    from sqlalchemy import select
    canvas: VpcCanvas = await _get_canvas_for_user(canvas_id, current_user, db)
    result = await db.execute(
        select(DeploymentLog)
        .where(DeploymentLog.canvas_id == canvas_id)
        .order_by(DeploymentLog.created_at.desc())
        .limit(20)
    )
    return list(result.scalars().all())


@router.websocket("/ws/{canvas_id}")
async def deploy_websocket(websocket: WebSocket, canvas_id: str) -> None:
    """
    WebSocket endpoint for streaming live Terraform deployment logs.

    Connect before triggering a deploy to receive real-time output.
    Messages: {"type": "log"|"status", "line": "...", "ts": "..."}
    """
    await websocket.accept()
    channel = f"{CHANNEL_PREFIX}:{canvas_id}"

    redis_conn = aioredis.from_url(settings.redis_url, decode_responses=True)
    pubsub = redis_conn.pubsub()
    await pubsub.subscribe(channel)

    try:
        async for message in pubsub.listen():
            if message["type"] == "message":
                await websocket.send_text(message["data"])
    except WebSocketDisconnect:
        pass
    finally:
        await pubsub.unsubscribe(channel)
        await redis_conn.aclose()

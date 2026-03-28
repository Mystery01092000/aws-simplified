import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel


class CanvasCreate(BaseModel):
    name: str
    description: str | None = None
    aws_region: str = "us-east-1"
    vpc_cidr: str = "10.0.0.0/16"
    canvas_state: dict[str, Any] = {}


class CanvasUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    aws_region: str | None = None
    vpc_cidr: str | None = None
    canvas_state: dict[str, Any] | None = None


class CanvasResponse(BaseModel):
    id: uuid.UUID
    name: str
    description: str | None
    role_id: uuid.UUID
    aws_region: str
    vpc_cidr: str
    canvas_state: dict
    terraform_hcl: str | None
    is_deployed: bool
    is_dirty: bool
    last_deployed_at: datetime | None
    estimated_monthly_cost: float
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DeployRequest(BaseModel):
    action: str  # "plan" | "apply" | "destroy"

    def validate_action(self) -> None:
        if self.action not in ("plan", "apply", "destroy"):
            raise ValueError("action must be 'plan', 'apply', or 'destroy'")


class DeployResponse(BaseModel):
    deployment_id: uuid.UUID
    canvas_id: uuid.UUID
    action: str
    status: str
    celery_task_id: str | None


class DeploymentLogResponse(BaseModel):
    id: uuid.UUID
    canvas_id: uuid.UUID
    action: str
    status: str
    log_output: str | None
    created_at: datetime
    finished_at: datetime | None

    model_config = {"from_attributes": True}

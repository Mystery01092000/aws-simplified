import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class VpcCanvas(Base):
    __tablename__ = "vpc_canvases"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)

    role_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("roles.id", ondelete="CASCADE"), nullable=False
    )

    # AWS context
    aws_region: Mapped[str] = mapped_column(String(30), default="us-east-1")
    vpc_cidr: Mapped[str] = mapped_column(String(20), default="10.0.0.0/16")

    # Full React Flow canvas state: {nodes: [...], edges: [...], viewport: {...}}
    canvas_state: Mapped[dict] = mapped_column(JSONB, default=dict)

    # Last generated Terraform HCL (cached)
    terraform_hcl: Mapped[str | None] = mapped_column(Text)

    # Deployment status
    is_deployed: Mapped[bool] = mapped_column(Boolean, default=False)
    is_dirty: Mapped[bool] = mapped_column(Boolean, default=True)  # Canvas changed since last deploy
    last_deployed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    # Total estimated monthly cost in USD
    estimated_monthly_cost: Mapped[float] = mapped_column(Float, default=0.0)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Relationships
    role: Mapped["Role"] = relationship("Role", back_populates="canvases")
    deployments: Mapped[list["DeploymentLog"]] = relationship(
        "DeploymentLog", back_populates="canvas", order_by="DeploymentLog.created_at.desc()"
    )

    def __repr__(self) -> str:
        return f"<VpcCanvas name={self.name} region={self.aws_region}>"


class DeploymentLog(Base):
    __tablename__ = "deployment_logs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    canvas_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("vpc_canvases.id", ondelete="CASCADE"), nullable=False
    )
    action: Mapped[str] = mapped_column(String(20))  # "plan" | "apply" | "destroy"
    status: Mapped[str] = mapped_column(String(20), default="pending")  # pending|running|success|failed
    log_output: Mapped[str | None] = mapped_column(Text)
    terraform_hcl: Mapped[str | None] = mapped_column(Text)  # HCL snapshot at deploy time
    celery_task_id: Mapped[str | None] = mapped_column(String(255))
    initiated_by_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    # Relationships
    canvas: Mapped["VpcCanvas"] = relationship("VpcCanvas", back_populates="deployments")

    def __repr__(self) -> str:
        return f"<DeploymentLog canvas={self.canvas_id} action={self.action} status={self.status}>"


# Forward reference fix
from app.models.role import Role  # noqa: E402, F401

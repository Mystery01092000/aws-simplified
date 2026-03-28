import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Role(Base):
    __tablename__ = "roles"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text)

    # AWS configuration
    aws_account_id: Mapped[str | None] = mapped_column(String(12))
    aws_region: Mapped[str] = mapped_column(String(30), default="us-east-1")
    # Encrypted AWS credentials — stored as JSON with encrypted values
    aws_credentials: Mapped[dict | None] = mapped_column(JSONB)

    # IAM policies attached to this role
    # List of {"type": "managed"|"inline", "arn": "...", "document": {...}}
    iam_policies: Mapped[list] = mapped_column(JSONB, default=list)

    # AWS services this role is allowed to create/manage
    # e.g. ["EC2", "RDS", "S3", "LAMBDA"]  — empty list = no restrictions (admin)
    allowed_services: Mapped[list] = mapped_column(JSONB, default=list)

    # Terraform remote state backend (S3 + DynamoDB)
    # Set via POST /admin/roles/{id}/setup-state-backend
    terraform_state_bucket: Mapped[str | None] = mapped_column(String(255))
    terraform_lock_table: Mapped[str | None] = mapped_column(String(255))

    # App-level permission flags
    # e.g. {"can_deploy": true, "can_manage_roles": false, "can_view_cost": true}
    permissions: Mapped[dict] = mapped_column(JSONB, default=dict)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Relationships
    users: Mapped[list["User"]] = relationship("User", back_populates="role")
    canvases: Mapped[list["VpcCanvas"]] = relationship("VpcCanvas", back_populates="role")

    def __repr__(self) -> str:
        return f"<Role name={self.name}>"

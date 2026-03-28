"""initial schema with terraform remote state backend fields

Revision ID: 001
Revises:
Create Date: 2026-03-22
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # roles table
    op.create_table(
        "roles",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(100), nullable=False, unique=True, index=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("aws_account_id", sa.String(12), nullable=True),
        sa.Column("aws_region", sa.String(30), nullable=False, server_default="us-east-1"),
        sa.Column("aws_credentials", postgresql.JSONB(), nullable=True),
        sa.Column("iam_policies", postgresql.JSONB(), nullable=False, server_default="[]"),
        sa.Column("allowed_services", postgresql.JSONB(), nullable=False, server_default="[]"),
        sa.Column("terraform_state_bucket", sa.String(255), nullable=True),
        sa.Column("terraform_lock_table", sa.String(255), nullable=True),
        sa.Column("permissions", postgresql.JSONB(), nullable=False, server_default="{}"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    # users table
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("email", sa.String(255), nullable=False, unique=True, index=True),
        sa.Column("hashed_password", sa.String(255), nullable=False),
        sa.Column("full_name", sa.String(255), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column(
            "role_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("roles.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    # vpc_canvases table
    op.create_table(
        "vpc_canvases",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column(
            "role_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("roles.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("canvas_state", postgresql.JSONB(), nullable=False, server_default="{}"),
        sa.Column("terraform_hcl", sa.Text(), nullable=True),
        sa.Column("vpc_cidr", sa.String(20), nullable=False, server_default="10.0.0.0/16"),
        sa.Column("aws_region", sa.String(30), nullable=False, server_default="us-east-1"),
        sa.Column("is_deployed", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("is_dirty", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("estimated_monthly_cost", sa.Float(), nullable=False, server_default="0.0"),
        sa.Column("last_deployed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_vpc_canvases_role_id", "vpc_canvases", ["role_id"])

    # deployment_logs table
    op.create_table(
        "deployment_logs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "canvas_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("vpc_canvases.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("action", sa.String(20), nullable=False),  # plan|apply|destroy
        sa.Column("status", sa.String(20), nullable=False, server_default="pending"),
        sa.Column("log_output", sa.Text(), nullable=True),
        sa.Column("terraform_hcl", sa.Text(), nullable=True),
        sa.Column("celery_task_id", sa.String(255), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_deployment_logs_canvas_id", "deployment_logs", ["canvas_id"])


def downgrade() -> None:
    op.drop_table("deployment_logs")
    op.drop_table("vpc_canvases")
    op.drop_table("users")
    op.drop_table("roles")

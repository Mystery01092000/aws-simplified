"""
Celery tasks for Terraform execution.

Each task:
1. Writes generated HCL to a workspace directory
2. Runs terraform init / plan / apply / destroy via subprocess
3. Streams log output line-by-line to Redis pub/sub channel
4. Updates the DeploymentLog row in the database when complete
"""

import json
import os
import subprocess
import uuid
from datetime import datetime, timezone
from pathlib import Path

import redis
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings
from app.models.vpc_canvas import DeploymentLog, VpcCanvas
from app.services import terraform_service
from app.workers.celery_app import celery_app

# Synchronous DB session for Celery tasks (Celery workers are sync)
sync_engine = create_engine(settings.database_url_sync, pool_pre_ping=True)
SyncSession = sessionmaker(bind=sync_engine)

redis_client = redis.from_url(settings.redis_url, decode_responses=True)

CHANNEL_PREFIX = "deploy"


def _publish(canvas_id: str, msg_type: str, **kwargs: object) -> None:
    payload = json.dumps({"type": msg_type, "ts": datetime.now(timezone.utc).isoformat(), **kwargs})
    redis_client.publish(f"{CHANNEL_PREFIX}:{canvas_id}", payload)


def _run_terraform_command(cmd: list[str], cwd: str, canvas_id: str) -> int:
    """Run a terraform command, streaming stdout line-by-line to Redis."""
    process = subprocess.Popen(
        cmd,
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        env={**os.environ, "TF_IN_AUTOMATION": "1", "TF_CLI_ARGS": "-no-color"},
    )
    for line in process.stdout:  # type: ignore[union-attr]
        stripped = line.rstrip()
        if stripped:
            _publish(canvas_id, "log", line=stripped)
    return process.wait()


@celery_app.task(bind=True, name="terraform.deploy")
def run_terraform_deploy(
    self,
    deployment_id: str,
    canvas_id: str,
    action: str,
) -> dict:
    """
    Execute a terraform action for a canvas deployment.

    Args:
        deployment_id: UUID of the DeploymentLog row
        canvas_id: UUID of the VpcCanvas
        action: "plan" | "apply" | "destroy"
    """
    workspace_dir = str(Path(settings.terraform_workspaces_dir) / canvas_id)

    with SyncSession() as db:
        deployment: DeploymentLog | None = db.get(DeploymentLog, uuid.UUID(deployment_id))
        canvas: VpcCanvas | None = db.get(VpcCanvas, uuid.UUID(canvas_id))

        if not deployment or not canvas:
            return {"status": "error", "detail": "Deployment or canvas not found"}

        deployment.status = "running"
        db.commit()

    _publish(canvas_id, "status", status="running", action=action)

    try:
        # --- Write HCL to workspace ---
        with SyncSession() as db:
            canvas = db.get(VpcCanvas, uuid.UUID(canvas_id))
            role = canvas.role if canvas else None
            credentials = role.aws_credentials if role else None
            state_bucket = role.terraform_state_bucket if role else None
            lock_table = role.terraform_lock_table if role else None
            canvas_state = canvas.canvas_state if canvas else {}
            canvas_name = canvas.name if canvas else canvas_id
            vpc_cidr = canvas.vpc_cidr if canvas else "10.0.0.0/16"
            region = canvas.aws_region if canvas else "us-east-1"

        hcl = terraform_service.generate_hcl(
            canvas_state=canvas_state,
            project_name=canvas_name,
            vpc_cidr=vpc_cidr,
            region=region,
            aws_credentials=credentials,
        )
        terraform_service.write_workspace(
            workspace_dir,
            hcl,
            state_bucket=state_bucket,
            lock_table=lock_table,
            canvas_id=canvas_id,
            region=region,
        )

        # --- terraform init ---
        # Use -migrate-state when a remote backend is configured so that any
        # existing local state is uploaded to S3 on first run.
        _publish(canvas_id, "log", line="→ Running terraform init...")
        init_flags = ["-migrate-state", "-force-copy"] if state_bucket else ["-reconfigure"]
        rc = _run_terraform_command(
            [settings.terraform_bin, "init", *init_flags],
            cwd=workspace_dir,
            canvas_id=canvas_id,
        )
        if rc != 0:
            raise RuntimeError(f"terraform init failed (exit {rc})")

        # --- terraform plan / apply / destroy ---
        if action == "plan":
            tf_cmd = [settings.terraform_bin, "plan"]
        elif action == "apply":
            tf_cmd = [settings.terraform_bin, "apply", "-auto-approve"]
        elif action == "destroy":
            tf_cmd = [settings.terraform_bin, "destroy", "-auto-approve"]
        else:
            raise ValueError(f"Unknown action: {action}")

        _publish(canvas_id, "log", line=f"→ Running terraform {action}...")
        rc = _run_terraform_command(tf_cmd, cwd=workspace_dir, canvas_id=canvas_id)

        if rc != 0:
            raise RuntimeError(f"terraform {action} failed (exit {rc})")

        final_status = "success"
        _publish(canvas_id, "status", status="success", action=action)

        # Update canvas deployed state
        with SyncSession() as db:
            canvas = db.get(VpcCanvas, uuid.UUID(canvas_id))
            if canvas and action == "apply":
                canvas.is_deployed = True
                canvas.is_dirty = False
                canvas.last_deployed_at = datetime.now(timezone.utc)
            elif canvas and action == "destroy":
                canvas.is_deployed = False
            db.commit()

    except Exception as exc:
        final_status = "failed"
        _publish(canvas_id, "log", line=f"✗ Error: {exc}")
        _publish(canvas_id, "status", status="failed", action=action, error=str(exc))

    finally:
        now = datetime.now(timezone.utc)
        with SyncSession() as db:
            deployment = db.get(DeploymentLog, uuid.UUID(deployment_id))
            if deployment:
                deployment.status = final_status
                deployment.finished_at = now
                deployment.terraform_hcl = hcl if "hcl" in dir() else None
                db.commit()

    return {"status": final_status, "action": action}

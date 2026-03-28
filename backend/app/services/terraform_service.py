"""
Terraform HCL generator.

Converts a React Flow canvas state (nodes + edges) into Terraform HCL
using Jinja2 templates. One file per resource type is generated, then
assembled into a single workspace directory ready for `terraform apply`.
"""

import ipaddress
import os
import re
from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader, select_autoescape

TEMPLATES_DIR = Path(__file__).parent.parent.parent / "terraform" / "templates"

_jinja_env = Environment(
    loader=FileSystemLoader(str(TEMPLATES_DIR)),
    autoescape=select_autoescape(enabled_extensions=()),
    trim_blocks=True,
    lstrip_blocks=True,
)

_RESOURCE_TEMPLATE_MAP: dict[str, str] = {
    # Compute
    "EC2": "ec2.tf.j2",
    "LAMBDA": "lambda.tf.j2",
    "ECS": "ecs.tf.j2",
    "EKS": "eks.tf.j2",
    "ASG": "asg.tf.j2",
    # Storage
    "S3": "s3.tf.j2",
    "EBS": "ebs.tf.j2",
    # Container Registry
    "ECR": "ecr.tf.j2",
    # Database
    "RDS": "rds.tf.j2",
    "DYNAMODB": "dynamodb.tf.j2",
    "ELASTICACHE": "elasticache.tf.j2",
    "OPENSEARCH": "opensearch.tf.j2",
    "ELASTICSEARCH": "opensearch.tf.j2",  # alias
    # Network
    "ALB": "alb.tf.j2",
    "NLB": "nlb.tf.j2",
    "NAT_GATEWAY": "nat_gateway.tf.j2",
    "NATGATEWAY": "nat_gateway.tf.j2",
    "CLOUDFRONT": "cloudfront.tf.j2",
    "ROUTE53": "route53.tf.j2",
    "WAF": "waf.tf.j2",
    # API
    "API_GATEWAY": "api_gateway.tf.j2",
    "APIGATEWAY": "api_gateway.tf.j2",
    # Messaging & Streaming
    "SQS": "sqs.tf.j2",
    "SNS": "sns.tf.j2",
    "KINESIS": "kinesis.tf.j2",
    "MSK": "msk.tf.j2",
    "EVENTBRIDGE": "eventbridge.tf.j2",
    # Auth
    "COGNITO": "cognito.tf.j2",
    # Secrets
    "SECRETS_MANAGER": "secrets_manager.tf.j2",
    "SECRETSMANAGER": "secrets_manager.tf.j2",
    # Orchestration
    "STEP_FUNCTIONS": "step_functions.tf.j2",
    "STEPFUNCTIONS": "step_functions.tf.j2",
    # Observability
    "CLOUDWATCH": "cloudwatch.tf.j2",
    # Security
    "SECURITY_GROUP": "security_group.tf.j2",
    "SECURITYGROUP": "security_group.tf.j2",
    "KMS": "kms.tf.j2",
}


def _sanitize_name(name: str) -> str:
    """Convert arbitrary label to a valid Terraform identifier."""
    name = re.sub(r"[^a-zA-Z0-9_-]", "_", name.lower())
    if name and name[0].isdigit():
        name = "r_" + name
    return name or "resource"


def _derive_subnets(vpc_cidr: str, num_subnets: int = 2) -> list[dict]:
    """Auto-generate subnet CIDRs from the VPC CIDR block."""
    try:
        network = ipaddress.IPv4Network(vpc_cidr, strict=False)
        subnets = list(network.subnets(new_prefix=min(network.prefixlen + 4, 28)))
        azs = ["us-east-1a", "us-east-1b", "us-east-1c", "us-east-1d"]
        return [
            {
                "name": f"subnet_public_{i + 1}",
                "cidr": str(subnets[i]),
                "az": azs[i % len(azs)],
            }
            for i in range(min(num_subnets, len(subnets)))
        ]
    except ValueError:
        return [{"name": "subnet_public_1", "cidr": "10.0.1.0/24", "az": "us-east-1a"}]


def _extract_subnets_from_canvas(canvas_state: dict) -> list[dict]:
    """Extract subnet nodes from canvas; fall back to auto-generated subnets."""
    nodes = canvas_state.get("nodes", [])
    subnet_nodes = [
        n for n in nodes
        if n.get("data", {}).get("resourceType", "").upper() in ("SUBNET",)
    ]
    if subnet_nodes:
        return [
            {
                "name": _sanitize_name(n.get("data", {}).get("label", f"subnet_{i}")),
                "cidr": n.get("data", {}).get("config", {}).get("cidr", f"10.0.{i + 1}.0/24"),
                "az": n.get("data", {}).get("config", {}).get("az", "us-east-1a"),
            }
            for i, n in enumerate(subnet_nodes)
        ]
    return _derive_subnets(canvas_state.get("vpc_cidr", "10.0.0.0/16"))


def generate_hcl(
    canvas_state: dict[str, Any],
    project_name: str,
    vpc_cidr: str,
    region: str,
    aws_credentials: dict[str, str] | None,
) -> str:
    """
    Generate a single concatenated HCL string from the canvas state.

    Returns the full Terraform configuration as a string.
    """
    blocks: list[str] = []

    # --- Provider ---
    provider_tpl = _jinja_env.get_template("provider.tf.j2")
    creds = aws_credentials or {}
    blocks.append(
        provider_tpl.render(
            aws_access_key=creds.get("access_key", ""),
            aws_secret_key=creds.get("secret_key", ""),
            region=region,
        )
    )

    # --- VPC + Subnets ---
    subnets = _extract_subnets_from_canvas(canvas_state)
    vpc_tpl = _jinja_env.get_template("vpc.tf.j2")
    blocks.append(vpc_tpl.render(vpc_cidr=vpc_cidr, project_name=project_name, subnets=subnets))

    # --- Resource nodes ---
    nodes = canvas_state.get("nodes", [])
    subnet_names = [s["name"] for s in subnets]

    for node in nodes:
        data = node.get("data", {})
        resource_type = data.get("resourceType", "").upper()
        template_name = _RESOURCE_TEMPLATE_MAP.get(resource_type)
        if not template_name:
            continue  # Skip non-resource nodes (VPC, subnet, label…)

        resource_name = _sanitize_name(data.get("label", node.get("id", "resource")))
        config = data.get("config", {})

        tpl = _jinja_env.get_template(template_name)
        rendered = tpl.render(
            resource_name=resource_name,
            config=config,
            subnet_ids=subnet_names,
            environment="production",
        )
        blocks.append(rendered)

    return "\n\n".join(blocks)


def write_workspace(
    workspace_dir: str,
    hcl_content: str,
    state_bucket: str | None = None,
    lock_table: str | None = None,
    canvas_id: str | None = None,
    region: str = "us-east-1",
) -> None:
    """
    Write the generated HCL to a workspace directory.

    Creates:
    - main.tf       — provider + resources
    - backend.tf    — S3 remote state config (only if state_bucket is provided)
    """
    path = Path(workspace_dir)
    path.mkdir(parents=True, exist_ok=True)
    (path / "main.tf").write_text(hcl_content, encoding="utf-8")

    if state_bucket and lock_table and canvas_id:
        backend_tpl = _jinja_env.get_template("backend.tf.j2")
        backend_hcl = backend_tpl.render(
            state_bucket=state_bucket,
            canvas_id=canvas_id,
            region=region,
            lock_table=lock_table,
        )
        (path / "backend.tf").write_text(backend_hcl, encoding="utf-8")
    else:
        # Remove stale backend.tf if state backend was removed
        backend_file = path / "backend.tf"
        if backend_file.exists():
            backend_file.unlink()

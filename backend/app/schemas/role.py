import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, field_validator

# All supported service types — matches terraform template keys
SUPPORTED_SERVICES = {
    # Compute
    "EC2", "LAMBDA", "ECS", "EKS", "ASG",
    # Storage
    "S3", "EBS",
    # Container
    "ECR",
    # Database
    "RDS", "DYNAMODB", "ELASTICACHE", "OPENSEARCH",
    # Network
    "ALB", "NLB", "NAT_GATEWAY", "CLOUDFRONT", "ROUTE53", "WAF",
    # API
    "API_GATEWAY",
    # Messaging & Streaming
    "SQS", "SNS", "KINESIS", "MSK", "EVENTBRIDGE",
    # Auth
    "COGNITO",
    # Secrets & Config
    "SECRETS_MANAGER",
    # Orchestration
    "STEP_FUNCTIONS",
    # Observability
    "CLOUDWATCH",
    # Security
    "SECURITY_GROUP", "KMS",
}


class IamPolicyItem(BaseModel):
    type: str  # "managed" | "inline"
    arn: str | None = None
    name: str | None = None
    document: dict[str, Any] | None = None


class RoleCreate(BaseModel):
    name: str
    description: str | None = None
    aws_account_id: str | None = None
    aws_region: str = "us-east-1"
    # Credentials stored as JSON; access_key + secret_key for Terraform
    aws_credentials: dict[str, str] | None = None
    iam_policies: list[IamPolicyItem] = []
    # Which AWS service types this role may create/manage
    allowed_services: list[str] = []
    permissions: dict[str, bool] = {}

    @field_validator("name")
    @classmethod
    def name_no_spaces(cls, v: str) -> str:
        return v.strip().lower().replace(" ", "-")

    @field_validator("aws_account_id")
    @classmethod
    def validate_account_id(cls, v: str | None) -> str | None:
        if v and not v.isdigit():
            raise ValueError("AWS account ID must be numeric")
        return v

    @field_validator("allowed_services")
    @classmethod
    def validate_services(cls, v: list[str]) -> list[str]:
        uppercased = [s.upper().replace("-", "_") for s in v]
        unknown = set(uppercased) - SUPPORTED_SERVICES
        if unknown:
            raise ValueError(f"Unsupported service types: {unknown}. Supported: {SUPPORTED_SERVICES}")
        return uppercased


class RoleUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    aws_account_id: str | None = None
    aws_region: str | None = None
    aws_credentials: dict[str, str] | None = None
    iam_policies: list[IamPolicyItem] | None = None
    allowed_services: list[str] | None = None
    permissions: dict[str, bool] | None = None
    is_active: bool | None = None

    @field_validator("allowed_services")
    @classmethod
    def validate_services(cls, v: list[str] | None) -> list[str] | None:
        if v is None:
            return v
        uppercased = [s.upper().replace("-", "_") for s in v]
        unknown = set(uppercased) - SUPPORTED_SERVICES
        if unknown:
            raise ValueError(f"Unsupported service types: {unknown}")
        return uppercased


class RoleCredentialsUpdate(BaseModel):
    """Dedicated schema for updating AWS credentials without touching other fields."""
    aws_access_key: str
    aws_secret_key: str
    aws_account_id: str | None = None
    aws_region: str | None = None
    # Optional: ARN of an existing AWS IAM role to assume (instead of access key auth)
    aws_role_arn: str | None = None

    @field_validator("aws_access_key")
    @classmethod
    def validate_access_key(cls, v: str) -> str:
        v = v.strip()
        if not v.startswith("AKIA") and not v.startswith("ASIA"):
            raise ValueError("Access key must start with AKIA or ASIA")
        if len(v) != 20:
            raise ValueError("Access key must be 20 characters")
        return v

    @field_validator("aws_secret_key")
    @classmethod
    def validate_secret_key(cls, v: str) -> str:
        if len(v) < 40:
            raise ValueError("Secret key must be at least 40 characters")
        return v


class RoleResponse(BaseModel):
    id: uuid.UUID
    name: str
    description: str | None
    aws_account_id: str | None
    aws_region: str
    iam_policies: list[dict]
    allowed_services: list[str]
    permissions: dict
    is_active: bool
    # Never expose credentials in response
    has_credentials: bool = False
    # Remote state backend
    state_backend_configured: bool = False
    terraform_state_bucket: str | None = None
    terraform_lock_table: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

    @classmethod
    def from_orm_safe(cls, role: Any) -> "RoleResponse":
        return cls(
            id=role.id,
            name=role.name,
            description=role.description,
            aws_account_id=role.aws_account_id,
            aws_region=role.aws_region,
            iam_policies=role.iam_policies or [],
            allowed_services=role.allowed_services or [],
            permissions=role.permissions or {},
            is_active=role.is_active,
            has_credentials=bool(role.aws_credentials),
            state_backend_configured=bool(role.terraform_state_bucket),
            terraform_state_bucket=role.terraform_state_bucket,
            terraform_lock_table=role.terraform_lock_table,
            created_at=role.created_at,
            updated_at=role.updated_at,
        )

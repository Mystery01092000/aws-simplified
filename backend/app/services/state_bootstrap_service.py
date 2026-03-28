"""
Terraform remote state bootstrap service.

Creates an S3 bucket (for state storage) and a DynamoDB table (for state locking)
in the role's AWS account using the role's own AWS credentials.

Each role gets:
  - S3 bucket: cloudforge-state-{account_id}-{region}
  - DynamoDB table: cloudforge-locks-{account_id}
"""

import logging

import boto3
from botocore.exceptions import ClientError

logger = logging.getLogger(__name__)

_LOCK_TABLE_BILLING_MODE = "PAY_PER_REQUEST"
_STATE_KEY_PREFIX = "cloudforge"


def _make_bucket_name(aws_account_id: str, region: str) -> str:
    # S3 bucket names must be globally unique, lowercase, 3-63 chars
    account_suffix = (aws_account_id or "shared")[-8:]
    return f"cloudforge-state-{account_suffix}-{region}"


def _make_lock_table_name(aws_account_id: str) -> str:
    account_suffix = (aws_account_id or "shared")[-8:]
    return f"cloudforge-locks-{account_suffix}"


def _boto_session(credentials: dict, region: str) -> boto3.Session:
    return boto3.Session(
        aws_access_key_id=credentials["access_key"],
        aws_secret_access_key=credentials["secret_key"],
        region_name=region,
    )


def bootstrap_state_backend(
    credentials: dict,
    aws_account_id: str,
    region: str,
) -> dict[str, str]:
    """
    Create the S3 bucket and DynamoDB table required for Terraform remote state.

    Returns:
        {"state_bucket": <name>, "lock_table": <name>}

    Raises:
        RuntimeError: if AWS API calls fail.
    """
    bucket_name = _make_bucket_name(aws_account_id, region)
    table_name = _make_lock_table_name(aws_account_id)

    session = _boto_session(credentials, region)

    _ensure_s3_bucket(session, bucket_name, region)
    _ensure_dynamodb_table(session, table_name, region)

    logger.info("State backend ready: bucket=%s table=%s", bucket_name, table_name)
    return {"state_bucket": bucket_name, "lock_table": table_name}


def _ensure_s3_bucket(session: boto3.Session, bucket_name: str, region: str) -> None:
    s3 = session.client("s3", region_name=region)

    try:
        if region == "us-east-1":
            s3.create_bucket(Bucket=bucket_name)
        else:
            s3.create_bucket(
                Bucket=bucket_name,
                CreateBucketConfiguration={"LocationConstraint": region},
            )
        logger.info("Created S3 bucket: %s", bucket_name)
    except ClientError as e:
        code = e.response["Error"]["Code"]
        if code in ("BucketAlreadyOwnedByYou", "BucketAlreadyExists"):
            logger.info("S3 bucket already exists: %s", bucket_name)
        else:
            raise RuntimeError(f"Failed to create S3 bucket '{bucket_name}': {e}") from e

    # Enable versioning so state files can be recovered
    try:
        s3.put_bucket_versioning(
            Bucket=bucket_name,
            VersioningConfiguration={"Status": "Enabled"},
        )
    except ClientError as e:
        logger.warning("Could not enable versioning on %s: %s", bucket_name, e)

    # Block all public access
    try:
        s3.put_public_access_block(
            Bucket=bucket_name,
            PublicAccessBlockConfiguration={
                "BlockPublicAcls": True,
                "IgnorePublicAcls": True,
                "BlockPublicPolicy": True,
                "RestrictPublicBuckets": True,
            },
        )
    except ClientError as e:
        logger.warning("Could not set public access block on %s: %s", bucket_name, e)

    # Enable server-side encryption
    try:
        s3.put_bucket_encryption(
            Bucket=bucket_name,
            ServerSideEncryptionConfiguration={
                "Rules": [
                    {
                        "ApplyServerSideEncryptionByDefault": {
                            "SSEAlgorithm": "AES256"
                        }
                    }
                ]
            },
        )
    except ClientError as e:
        logger.warning("Could not enable encryption on %s: %s", bucket_name, e)


def _ensure_dynamodb_table(session: boto3.Session, table_name: str, region: str) -> None:
    dynamodb = session.client("dynamodb", region_name=region)

    try:
        dynamodb.create_table(
            TableName=table_name,
            KeySchema=[{"AttributeName": "LockID", "KeyType": "HASH"}],
            AttributeDefinitions=[{"AttributeName": "LockID", "AttributeType": "S"}],
            BillingMode=_LOCK_TABLE_BILLING_MODE,
        )
        logger.info("Created DynamoDB lock table: %s", table_name)

        # Wait until table is active
        waiter = dynamodb.get_waiter("table_exists")
        waiter.wait(TableName=table_name)
    except ClientError as e:
        code = e.response["Error"]["Code"]
        if code == "ResourceInUseException":
            logger.info("DynamoDB lock table already exists: %s", table_name)
        else:
            raise RuntimeError(
                f"Failed to create DynamoDB table '{table_name}': {e}"
            ) from e

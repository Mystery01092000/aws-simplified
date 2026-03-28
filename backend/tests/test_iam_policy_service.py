import json
import pytest
from app.services.iam_policy_service import (
    generate_iam_policy,
    generate_policy_json,
    generate_setup_steps,
    SERVICE_IAM_ACTIONS,
)


def test_policy_has_correct_version():
    policy = generate_iam_policy(["EC2"])
    assert policy["Version"] == "2012-10-17"


def test_policy_statements_not_empty():
    policy = generate_iam_policy(["EC2", "S3"])
    assert len(policy["Statement"]) > 0


def test_policy_includes_ec2_actions_for_ec2_service():
    policy = generate_iam_policy(["EC2"])
    all_actions = {a for stmt in policy["Statement"] for a in stmt["Action"]}
    assert "ec2:RunInstances" in all_actions
    assert "ec2:TerminateInstances" in all_actions


def test_policy_includes_s3_actions_for_s3_service():
    policy = generate_iam_policy(["S3"])
    all_actions = {a for stmt in policy["Statement"] for a in stmt["Action"]}
    assert "s3:CreateBucket" in all_actions
    assert "s3:DeleteBucket" in all_actions


def test_policy_always_includes_vpc_actions():
    # VPC is always required for Terraform
    policy = generate_iam_policy(["EC2"])
    all_actions = {a for stmt in policy["Statement"] for a in stmt["Action"]}
    assert "ec2:CreateVpc" in all_actions


def test_policy_always_includes_terraform_state_actions():
    policy = generate_iam_policy(["S3"])
    all_actions = {a for stmt in policy["Statement"] for a in stmt["Action"]}
    assert "sts:GetCallerIdentity" in all_actions


def test_policy_no_duplicate_actions():
    policy = generate_iam_policy(["EC2", "RDS", "S3", "LAMBDA"])
    for stmt in policy["Statement"]:
        assert len(stmt["Action"]) == len(set(stmt["Action"])), f"Duplicates in {stmt['Sid']}"


def test_policy_json_is_valid_json():
    json_str = generate_policy_json(["EC2", "S3"])
    parsed = json.loads(json_str)
    assert parsed["Version"] == "2012-10-17"


def test_all_services_have_at_least_one_action():
    for svc, actions in SERVICE_IAM_ACTIONS.items():
        assert len(actions) > 0, f"{svc} has no actions defined"


def test_setup_steps_returns_list():
    steps = generate_setup_steps("developer", ["EC2", "S3"])
    assert isinstance(steps, list)
    assert len(steps) >= 5


def test_setup_steps_contains_console_step():
    steps = generate_setup_steps("developer", ["EC2"])
    methods = [s["method"] for s in steps]
    assert "console" in methods


def test_setup_steps_contains_cli_step():
    steps = generate_setup_steps("developer", ["EC2"], aws_account_id="123456789012")
    cli = next((s for s in steps if s["method"] == "cli"), None)
    assert cli is not None
    assert "aws iam create-policy" in cli["description"]
    assert "123456789012" in cli["description"]


def test_setup_steps_role_name_in_policy_name():
    steps = generate_setup_steps("my-team", ["EC2"])
    all_text = " ".join(s["description"] for s in steps)
    assert "my-team" in all_text


def test_generate_policy_for_all_services():
    """Generate policy for every supported service — no KeyError should occur."""
    all_services = list(SERVICE_IAM_ACTIONS.keys())
    policy = generate_iam_policy(all_services)
    assert policy["Version"] == "2012-10-17"
    assert len(policy["Statement"]) > 0

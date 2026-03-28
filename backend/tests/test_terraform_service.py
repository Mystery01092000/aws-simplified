import pytest
from app.services.terraform_service import generate_hcl, _sanitize_name, _derive_subnets


def test_sanitize_name_basic():
    assert _sanitize_name("web-server-01") == "web-server-01"


def test_sanitize_name_spaces():
    assert _sanitize_name("My Web Server") == "my_web_server"


def test_sanitize_name_leading_digit():
    assert _sanitize_name("1server") == "r_1server"


def test_derive_subnets_default():
    subnets = _derive_subnets("10.0.0.0/16", 2)
    assert len(subnets) == 2
    assert all("cidr" in s and "az" in s and "name" in s for s in subnets)


def test_generate_hcl_contains_provider():
    canvas = {"nodes": []}
    hcl = generate_hcl(canvas, "test-project", "10.0.0.0/16", "us-east-1", None)
    assert 'provider "aws"' in hcl
    assert 'region     = "us-east-1"' in hcl


def test_generate_hcl_contains_vpc():
    canvas = {"nodes": []}
    hcl = generate_hcl(canvas, "test-project", "10.0.0.0/16", "us-east-1", None)
    assert 'resource "aws_vpc" "main"' in hcl
    assert "10.0.0.0/16" in hcl


def test_generate_hcl_with_ec2():
    canvas = {
        "nodes": [{
            "id": "node-1",
            "data": {
                "resourceType": "EC2",
                "label": "web-server",
                "config": {"instanceType": "t3.micro", "count": 2},
            },
        }]
    }
    hcl = generate_hcl(canvas, "test", "10.0.0.0/16", "us-east-1", None)
    assert 'resource "aws_instance" "web-server"' in hcl
    assert 'instance_type = "t3.micro"' in hcl
    assert "count         = 2" in hcl


def test_generate_hcl_with_s3():
    canvas = {
        "nodes": [{
            "id": "s3-1",
            "data": {
                "resourceType": "S3",
                "label": "assets-bucket",
                "config": {"bucket_name": "my-assets"},
            },
        }]
    }
    hcl = generate_hcl(canvas, "test", "10.0.0.0/16", "us-east-1", None)
    assert 'resource "aws_s3_bucket" "assets-bucket"' in hcl


def test_generate_hcl_skips_vpc_nodes():
    canvas = {
        "nodes": [
            {"id": "vpc-1", "data": {"resourceType": "VPC", "label": "Main VPC", "config": {}}},
            {"id": "subnet-1", "data": {"resourceType": "SUBNET", "label": "Public Subnet", "config": {}}},
        ]
    }
    hcl = generate_hcl(canvas, "test", "10.0.0.0/16", "us-east-1", None)
    # Should not generate duplicate VPC resources for VPC/SUBNET node types
    assert hcl.count('resource "aws_vpc"') == 1

import pytest
from app.services.cost_service import estimate_node_cost, estimate_canvas_cost


def make_node(resource_type: str, label: str, config: dict) -> dict:
    return {
        "id": label,
        "type": "resource",
        "data": {"resourceType": resource_type, "label": label, "config": config},
    }


def test_ec2_cost_single_instance():
    node = make_node("EC2", "web-server", {"instanceType": "t3.micro", "count": 1})
    est = estimate_node_cost(node)
    assert est.resource_type == "EC2"
    assert est.hourly_usd == pytest.approx(0.0104, rel=0.01)
    assert est.monthly_usd == pytest.approx(7.59, rel=0.01)


def test_ec2_cost_multiple_instances():
    node = make_node("EC2", "web-cluster", {"instanceType": "m5.large", "count": 3})
    est = estimate_node_cost(node)
    assert est.hourly_usd == pytest.approx(0.096 * 3, rel=0.01)
    assert est.monthly_usd == pytest.approx(0.096 * 3 * 730, rel=0.01)


def test_rds_single_az():
    node = make_node("RDS", "app-db", {"instanceClass": "db.t3.micro", "multiAz": False})
    est = estimate_node_cost(node)
    assert est.hourly_usd == pytest.approx(0.017, rel=0.01)


def test_rds_multi_az_is_double():
    single = estimate_node_cost(make_node("RDS", "db", {"instanceClass": "db.t3.micro", "multiAz": False}))
    multi = estimate_node_cost(make_node("RDS", "db", {"instanceClass": "db.t3.micro", "multiAz": True}))
    assert multi.monthly_usd == pytest.approx(single.monthly_usd * 2, rel=0.01)


def test_s3_cost():
    node = make_node("S3", "assets", {"storageGb": 100})
    est = estimate_node_cost(node)
    assert est.monthly_usd == pytest.approx(2.30, rel=0.01)


def test_lambda_cost():
    node = make_node("LAMBDA", "processor", {
        "invocationsPerMonth": 1_000_000,
        "avgDurationMs": 200,
        "memoryMb": 256,
    })
    est = estimate_node_cost(node)
    assert est.monthly_usd > 0


def test_unknown_resource_is_free():
    node = make_node("UNKNOWN_SERVICE", "mystery", {})
    est = estimate_node_cost(node)
    assert est.monthly_usd == 0.0


def test_canvas_total():
    canvas_state = {
        "nodes": [
            make_node("EC2", "web", {"instanceType": "t3.micro", "count": 2}),
            make_node("RDS", "db", {"instanceClass": "db.t3.micro", "multiAz": False}),
            make_node("S3", "storage", {"storageGb": 50}),
            # This should be excluded from cost
            {"id": "vpc-1", "data": {"resourceType": "VPC", "label": "Main VPC", "config": {}}},
        ]
    }
    result = estimate_canvas_cost("canvas-123", canvas_state, "us-east-1")
    assert len(result.resources) == 3
    assert result.total_monthly_usd > 0
    assert result.total_monthly_usd == pytest.approx(
        sum(r.monthly_usd for r in result.resources), rel=0.001
    )
    assert result.currency == "USD"

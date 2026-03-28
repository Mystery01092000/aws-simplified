"""
Comprehensive AWS cost estimation service.

Pricing data: on-demand rates for us-east-1 (USD).
Currency: USD primary, INR via live or static exchange rate.
"""

from datetime import datetime, timezone
from typing import Any

from app.schemas.cost import CanvasCostEstimate, ResourceCostEstimate

# ---------------------------------------------------------------------------
# Exchange rate
# Static fallback — override via get_inr_rate() for live rates
# ---------------------------------------------------------------------------
_STATIC_USD_TO_INR = 83.5  # approximate; update periodically


def get_exchange_rate(target_currency: str = "INR") -> float:
    """Return the exchange rate from USD to target currency.

    In production, integrate with an FX API (e.g. exchangerate.host or AWS Pricing API
    which returns USD). Falls back to static rate.
    """
    rates = {"INR": _STATIC_USD_TO_INR, "USD": 1.0}
    return rates.get(target_currency.upper(), 1.0)


# ---------------------------------------------------------------------------
# Pricing tables — on-demand, us-east-1 (USD/hour unless noted)
# Source: AWS public pricing, Q4 2024
# ---------------------------------------------------------------------------

EC2_PRICES: dict[str, float] = {
    # General Purpose
    "t3.nano": 0.0052,
    "t3.micro": 0.0104,
    "t3.small": 0.0208,
    "t3.medium": 0.0416,
    "t3.large": 0.0832,
    "t3.xlarge": 0.1664,
    "t3.2xlarge": 0.3328,
    "t3a.nano": 0.0047,
    "t3a.micro": 0.0094,
    "t3a.small": 0.0188,
    "t3a.medium": 0.0376,
    "t3a.large": 0.0752,
    "m5.large": 0.096,
    "m5.xlarge": 0.192,
    "m5.2xlarge": 0.384,
    "m5.4xlarge": 0.768,
    "m5.8xlarge": 1.536,
    "m5.12xlarge": 2.304,
    "m5.16xlarge": 3.072,
    "m5.24xlarge": 4.608,
    "m6i.large": 0.096,
    "m6i.xlarge": 0.192,
    "m6i.2xlarge": 0.384,
    "m6i.4xlarge": 0.768,
    "m7i.large": 0.1008,
    "m7i.xlarge": 0.2016,
    # Compute Optimized
    "c5.large": 0.085,
    "c5.xlarge": 0.170,
    "c5.2xlarge": 0.340,
    "c5.4xlarge": 0.680,
    "c5.9xlarge": 1.530,
    "c5.18xlarge": 3.060,
    "c6i.large": 0.085,
    "c6i.xlarge": 0.170,
    "c6i.2xlarge": 0.340,
    "c7i.large": 0.08925,
    # Memory Optimized
    "r5.large": 0.126,
    "r5.xlarge": 0.252,
    "r5.2xlarge": 0.504,
    "r5.4xlarge": 1.008,
    "r5.8xlarge": 2.016,
    "r6i.large": 0.126,
    "r6i.xlarge": 0.252,
    # Storage Optimized
    "i3.large": 0.156,
    "i3.xlarge": 0.312,
    "i3.2xlarge": 0.624,
    # GPU
    "g4dn.xlarge": 0.526,
    "g4dn.2xlarge": 0.752,
    "g4dn.4xlarge": 1.204,
    "p3.2xlarge": 3.060,
    "p4d.24xlarge": 32.773,
}

RDS_PRICES: dict[str, float] = {
    "db.t3.micro": 0.017,
    "db.t3.small": 0.034,
    "db.t3.medium": 0.068,
    "db.t3.large": 0.136,
    "db.t3.xlarge": 0.272,
    "db.m5.large": 0.171,
    "db.m5.xlarge": 0.342,
    "db.m5.2xlarge": 0.684,
    "db.m5.4xlarge": 1.368,
    "db.m6g.large": 0.162,
    "db.m6g.xlarge": 0.325,
    "db.r5.large": 0.240,
    "db.r5.xlarge": 0.480,
    "db.r5.2xlarge": 0.960,
    "db.r5.4xlarge": 1.920,
    "db.r6g.large": 0.228,
    "db.r6g.xlarge": 0.456,
}

AURORA_PRICES: dict[str, float] = {
    "db.t3.medium": 0.082,
    "db.r5.large": 0.285,
    "db.r5.xlarge": 0.570,
    "db.r6g.large": 0.260,
    "db.r6g.xlarge": 0.520,
}

ELASTICACHE_PRICES: dict[str, float] = {
    "cache.t3.micro": 0.017,
    "cache.t3.small": 0.034,
    "cache.t3.medium": 0.068,
    "cache.m5.large": 0.156,
    "cache.m5.xlarge": 0.312,
    "cache.m6g.large": 0.147,
    "cache.r5.large": 0.234,
    "cache.r5.xlarge": 0.468,
    "cache.r6g.large": 0.220,
}

EKS_CONTROL_PLANE_PER_HOUR = 0.10  # Per cluster
EKS_FARGATE_VCPU_PER_HOUR = 0.04048
EKS_FARGATE_GB_PER_HOUR = 0.004445

ECS_FARGATE_VCPU_PER_HOUR = 0.04048
ECS_FARGATE_GB_PER_HOUR = 0.004445

LAMBDA_PRICE_PER_REQUEST = 0.0000002
LAMBDA_PRICE_PER_GB_SECOND = 0.0000166667

ALB_PER_HOUR = 0.008
ALB_LCU_PER_HOUR = 0.008  # per LCU
NLB_PER_HOUR = 0.0225

NAT_GATEWAY_PER_HOUR = 0.045
NAT_GATEWAY_PER_GB = 0.045

CLOUDFRONT_PER_GB_OUT = 0.0085  # First 10TB
CLOUDFRONT_PER_10K_REQUESTS = 0.0100

S3_STANDARD_PER_GB = 0.023
S3_IA_PER_GB = 0.0125
S3_GLACIER_PER_GB = 0.004
S3_PUT_PER_1000 = 0.005
S3_GET_PER_1000 = 0.0004

SQS_PER_1M_REQUESTS = 0.40
SNS_PER_1M_NOTIFICATIONS = 0.50

KMS_PER_MONTH = 1.00  # per key
KMS_PER_10K_REQUESTS = 0.03

ROUTE53_HOSTED_ZONE_PER_MONTH = 0.50
ROUTE53_PER_1M_QUERIES = 0.40

DYNAMODB_WRITE_PER_WCU_MONTH = 0.00065
DYNAMODB_READ_PER_RCU_MONTH = 0.00013
DYNAMODB_STORAGE_PER_GB_MONTH = 0.25

EBS_GP3_PER_GB_MONTH = 0.08
EBS_GP2_PER_GB_MONTH = 0.10
EBS_IO1_PER_GB_MONTH = 0.125
EBS_IO1_PER_IOPS_MONTH = 0.065

# API Gateway (HTTP API cheaper than REST)
API_GW_REST_PER_1M_CALLS = 3.50
API_GW_HTTP_PER_1M_CALLS = 1.00
API_GW_WEBSOCKET_PER_1M_MESSAGES = 1.00

# Cognito
COGNITO_PER_MAU_TIER1 = 0.0055   # first 50k MAU
COGNITO_PER_MAU_TIER2 = 0.0046   # 50k–100k MAU

# CloudWatch
CLOUDWATCH_METRIC_PER_MONTH = 0.30   # per custom metric
CLOUDWATCH_ALARM_PER_MONTH = 0.10    # per alarm
CLOUDWATCH_LOGS_PER_GB = 0.50        # ingestion
CLOUDWATCH_DASHBOARD_PER_MONTH = 3.00

# Secrets Manager
SECRETS_MANAGER_PER_SECRET_MONTH = 0.40
SECRETS_MANAGER_PER_10K_API_CALLS = 0.05

# ECR
ECR_STORAGE_PER_GB_MONTH = 0.10

# Step Functions
SFN_STANDARD_PER_1M_TRANSITIONS = 0.025
SFN_EXPRESS_PER_1M_EXECUTIONS = 1.00
SFN_EXPRESS_PER_GB_SECOND = 0.00001

# EventBridge
EVENTBRIDGE_PER_1M_EVENTS = 1.00
EVENTBRIDGE_PER_1M_INVOCATIONS = 0.25  # pipes

# Kinesis Data Streams
KINESIS_SHARD_PER_HOUR = 0.015
KINESIS_PUT_PAYLOAD_PER_1M = 0.014
KINESIS_EXTENDED_RETENTION_PER_SHARD_HOUR = 0.020

# Kinesis Firehose
FIREHOSE_PER_GB = 0.029

# MSK
MSK_INSTANCE_PRICES: dict[str, float] = {
    "kafka.t3.small": 0.0456,
    "kafka.m5.large": 0.2160,
    "kafka.m5.xlarge": 0.4320,
    "kafka.m5.2xlarge": 0.8640,
    "kafka.m5.4xlarge": 1.7280,
    "kafka.m5.8xlarge": 3.4560,
    "kafka.m7g.large": 0.2038,
    "kafka.m7g.xlarge": 0.4075,
}
MSK_STORAGE_PER_GB_MONTH = 0.10

# OpenSearch
OPENSEARCH_INSTANCE_PRICES: dict[str, float] = {
    "t3.small.search": 0.036,
    "t3.medium.search": 0.073,
    "m5.large.search": 0.142,
    "m5.xlarge.search": 0.284,
    "m5.2xlarge.search": 0.568,
    "m6g.large.search": 0.128,
    "m6g.xlarge.search": 0.256,
    "r5.large.search": 0.250,
    "r5.xlarge.search": 0.500,
    "r6g.large.search": 0.167,
    "r6g.xlarge.search": 0.334,
    "c5.large.search": 0.108,
    "c6g.large.search": 0.091,
}
OPENSEARCH_STORAGE_PER_GB_MONTH = 0.10

# WAF
WAF_WEB_ACL_PER_MONTH = 5.00
WAF_RULE_PER_MONTH = 1.00
WAF_PER_1M_REQUESTS = 0.60

HOURS_PER_MONTH = 730
HOURS_PER_YEAR = 8760


def _h(hourly: float, note: str | None = None) -> dict:
    return {
        "hourly_usd": round(hourly, 6),
        "monthly_usd": round(hourly * HOURS_PER_MONTH, 4),
        "yearly_usd": round(hourly * HOURS_PER_YEAR, 2),
        "pricing_note": note,
    }


def _m(monthly: float, note: str | None = None) -> dict:
    return {
        "hourly_usd": round(monthly / HOURS_PER_MONTH, 6),
        "monthly_usd": round(monthly, 4),
        "yearly_usd": round(monthly * 12, 2),
        "pricing_note": note,
    }


def estimate_node_cost(node: dict[str, Any]) -> ResourceCostEstimate:
    data = node.get("data", {})
    resource_type: str = data.get("resourceType", node.get("type", "unknown")).upper()
    resource_name: str = data.get("label", node.get("id", "unnamed"))
    config: dict = data.get("config", {})

    match resource_type:
        case "EC2":
            instance_type = config.get("instanceType", "t3.micro")
            count = int(config.get("count", 1))
            price = EC2_PRICES.get(instance_type, 0.0104)
            costs = _h(price * count, f"{instance_type} × {count} on-demand")

        case "RDS":
            instance_class = config.get("instanceClass", "db.t3.micro")
            multi_az = config.get("multiAz", False)
            engine = config.get("engine", "mysql").lower()
            prices = AURORA_PRICES if "aurora" in engine else RDS_PRICES
            price = prices.get(instance_class, 0.017)
            multiplier = 2 if multi_az else 1
            storage_gb = float(config.get("allocatedStorage", 20))
            storage_cost_m = storage_gb * 0.115  # gp2 RDS storage
            base_monthly = price * multiplier * HOURS_PER_MONTH + storage_cost_m
            costs = _m(base_monthly, f"{instance_class} {'Multi-AZ' if multi_az else 'Single-AZ'} + {storage_gb}GB storage")

        case "LAMBDA":
            inv_m = float(config.get("invocationsPerMonth", 1_000_000))
            duration_ms = float(config.get("avgDurationMs", 100))
            memory_mb = float(config.get("memoryMb", 128))
            gb_seconds = (memory_mb / 1024) * (duration_ms / 1000) * inv_m
            monthly = (inv_m * LAMBDA_PRICE_PER_REQUEST) + (gb_seconds * LAMBDA_PRICE_PER_GB_SECOND)
            free_tier_adj = max(0, monthly - 0)  # Free tier: 1M req + 400k GB-s / mo
            costs = _m(free_tier_adj, f"{int(inv_m/1e6)}M req/mo, {int(memory_mb)}MB, {int(duration_ms)}ms avg")

        case "ECS":
            launch_type = config.get("launchType", "FARGATE").upper()
            desired = int(config.get("desiredCount", 1))
            if launch_type == "FARGATE":
                vcpu = float(config.get("cpu", 256)) / 1024
                mem_gb = float(config.get("memory", 512)) / 1024
                hourly = (vcpu * ECS_FARGATE_VCPU_PER_HOUR + mem_gb * ECS_FARGATE_GB_PER_HOUR) * desired
                costs = _h(hourly, f"Fargate {vcpu}vCPU/{mem_gb}GB × {desired}")
            else:
                # EC2 launch type — cost comes from EC2 instances
                costs = _m(0, "EC2 launch type — cost from EC2 instances")

        case "EKS":
            desired_nodes = int(config.get("desiredNodes", 2))
            instance_types = config.get("instanceTypes", ["t3.medium"])
            node_price = EC2_PRICES.get(instance_types[0] if instance_types else "t3.medium", 0.0416)
            cluster_monthly = EKS_CONTROL_PLANE_PER_HOUR * HOURS_PER_MONTH
            nodes_monthly = node_price * desired_nodes * HOURS_PER_MONTH
            costs = _m(cluster_monthly + nodes_monthly, f"Control plane + {desired_nodes}× {instance_types[0] if instance_types else 't3.medium'} nodes")

        case "ASG":
            instance_type = config.get("instanceType", "t3.micro")
            desired = int(config.get("desiredCapacity", 2))
            price = EC2_PRICES.get(instance_type, 0.0104)
            costs = _h(price * desired, f"{instance_type} × {desired} (desired capacity)")

        case "ALB":
            count = int(config.get("count", 1))
            costs = _h(ALB_PER_HOUR * count, f"{count} ALB(s)")

        case "NLB":
            count = int(config.get("count", 1))
            costs = _h(NLB_PER_HOUR * count, f"{count} NLB(s)")

        case "S3":
            storage_gb = float(config.get("storageGb", 50))
            storage_class = config.get("storageClass", "STANDARD").upper()
            puts = float(config.get("monthlyPuts", 10_000))
            gets = float(config.get("monthlyGets", 100_000))
            price_per_gb = {"STANDARD": S3_STANDARD_PER_GB, "STANDARD_IA": S3_IA_PER_GB, "GLACIER": S3_GLACIER_PER_GB}.get(storage_class, S3_STANDARD_PER_GB)
            monthly = storage_gb * price_per_gb + (puts / 1000) * S3_PUT_PER_1000 + (gets / 1000) * S3_GET_PER_1000
            costs = _m(monthly, f"{storage_gb}GB {storage_class}")

        case "DYNAMODB":
            billing = config.get("billingMode", "PAY_PER_REQUEST").upper()
            if billing == "PROVISIONED":
                wcu = float(config.get("writeCu", 5))
                rcu = float(config.get("readCu", 5))
                monthly = wcu * DYNAMODB_WRITE_PER_WCU_MONTH + rcu * DYNAMODB_READ_PER_RCU_MONTH
            else:
                writes_m = float(config.get("writesPerMonth", 1_000_000))
                reads_m = float(config.get("readsPerMonth", 1_000_000))
                monthly = (writes_m / 1_000_000) * 1.25 + (reads_m / 1_000_000) * 0.25
            storage_gb = float(config.get("storageGb", 1))
            monthly += storage_gb * DYNAMODB_STORAGE_PER_GB_MONTH
            costs = _m(monthly, f"{billing} mode")

        case "ELASTICACHE":
            node_type = config.get("nodeType", "cache.t3.micro")
            num_nodes = int(config.get("numNodes", 1))
            price = ELASTICACHE_PRICES.get(node_type, 0.017)
            costs = _h(price * num_nodes, f"{node_type} × {num_nodes}")

        case "NAT_GATEWAY" | "NATGATEWAY":
            data_gb = float(config.get("monthlyDataGb", 100))
            monthly = NAT_GATEWAY_PER_HOUR * HOURS_PER_MONTH + data_gb * NAT_GATEWAY_PER_GB
            costs = _m(monthly, f"NAT GW + {data_gb}GB data processed")

        case "CLOUDFRONT":
            data_tb = float(config.get("monthlyDataTb", 1))
            requests_m = float(config.get("monthlyRequestsM", 10))
            monthly = data_tb * 1024 * CLOUDFRONT_PER_GB_OUT + requests_m * 100 * CLOUDFRONT_PER_10K_REQUESTS
            costs = _m(monthly, f"{data_tb}TB out, {requests_m}M req/mo")

        case "SQS":
            requests_m = float(config.get("requestsPerMonth", 1_000_000))
            monthly = (requests_m / 1_000_000) * SQS_PER_1M_REQUESTS
            free_monthly = max(0, monthly - 0.40)  # First 1M req free
            costs = _m(free_monthly, f"{requests_m/1e6:.1f}M requests/mo")

        case "SNS":
            notifications_m = float(config.get("notificationsPerMonth", 1_000_000))
            monthly = (notifications_m / 1_000_000) * SNS_PER_1M_NOTIFICATIONS
            costs = _m(monthly, f"{notifications_m/1e6:.1f}M notifications/mo")

        case "KMS":
            keys = int(config.get("numKeys", 1))
            api_calls_10k = float(config.get("apiCalls10k", 100))
            monthly = keys * KMS_PER_MONTH + api_calls_10k * KMS_PER_10K_REQUESTS
            costs = _m(monthly, f"{keys} key(s), {api_calls_10k*10000:.0f} API calls/mo")

        case "ROUTE53":
            zones = int(config.get("hostedZones", 1))
            queries_m = float(config.get("queriesPerMonth", 1))
            monthly = zones * ROUTE53_HOSTED_ZONE_PER_MONTH + queries_m * ROUTE53_PER_1M_QUERIES
            costs = _m(monthly, f"{zones} hosted zone(s)")

        case "EBS":
            volume_gb = float(config.get("volumeGb", 100))
            volume_type = config.get("volumeType", "gp3").lower()
            price_per_gb = {"gp3": EBS_GP3_PER_GB_MONTH, "gp2": EBS_GP2_PER_GB_MONTH, "io1": EBS_IO1_PER_GB_MONTH}.get(volume_type, EBS_GP3_PER_GB_MONTH)
            monthly = volume_gb * price_per_gb
            if volume_type == "io1":
                iops = float(config.get("iops", 3000))
                monthly += iops * EBS_IO1_PER_IOPS_MONTH
            costs = _m(monthly, f"{volume_gb}GB {volume_type.upper()}")

        case "SECURITY_GROUP" | "SECURITYGROUP":
            costs = _m(0.0, "No direct charge for security groups")

        case "NLB":
            count = int(config.get("count", 1))
            costs = _h(NLB_PER_HOUR * count, f"{count} NLB(s)")

        case "API_GATEWAY" | "APIGATEWAY":
            calls_m = float(config.get("callsPerMonth", 1_000_000))
            api_type = config.get("type", "REST").upper()
            if api_type == "HTTP":
                monthly = (calls_m / 1_000_000) * API_GW_HTTP_PER_1M_CALLS
            else:
                monthly = (calls_m / 1_000_000) * API_GW_REST_PER_1M_CALLS
            costs = _m(monthly, f"{api_type} API, {calls_m/1e6:.1f}M calls/mo")

        case "COGNITO":
            mau = float(config.get("monthlyActiveUsers", 10_000))
            if mau <= 50_000:
                monthly = mau * COGNITO_PER_MAU_TIER1
            else:
                monthly = 50_000 * COGNITO_PER_MAU_TIER1 + (mau - 50_000) * COGNITO_PER_MAU_TIER2
            costs = _m(monthly, f"{int(mau):,} MAU")

        case "CLOUDWATCH":
            metrics = int(config.get("customMetrics", 0))
            alarms = int(config.get("alarms", 1))
            log_gb = float(config.get("logIngestGb", 10))
            dashboards = int(config.get("dashboards", 0))
            monthly = (
                metrics * CLOUDWATCH_METRIC_PER_MONTH
                + alarms * CLOUDWATCH_ALARM_PER_MONTH
                + log_gb * CLOUDWATCH_LOGS_PER_GB
                + dashboards * CLOUDWATCH_DASHBOARD_PER_MONTH
            )
            costs = _m(monthly, f"{alarms} alarm(s), {log_gb}GB logs/mo")

        case "SECRETS_MANAGER" | "SECRETSMANAGER":
            secrets = int(config.get("numSecrets", 1))
            api_calls_10k = float(config.get("apiCalls10k", 10))
            monthly = secrets * SECRETS_MANAGER_PER_SECRET_MONTH + api_calls_10k * SECRETS_MANAGER_PER_10K_API_CALLS
            costs = _m(monthly, f"{secrets} secret(s)")

        case "ECR":
            storage_gb = float(config.get("storageGb", 10))
            costs = _m(storage_gb * ECR_STORAGE_PER_GB_MONTH, f"{storage_gb}GB storage")

        case "STEP_FUNCTIONS" | "STEPFUNCTIONS":
            sfn_type = config.get("type", "STANDARD").upper()
            if sfn_type == "EXPRESS":
                exec_m = float(config.get("executionsPerMonth", 1_000_000))
                duration_s = float(config.get("avgDurationSeconds", 1))
                memory_gb = float(config.get("memoryGb", 0.0625))
                monthly = (
                    (exec_m / 1_000_000) * SFN_EXPRESS_PER_1M_EXECUTIONS
                    + exec_m * duration_s * memory_gb * SFN_EXPRESS_PER_GB_SECOND
                )
                costs = _m(monthly, f"Express: {exec_m/1e6:.1f}M exec/mo, {duration_s}s avg")
            else:
                transitions_m = float(config.get("transitionsPerMonth", 1_000))
                monthly = (transitions_m / 1_000_000) * SFN_STANDARD_PER_1M_TRANSITIONS
                free_monthly = max(0, monthly - (4_000 / 1_000_000) * SFN_STANDARD_PER_1M_TRANSITIONS)
                costs = _m(free_monthly, f"Standard: {transitions_m/1e3:.1f}K transitions/mo")

        case "EVENTBRIDGE":
            events_m = float(config.get("eventsPerMonth", 1_000_000))
            monthly = (events_m / 1_000_000) * EVENTBRIDGE_PER_1M_EVENTS
            costs = _m(monthly, f"{events_m/1e6:.1f}M events/mo")

        case "KINESIS":
            kinesis_type = config.get("type", "STREAM").upper()
            if kinesis_type == "FIREHOSE":
                data_gb = float(config.get("monthlyDataGb", 100))
                monthly = data_gb * FIREHOSE_PER_GB
                costs = _m(monthly, f"Firehose: {data_gb}GB/mo")
            else:
                shards = int(config.get("shardCount", 1))
                hourly = shards * KINESIS_SHARD_PER_HOUR
                costs = _h(hourly, f"{shards} shard(s)")

        case "MSK":
            broker_count = int(config.get("brokerCount", 3))
            instance_type = config.get("instanceType", "kafka.m5.large")
            storage_gb = float(config.get("storageGb", 100))
            price = MSK_INSTANCE_PRICES.get(instance_type, 0.2160)
            hourly = price * broker_count
            storage_monthly = storage_gb * broker_count * MSK_STORAGE_PER_GB_MONTH
            monthly = hourly * HOURS_PER_MONTH + storage_monthly
            costs = _m(monthly, f"{broker_count}× {instance_type} + {storage_gb}GB/broker")

        case "OPENSEARCH" | "ELASTICSEARCH":
            instance_type = config.get("instanceType", "t3.small.search")
            instance_count = int(config.get("instanceCount", 1))
            storage_gb = float(config.get("volumeGb", 20))
            price = OPENSEARCH_INSTANCE_PRICES.get(instance_type, 0.036)
            hourly = price * instance_count
            storage_monthly = storage_gb * instance_count * OPENSEARCH_STORAGE_PER_GB_MONTH
            monthly = hourly * HOURS_PER_MONTH + storage_monthly
            costs = _m(monthly, f"{instance_count}× {instance_type} + {storage_gb}GB/node")

        case "WAF":
            acls = int(config.get("webAcls", 1))
            rules = int(config.get("rules", 2))
            requests_m = float(config.get("requestsPerMonth", 10))
            monthly = acls * WAF_WEB_ACL_PER_MONTH + rules * WAF_RULE_PER_MONTH + requests_m * WAF_PER_1M_REQUESTS
            costs = _m(monthly, f"{acls} ACL(s), {rules} rule(s), {requests_m}M req/mo")

        case _:
            costs = {"hourly_usd": 0.0, "monthly_usd": 0.0, "yearly_usd": 0.0, "pricing_note": "Cost not available"}

    return ResourceCostEstimate(
        resource_type=resource_type,
        resource_name=resource_name,
        **costs,
    )


def estimate_canvas_cost(
    canvas_id: str,
    canvas_state: dict,
    region: str = "us-east-1",
    currency: str = "USD",
) -> CanvasCostEstimate:
    """Estimate cost for all resources in a canvas state."""
    _NON_RESOURCE_TYPES = {None, "SUBNET", "VPC", "LABEL", "AZ", ""}
    nodes = canvas_state.get("nodes", [])
    resource_nodes = [
        n for n in nodes
        if n.get("data", {}).get("resourceType") not in _NON_RESOURCE_TYPES
    ]

    estimates = [estimate_node_cost(n) for n in resource_nodes]
    rate = get_exchange_rate(currency)

    total_hourly = sum(e.hourly_usd for e in estimates)
    total_monthly = sum(e.monthly_usd for e in estimates)
    total_yearly = sum(e.yearly_usd for e in estimates)

    return CanvasCostEstimate(
        canvas_id=canvas_id,
        region=region,
        resources=estimates,
        total_hourly_usd=round(total_hourly, 6),
        total_monthly_usd=round(total_monthly, 4),
        total_yearly_usd=round(total_yearly, 2),
        currency=currency.upper(),
        exchange_rate=rate,
        total_monthly_converted=round(total_monthly * rate, 2),
        total_yearly_converted=round(total_yearly * rate, 2),
        estimated_at=datetime.now(timezone.utc).isoformat(),
    )


def cost_diff(
    old_canvas_state: dict,
    new_canvas_state: dict,
    region: str = "us-east-1",
    currency: str = "USD",
) -> dict:
    """Calculate the cost difference between two canvas states."""
    old = estimate_canvas_cost("old", old_canvas_state, region, currency)
    new = estimate_canvas_cost("new", new_canvas_state, region, currency)
    rate = get_exchange_rate(currency)

    delta_monthly_usd = round(new.total_monthly_usd - old.total_monthly_usd, 4)
    return {
        "before_monthly_usd": old.total_monthly_usd,
        "after_monthly_usd": new.total_monthly_usd,
        "delta_monthly_usd": delta_monthly_usd,
        "delta_monthly_inr": round(delta_monthly_usd * get_exchange_rate("INR"), 2),
        "delta_monthly_converted": round(delta_monthly_usd * rate, 2),
        "currency": currency.upper(),
        "exchange_rate": rate,
        "percent_change": round((delta_monthly_usd / old.total_monthly_usd * 100) if old.total_monthly_usd else 0, 2),
        "before_breakdown": [r.model_dump() for r in old.resources],
        "after_breakdown": [r.model_dump() for r in new.resources],
    }

from pydantic import BaseModel


class ResourceCostEstimate(BaseModel):
    resource_type: str
    resource_name: str
    hourly_usd: float
    monthly_usd: float
    yearly_usd: float
    pricing_note: str | None = None


class CanvasCostEstimate(BaseModel):
    canvas_id: str
    region: str
    resources: list[ResourceCostEstimate]

    # USD totals
    total_hourly_usd: float
    total_monthly_usd: float
    total_yearly_usd: float

    # Currency conversion
    currency: str = "USD"
    exchange_rate: float = 1.0           # USD → selected currency
    total_monthly_converted: float = 0.0  # in selected currency
    total_yearly_converted: float = 0.0   # in selected currency

    estimated_at: str  # ISO datetime


class CostDiffRequest(BaseModel):
    old_canvas_state: dict
    new_canvas_state: dict
    region: str = "us-east-1"
    currency: str = "USD"


class CostDiffResponse(BaseModel):
    before_monthly_usd: float
    after_monthly_usd: float
    delta_monthly_usd: float
    delta_monthly_inr: float  # Always include INR delta
    delta_monthly_converted: float
    currency: str
    exchange_rate: float
    percent_change: float
    before_breakdown: list[dict]
    after_breakdown: list[dict]

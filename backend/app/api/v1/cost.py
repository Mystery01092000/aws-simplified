import uuid
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.vpc_canvas import VpcCanvas
from app.schemas.cost import CanvasCostEstimate, CostDiffRequest, CostDiffResponse
from app.services.cost_service import estimate_canvas_cost, cost_diff, get_exchange_rate
from app.api.v1.deps import get_current_user
from app.api.v1.canvas import _get_canvas_for_user
from app.models.user import User

router = APIRouter(prefix="/cost", tags=["cost"])

_SUPPORTED_CURRENCIES = {"USD", "INR", "EUR", "GBP"}


@router.get("/canvas/{canvas_id}", response_model=CanvasCostEstimate)
async def estimate_cost(
    canvas_id: uuid.UUID,
    currency: str = Query(default="USD", description="Currency: USD, INR, EUR, GBP"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> CanvasCostEstimate:
    """Estimate total cost of a canvas in the requested currency."""
    currency = currency.upper()
    if currency not in _SUPPORTED_CURRENCIES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported currency. Supported: {sorted(_SUPPORTED_CURRENCIES)}",
        )

    canvas: VpcCanvas = await _get_canvas_for_user(canvas_id, current_user, db)
    estimate = estimate_canvas_cost(
        canvas_id=str(canvas_id),
        canvas_state=canvas.canvas_state,
        region=canvas.aws_region,
        currency=currency,
    )

    # Persist latest USD estimate
    canvas.estimated_monthly_cost = estimate.total_monthly_usd
    await db.flush()

    return estimate


@router.post("/diff", response_model=CostDiffResponse)
async def calculate_cost_diff(
    request: CostDiffRequest,
    _: User = Depends(get_current_user),
) -> CostDiffResponse:
    """
    Calculate cost difference between two canvas states.

    Use this to show the user what their config change will cost
    before running terraform apply — displayed in both USD and INR.
    """
    request.currency = request.currency.upper()
    if request.currency not in _SUPPORTED_CURRENCIES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported currency. Supported: {sorted(_SUPPORTED_CURRENCIES)}",
        )

    diff = cost_diff(
        old_canvas_state=request.old_canvas_state,
        new_canvas_state=request.new_canvas_state,
        region=request.region,
        currency=request.currency,
    )
    return CostDiffResponse(**diff)


@router.get("/exchange-rates")
async def get_exchange_rates(_: User = Depends(get_current_user)) -> dict:
    """Return current exchange rates from USD."""
    return {
        "base": "USD",
        "rates": {
            "USD": get_exchange_rate("USD"),
            "INR": get_exchange_rate("INR"),
        },
        "note": "Static rates — update AWS_USD_TO_INR env var for live rate",
    }

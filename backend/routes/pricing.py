"""POST /api/pricing/calculate — final price for the current design version."""
import logging

from flask import Blueprint, request

from schemas.cake import ready_for_pricing
from services import image_service, order_service, pricing_service
from utils.helpers import error_response, success_response

logger = logging.getLogger(__name__)

pricing_bp = Blueprint("pricing", __name__)


@pricing_bp.post("/pricing/calculate")
def calculate():
    payload = request.get_json(silent=True) or {}
    order_id = (payload.get("order_id") or "").strip()
    version_id = (payload.get("version_id") or "").strip()

    if not order_id:
        return error_response("order_id is required")

    try:
        spec = order_service.get_specification(order_id)
        if not ready_for_pricing(spec):
            return error_response("Cake specification is incomplete — cannot price yet")

        breakdown, method = pricing_service.calculate_price(spec)

        if version_id:
            image_service.set_version_price(
                version_id, breakdown.final_price, method, breakdown.model_dump()
            )

        return success_response(
            {
                "final_price": breakdown.final_price,
                "pricing_method": method,
                "breakdown": breakdown.model_dump(),
            }
        )
    except Exception as error:
        logger.exception("Pricing failed")
        return error_response(f"Pricing failed: {error}", 500)

"""Design generation and version history endpoints."""
import logging

from flask import Blueprint, request

from schemas.cake import CakeSpecification, ready_for_image
from services import image_service, order_service
from utils.helpers import error_response, success_response

logger = logging.getLogger(__name__)

designs_bp = Blueprint("designs", __name__)


@designs_bp.post("/designs/generate")
def generate():
    payload = request.get_json(silent=True) or {}
    order_id = (payload.get("order_id") or "").strip()
    if not order_id:
        return error_response("order_id is required")

    try:
        order = order_service.get_order(order_id)
        if order is None:
            return error_response("Order not found", 404)

        spec = order_service.get_specification(order_id)
        if not ready_for_image(spec):
            return error_response("Not enough information to generate an image yet")

        version = image_service.generate_version(order_id, spec)
        return success_response({"version": version})
    except Exception as error:
        logger.exception("Image generation failed")
        return error_response(f"Image generation failed: {error}", 500)


@designs_bp.get("/designs/<order_id>/versions")
def versions(order_id):
    try:
        return success_response({"versions": image_service.list_versions(order_id)})
    except Exception as error:
        logger.exception("Listing versions failed")
        return error_response(f"Listing versions failed: {error}", 500)


@designs_bp.post("/designs/<order_id>/versions/<version_id>/restore")
def restore(order_id, version_id):
    try:
        version = image_service.get_version(order_id, version_id)
        if version is None:
            return error_response("Version not found", 404)

        spec = CakeSpecification.model_validate(version["cake_specification"])
        order_service.save_specification(order_id, spec)

        return success_response(
            {
                "version": version,
                "cake_specification": spec.model_dump(),
                "price": version.get("price"),
            }
        )
    except Exception as error:
        logger.exception("Restore failed")
        return error_response(f"Restore failed: {error}", 500)

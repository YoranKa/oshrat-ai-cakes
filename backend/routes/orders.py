"""Order submission and retrieval."""
import logging

from flask import Blueprint, request

from schemas.order import OrderSubmission
from services import image_service, order_service
from utils.helpers import error_response, success_response
from utils.validators import validate_payload

logger = logging.getLogger(__name__)

orders_bp = Blueprint("orders", __name__)


@orders_bp.post("/orders")
def submit():
    submission, validation_error = validate_payload(OrderSubmission, request.get_json(silent=True))
    if validation_error:
        return error_response(validation_error)

    try:
        order = order_service.get_or_create_order(submission.session_id)
        version = image_service.get_version(order["id"], submission.final_version_id)
        if version is None:
            return error_response("Design version not found", 404)
        if version.get("price") is None:
            return error_response("Selected version has no final price yet")

        updated = order_service.submit_order(
            order_id=order["id"],
            customer={
                "customer_name": submission.customer_name,
                "customer_phone": submission.customer_phone,
                "customer_email": str(submission.customer_email),
            },
            final_version_id=submission.final_version_id,
            requested_date=submission.requested_date,
            final_price=version.get("price"),
            pricing_method=version.get("pricing_method"),
        )
        return success_response({"order": updated}, 201)
    except Exception as error:
        logger.exception("Order submission failed")
        return error_response(f"Order submission failed: {error}", 500)


@orders_bp.get("/orders/<order_id>")
def get_order(order_id):
    try:
        order = order_service.get_order(order_id)
        if order is None:
            return error_response("Order not found", 404)
        return success_response({"order": order})
    except Exception as error:
        logger.exception("Fetching order failed")
        return error_response(f"Fetching order failed: {error}", 500)

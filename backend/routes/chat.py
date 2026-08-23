"""POST /api/chat — one conversation turn with the Cake Designer Agent."""
import logging

from flask import Blueprint, request

from agents import cake_designer
from services import order_service
from utils.helpers import error_response, success_response

logger = logging.getLogger(__name__)

chat_bp = Blueprint("chat", __name__)


@chat_bp.post("/chat")
def chat():
    payload = request.get_json(silent=True) or {}
    session_id = (payload.get("session_id") or "").strip()
    user_message = (payload.get("message") or "").strip()

    if not session_id or not user_message:
        return error_response("session_id and message are required")
    if len(user_message) > 2000:
        return error_response("Message is too long")

    try:
        order = order_service.get_or_create_order(session_id)
        history = order_service.get_conversation(order["id"])
        current_spec = order_service.get_specification(order["id"])

        response, updated_spec, flags = cake_designer.run_turn(history, current_spec, user_message)

        order_service.save_message(order["id"], "user", user_message)
        order_service.save_message(
            order["id"],
            "assistant",
            response.message,
            structured_data={
                "cake_updates": response.cake_updates.model_dump(exclude_none=True),
                "french_word": response.french_word.model_dump(),
                **flags,
            },
        )
        order_service.save_specification(order["id"], updated_spec)

        return success_response(
            {
                "order_id": order["id"],
                "message": response.message,
                "cake_specification": updated_spec.model_dump(),
                "missing_fields": flags["missing_fields"],
                "ready_for_image": flags["ready_for_image"],
                "ready_for_pricing": flags["ready_for_pricing"],
                "refused_values": flags["refused_values"],
                "french_word": response.french_word.model_dump(),
            }
        )
    except Exception as error:
        logger.exception("Chat turn failed")
        return error_response(f"Chat failed: {error}", 500)

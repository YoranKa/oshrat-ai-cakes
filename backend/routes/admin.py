"""Admin authentication and order management."""
import logging
from functools import wraps

from flask import Blueprint, request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from werkzeug.security import check_password_hash

from config import Config
from services import email_service, image_service, order_service, supabase_service
from utils.helpers import error_response, success_response

logger = logging.getLogger(__name__)

admin_bp = Blueprint("admin", __name__)

TOKEN_MAX_AGE_SECONDS = 60 * 60 * 12  # 12 hours


def _serializer() -> URLSafeTimedSerializer:
    if not Config.SECRET_KEY:
        raise RuntimeError("SECRET_KEY is not configured")
    return URLSafeTimedSerializer(Config.SECRET_KEY, salt="admin-auth")


def require_admin(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        header = request.headers.get("Authorization", "")
        token = header.removeprefix("Bearer ").strip()
        if not token:
            return error_response("Missing admin token", 401)
        try:
            _serializer().loads(token, max_age=TOKEN_MAX_AGE_SECONDS)
        except SignatureExpired:
            return error_response("Token expired", 401)
        except BadSignature:
            return error_response("Invalid token", 401)
        return view(*args, **kwargs)

    return wrapper


@admin_bp.post("/login")
def login():
    payload = request.get_json(silent=True) or {}
    username = (payload.get("username") or "").strip()
    password = payload.get("password") or ""
    if not username or not password:
        return error_response("username and password are required")

    try:
        result = (
            supabase_service.table("admin_users")
            .select("username, password_hash")
            .eq("username", username)
            .limit(1)
            .execute()
        )
        user = result.data[0] if result.data else None
        if user is None or not check_password_hash(user["password_hash"], password):
            return error_response("Invalid credentials", 401)

        token = _serializer().dumps({"username": username})
        return success_response({"token": token})
    except Exception as error:
        logger.exception("Admin login failed")
        return error_response(f"Login failed: {error}", 500)


@admin_bp.get("/orders")
@require_admin
def list_orders():
    status = request.args.get("status")
    try:
        query = supabase_service.table("orders").select("*").neq("status", "DRAFT")
        if status:
            query = query.eq("status", status)
        result = query.order("created_at", desc=True).execute()

        orders = result.data or []
        for order in orders:
            if order.get("final_version_id"):
                version = image_service.get_version(order["id"], order["final_version_id"])
                order["image_url"] = version.get("image_url") if version else None
        return success_response({"orders": orders})
    except Exception as error:
        logger.exception("Listing orders failed")
        return error_response(f"Listing orders failed: {error}", 500)


@admin_bp.get("/orders/<order_id>")
@require_admin
def order_details(order_id):
    try:
        order = order_service.get_order(order_id)
        if order is None:
            return error_response("Order not found", 404)

        spec = order_service.get_specification(order_id)
        conversation = order_service.get_conversation(order_id)
        versions = image_service.list_versions(order_id)

        final_version = None
        if order.get("final_version_id"):
            final_version = image_service.get_version(order_id, order["final_version_id"])

        return success_response(
            {
                "order": order,
                "cake_specification": spec.model_dump(),
                "conversation": conversation,
                "versions": versions,
                "final_version": final_version,
            }
        )
    except Exception as error:
        logger.exception("Order details failed")
        return error_response(f"Order details failed: {error}", 500)


def _decide(order_id: str, status: str, admin_note: str | None):
    order = order_service.get_order(order_id)
    if order is None:
        return error_response("Order not found", 404)
    if order["status"] != "PENDING_APPROVAL":
        return error_response("Order is not pending approval")

    updated = (
        supabase_service.table("orders")
        .update({"status": status, "admin_note": admin_note})
        .eq("id", order_id)
        .execute()
    ).data[0]

    if status == "APPROVED":
        version = None
        if updated.get("final_version_id"):
            version = image_service.get_version(order_id, updated["final_version_id"])
        email_sent = email_service.send_approval_email(updated, version.get("image_url") if version else None)
    else:
        email_sent = email_service.send_rejection_email(updated, admin_note)

    return success_response({"order": updated, "email_sent": email_sent})


@admin_bp.post("/orders/<order_id>/approve")
@require_admin
def approve(order_id):
    try:
        return _decide(order_id, "APPROVED", None)
    except Exception as error:
        logger.exception("Approve failed")
        return error_response(f"Approve failed: {error}", 500)


@admin_bp.post("/orders/<order_id>/reject")
@require_admin
def reject(order_id):
    payload = request.get_json(silent=True) or {}
    try:
        return _decide(order_id, "REJECTED", payload.get("admin_note"))
    except Exception as error:
        logger.exception("Reject failed")
        return error_response(f"Reject failed: {error}", 500)

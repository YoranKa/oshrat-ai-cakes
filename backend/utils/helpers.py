"""Small shared helpers."""
from datetime import datetime, timezone


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def error_response(message: str, status: int = 400):
    from flask import jsonify

    return jsonify({"success": False, "error": message}), status


def success_response(data: dict, status: int = 200):
    from flask import jsonify

    return jsonify({"success": True, "data": data}), status

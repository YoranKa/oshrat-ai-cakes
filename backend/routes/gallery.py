"""GET /api/gallery — active gallery items."""
import logging

from flask import Blueprint

from services import supabase_service
from utils.helpers import error_response, success_response

logger = logging.getLogger(__name__)

gallery_bp = Blueprint("gallery", __name__)


@gallery_bp.get("/gallery")
def gallery():
    try:
        result = (
            supabase_service.table("gallery")
            .select("id, title, description, image_url, cake_specification")
            .eq("active", True)
            .order("created_at", desc=True)
            .execute()
        )
        return success_response({"items": result.data or []})
    except Exception as error:
        logger.exception("Gallery fetch failed")
        return error_response(f"Gallery fetch failed: {error}", 500)

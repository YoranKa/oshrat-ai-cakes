"""Thin wrapper around the Supabase client (server-side, service-role key)."""
from functools import lru_cache

from supabase import create_client, Client

from config import Config

STORAGE_BUCKET = "cake-images"


@lru_cache(maxsize=1)
def get_client() -> Client:
    if not Config.SUPABASE_URL or not Config.SUPABASE_SERVICE_ROLE_KEY:
        raise RuntimeError("Supabase is not configured (SUPABASE_URL / SUPABASE_SERVICE_ROLE_KEY)")
    return create_client(Config.SUPABASE_URL, Config.SUPABASE_SERVICE_ROLE_KEY)


def table(name: str):
    return get_client().table(name)


def upload_image(path: str, data: bytes, content_type: str = "image/png") -> str:
    """Upload image bytes to storage and return the public URL."""
    storage = get_client().storage.from_(STORAGE_BUCKET)
    storage.upload(path, data, {"content-type": content_type, "upsert": "true"})
    return storage.get_public_url(path)

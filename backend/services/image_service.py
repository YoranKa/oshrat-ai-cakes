"""Builds image prompts from cake specifications and manages design versions."""
import uuid

from schemas.cake import CakeSpecification
from services import openai_service, supabase_service

TIER_WORDS = {1: "single", 2: "two", 3: "three", 4: "four", 5: "five"}


def build_image_prompt(spec: CakeSpecification) -> str:
    """Deterministically convert a specification into an image prompt (spec section 27)."""
    layers_word = TIER_WORDS.get(spec.layers or 1, str(spec.layers))
    lines = [
        "Professional photorealistic bakery product photography.",
        "",
        f"Create a {layers_word}-tier {spec.shape or 'round'} {spec.occasion or ''} cake.".replace("  ", " "),
    ]
    if spec.theme:
        lines += ["", "Theme:", f"{spec.theme}."]
    if spec.colors:
        lines += ["", "Colors:", f"{', '.join(spec.colors)}."]
    if spec.decorations:
        lines += ["", "Decorations:", ",\n".join(spec.decorations) + "."]
    if spec.cake_text:
        lines += ["", "Cake inscription:", f'"{spec.cake_text}"']
    if spec.coating:
        lines += ["", f"Coating: {spec.coating}."]
    if spec.special_requests:
        lines += ["", spec.special_requests]
    lines += [
        "",
        "Realistic edible materials.",
        "Professional pastry craftsmanship.",
        "Neutral studio background.",
        "Soft professional lighting.",
        "High-end commercial bakery photography.",
    ]
    return "\n".join(lines)


def next_version_number(order_id: str) -> int:
    result = (
        supabase_service.table("design_versions")
        .select("version_number")
        .eq("order_id", order_id)
        .order("version_number", desc=True)
        .limit(1)
        .execute()
    )
    return (result.data[0]["version_number"] + 1) if result.data else 1


def generate_version(order_id: str, spec: CakeSpecification) -> dict:
    """Generate one image, store it, and create a design_versions row."""
    prompt = build_image_prompt(spec)
    image_bytes = openai_service.generate_image(prompt)

    version_number = next_version_number(order_id)
    storage_path = f"{order_id}/v{version_number}-{uuid.uuid4().hex[:8]}.png"
    image_url = supabase_service.upload_image(storage_path, image_bytes)

    created = (
        supabase_service.table("design_versions")
        .insert(
            {
                "order_id": order_id,
                "version_number": version_number,
                "cake_specification": spec.model_dump(),
                "image_url": image_url,
                "image_prompt": prompt,
            }
        )
        .execute()
    )
    return created.data[0]


def list_versions(order_id: str) -> list[dict]:
    result = (
        supabase_service.table("design_versions")
        .select("id, version_number, cake_specification, image_url, price, pricing_method, created_at")
        .eq("order_id", order_id)
        .order("version_number")
        .execute()
    )
    return result.data or []


def get_version(order_id: str, version_id: str) -> dict | None:
    result = (
        supabase_service.table("design_versions")
        .select("*")
        .eq("order_id", order_id)
        .eq("id", version_id)
        .limit(1)
        .execute()
    )
    return result.data[0] if result.data else None


def set_version_price(version_id: str, price: float, method: str, breakdown: dict) -> None:
    supabase_service.table("design_versions").update(
        {"price": price, "pricing_method": method, "pricing_breakdown": breakdown}
    ).eq("id", version_id).execute()

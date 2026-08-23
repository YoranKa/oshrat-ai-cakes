"""Cake specification schema (spec section 22)."""
from typing import Optional

from pydantic import BaseModel, Field, ValidationError

MANDATORY_FIELDS = [
    "occasion",
    "guests",
    "size",
    "shape",
    "layers",
    "flavor",
    "filling",
    "coating",
    "colors",
    "theme",
    "decorations",
    "cake_text",
    "complexity",
    "requested_date",
]

# Minimum info needed before an image can be generated.
IMAGE_REQUIRED_FIELDS = ["occasion", "shape", "colors", "theme"]


class CakeSpecification(BaseModel):
    occasion: Optional[str] = None
    guests: Optional[int] = Field(default=None, ge=1, le=1000)
    size: Optional[str] = None
    shape: Optional[str] = None
    layers: Optional[int] = Field(default=None, ge=1, le=10)

    flavor: Optional[str] = None
    filling: Optional[str] = None
    coating: Optional[str] = None

    colors: Optional[list[str]] = None
    theme: Optional[str] = None
    decorations: Optional[list[str]] = None

    cake_text: Optional[str] = None
    complexity: Optional[str] = None
    requested_date: Optional[str] = None
    special_requests: Optional[str] = None


# Customer-facing names for the fields that carry numeric limits: (Hebrew, English).
FIELD_LABELS: dict[str, tuple[str, str]] = {
    "guests": ("אורחים", "guests"),
    "layers": ("קומות", "layers"),
}


def field_bounds(field: str) -> tuple[Optional[int], Optional[int]]:
    """Read the declared ge/le for a field, so the limits live in one place."""
    low = high = None
    for item in CakeSpecification.model_fields[field].metadata:
        low = getattr(item, "ge", None) if getattr(item, "ge", None) is not None else low
        high = getattr(item, "le", None) if getattr(item, "le", None) is not None else high
    return low, high


def merge_specification(
    current: CakeSpecification, updates: dict
) -> tuple[CakeSpecification, dict]:
    """Apply non-null updates and return (new specification, refused values).

    ``model_copy(update=...)`` does **not** validate, so applying updates that way
    let out-of-range values straight through — a 97-tier cake priced at 70 ₪ per
    extra tier. Every candidate value is validated here instead. A value outside
    its declared range is refused: the field keeps whatever it had, and the field
    name is returned with the offending value so the customer can be told.
    """
    cleaned = {key: value for key, value in updates.items() if value is not None}

    accepted: dict = {}
    refused: dict = {}
    for key, value in cleaned.items():
        try:
            # Validating the single field in isolation keeps one bad value from
            # discarding every other update in the same turn.
            CakeSpecification(**{key: value})
        except ValidationError:
            refused[key] = value
            continue
        accepted[key] = value

    return current.model_copy(update=accepted), refused


def describe_rejections(refused: dict, language: str = "he") -> str:
    """A sentence telling the customer which value was refused, and the legal range."""
    if not refused:
        return ""

    parts = []
    for field, value in refused.items():
        low, high = field_bounds(field)
        hebrew_label, english_label = FIELD_LABELS.get(field, (field, field))
        if language == "he":
            parts.append(f"{hebrew_label}: {value} (הטווח האפשרי הוא {low} עד {high})")
        else:
            parts.append(f"{english_label}: {value} (must be between {low} and {high})")

    if language == "he":
        return "לא הצלחתי לקבל את הערכים האלה — " + "; ".join(parts) + ". אפשר לתקן?"
    return "I couldn't accept these values — " + "; ".join(parts) + ". Could you adjust?"


def missing_fields(spec: CakeSpecification) -> list[str]:
    data = spec.model_dump()
    return [field for field in MANDATORY_FIELDS if not data.get(field)]


def ready_for_image(spec: CakeSpecification) -> bool:
    data = spec.model_dump()
    return all(data.get(field) for field in IMAGE_REQUIRED_FIELDS)


def ready_for_pricing(spec: CakeSpecification) -> bool:
    return len(missing_fields(spec)) == 0

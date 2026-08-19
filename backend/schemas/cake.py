"""Cake specification schema (spec section 22)."""
from typing import Optional

from pydantic import BaseModel, Field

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


def merge_specification(current: CakeSpecification, updates: dict) -> CakeSpecification:
    """Return a new specification with non-null updates applied (immutable merge)."""
    cleaned = {key: value for key, value in updates.items() if value is not None}
    return current.model_copy(update=cleaned)


def missing_fields(spec: CakeSpecification) -> list[str]:
    data = spec.model_dump()
    return [field for field in MANDATORY_FIELDS if not data.get(field)]


def ready_for_image(spec: CakeSpecification) -> bool:
    data = spec.model_dump()
    return all(data.get(field) for field in IMAGE_REQUIRED_FIELDS)


def ready_for_pricing(spec: CakeSpecification) -> bool:
    return len(missing_fields(spec)) == 0

"""Request payload validation helpers."""
from typing import Type, TypeVar

from pydantic import BaseModel, ValidationError

T = TypeVar("T", bound=BaseModel)


def validate_payload(schema: Type[T], payload: dict | None) -> tuple[T | None, str | None]:
    """Validate a JSON payload against a Pydantic schema.

    Returns (model, None) on success or (None, error_message) on failure.
    """
    if payload is None:
        return None, "Missing JSON body"
    try:
        return schema.model_validate(payload), None
    except ValidationError as error:
        first = error.errors()[0]
        field = ".".join(str(part) for part in first.get("loc", []))
        return None, f"Invalid field '{field}': {first.get('msg', 'invalid value')}"

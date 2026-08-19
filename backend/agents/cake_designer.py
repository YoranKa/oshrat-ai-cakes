"""Cake Designer Agent: conversation orchestration with structured outputs."""
import json
from pathlib import Path

from schemas.cake import (
    CakeSpecification,
    merge_specification,
    missing_fields,
    ready_for_image,
    ready_for_pricing,
)
from schemas.chat import DesignerResponse
from services import openai_service

PROMPT_PATH = Path(__file__).parent.parent / "prompts" / "cake_designer.md"


def load_system_prompt() -> str:
    return PROMPT_PATH.read_text(encoding="utf-8")


def build_messages(history: list[dict], current_spec: CakeSpecification, user_message: str) -> list[dict]:
    """Build the chat completion message list from stored history."""
    messages = [
        {
            "role": "system",
            "content": (
                "Current cake specification (JSON):\n"
                + json.dumps(current_spec.model_dump(), ensure_ascii=False)
                + "\nMissing mandatory fields: "
                + ", ".join(missing_fields(current_spec) or ["none"])
            ),
        }
    ]
    for entry in history:
        messages.append({"role": entry["role"], "content": entry["message"]})
    messages.append({"role": "user", "content": user_message})
    return messages


def run_turn(
    history: list[dict],
    current_spec: CakeSpecification,
    user_message: str,
) -> tuple[DesignerResponse, CakeSpecification, dict]:
    """Run one conversation turn.

    Returns the agent response, the updated specification, and the derived flags
    (computed server-side — the model is not trusted for readiness).
    """
    response = openai_service.structured_completion(
        system_prompt=load_system_prompt(),
        messages=build_messages(history, current_spec, user_message),
        schema=DesignerResponse,
    )

    updated_spec = merge_specification(current_spec, response.cake_updates.model_dump())

    flags = {
        "missing_fields": missing_fields(updated_spec),
        "ready_for_image": ready_for_image(updated_spec),
        "ready_for_pricing": ready_for_pricing(updated_spec),
    }
    return response, updated_spec, flags

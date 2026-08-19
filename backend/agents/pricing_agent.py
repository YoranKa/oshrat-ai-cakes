"""Pricing Agent for unique cakes that don't fit the rules engine."""
import json
from pathlib import Path

from schemas.cake import CakeSpecification
from schemas.order import PricingBreakdown
from services import openai_service

PROMPT_PATH = Path(__file__).parent.parent / "prompts" / "pricing.md"


def price_unique_cake(spec: CakeSpecification, rules: list[dict]) -> PricingBreakdown:
    system_prompt = PROMPT_PATH.read_text(encoding="utf-8")
    user_content = json.dumps(
        {
            "cake_specification": spec.model_dump(),
            "standard_pricing_rules": [
                {"category": rule["category"], "name": rule["name"], "price": rule["price"], "unit": rule["unit"]}
                for rule in rules
            ],
        },
        ensure_ascii=False,
    )
    return openai_service.structured_completion(
        system_prompt=system_prompt,
        messages=[{"role": "user", "content": user_content}],
        schema=PricingBreakdown,
    )

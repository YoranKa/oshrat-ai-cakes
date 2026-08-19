"""Hybrid pricing: deterministic rules engine with an AI agent fallback (spec 31-35)."""
from agents import pricing_agent
from schemas.cake import CakeSpecification
from schemas.order import PricingBreakdown
from services import supabase_service

PREMIUM_FILLINGS = {"pistachio", "lotus", "nutella", "premium", "פיסטוק", "לוטוס", "נוטלה"}
FIGURE_KEYWORDS = {"figure", "sculpted", "unicorn", "character", "דמות", "חד קרן", "פסל"}


def load_rules() -> list[dict]:
    result = supabase_service.table("pricing_rules").select("*").eq("active", True).execute()
    return result.data or []


def rule_price(rules: list[dict], category: str, name: str) -> float:
    for rule in rules:
        if rule["category"] == category and rule["name"] == name:
            return float(rule["price"])
    return 0.0


def is_unique(spec: CakeSpecification) -> bool:
    """Route to the Pricing Agent when the cake doesn't fit the standard model."""
    if spec.special_requests:
        return True
    if (spec.layers or 1) > 3:
        return True
    if len(spec.decorations or []) > 5:
        return True
    return False


def price_by_rules(spec: CakeSpecification, rules: list[dict]) -> PricingBreakdown:
    base = rule_price(rules, "base", "base_cake")
    guests_cost = rule_price(rules, "base", "per_guest") * (spec.guests or 0)

    extra_layers = max((spec.layers or 1) - 1, 0)
    layers_cost = rule_price(rules, "structure", "extra_layer") * extra_layers

    coating_cost = rule_price(rules, "coating", (spec.coating or "").lower())

    filling_cost = 0.0
    if spec.filling and any(word in spec.filling.lower() for word in PREMIUM_FILLINGS):
        filling_cost = rule_price(rules, "filling", "premium_filling")

    decorations_cost = 0.0
    for decoration in spec.decorations or []:
        if any(word in decoration.lower() for word in FIGURE_KEYWORDS):
            decorations_cost += rule_price(rules, "decoration", "custom_figure")
        else:
            decorations_cost += rule_price(rules, "decoration", "standard_decoration")

    complexity_cost = rule_price(rules, "complexity", (spec.complexity or "low").lower())

    materials = base + guests_cost + layers_cost + coating_cost + filling_cost
    final_price = round(materials + decorations_cost + complexity_cost)

    return PricingBreakdown(
        materials=materials,
        labor_hours=0,
        labor_cost=0,
        complexity_cost=complexity_cost,
        extras=decorations_cost,
        final_price=final_price,
    )


def calculate_price(spec: CakeSpecification) -> tuple[PricingBreakdown, str]:
    """Returns (breakdown, method) where method is 'rules' or 'agent'."""
    rules = load_rules()
    if is_unique(spec):
        return pricing_agent.price_unique_cake(spec, rules), "agent"
    return price_by_rules(spec, rules), "rules"

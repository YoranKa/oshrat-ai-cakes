"""Order/session persistence built on Supabase."""
from schemas.cake import CakeSpecification
from services import supabase_service


def get_or_create_order(session_id: str) -> dict:
    existing = (
        supabase_service.table("orders")
        .select("*")
        .eq("session_id", session_id)
        .limit(1)
        .execute()
    )
    if existing.data:
        return existing.data[0]
    created = (
        supabase_service.table("orders")
        .insert({"session_id": session_id, "status": "DRAFT"})
        .execute()
    )
    return created.data[0]


def get_order(order_id: str) -> dict | None:
    result = supabase_service.table("orders").select("*").eq("id", order_id).limit(1).execute()
    return result.data[0] if result.data else None


def get_conversation(order_id: str) -> list[dict]:
    result = (
        supabase_service.table("conversation_messages")
        .select("role, message, structured_data, created_at")
        .eq("order_id", order_id)
        .order("created_at")
        .execute()
    )
    return result.data or []


def save_message(order_id: str, role: str, message: str, structured_data: dict | None = None) -> None:
    supabase_service.table("conversation_messages").insert(
        {"order_id": order_id, "role": role, "message": message, "structured_data": structured_data}
    ).execute()


def get_specification(order_id: str) -> CakeSpecification:
    result = (
        supabase_service.table("cake_designs").select("*").eq("order_id", order_id).limit(1).execute()
    )
    if not result.data:
        return CakeSpecification()
    row = result.data[0]
    fields = {key: row.get(key) for key in CakeSpecification.model_fields}
    if fields.get("requested_date") is not None:
        fields["requested_date"] = str(fields["requested_date"])
    return CakeSpecification.model_validate(fields)


def save_specification(order_id: str, spec: CakeSpecification) -> None:
    payload = {"order_id": order_id, **spec.model_dump()}
    supabase_service.table("cake_designs").upsert(payload, on_conflict="order_id").execute()


def submit_order(order_id: str, customer: dict, final_version_id: str, requested_date: str,
                 final_price: float | None, pricing_method: str | None) -> dict:
    updated = (
        supabase_service.table("orders")
        .update(
            {
                **customer,
                "final_version_id": final_version_id,
                "requested_date": requested_date,
                "final_price": final_price,
                "pricing_method": pricing_method,
                "status": "PENDING_APPROVAL",
            }
        )
        .eq("id", order_id)
        .execute()
    )
    return updated.data[0]

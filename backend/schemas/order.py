"""Order and customer schemas."""
import re

from pydantic import BaseModel, EmailStr, field_validator

PHONE_PATTERN = re.compile(r"^\+?[0-9\-\s]{7,15}$")


class CustomerDetails(BaseModel):
    customer_name: str
    customer_phone: str
    customer_email: EmailStr

    @field_validator("customer_name")
    @classmethod
    def name_not_empty(cls, value: str) -> str:
        stripped = value.strip()
        if len(stripped) < 2:
            raise ValueError("Customer name is too short")
        return stripped

    @field_validator("customer_phone")
    @classmethod
    def valid_phone(cls, value: str) -> str:
        stripped = value.strip()
        if not PHONE_PATTERN.match(stripped):
            raise ValueError("Invalid phone number")
        return stripped


class OrderSubmission(CustomerDetails):
    session_id: str
    final_version_id: str
    requested_date: str


class PricingBreakdown(BaseModel):
    materials: float = 0
    labor_hours: float = 0
    labor_cost: float = 0
    complexity_cost: float = 0
    extras: float = 0
    final_price: float

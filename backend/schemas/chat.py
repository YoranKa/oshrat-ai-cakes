"""Structured output schema for the Cake Designer Agent (spec section 24)."""
from typing import Optional

from pydantic import BaseModel


class FrenchWord(BaseModel):
    word: str
    translation: str


class CakeUpdates(BaseModel):
    """Fields the agent extracted from the latest user message. Null = no change."""
    occasion: Optional[str] = None
    guests: Optional[int] = None
    size: Optional[str] = None
    shape: Optional[str] = None
    layers: Optional[int] = None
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


class DesignerResponse(BaseModel):
    message: str
    cake_updates: CakeUpdates
    french_word: FrenchWord

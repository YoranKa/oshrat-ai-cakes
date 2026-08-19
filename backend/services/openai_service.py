"""OpenAI SDK helpers: structured chat completions and image generation."""
import base64
from functools import lru_cache
from typing import Type, TypeVar

from openai import OpenAI
from pydantic import BaseModel

from config import Config

T = TypeVar("T", bound=BaseModel)


@lru_cache(maxsize=1)
def get_client() -> OpenAI:
    if not Config.OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY is not configured")
    return OpenAI(api_key=Config.OPENAI_API_KEY)


def structured_completion(system_prompt: str, messages: list[dict], schema: Type[T]) -> T:
    """Run a chat completion that must return the given Pydantic schema."""
    response = get_client().beta.chat.completions.parse(
        model=Config.CHAT_MODEL,
        messages=[{"role": "system", "content": system_prompt}, *messages],
        response_format=schema,
    )
    parsed = response.choices[0].message.parsed
    if parsed is None:
        raise RuntimeError("Model did not return a structured response")
    return parsed


def generate_image(prompt: str) -> bytes:
    """Generate a single image (spec section 28) and return PNG bytes."""
    response = get_client().images.generate(
        model=Config.IMAGE_MODEL,
        prompt=prompt,
        n=1,
        size="1024x1024",
    )
    b64 = response.data[0].b64_json if response.data else None
    if not b64:
        raise RuntimeError("Image generation returned no data")
    return base64.b64decode(b64)

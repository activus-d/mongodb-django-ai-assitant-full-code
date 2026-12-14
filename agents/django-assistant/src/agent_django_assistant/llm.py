"""LLM provider selection for django-assistant."""

from __future__ import annotations

import os

from google.adk.models.lite_llm import LiteLlm
from google.adk.models import BaseLlm

MODEL = "openai/nvidia/nemotron-3.5-lightning:free"


def build_llm(temperature: float = 0) -> BaseLlm:
    api_key = os.environ.get("LLM_API_KEY", "")
    if not api_key:
        raise RuntimeError("LLM_API_KEY is missing; add it to .env or project secrets")
    # Endpoint deployments use opaque aliases whose model family cannot be
    # inferred, so the provider default governs; the LangGraph gateway builders
    # omit temperature for the same reason.
    return LiteLlm(
        model=MODEL,
        api_key=api_key,
        api_base="https://openrouter.ai/api/v1",
        # Keep the model's reasoning out of the reply.
        extra_body={"reasoning": {"exclude": True}},
    )

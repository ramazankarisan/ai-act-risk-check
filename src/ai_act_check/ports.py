"""Ports: the small interfaces the core depends on. Adapters implement them.

The core never imports a vendor SDK. It asks for "something that can complete JSON" or
"something that can search chunks", and the caller passes in a concrete adapter.
"""

from typing import Protocol

from pydantic import BaseModel

from ai_act_check.corpus import Chunk
from ai_act_check.facts import ExtractedFacts


class Usage(BaseModel):
    """Cost and speed of one LLM call."""

    model: str  # model id reported by the provider
    input_tokens: int
    output_tokens: int
    latency_ms: float


class LLMError(Exception):
    """An LLM call failed. Adapters raise it instead of the errors of their vendor."""


class LLMRefusedError(LLMError):
    """The model refused to answer, or a content filter blocked the prompt or the answer."""

    def __init__(self, message: str, usage: Usage | None = None) -> None:
        """Keep the usage of the refused call, if the provider reported it."""
        super().__init__(message)
        self.usage = usage


class LLMClient(Protocol):
    """Anything that turns a prompt into a validated pydantic object."""

    # `[T: BaseModel]` is a type parameter: whatever schema class you pass in,
    # you get an instance of that same class back.
    def complete_json[T: BaseModel](
        self, system: str, user: str, schema: type[T]
    ) -> tuple[T, Usage]:
        """Send the prompt and return the answer parsed as `schema`, plus usage.

        Raises `LLMRefusedError` if there is no answer because of a refusal or a content filter,
        and `LLMError` if the call failed for another reason. An answer that does not match
        `schema` raises pydantic's `ValidationError`.
        """
        ...


class Retriever(Protocol):
    """Anything that finds the corpus chunks most relevant to a query."""

    def search(self, query: str, top_k: int = 8) -> list[Chunk]:
        """Return up to `top_k` chunks, best match first."""
        ...


class Extractor(Protocol):
    """Anything that reads the facts about an AI system out of its description."""

    def extract(self, description: str) -> ExtractedFacts:
        """Return the facts; what the description does not say is "unknown".

        Raises `LLMRefusedError` if the model refuses to read the description.
        """
        ...

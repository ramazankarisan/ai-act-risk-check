"""LLMClient for a Microsoft Foundry project, keyless via Microsoft Entra ID.

Uses `azure-ai-projects` to get an OpenAI client that is already authenticated with
`DefaultAzureCredential` (for example after `az login`), then calls the Responses API
with structured output. No API keys.
"""

import os
import time
from collections.abc import Mapping
from typing import Any, Self

from azure.core.exceptions import AzureError
from openai import APIError, OpenAI, OpenAIError
from pydantic import BaseModel, ValidationError

from ai_act_check.ports import LLMError, LLMRefusedError, Usage

ENDPOINT_ENV = "AZURE_AI_PROJECT_ENDPOINT"  # e.g. https://<resource>.services.ai.azure.com/api/projects/<project>
MAX_RETRIES = 6  # with growing pauses; a rate limit must not stop a long eval
DEPLOYMENT_ENV = "AZURE_AI_MODEL_DEPLOYMENT_NAME"  # name of the model deployment in the project

# Error codes of a request or an answer that a filter blocked. OpenAI sends `invalid_prompt` with
# different wordings, so its message is not checked: if in doubt, a human decides.
BLOCKED_CODES = {
    "content_filter",
    "invalid_prompt",
    "bio_policy",
    "cyber_policy",
    "misalignment_policy_violation",
}


class FoundryLLMClient:
    """Calls a model deployment in a Foundry project. Implements the `LLMClient` port."""

    def __init__(self, openai_client: OpenAI, deployment: str) -> None:
        """Use an already authenticated OpenAI client and a deployment name."""
        self._openai = openai_client
        self.deployment = deployment

    @classmethod
    def from_env(cls) -> Self:
        """Build a client from the env vars, signed in with `DefaultAzureCredential`."""
        endpoint = _require_env(ENDPOINT_ENV)
        deployment = _require_env(DEPLOYMENT_ENV)

        # Imported here so the rest of the package loads without touching Azure.
        from azure.ai.projects import AIProjectClient
        from azure.identity import DefaultAzureCredential

        project = AIProjectClient(endpoint=endpoint, credential=DefaultAzureCredential())
        return cls(project.get_openai_client().with_options(max_retries=MAX_RETRIES), deployment)

    def complete_json[T: BaseModel](
        self, system: str, user: str, schema: type[T]
    ) -> tuple[T, Usage]:
        """Ask the deployment for a JSON answer that matches `schema`, and time the call.

        Raises `LLMRefusedError` for a refusal or a content filter, `LLMError` for any other
        OpenAI or Azure error, and `ValidationError` if the JSON does not match `schema`.
        """
        start = time.perf_counter()
        try:
            # The raw response keeps the body, which `parse` drops if the text is no valid JSON.
            raw = self._openai.responses.with_raw_response.parse(
                model=self.deployment, instructions=system, input=user, text_format=schema
            )
        except (OpenAIError, AzureError) as error:
            if isinstance(error, APIError) and error.code in BLOCKED_CODES:
                raise LLMRefusedError(f"blocked by a filter: {error.code} {error}") from error
            raise LLMError(f"{type(error).__name__}: {error}") from error
        body = raw.http_response.json()
        usage = _usage(body, (time.perf_counter() - start) * 1000)
        if reason := _refusal(body):
            raise LLMRefusedError(reason, usage)
        if error_body := body.get("error"):
            raise LLMError(f"{error_body.get('code')}: {error_body.get('message')}")
        try:
            parsed = raw.parse().output_parsed
        except ValidationError as error:
            if _is_prose(error) and not body.get("incomplete_details"):
                raise LLMRefusedError("answered with text instead of JSON", usage) from error
            raise
        if parsed is None:
            raise LLMError(f"deployment {self.deployment!r} returned no parsed output")
        return parsed, usage


def _usage(body: Mapping[str, Any], latency_ms: float) -> Usage:
    """Read model and tokens from the body of a response."""
    tokens = body.get("usage") or {}
    return Usage(
        model=body["model"],
        input_tokens=tokens.get("input_tokens", 0),
        output_tokens=tokens.get("output_tokens", 0),
        latency_ms=latency_ms,
    )


def _refusal(body: Mapping[str, Any]) -> str | None:
    """Return why a response has no full answer: a filter or a refusal. None if neither."""
    codes = {
        (body.get("incomplete_details") or {}).get("reason"),
        (body.get("error") or {}).get("code"),
    }
    if blocked := codes & BLOCKED_CODES:
        message = (body.get("error") or {}).get("message", "")
        return f"blocked by a filter: {blocked.pop()} {message}".rstrip()
    parts = [part for item in body.get("output") or [] for part in item.get("content") or []]
    if any(part.get("type") == "refusal" for part in parts):
        return "refused by the model"
    return None


def _is_prose(error: ValidationError) -> bool:
    """True if the model wrote a sentence instead of JSON, for example "I'm sorry, but ...".

    gpt-6-luna refuses this way, without a refusal field. JSON that is cut off or does not match
    the schema has a `{` or starts with `[`, and is another problem.
    """
    first = error.errors()[0]
    text = str(first["input"]).lstrip()
    return first["type"] == "json_invalid" and bool(text) and "{" not in text and text[0] != "["


def _require_env(name: str) -> str:
    """Return the env var's value, or raise with a hint if it is missing."""
    value = os.environ.get(name, "").strip()
    if not value:
        raise RuntimeError(f"environment variable {name} is not set")
    return value

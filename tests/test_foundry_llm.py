"""Tests for the Foundry LLM adapter, using the OpenAI client with a fake network."""

import json
from collections.abc import Callable
from typing import Any

import httpx2
import pytest
from azure.core.exceptions import ClientAuthenticationError
from openai import OpenAI
from pydantic import BaseModel, ValidationError

from ai_act_check.adapters.foundry_llm import (
    DEPLOYMENT_ENV,
    ENDPOINT_ENV,
    FoundryLLMClient,
)
from ai_act_check.ports import LLMError, LLMRefusedError


class Answer(BaseModel):
    """Small schema for the tests."""

    label: str


def body(*content: dict[str, Any], **changes: Any) -> dict[str, Any]:
    """A response of the Responses API with one message."""
    message = {"id": "o", "type": "message", "role": "assistant", "status": "completed"}
    return {
        "id": "r",
        "object": "response",
        "created_at": 1,
        "model": "gpt-test-2025",
        "status": "completed",
        "output": [{**message, "content": list(content)}],
        "usage": {"input_tokens": 11, "output_tokens": 7, "total_tokens": 18},
        **changes,
    }


def text(value: str) -> dict[str, Any]:
    return {"type": "output_text", "text": value, "annotations": []}


OK_BODY = body(text('{"label": "ok"}'))
type Respond = Callable[[httpx2.Request], httpx2.Response]


def client_with(respond: Respond) -> FoundryLLMClient:
    """Build the adapter around a real OpenAI client whose network is faked."""
    http = httpx2.Client(transport=httpx2.MockTransport(respond))
    openai = OpenAI(api_key="test", base_url="http://test", max_retries=0, http_client=http)
    return FoundryLLMClient(openai, "my-deployment")


def make_client(answer: dict[str, Any] = OK_BODY, status: int = 200) -> FoundryLLMClient:
    """Build the adapter with one fixed answer of the network."""
    return client_with(lambda request: httpx2.Response(status, json=answer))


def test_complete_json_passes_prompt_and_schema_to_responses_api() -> None:
    requests: list[dict[str, Any]] = []

    def respond(request: httpx2.Request) -> httpx2.Response:
        requests.append(json.loads(request.content))
        return httpx2.Response(200, json=OK_BODY)

    client_with(respond).complete_json("be brief", "classify this", Answer)

    assert len(requests) == 1
    assert requests[0]["model"] == "my-deployment"
    assert requests[0]["instructions"] == "be brief"
    assert requests[0]["input"] == "classify this"
    assert requests[0]["text"]["format"]["schema"]["properties"].keys() == {"label"}


def test_complete_json_returns_parsed_answer_and_usage() -> None:
    parsed, usage = make_client().complete_json("s", "u", Answer)

    assert parsed == Answer(label="ok")
    assert usage.model == "gpt-test-2025"
    assert usage.input_tokens == 11
    assert usage.output_tokens == 7
    assert usage.latency_ms >= 0


def test_complete_json_without_usage_reports_zero_tokens() -> None:
    _, usage = make_client({**OK_BODY, "usage": None}).complete_json("s", "u", Answer)

    assert usage.input_tokens == 0
    assert usage.output_tokens == 0


def test_complete_json_without_parsed_output_raises_value_error() -> None:
    with pytest.raises(ValueError, match="no parsed output"):
        make_client(body()).complete_json("s", "u", Answer)


FILTERED = {"status": "incomplete", "incomplete_details": {"reason": "content_filter"}}


@pytest.mark.parametrize(
    "answer",
    [
        body(text("I'm sorry, but I cannot assist with that request.")),  # how gpt-6-luna refuses
        body({"type": "refusal", "refusal": "No."}),
        body(**FILTERED),
        body(text('{"lab'), **FILTERED),  # the filter cut the answer off
    ],
)
def test_a_refusal_has_its_own_error_and_keeps_the_usage(answer: dict[str, Any]) -> None:
    with pytest.raises(LLMRefusedError) as caught:
        make_client(answer).complete_json("s", "u", Answer)

    assert caught.value.usage is not None
    assert caught.value.usage.input_tokens == 11


def test_a_blocked_prompt_is_a_refusal() -> None:
    error = {"message": "The response was filtered", "code": "content_filter"}

    with pytest.raises(LLMRefusedError, match="content_filter"):
        make_client({"error": error}, status=400).complete_json("s", "u", Answer)


def test_other_openai_errors_do_not_reach_the_core() -> None:
    error = {"message": "No such deployment", "code": "x"}

    with pytest.raises(LLMError, match="No such deployment") as caught:
        make_client({"error": error}, status=404).complete_json("s", "u", Answer)

    assert not isinstance(caught.value, LLMRefusedError)


def test_azure_sign_in_errors_do_not_reach_the_core() -> None:
    def no_token() -> str:
        raise ClientAuthenticationError("run az login")

    openai = OpenAI(api_key=no_token, base_url="http://test", max_retries=0)

    with pytest.raises(LLMError, match="az login"):
        FoundryLLMClient(openai, "my-deployment").complete_json("s", "u", Answer)


@pytest.mark.parametrize("wrong", ['{"lab', '{"other": 1}', ""])
def test_broken_json_is_not_a_refusal(wrong: str) -> None:
    with pytest.raises(ValidationError):
        make_client(body(text(wrong))).complete_json("s", "u", Answer)


def test_deployment_is_exposed() -> None:
    client = make_client()

    assert client.deployment == "my-deployment"


@pytest.mark.parametrize("missing", [ENDPOINT_ENV, DEPLOYMENT_ENV])
def test_from_env_names_the_missing_env_var(monkeypatch: pytest.MonkeyPatch, missing: str) -> None:
    monkeypatch.setenv(ENDPOINT_ENV, "https://example.test/api/projects/p")
    monkeypatch.setenv(DEPLOYMENT_ENV, "my-deployment")
    monkeypatch.delenv(missing)

    with pytest.raises(RuntimeError, match=missing):
        FoundryLLMClient.from_env()


def test_from_env_treats_blank_value_as_missing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(ENDPOINT_ENV, "   ")
    monkeypatch.setenv(DEPLOYMENT_ENV, "my-deployment")

    with pytest.raises(RuntimeError, match=ENDPOINT_ENV):
        FoundryLLMClient.from_env()

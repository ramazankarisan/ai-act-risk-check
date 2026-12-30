"""Fakes shared by the tests of the pipeline parts."""

from pydantic import BaseModel

from ai_act_check.ports import Usage


class ScriptedLLM:
    """Returns the given answers in order, one per call, and records the prompts."""

    def __init__(self, *answers: BaseModel) -> None:
        self.answers = list(answers)
        self.calls: list[tuple[str, str]] = []

    def complete_json[T: BaseModel](
        self, system: str, user: str, schema: type[T]
    ) -> tuple[T, Usage]:
        answer = self.answers[len(self.calls)]
        self.calls.append((system, user))
        assert isinstance(answer, schema)
        usage = Usage(model="gpt-test", input_tokens=10, output_tokens=5, latency_ms=1.0)
        return answer, usage

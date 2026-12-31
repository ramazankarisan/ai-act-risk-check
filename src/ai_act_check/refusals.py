"""Ask an LLM again if it refuses to answer."""

import logging

from pydantic import BaseModel

from ai_act_check.ports import LLMClient, LLMRefusedError, Usage

logger = logging.getLogger(__name__)

MODEL_REFUSED = "model refused"  # the reason of a result without an answer


def ask_twice[T: BaseModel](
    llm: LLMClient, system: str, user: str, schema: type[T]
) -> tuple[T, Usage]:
    """Ask the LLM, and if it refuses, ask the same once more.

    Raises `LLMRefusedError` if it refuses again. The usage is that of the answered call.
    """
    try:
        return llm.complete_json(system, user, schema)
    except LLMRefusedError as error:
        logger.warning("The model refused to answer, asking once more: %s", error)
    return llm.complete_json(system, user, schema)

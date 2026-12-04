
from app.context.prompt_builder import PromptBuilder
from app.core.prompts import KAREN_SYSTEM_PROMPT


def test_build_prompt_without_memories():

    builder = PromptBuilder()

    context = [
        {"role": "user", "content": "Hello KAREN"}
    ]

    result = builder.build_prompt(context)

    assert result[0]["role"] == "system"
    assert result[0]["content"] == KAREN_SYSTEM_PROMPT
    assert result[1:] == context


def test_build_prompt_with_memories():

    builder = PromptBuilder()

    context = [
        {"role": "user", "content": "What is my project?"}
    ]

    memories = [
        "The user is building KAREN.",
        "The user is interested in robotics."
    ]

    result = builder.build_prompt(context, memories)

    assert result[0]["role"] == "system"
    assert "LONG-TERM MEMORY" in result[0]["content"]
    assert "The user is building KAREN." in result[0]["content"]
    assert "The user is interested in robotics." in result[0]["content"]
    assert result[1:] == context


def test_build_prompt_with_empty_memories():

    builder = PromptBuilder()

    context = [
        {"role": "user", "content": "Hello"}
    ]

    result = builder.build_prompt(context, [])

    assert result[0]["content"] == KAREN_SYSTEM_PROMPT
    assert result[1:] == context

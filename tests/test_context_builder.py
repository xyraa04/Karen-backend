
from types import SimpleNamespace

import pytest

from app.context.context_builder import ContextBuilder
from app.context.token_counter import TokenCounter


def create_message(role, content):
    return SimpleNamespace(role=role, content=content)


def test_context_respects_message_limit():
    builder = ContextBuilder(
        token_counter=TokenCounter(),
        max_messages=2
    )

    messages = [
        create_message("user", "First"),
        create_message("assistant", "Second"),
        create_message("user", "Third")
    ]

    result = builder.build_context(messages, token_budget=3000)

    assert len(result) == 2
    assert result[0]["content"] == "Second"
    assert result[1]["content"] == "Third"


def test_context_preserves_chronological_order():
    builder = ContextBuilder(
        token_counter=TokenCounter(),
        max_messages=20
    )

    messages = [
        create_message("user", "First"),
        create_message("assistant", "Second"),
        create_message("user", "Third")
    ]

    result = builder.build_context(messages, token_budget=3000)

    assert [item["content"] for item in result] == [
        "First",
        "Second",
        "Third"
    ]


def test_context_respects_token_budget():
    builder = ContextBuilder(
        token_counter=TokenCounter()
    )

    messages = [
        create_message("user", "A" * 40),
        create_message("assistant", "B" * 20)
    ]

    result = builder.build_context(messages, token_budget=15)

    assert len(result) == 1
    assert result[0]["content"] == "B" * 20


def test_latest_message_exceeding_budget_raises_error():
    builder = ContextBuilder(
        token_counter=TokenCounter()
    )

    messages = [
        create_message("user", "A" * 100)
    ]

    with pytest.raises(ValueError):
        builder.build_context(messages, token_budget=5)


def test_invalid_token_budget():
    builder = ContextBuilder(
        token_counter=TokenCounter()
    )

    with pytest.raises(ValueError):
        builder.build_context([], token_budget=0)

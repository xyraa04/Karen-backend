
import pytest

from app.context.token_counter import TokenCounter
from app.context.context_budget_manager import ContextBudgetManager


def test_calculate_context_budget():
    counter = TokenCounter()

    manager = ContextBudgetManager(
        token_counter=counter,
        max_context_tokens=8192,
        response_reserve=1024,
        formatting_overhead=100
    )

    budget = manager.calculate_context_budget("A" * 400)

    # 400 characters / 4 = 100 estimated tokens.
    assert budget == 6968


def test_empty_system_prompt():
    manager = ContextBudgetManager(
        token_counter=TokenCounter(),
        max_context_tokens=8192,
        response_reserve=1024,
        formatting_overhead=100
    )

    budget = manager.calculate_context_budget("")

    assert budget == 7068


def test_insufficient_context_budget():
    manager = ContextBudgetManager(
        token_counter=TokenCounter(),
        max_context_tokens=100,
        response_reserve=80,
        formatting_overhead=20
    )

    with pytest.raises(ValueError):
        manager.calculate_context_budget("Hello")


def test_invalid_configuration():
    with pytest.raises(ValueError):
        ContextBudgetManager(
            token_counter=TokenCounter(),
            max_context_tokens=0
        )

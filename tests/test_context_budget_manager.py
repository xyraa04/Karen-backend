
import pytest

from app.context.token_counter import TokenCounter
from app.context.context_budget_manager import ContextBudgetManager


def test_calculates_context_budget():

    counter = TokenCounter()

    manager = ContextBudgetManager(
        token_counter=counter,
        max_context_tokens=8192,
        response_reserve=1024,
        formatting_overhead=100
    )

    budget = manager.calculate_context_budget("A" * 400)

    assert budget == 6968


def test_larger_system_prompt_reduces_budget():

    counter = TokenCounter()

    manager = ContextBudgetManager(
        token_counter=counter,
        max_context_tokens=8192,
        response_reserve=1024,
        formatting_overhead=100
    )

    small_budget = manager.calculate_context_budget("A" * 400)
    large_budget = manager.calculate_context_budget("A" * 4000)

    assert large_budget < small_budget


def test_rejects_insufficient_budget():

    counter = TokenCounter()

    manager = ContextBudgetManager(
        token_counter=counter,
        max_context_tokens=100,
        response_reserve=50,
        formatting_overhead=50
    )

    with pytest.raises(ValueError):
        manager.calculate_context_budget("System prompt")

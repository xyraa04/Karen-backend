
from app.context.token_counter import TokenCounter


def test_count_tokens():
    counter = TokenCounter()

    result = counter.count_tokens("Hello KAREN")

    assert result == 3


def test_count_empty_text():
    counter = TokenCounter()

    assert counter.count_tokens("") == 0


def test_count_message_tokens():
    counter = TokenCounter()

    message = {
        "role": "user",
        "content": "Hello KAREN"
    }

    assert counter.count_message_tokens(message) == 9


def test_count_multiple_messages():
    counter = TokenCounter()

    messages = [
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Hello! How can I help?"}
    ]

    result = counter.count_messages_tokens(messages)

    assert result > 0

"""Wake-word handling aur assistant loop logic ke tests."""

import pytest

from bhidu.assistant import Assistant
from bhidu.config import Config


@pytest.fixture()
def assistant() -> Assistant:
    # text_mode=True => mic nahi chahiye; pyttsx3 na ho to silent fallback.
    return Assistant(config=Config(), text_mode=True)


def test_wake_word_required_ignores_without_name(assistant: Assistant) -> None:
    assert assistant._strip_wake_word("open notepad") is None


def test_wake_word_strips_name(assistant: Assistant) -> None:
    assert assistant._strip_wake_word("bhidu open notepad") == "open notepad"


def test_wake_word_only_name_returns_empty(assistant: Assistant) -> None:
    assert assistant._strip_wake_word("bhidu") == ""


def test_no_wake_word_mode_passes_through() -> None:
    config = Config()
    config.require_wake_word = False
    asst = Assistant(config=config, text_mode=True)
    assert asst._strip_wake_word("open notepad") == "open notepad"


def test_handle_text_exit_returns_true(assistant: Assistant) -> None:
    assert assistant.handle_text("bhidu bye") is True


def test_handle_text_without_wake_word_returns_false(assistant: Assistant) -> None:
    # Wake word nahi -> ignore, exit nahi.
    assert assistant.handle_text("bye") is False

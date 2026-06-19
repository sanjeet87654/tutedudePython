"""Mic setup / fallback ke tests (PyAudio ke bina bhi safe chalein)."""

import pytest

from bhidu.config import Config
from bhidu.speech import (
    Listener,
    MicSetupError,
    TextListener,
    build_listener,
    list_microphones,
)


def test_text_mode_always_text_listener() -> None:
    listener = build_listener(Config(), text_mode=True)
    assert isinstance(listener, TextListener)


def test_build_listener_falls_back_when_mic_unavailable() -> None:
    # Is VM par PyAudio nahi hai -> mic setup fail -> text mode fallback.
    listener = build_listener(Config(), text_mode=False)
    assert isinstance(listener, TextListener)


def test_listener_raises_clear_error_without_pyaudio() -> None:
    try:
        import pyaudio  # noqa: F401
    except ImportError:
        with pytest.raises(MicSetupError):
            Listener(Config())
    else:  # pragma: no cover - PyAudio installed (e.g. on a real machine)
        pytest.skip("PyAudio installed; skip the missing-PyAudio path")


def test_list_microphones_returns_list_without_crash() -> None:
    result = list_microphones()
    assert isinstance(result, list)

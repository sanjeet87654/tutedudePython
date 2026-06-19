"""Sunne (STT) aur bolne (TTS) ka layer.

Yeh module microphone se sunne aur awaaz me jawab dene ka kaam karta hai.
Agar microphone ya libraries available nahi hain (jaise testing ke time),
to `TextListener` use karke keyboard se commands type kiye ja sakte hain.
"""

from __future__ import annotations

from typing import Optional

from .config import Config


class Speaker:
    """Bhidu ki awaaz - text ko speech me badalta hai (pyttsx3)."""

    def __init__(self, config: Config) -> None:
        self.config = config
        self._engine = None
        try:
            import pyttsx3  # noqa: WPS433 (lazy import - optional dependency)

            self._engine = pyttsx3.init()
            self._engine.setProperty("rate", config.tts_rate)
            self._engine.setProperty("volume", config.tts_volume)
            self._select_voice()
        except Exception as exc:  # pragma: no cover - depends on system audio
            print(f"[Bhidu] TTS init nahi ho paya ({exc}). Text-only mode me chal raha hoon.")
            self._engine = None

    def _select_voice(self) -> None:
        """Config me diye gaye naam se milti-julti voice chunne ki koshish."""
        if not self._engine or not self.config.tts_voice:
            return
        wanted = self.config.tts_voice.lower()
        for voice in self._engine.getProperty("voices"):
            if wanted in voice.name.lower() or wanted in voice.id.lower():
                self._engine.setProperty("voice", voice.id)
                return

    def say(self, text: str) -> None:
        """Diya gaya text bolo (aur screen par bhi dikhao)."""
        if not text:
            return
        print(f"Bhidu: {text}")
        if self._engine is not None:
            try:
                self._engine.say(text)
                self._engine.runAndWait()
            except Exception as exc:  # pragma: no cover - runtime audio issues
                print(f"[Bhidu] Bol nahi paya ({exc}).")


class Listener:
    """Microphone se sunkar text return karta hai (SpeechRecognition + Google)."""

    def __init__(self, config: Config) -> None:
        self.config = config
        self._sr = None
        self._recognizer = None
        self._mic = None
        try:
            import speech_recognition as sr  # noqa: WPS433

            self._sr = sr
            self._recognizer = sr.Recognizer()
            self._mic = sr.Microphone()
            with self._mic as source:
                self._recognizer.adjust_for_ambient_noise(source, duration=0.6)
        except Exception as exc:  # pragma: no cover - depends on mic hardware
            raise RuntimeError(
                "Microphone setup nahi ho paya. PyAudio install hai? "
                f"Detail: {exc}"
            ) from exc

    def listen(self) -> Optional[str]:
        """Ek baar suno aur jo samajh aaye wo lowercase text lautao."""
        assert self._recognizer is not None and self._mic is not None
        try:
            with self._mic as source:
                audio = self._recognizer.listen(
                    source,
                    timeout=self.config.listen_timeout,
                    phrase_time_limit=self.config.phrase_time_limit,
                )
        except self._sr.WaitTimeoutError:
            return None
        try:
            text = self._recognizer.recognize_google(
                audio, language=self.config.stt_language
            )
            return text.lower().strip()
        except self._sr.UnknownValueError:
            return None
        except self._sr.RequestError as exc:
            print(f"[Bhidu] Speech service tak nahi pahuncha ({exc}).")
            return None


class TextListener:
    """Mic ke bina testing/fallback ke liye keyboard se input leta hai."""

    def __init__(self, config: Config) -> None:
        self.config = config

    def listen(self) -> Optional[str]:
        try:
            text = input("Aap (type karo): ")
        except EOFError:
            return None
        text = text.strip().lower()
        return text or None


def build_speaker(config: Config) -> Speaker:
    return Speaker(config)


def build_listener(config: Config, text_mode: bool):
    """Mode ke hisaab se sahi listener banao."""
    if text_mode:
        return TextListener(config)
    try:
        return Listener(config)
    except RuntimeError as exc:
        print(f"[Bhidu] {exc}")
        print("[Bhidu] Mic nahi mila, text mode par switch kar raha hoon.")
        return TextListener(config)

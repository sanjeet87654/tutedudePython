"""Bhidu ki saari settings ek hi jagah par.

Yahan se aap assistant ka naam, wake word, language, aur apne apps/websites
ke shortcuts customise kar sakte hain.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


# Default applications jinhe Bhidu Windows par khol sakta hai.
# Key = bola jaane wala naam, Value = Windows command/exe.
DEFAULT_APPS: Dict[str, str] = {
    "notepad": "notepad",
    "calculator": "calc",
    "calc": "calc",
    "paint": "mspaint",
    "command prompt": "cmd",
    "cmd": "cmd",
    "powershell": "powershell",
    "file explorer": "explorer",
    "explorer": "explorer",
    "task manager": "taskmgr",
    "control panel": "control",
    "settings": "start ms-settings:",
    "camera": "start microsoft.windows.camera:",
    "word": "winword",
    "excel": "excel",
    "powerpoint": "powerpnt",
    "chrome": "start chrome",
    "edge": "start msedge",
    "vs code": "code",
    "vscode": "code",
    "code": "code",
    "spotify": "start spotify:",
}


# Websites jinhe naam lekar khola ja sakta hai.
DEFAULT_WEBSITES: Dict[str, str] = {
    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "gmail": "https://mail.google.com",
    "github": "https://github.com",
    "whatsapp": "https://web.whatsapp.com",
    "instagram": "https://www.instagram.com",
    "facebook": "https://www.facebook.com",
    "twitter": "https://twitter.com",
    "x": "https://x.com",
    "linkedin": "https://www.linkedin.com",
    "maps": "https://maps.google.com",
    "google maps": "https://maps.google.com",
    "stack overflow": "https://stackoverflow.com",
    "stackoverflow": "https://stackoverflow.com",
    "netflix": "https://www.netflix.com",
    "amazon": "https://www.amazon.in",
    "flipkart": "https://www.flipkart.com",
    "chatgpt": "https://chat.openai.com",
}


@dataclass
class Config:
    """Bhidu ki runtime configuration."""

    # Assistant ka naam (yehi wake word bhi hai).
    name: str = "bhidu"

    # Kya har command se pehle wake word bolna zaroori hai?
    # Agar False hai to Bhidu har sentence ko command maanega.
    require_wake_word: bool = True

    # Speech recognition language. "en-IN" Indian English + Hinglish ke liye
    # achha kaam karta hai. Pure Hindi ke liye "hi-IN" use karein.
    stt_language: str = "en-IN"

    # TTS (bolne wali) settings.
    tts_rate: int = 175          # words per minute
    tts_volume: float = 1.0      # 0.0 - 1.0
    # Voice ka naam ya uska part (e.g. "Heera", "Zira", "David").
    # Khali chhodne par system default voice use hogi.
    tts_voice: str = ""

    # Mic ke saamne kitni der tak ek command sune (seconds).
    listen_timeout: int = 6
    phrase_time_limit: int = 8

    # Kaunsa microphone use karna hai (index). None = system default.
    # Indexes dekhne ke liye: python main.py --list-mics
    mic_index: Optional[int] = None

    # Notes is file me save hote hain (home directory me).
    notes_filename: str = "bhidu_notes.txt"

    apps: Dict[str, str] = field(default_factory=lambda: dict(DEFAULT_APPS))
    websites: Dict[str, str] = field(default_factory=lambda: dict(DEFAULT_WEBSITES))

    # Shutdown/restart jaise risky commands se pehle confirm maange?
    confirm_dangerous: bool = True

    # Exit karne wale shabd.
    exit_words: List[str] = field(
        default_factory=lambda: [
            "exit", "quit", "stop", "band karo", "bandh karo",
            "so jao", "sojao", "bye", "goodbye", "alvida", "ruk ja", "ruk jao",
        ]
    )

"""Bhidu ka main loop - sunna, samajhna, aur jawab dena."""

from __future__ import annotations

import re
from typing import Optional

from .commands import CommandRouter, Context
from .config import Config
from .speech import build_listener, build_speaker


class Assistant:
    def __init__(self, config: Optional[Config] = None, text_mode: bool = False) -> None:
        self.config = config or Config()
        self.text_mode = text_mode
        self.speaker = build_speaker(self.config)
        self.listener = build_listener(self.config, text_mode)
        self.router = CommandRouter(self.config)
        self.ctx = Context(config=self.config, speaker=self.speaker)

    # -- wake word handling ------------------------------------------------
    def _strip_wake_word(self, text: str) -> Optional[str]:
        """Wake word check karo. Match hone par baaki command lautao."""
        if not self.config.require_wake_word:
            return text
        name = self.config.name.lower()
        if name not in text:
            return None
        # Wake word hata kar baaki command nikaalo.
        command = re.sub(rf"\b{name}\b", " ", text).strip()
        command = re.sub(r"\s+", " ", command)
        return command or ""

    # -- main loop ---------------------------------------------------------
    def greet(self) -> None:
        mode = "text mode" if self.text_mode else "voice mode"
        wake = (
            f"Mujhe bulane ke liye pehle '{self.config.name.title()}' bolo, "
            "phir command."
            if self.config.require_wake_word
            else "Seedha command bol do."
        )
        self.speaker.say(
            f"Namaste! Main {self.config.name.title()} hoon, {mode} me ready. {wake}"
        )

    def handle_text(self, text: str) -> bool:
        """Ek command process karo. True agar exit karna hai."""
        text = text.lower().strip()
        if not text:
            return False

        command = self._strip_wake_word(text)
        if command is None:
            # Wake word nahi bola gaya - ignore karo.
            return False
        if command == "":
            self.speaker.say("Haan bolo, main sun raha hoon.")
            return False

        result = self.router.handle(command, self.ctx)
        self.speaker.say(result.reply)
        return result.should_exit

    def run(self) -> None:
        self.greet()
        try:
            while True:
                text = self.listener.listen()
                if text is None:
                    continue
                if self.text_mode:
                    print(f"Aap: {text}")
                should_exit = self.handle_text(text)
                if should_exit:
                    break
        except KeyboardInterrupt:
            self.speaker.say("Theek hai, band kar raha hoon. Bye!")

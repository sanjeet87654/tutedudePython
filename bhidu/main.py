"""Bhidu voice assistant ka entry point.

Chalane ke tareeke:
    python main.py                # voice mode (mic chahiye)
    python main.py --text         # text mode (bina mic ke, type karo)
    python main.py --no-wake      # bina wake word ke (seedha command)
    python main.py --lang hi-IN   # Hindi recognition
    python main.py --list-mics    # available microphones dekho
    python main.py --mic 1        # microphone index 1 use karo
"""

from __future__ import annotations

import argparse

from bhidu.assistant import Assistant
from bhidu.config import Config
from bhidu.speech import list_microphones


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Bhidu - aapka voice assistant")
    parser.add_argument(
        "--text", action="store_true",
        help="Text mode: mic ke bina keyboard se command type karo",
    )
    parser.add_argument(
        "--no-wake", action="store_true",
        help="Wake word ('bhidu') ki zaroorat nahi, seedha command",
    )
    parser.add_argument(
        "--lang", default=None,
        help="Speech recognition language code (default en-IN, Hindi: hi-IN)",
    )
    parser.add_argument(
        "--name", default=None,
        help="Assistant ka naam / wake word badlo (default: bhidu)",
    )
    parser.add_argument(
        "--voice", default=None,
        help="TTS voice ka naam ya uska part (e.g. Heera, Zira, David)",
    )
    parser.add_argument(
        "--list-mics", action="store_true",
        help="Available microphones (index + naam) dikhao aur exit karo",
    )
    parser.add_argument(
        "--mic", type=int, default=None,
        help="Microphone index chuno (--list-mics se index dekho)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.list_mics:
        list_microphones()
        return

    config = Config()
    if args.no_wake:
        config.require_wake_word = False
    if args.lang:
        config.stt_language = args.lang
    if args.name:
        config.name = args.name.lower()
    if args.voice:
        config.tts_voice = args.voice
    if args.mic is not None:
        config.mic_index = args.mic

    assistant = Assistant(config=config, text_mode=args.text)
    assistant.run()


if __name__ == "__main__":
    main()

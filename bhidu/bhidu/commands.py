"""Bhidu ka 'dimaag' - bole gaye text ko samajhkar action karta hai.

Har command ek `Intent` hai jiske paas matching logic (`matches`) aur action
(`run`) dono hote hain. `CommandRouter` text ko sabse pehle match hone wale
intent tak pahuncha deta hai. Matching aur action alag hain taaki testing
ke time bina side-effect ke sirf intent identify kiya ja sake.
"""

from __future__ import annotations

import datetime as _dt
import random
import re
from dataclasses import dataclass
from typing import Callable, List

from . import system
from .config import Config


@dataclass
class Context:
    """Handler ko config aur speaker tak pahunch deta hai."""

    config: Config
    speaker: object  # speech.Speaker (loose typing to avoid import cycle)


@dataclass
class CommandResult:
    reply: str
    should_exit: bool = False


# Handler signature: (text, config) -> CommandResult
Handler = Callable[[str, Context], CommandResult]


@dataclass
class Intent:
    name: str
    matcher: Callable[[str, Config], bool]
    handler: Handler

    def matches(self, text: str, config: Config) -> bool:
        return self.matcher(text, config)


# ---------------------------------------------------------------------------
# Chhote helpers
# ---------------------------------------------------------------------------
def _has_any(text: str, words: List[str]) -> bool:
    return any(w in text for w in words)


_OPEN_WORDS = ["open", "khol", "kholo", "khol do", "launch", "chalu", "start", "chala"]
_SEARCH_WORDS = ["search", "google", "dhund", "khoj", "find", "search karo"]


def _strip_words(text: str, words: List[str]) -> str:
    out = text
    for w in sorted(words, key=len, reverse=True):
        out = out.replace(w, " ")
    return re.sub(r"\s+", " ", out).strip()


# ---------------------------------------------------------------------------
# Handlers
# ---------------------------------------------------------------------------
def _exit(text: str, ctx: Context) -> CommandResult:
    return CommandResult(random.choice([
        "Theek hai, milte hain. Bye!",
        "Chalo, Bhidu ja raha hai. Alvida!",
        "Band kar raha hoon. Jab zaroorat ho bula lena!",
    ]), should_exit=True)


def _greeting(text: str, ctx: Context) -> CommandResult:
    return CommandResult(random.choice([
        "Namaste! Main Bhidu, bolo kya kaam hai?",
        "Hello bhidu yahan! Kaise madad karun?",
        "Hey! Bilkul mast. Bolo kya karna hai?",
    ]))


def _who(text: str, ctx: Context) -> CommandResult:
    return CommandResult(
        "Main Bhidu hoon, aapka personal voice assistant. Main aapka laptop "
        "control kar sakta hoon - apps kholna, search karna, volume, screenshot "
        "aur bahut kuch. 'help' bolkar saari cheezein sun sakte ho."
    )


def _time(text: str, ctx: Context) -> CommandResult:
    now = _dt.datetime.now().strftime("%I:%M %p")
    return CommandResult(f"Abhi {now} baj rahe hain.")


def _date(text: str, ctx: Context) -> CommandResult:
    today = _dt.datetime.now().strftime("%A, %d %B %Y")
    return CommandResult(f"Aaj hai {today}.")


def _open_website(text: str, ctx: Context) -> CommandResult:
    for name, url in ctx.config.websites.items():
        if name in text:
            system.open_url(url)
            return CommandResult(f"{name.title()} khol raha hoon.")
    return CommandResult("Konsi website kholun? Naam clear nahi tha.")


def _open_app(text: str, ctx: Context) -> CommandResult:
    # Sabse lamba match pehle (e.g. 'task manager' > 'task').
    for name in sorted(ctx.config.apps, key=len, reverse=True):
        if name in text:
            ok = system.open_app(ctx.config.apps[name])
            if ok:
                return CommandResult(f"{name.title()} khol raha hoon.")
            return CommandResult(f"{name.title()} open nahi ho paya.")
    return CommandResult("Konsa app kholun? Mujhe pehchaan nahi aaya.")


def _youtube(text: str, ctx: Context) -> CommandResult:
    query = _strip_words(
        text,
        ["youtube", "par", "pe", "play", "chala", "chalao", "song", "gaana",
         "gana", "sunao", "search", "video", "karo", "do", "bhidu"] + _OPEN_WORDS,
    )
    if query:
        system.youtube_search(query)
        return CommandResult(f"YouTube par '{query}' chala raha hoon.")
    system.open_url(ctx.config.websites.get("youtube", "https://youtube.com"))
    return CommandResult("YouTube khol raha hoon.")


def _search(text: str, ctx: Context) -> CommandResult:
    query = _strip_words(
        text, _SEARCH_WORDS + ["karo", "ke liye", "for", "kar do", "bhidu", "about"]
    )
    if not query:
        return CommandResult("Kya search karun? Topic bata do.")
    system.web_search(query)
    return CommandResult(f"Google par '{query}' search kar raha hoon.")


def _wikipedia(text: str, ctx: Context) -> CommandResult:
    query = _strip_words(
        text,
        ["wikipedia", "kaun hai", "kaun the", "kya hai", "ke bare me", "ke baare me",
         "batao", "bata do", "about", "who is", "what is", "tell me", "bhidu"],
    )
    if not query:
        return CommandResult("Kis cheez ke baare me jaanna hai?")
    summary = system.wikipedia_summary(query)
    if summary:
        return CommandResult(summary)
    return CommandResult(
        f"'{query}' ke baare me Wikipedia se kuch nahi mila. (wikipedia library "
        "install hai?)"
    )


def _volume(text: str, ctx: Context) -> CommandResult:
    if _has_any(text, ["mute", "chup", "silent", "awaaz band"]):
        system.volume_mute()
        return CommandResult("Volume mute/unmute kar diya.")
    if _has_any(text, ["badha", "increase", "up", "tez", "zyada", "high", "loud"]):
        system.volume_up()
        return CommandResult("Volume badha raha hoon.")
    system.volume_down()
    return CommandResult("Volume kam kar raha hoon.")


def _brightness(text: str, ctx: Context) -> CommandResult:
    match = re.search(r"(\d{1,3})", text)
    if match:
        level = int(match.group(1))
        if system.set_brightness(level):
            return CommandResult(f"Brightness {min(level, 100)} percent kar di.")
        return CommandResult("Brightness change nahi ho payi.")
    if _has_any(text, ["badha", "increase", "up", "tez", "zyada", "high"]):
        system.set_brightness(90)
        return CommandResult("Brightness badha di.")
    system.set_brightness(30)
    return CommandResult("Brightness kam kar di.")


def _screenshot(text: str, ctx: Context) -> CommandResult:
    path = system.take_screenshot()
    if path:
        return CommandResult(f"Screenshot le liya, save kiya: {path}")
    return CommandResult("Screenshot lene me dikkat aayi.")


def _battery(text: str, ctx: Context) -> CommandResult:
    status = system.battery_status()
    if status:
        return CommandResult(f"Battery {status} hai.")
    return CommandResult("Battery info nahi mil payi.")


def _usage(text: str, ctx: Context) -> CommandResult:
    usage = system.system_usage()
    if usage:
        return CommandResult(usage)
    return CommandResult("System info nahi mil payi.")


def _lock(text: str, ctx: Context) -> CommandResult:
    system.lock_screen()
    return CommandResult("Screen lock kar raha hoon.")


def _cancel_shutdown(text: str, ctx: Context) -> CommandResult:
    system.cancel_shutdown()
    return CommandResult("Shutdown cancel kar diya.")


def _shutdown(text: str, ctx: Context) -> CommandResult:
    delay = 20
    system.shutdown(delay)
    return CommandResult(
        f"Laptop {delay} second me band ho jayega. Rokne ke liye 'cancel "
        "shutdown' bol dena."
    )


def _restart(text: str, ctx: Context) -> CommandResult:
    delay = 20
    system.restart(delay)
    return CommandResult(
        f"Laptop {delay} second me restart hoga. Rokne ke liye 'cancel shutdown' "
        "bol dena."
    )


def _sleep_pc(text: str, ctx: Context) -> CommandResult:
    system.sleep_pc()
    return CommandResult("Laptop ko sleep mode me daal raha hoon.")


def _logoff(text: str, ctx: Context) -> CommandResult:
    system.logoff()
    return CommandResult("Sign out kar raha hoon.")


def _note(text: str, ctx: Context) -> CommandResult:
    import os

    note = _strip_words(
        text, ["note", "likho", "likh do", "yaad rakho", "save karo", "bhidu", "karo"]
    )
    if not note:
        return CommandResult("Kya note karun? Bolo to likh leta hoon.")
    path = os.path.join(os.path.expanduser("~"), ctx.config.notes_filename)
    stamp = _dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    try:
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(f"[{stamp}] {note}\n")
        return CommandResult(f"Note save kar liya: '{note}'")
    except Exception as exc:  # pragma: no cover
        return CommandResult(f"Note save nahi hua: {exc}")


_JOKES = [
    "Teacher: Tum late kyun ho? Bhidu: Sir, aapne hi to kaha tha kabhi haar mat maano!",
    "Programmer ki biwi: Doodh le aana, ande hon to ek dozen. Wo ek dozen doodh le aaya.",
    "Wi-Fi se accha rishta kuch nahi - jaise hi door jao, signal kam ho jaata hai.",
    "Main itna fast hoon ki 'loading' mujhe dekhkar khud load ho jaata hai.",
]


def _joke(text: str, ctx: Context) -> CommandResult:
    try:
        import pyjokes  # noqa: WPS433

        return CommandResult(pyjokes.get_joke(language="en"))
    except Exception:
        return CommandResult(random.choice(_JOKES))


def _help(text: str, ctx: Context) -> CommandResult:
    return CommandResult(
        "Main yeh sab kar sakta hoon: apps kholna (notepad, chrome...), "
        "websites kholna (youtube, gmail...), Google/YouTube/Wikipedia search, "
        "time aur date batana, volume aur brightness control, screenshot lena, "
        "battery aur system status, screen lock, shutdown/restart/sleep, "
        "note likhna, aur jokes sunana. Band karne ke liye 'bye' ya 'stop' bolo."
    )


def _fallback(text: str, ctx: Context) -> CommandResult:
    return CommandResult(random.choice([
        "Sorry, samajh nahi aaya. 'help' bolo to bata du main kya kar sakta hoon.",
        "Yeh main abhi nahi kar paya. Dobara bolo ya 'help' try karo.",
    ]))


# ---------------------------------------------------------------------------
# Matchers
# ---------------------------------------------------------------------------
def _m_exit(text: str, config: Config) -> bool:
    return _has_any(text, config.exit_words)


# 'hello/hey/namaste' kahin bhi aaye to greeting. 'hi'/'yo' chhote hain aur
# Hindi me bhi aate hain (jaise 'tum hi ho'), isliye sirf shuruaat me.
_GREETING_RE = re.compile(
    r"\b(hello|hey|namaste|namaskar|good\s+(morning|evening|afternoon))\b",
)
_GREETING_START_RE = re.compile(r"^(hi+|yo|hey+)\b")


def _m_greeting(text: str, config: Config) -> bool:
    if _GREETING_RE.search(text) or _GREETING_START_RE.match(text):
        return True
    return _has_any(text, ["kaise ho", "kya haal", "kya scene", "kya chal raha"])


def _m_who(text: str, config: Config) -> bool:
    return _has_any(text, [
        "tumhara naam", "tera naam", "who are you", "kaun ho", "tum kaun",
        "introduce", "apne baare", "apne bare",
    ])


def _m_time(text: str, config: Config) -> bool:
    return _has_any(text, ["time", "kitne baje", "samay", "what time", "baj"])


def _m_date(text: str, config: Config) -> bool:
    return _has_any(text, ["date", "din", "what day", "aaj kaun", "kaunsa din", "tareekh"])


def _m_website(text: str, config: Config) -> bool:
    if not _has_any(text, _OPEN_WORDS + ["jaao", "jao", "le chalo"]):
        return False
    return any(name in text for name in config.websites)


def _m_app(text: str, config: Config) -> bool:
    if not _has_any(text, _OPEN_WORDS):
        return False
    return any(name in text for name in config.apps)


def _m_youtube(text: str, config: Config) -> bool:
    if "youtube" in text:
        return True
    return _has_any(text, ["gaana", "gana", "song"]) and _has_any(text, ["play", "chala", "sunao", "bajao"])


def _m_search(text: str, config: Config) -> bool:
    return _has_any(text, _SEARCH_WORDS)


def _m_wikipedia(text: str, config: Config) -> bool:
    return _has_any(text, [
        "wikipedia", "kaun hai", "kaun the", "ke bare me batao", "ke baare me batao",
        "who is", "what is",
    ])


def _m_volume(text: str, config: Config) -> bool:
    return _has_any(text, ["volume", "awaaz", "awaz", "sound"])


def _m_brightness(text: str, config: Config) -> bool:
    return "brightness" in text or "chamak" in text


def _m_screenshot(text: str, config: Config) -> bool:
    return _has_any(text, ["screenshot", "screen shot", "screen capture", "snap le"])


def _m_battery(text: str, config: Config) -> bool:
    return _has_any(text, ["battery", "charge", "charging"])


def _m_usage(text: str, config: Config) -> bool:
    return _has_any(text, ["cpu", "ram", "memory", "system status", "system usage", "performance"])


def _m_lock(text: str, config: Config) -> bool:
    return "lock" in text


def _m_cancel_shutdown(text: str, config: Config) -> bool:
    return _has_any(text, ["cancel shutdown", "shutdown cancel", "shutdown rok", "shutdown mat", "rok do shutdown"])


def _m_shutdown(text: str, config: Config) -> bool:
    return _has_any(text, ["shutdown", "shut down", "band kar do laptop", "laptop band", "computer band", "power off"])


def _m_restart(text: str, config: Config) -> bool:
    return _has_any(text, ["restart", "reboot", "dobara start"])


def _m_sleep(text: str, config: Config) -> bool:
    return _has_any(text, ["sleep mode", "sleep mein", "sula do", "so jaye laptop", "laptop sula"])


def _m_logoff(text: str, config: Config) -> bool:
    return _has_any(text, ["log off", "logoff", "sign out", "logout"])


def _m_note(text: str, config: Config) -> bool:
    return _has_any(text, ["note", "likho", "likh do", "yaad rakho"])


def _m_joke(text: str, config: Config) -> bool:
    return _has_any(text, ["joke", "chutkula", "hasao", "funny"])


def _m_help(text: str, config: Config) -> bool:
    return _has_any(text, ["help", "madad", "kya kar sakte", "commands", "kya kya kar"])


# Order matters: zyada specific intents pehle.
def build_intents() -> List[Intent]:
    return [
        Intent("exit", _m_exit, _exit),
        Intent("who", _m_who, _who),
        Intent("greeting", _m_greeting, _greeting),
        Intent("cancel_shutdown", _m_cancel_shutdown, _cancel_shutdown),
        Intent("time", _m_time, _time),
        Intent("date", _m_date, _date),
        Intent("youtube", _m_youtube, _youtube),
        Intent("website", _m_website, _open_website),
        Intent("app", _m_app, _open_app),
        Intent("wikipedia", _m_wikipedia, _wikipedia),
        Intent("search", _m_search, _search),
        Intent("volume", _m_volume, _volume),
        Intent("brightness", _m_brightness, _brightness),
        Intent("screenshot", _m_screenshot, _screenshot),
        Intent("battery", _m_battery, _battery),
        Intent("usage", _m_usage, _usage),
        Intent("lock", _m_lock, _lock),
        Intent("shutdown", _m_shutdown, _shutdown),
        Intent("restart", _m_restart, _restart),
        Intent("sleep", _m_sleep, _sleep_pc),
        Intent("logoff", _m_logoff, _logoff),
        Intent("note", _m_note, _note),
        Intent("joke", _m_joke, _joke),
        Intent("help", _m_help, _help),
    ]


class CommandRouter:
    """Text ko sahi intent tak route karta hai."""

    def __init__(self, config: Config) -> None:
        self.config = config
        self.intents = build_intents()

    def identify(self, text: str) -> str:
        """Side-effect ke bina intent ka naam batao (testing ke liye)."""
        for intent in self.intents:
            if intent.matches(text, self.config):
                return intent.name
        return "fallback"

    def handle(self, text: str, ctx: Context) -> CommandResult:
        for intent in self.intents:
            if intent.matches(text, self.config):
                return intent.handler(text, ctx)
        return _fallback(text, ctx)

"""Intent routing aur pure handlers ke tests (bina mic/side-effect ke)."""

import pytest

from bhidu.commands import (
    CommandRouter,
    Context,
    _date,
    _greeting,
    _help,
    _joke,
    _time,
    _who,
)
from bhidu.config import Config


@pytest.fixture()
def router() -> CommandRouter:
    return CommandRouter(Config())


@pytest.fixture()
def ctx() -> Context:
    return Context(config=Config(), speaker=object())


@pytest.mark.parametrize(
    "text,expected",
    [
        ("bye", "exit"),
        ("stop", "exit"),
        ("band karo", "exit"),
        ("hello", "greeting"),
        ("namaste bhidu", "greeting"),
        ("kaise ho", "greeting"),
        ("tumhara naam kya hai", "who"),
        ("who are you", "who"),
        ("kitne baje hain", "time"),
        ("what time is it", "time"),
        ("aaj kaunsa din hai", "date"),
        ("tareekh batao", "date"),
        ("open youtube", "youtube"),
        ("gmail kholo", "website"),
        ("open notepad", "app"),
        ("calculator khol do", "app"),
        ("task manager kholo", "app"),
        ("youtube par arijit singh chalao", "youtube"),
        ("ek gaana play karo", "youtube"),
        ("python tutorial search karo", "search"),
        ("google karo weather", "search"),
        ("who is sachin tendulkar", "wikipedia"),
        ("albert einstein ke baare me batao", "wikipedia"),
        ("volume badha do", "volume"),
        ("awaaz kam karo", "volume"),
        ("brightness 70", "brightness"),
        ("screenshot le lo", "screenshot"),
        ("battery kitni hai", "battery"),
        ("cpu usage batao", "usage"),
        ("screen lock kar do", "lock"),
        ("cancel shutdown", "cancel_shutdown"),
        ("laptop shutdown karo", "shutdown"),
        ("restart karo", "restart"),
        ("laptop sula do", "sleep"),
        ("sign out karo", "logoff"),
        ("note likho milk lana hai", "note"),
        ("ek joke sunao", "joke"),
        ("help", "help"),
        ("asdf random gibberish xyz", "fallback"),
    ],
)
def test_intent_identification(router: CommandRouter, text: str, expected: str) -> None:
    assert router.identify(text) == expected


def test_website_needs_open_word(router: CommandRouter) -> None:
    # Sirf 'youtube' bina open word ke -> youtube intent (search), website nahi.
    assert router.identify("youtube") == "youtube"


def test_exit_handler_sets_flag(router: CommandRouter, ctx: Context) -> None:
    result = router.handle("bye", ctx)
    assert result.should_exit is True
    assert result.reply


@pytest.mark.parametrize("handler", [_time, _date, _help, _joke, _who, _greeting])
def test_pure_handlers_return_reply(handler, ctx: Context) -> None:
    result = handler("", ctx)
    assert result.reply
    assert result.should_exit is False


def test_youtube_query_extraction(router: CommandRouter, ctx: Context, monkeypatch) -> None:
    captured = {}
    monkeypatch.setattr(
        "bhidu.system.youtube_search",
        lambda q: captured.setdefault("q", q) or True,
    )
    router.handle("youtube par tum hi ho chalao", ctx)
    assert "tum hi ho" in captured["q"]


def test_search_query_extraction(router: CommandRouter, ctx: Context, monkeypatch) -> None:
    captured = {}
    monkeypatch.setattr(
        "bhidu.system.web_search",
        lambda q: captured.setdefault("q", q) or True,
    )
    router.handle("python decorators search karo", ctx)
    assert "python decorators" in captured["q"]

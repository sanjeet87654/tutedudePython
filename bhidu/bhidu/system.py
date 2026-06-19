"""Operating-system level actions jo Bhidu perform karta hai.

Yeh functions mukhya roop se Windows ke liye likhe gaye hain. Imports
function ke andar lazily hote hain taaki module dusre OS par bhi import ho
sake (testing ke liye) bina crash hue.
"""

from __future__ import annotations

import datetime as _dt
import os
import subprocess
import sys
import webbrowser
from typing import Optional

IS_WINDOWS = sys.platform.startswith("win")


# ---------------------------------------------------------------------------
# Apps aur websites
# ---------------------------------------------------------------------------
def open_app(command: str) -> bool:
    """Diya gaya app/command launch karo. Success par True."""
    try:
        if IS_WINDOWS:
            subprocess.Popen(command, shell=True)
        else:
            # Non-Windows (dev/testing) par sirf log karte hain.
            subprocess.Popen(command, shell=True)
        return True
    except Exception as exc:  # pragma: no cover - depends on OS state
        print(f"[Bhidu] App open nahi hua: {exc}")
        return False


def open_url(url: str) -> bool:
    """Browser me URL kholo."""
    try:
        return webbrowser.open(url)
    except Exception as exc:  # pragma: no cover
        print(f"[Bhidu] URL open nahi hua: {exc}")
        return False


def web_search(query: str) -> bool:
    return open_url(f"https://www.google.com/search?q={_quote(query)}")


def youtube_search(query: str) -> bool:
    return open_url(f"https://www.youtube.com/results?search_query={_quote(query)}")


def _quote(text: str) -> str:
    from urllib.parse import quote_plus

    return quote_plus(text)


# ---------------------------------------------------------------------------
# Volume (Windows media keys via ctypes)
# ---------------------------------------------------------------------------
_VK_VOLUME_MUTE = 0xAD
_VK_VOLUME_DOWN = 0xAE
_VK_VOLUME_UP = 0xAF


def _press_vk(vk_code: int, times: int = 1) -> bool:
    if not IS_WINDOWS:
        print(f"[Bhidu] (dev) media key {hex(vk_code)} x{times}")
        return True
    try:
        import ctypes  # noqa: WPS433

        user32 = ctypes.windll.user32
        for _ in range(times):
            user32.keybd_event(vk_code, 0, 0, 0)
            user32.keybd_event(vk_code, 0, 2, 0)  # KEYEVENTF_KEYUP
        return True
    except Exception as exc:  # pragma: no cover
        print(f"[Bhidu] Volume control fail: {exc}")
        return False


def volume_up(steps: int = 5) -> bool:
    return _press_vk(_VK_VOLUME_UP, steps)


def volume_down(steps: int = 5) -> bool:
    return _press_vk(_VK_VOLUME_DOWN, steps)


def volume_mute() -> bool:
    return _press_vk(_VK_VOLUME_MUTE, 1)


# ---------------------------------------------------------------------------
# Brightness (optional: screen_brightness_control)
# ---------------------------------------------------------------------------
def set_brightness(level: int) -> bool:
    level = max(0, min(100, level))
    try:
        import screen_brightness_control as sbc  # noqa: WPS433

        sbc.set_brightness(level)
        return True
    except Exception as exc:  # pragma: no cover
        print(f"[Bhidu] Brightness set nahi hui: {exc}")
        return False


# ---------------------------------------------------------------------------
# Screenshot
# ---------------------------------------------------------------------------
def take_screenshot(directory: Optional[str] = None) -> Optional[str]:
    directory = directory or os.path.expanduser("~")
    stamp = _dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(directory, f"bhidu_screenshot_{stamp}.png")
    try:
        from PIL import ImageGrab  # noqa: WPS433

        ImageGrab.grab().save(path)
        return path
    except Exception:
        try:
            import pyautogui  # noqa: WPS433

            pyautogui.screenshot(path)
            return path
        except Exception as exc:  # pragma: no cover
            print(f"[Bhidu] Screenshot fail: {exc}")
            return None


# ---------------------------------------------------------------------------
# System info (psutil)
# ---------------------------------------------------------------------------
def battery_status() -> Optional[str]:
    try:
        import psutil  # noqa: WPS433

        batt = psutil.sensors_battery()
        if batt is None:
            return None
        plugged = "charging" if batt.power_plugged else "battery par"
        return f"{int(batt.percent)} percent, {plugged}"
    except Exception as exc:  # pragma: no cover
        print(f"[Bhidu] Battery info nahi mili: {exc}")
        return None


def system_usage() -> Optional[str]:
    try:
        import psutil  # noqa: WPS433

        cpu = psutil.cpu_percent(interval=0.5)
        mem = psutil.virtual_memory().percent
        return f"CPU {int(cpu)} percent par, RAM {int(mem)} percent use ho rahi hai"
    except Exception as exc:  # pragma: no cover
        print(f"[Bhidu] System info nahi mili: {exc}")
        return None


# ---------------------------------------------------------------------------
# Power / session
# ---------------------------------------------------------------------------
def lock_screen() -> bool:
    if not IS_WINDOWS:
        print("[Bhidu] (dev) lock screen")
        return True
    try:
        import ctypes  # noqa: WPS433

        ctypes.windll.user32.LockWorkStation()
        return True
    except Exception as exc:  # pragma: no cover
        print(f"[Bhidu] Lock fail: {exc}")
        return False


def shutdown(delay: int = 5) -> bool:
    return _power_cmd(f"shutdown /s /t {delay}")


def restart(delay: int = 5) -> bool:
    return _power_cmd(f"shutdown /r /t {delay}")


def cancel_shutdown() -> bool:
    return _power_cmd("shutdown /a")


def logoff() -> bool:
    return _power_cmd("shutdown /l")


def sleep_pc() -> bool:
    return _power_cmd("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")


def _power_cmd(cmd: str) -> bool:
    if not IS_WINDOWS:
        print(f"[Bhidu] (dev) power command skip: {cmd}")
        return True
    try:
        os.system(cmd)  # noqa: S605 - controlled, fixed commands
        return True
    except Exception as exc:  # pragma: no cover
        print(f"[Bhidu] Power command fail: {exc}")
        return False


# ---------------------------------------------------------------------------
# Knowledge helpers
# ---------------------------------------------------------------------------
def wikipedia_summary(query: str, sentences: int = 2) -> Optional[str]:
    try:
        import wikipedia  # noqa: WPS433

        return wikipedia.summary(query, sentences=sentences)
    except Exception as exc:  # pragma: no cover - network/lib dependent
        print(f"[Bhidu] Wikipedia se nahi mila: {exc}")
        return None

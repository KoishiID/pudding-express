"""Shared vocabulary for the CLI, publication paths and read-only image service."""

import json
import re
from pathlib import Path

from .art import THEMES

THEME_NAMES = (*THEMES, "cart")
MODES = ("auto", "full", "compact")
LOGIN = re.compile(r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,37}[a-zA-Z0-9])?")


def check_login(value):
    if not LOGIN.fullmatch(value) or "--" in value:
        raise ValueError("Expected a GitHub login, not a path or URL")
    return value.lower()


def settings(path: Path | None):
    values = {} if path is None else json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(values, dict) or set(values) - {"theme", "mode", "show_tools"}:
        raise ValueError("Expected an object with theme, mode and show_tools only")
    if (
        values.get("theme", "strawberry") not in THEME_NAMES
        or values.get("mode", "auto") not in MODES
    ):
        raise ValueError("Unsupported theme or mode")
    if not isinstance(values.get("show_tools", False), bool):
        raise ValueError("show_tools must be a JSON boolean")
    return values


def variant(theme, mode, show_tools):
    if theme not in THEME_NAMES or mode not in MODES or not isinstance(show_tools, bool):
        raise ValueError("Invalid variant")
    return f"{theme}-{mode}-" + ("tools" if show_tools else "plain")

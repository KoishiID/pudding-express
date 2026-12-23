"""Command-line entry point; the offline example never contacts GitHub."""

import argparse
import sys
from http.client import HTTPException
from pathlib import Path

from . import __version__
from .calendar import demo_calendar, fetch_calendar
from .options import MODES, THEME_NAMES, check_login, settings, variant
from .render import render


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate a pixel-art contribution calendar and a static fallback."
    )
    parser.add_argument("--version", action="version", version=f"pudding-express {__version__}")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument(
        "--demo", action="store_true", help="Use synthetic contributions offline"
    )
    source.add_argument(
        "--user", metavar="LOGIN", help="Read a public GitHub calendar without credentials"
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("output"),
        help="Destination folder (default: output)",
    )
    parser.add_argument(
        "--mode",
        choices=MODES,
        help="Automatically shorten dense maps, or force a playback mode",
    )
    parser.add_argument("--theme", choices=THEME_NAMES, help="Visual theme")
    parser.add_argument(
        "--settings", type=Path, help="JSON file; explicit flags take precedence"
    )
    parser.add_argument(
        "--show-tools",
        action=argparse.BooleanOptionalAction,
        default=None,
        help="Include the optional technology strip (off by default)",
    )
    parser.add_argument("--skin", type=Path, help="Local PNG override directory for cart")
    parser.add_argument(
        "--catalog", type=Path, help="Generate a named variant under a dedicated image API root"
    )
    args = parser.parse_args()
    try:
        config = settings(args.settings)
        if "card" in config and args.theme:
            parser.error("Studio cards already select their parts; omit --theme")
        theme = args.theme or config.get("theme", "strawberry")
        mode = args.mode or config.get("mode", "auto")
        show_tools = (
            config.get("show_tools", False) if args.show_tools is None else args.show_tools
        )
        if args.catalog is not None:
            if args.output != Path("output"):
                parser.error("Choose either --catalog or --output")
            name = "demo" if args.demo else check_login(args.user)
            args.output = args.catalog / name / variant(theme, mode, show_tools)
        days = demo_calendar() if args.demo else fetch_calendar(args.user)
        render(
            days,
            args.output,
            mode=mode,
            theme=theme,
            show_tools=show_tools,
            skin_dir=args.skin,
            card=config.get("card"),
        )
    except (ValueError, OSError, HTTPException) as error:
        print(f"pudding-express: {error}", file=sys.stderr)
        return 1
    print(
        f"{sum(day.count for day in days)} contributions on {sum(bool(day.count) for day in days)} active days"
    )
    print(f"Wrote {args.output / 'pudding.gif'} and {args.output / 'pudding.png'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

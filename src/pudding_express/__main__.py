"""Command-line entry point; the offline example never contacts GitHub."""

import argparse
import sys
from http.client import HTTPException
from pathlib import Path

from .art import THEMES
from .calendar import demo_calendar, fetch_calendar
from .render import render


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate a pixel-art contribution calendar and a static fallback."
    )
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
        choices=("auto", "full", "compact"),
        default="auto",
        help="Automatically shorten dense maps, or force a playback mode",
    )
    parser.add_argument(
        "--theme", choices=tuple(THEMES), default="strawberry", help="Color palette"
    )
    args = parser.parse_args()
    try:
        days = demo_calendar() if args.demo else fetch_calendar(args.user)
        render(days, args.output, mode=args.mode, theme=args.theme)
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

"""Convert approved, data-only cards into a static gallery index. Never fetch submission URLs."""

import argparse
import json
import re
from pathlib import Path

from pudding_express.calendar import demo_calendar
from pudding_express.route import plan_route
from pudding_express.studio import Studio


def collect(folder):
    cards = []
    days = demo_calendar()
    for path in sorted(folder.glob("*.json")):
        if (
            not re.fullmatch("[a-z0-9][a-z0-9-]{0,63}", path.stem)
            or path.is_symlink()
            or path.stat().st_size > 1400000
        ):
            raise ValueError("Invalid submission: " + path.name)
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        studio = Studio(data, days, plan_route(days))
        if not all(studio.card.get(k, "").strip() for k in ("name", "author", "license")):
            raise ValueError("Missing name, author or license: " + path.name)
        if len(data.get("assets", {})) > 0:
            raise ValueError(
                "Keep embedded art private until reviewed and added as a built-in part"
            )
        cards.append({"id": "community-" + path.stem, "card": data})
    return cards


def main():
    root = Path(__file__).resolve().parents[1]
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--input", type=Path, default=root / "gallery")
    args.add_argument("--output", type=Path, default=root / "docs/studio/community.js")
    opts = args.parse_args()
    if not opts.input.is_dir():
        args.error("Missing gallery directory")
    data = collect(opts.input)
    # Use JSON.parse so card contents are never treated as JavaScript expressions.
    payload = json.dumps(json.dumps(data, separators=(",", ":"))).replace("<", "\\u003c")
    opts.output.write_text(
        "window.COMMUNITY = JSON.parse(" + payload + ");\n", encoding="ascii"
    )
    print(f"{len(data)} approved cards")


if __name__ == "__main__":
    main()

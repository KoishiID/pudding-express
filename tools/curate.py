"""Data-only community gallery. Review is an explicit operator action, never a web write."""

import argparse
import base64
import hashlib
import json
import re
import sys
from io import BytesIO
from pathlib import Path

from PIL import Image

from pudding_express.calendar import demo_calendar
from pudding_express.route import plan_route
from pudding_express.studio import Studio, custom_asset, parse_card

ROOT = Path(__file__).resolve().parents[1]
CAP = 900000
LICENSES = ("MIT", "CC0-1.0", "CC-BY-4.0")
KINDS = ("card", "actor", "scene", "palette", "words", "vehicle", "items")


def field(value, limit, key, required=True):
    if (
        not isinstance(value, str)
        or len(value) > limit
        or (required and not value.strip())
        or any(not ch.isprintable() for ch in value)
    ):
        raise ValueError("Invalid field: " + key)
    return value.strip()


def normalize(raw, *, login=None):
    """Re-encode pixels only. Reject unknown fields, animation and external resources."""
    if not isinstance(raw, dict):
        raise ValueError("Expected an object")
    if "card" in raw:
        if (
            set(raw) - {"card", "kind", "description", "source", "tags", "consent"}
            or raw.get("consent") is not True
        ):
            raise ValueError("Expected a submission with consent")
        meta = raw
    else:
        if login is not None:
            raise ValueError("Use the submission form")
        meta = {"card": raw, "consent": True, "source": "Built-in parts"}
    card = meta["card"]
    parse_card(card)
    card = dict(card)
    name = field(card.get("name"), 60, "name")
    author = field(login or card.get("author"), 48, "author")
    if (
        author.casefold() in {"pudding express", "official", "官方", "koishiid"}
        and login is not None
    ):
        if not (login and login.lower() == "koishiid"):
            raise ValueError("Reserved author")
    license_id = field(card.get("license"), 35, "license")
    if license_id not in LICENSES:
        raise ValueError("Unsupported public license")
    kind = meta.get("kind", "card")
    if kind not in KINDS:
        raise ValueError("Unsupported submission type")
    tags = meta.get("tags", [])
    if not isinstance(tags, list) or len(tags) > 5:
        raise ValueError("At most five tags")
    tags = list(dict.fromkeys(field(v, 20, "tag") for v in tags))
    source = field(meta.get("source"), 240, "source")
    if card.get("assets") and source == "Built-in parts":
        raise ValueError("Custom art needs a source")
    if len(json.dumps(raw, ensure_ascii=False).encode()) > CAP:
        raise ValueError("Submission too large")
    assets = {}
    for slot, value in card.get("assets", {}).items():
        image = custom_asset(slot, value)
        clean = Image.frombytes("RGBA", image.size, image.tobytes())
        if not clean.getbbox():
            raise ValueError("Blank PNG: " + slot)
        clean.paste(
            (0, 0, 0, 0), mask=clean.getchannel("A").point(lambda a: 255 if a == 0 else 0)
        )
        buffer = BytesIO()
        clean.save(buffer, format="PNG")
        assets[slot] = "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode(
            "ascii"
        )
    card.update(name=name, author=author, license=license_id, assets=assets)
    for key in ("title", "caption", "label"):
        if key in card:
            field(card[key], 80, key, False)
    result = dict(
        card=card,
        kind=kind,
        source=source,
        description=field(meta.get("description", ""), 160, "description", False),
        tags=tags,
        consent=True,
    )
    if len(encode(result)) > CAP:
        raise ValueError("Submission too large")
    return result


def encode(data):
    return (
        json.dumps(data, sort_keys=True, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    ).encode()


def read_submission(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > CAP:
        raise ValueError("Expected a small regular submission file")
    return normalize(json.loads(path.read_text(encoding="utf-8-sig")))


def queue(folder, submission):
    """A pending file cannot enter the public index by itself."""
    if not folder.is_dir() or folder.is_symlink() or folder.resolve().is_relative_to(ROOT):
        raise ValueError("Inbox must be outside the source and public roots")
    payload = encode(submission)
    receipt = hashlib.sha256(payload).hexdigest()[:24]
    target = folder / (receipt + ".json")
    if not target.exists() and sum(1 for _ in folder.glob("*.json")) >= 500:
        raise ValueError("Inbox full")
    try:
        with target.open("xb") as stream:
            stream.write(payload)
    except FileExistsError:
        if target.is_symlink() or target.read_bytes() != payload:
            raise ValueError("Check the existing receipt before retrying") from None
    return receipt


def collect(folder):
    cards = []
    total = 0
    for path in sorted(folder.glob("*.json")):
        if not re.fullmatch("[a-z0-9][a-z0-9-]{0,63}", path.stem):
            raise ValueError("Invalid submission name")
        entry = read_submission(path)
        entry.pop("consent")
        total += len(encode(entry))
        if total > 12000000 or len(cards) >= 180:
            raise ValueError(
                "Gallery budget exceeded. Split the catalog before adding more cards."
            )
        cards.append({"id": "community-" + path.stem, **entry})
    return cards


def index_text(items):
    payload = json.dumps(json.dumps(items, separators=(",", ":"))).replace("<", "\\u003c")
    return "window.COMMUNITY = JSON.parse(" + payload + ");\n"


def review(path, out):
    data = read_submission(path)
    days = demo_calendar()
    stops = plan_route(days)
    s = Studio(data["card"], days, stops)
    last = stops[-1]
    image, score = s.draw(0, (len(stops) - 1, last.last_tick - 5, last.x))
    if score != sum(d.count for d in days):
        raise ValueError("Preview score does not reconcile")
    out.mkdir(parents=True, exist_ok=False)
    image.save(out / "preview.png")
    (out / "submission.json").write_bytes(encode(data))
    return hashlib.sha256(encode(data)).hexdigest()


def approve(path, slug, digest, folder):
    if not re.fullmatch("[a-z0-9][a-z0-9-]{0,63}", slug):
        raise ValueError("Unsafe slug")
    data = encode(read_submission(path))
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Review changed: inspect it again")
    with (folder / (slug + ".json")).open("xb") as f:
        f.write(data)


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--input", type=Path, default=ROOT / "gallery")
    args.add_argument("--output", type=Path, default=ROOT / "docs/studio/community.js")
    action = args.add_mutually_exclusive_group()
    action.add_argument("--review", type=Path)
    action.add_argument("--approve", type=Path)
    args.add_argument("--proof", type=Path)
    args.add_argument("--slug")
    args.add_argument("--digest")
    opts = args.parse_args()
    if opts.review:
        if not opts.proof:
            args.error("Choose a new --proof directory")
        print("Review digest:", review(opts.review, opts.proof))
        return
    if not opts.input.is_dir():
        args.error("Missing gallery directory")
    if opts.approve:
        if not opts.slug or not opts.digest:
            args.error("Specify reviewed --slug and --digest")
        approve(opts.approve, opts.slug, opts.digest, opts.input)
    data = collect(opts.input)
    opts.output.write_text(index_text(data), encoding="ascii")
    print(f"{len(data)} approved cards")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, TypeError, RecursionError) as exc:
        sys.exit(f"curate: {exc}")

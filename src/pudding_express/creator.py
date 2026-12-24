"""Local hand-off for a visual agent. The agent draws; this module never calls a model."""

import argparse
import base64
import json
import re
import sys
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageColor, ImageOps

from .calendar import demo_calendar
from .parts import actor_sheet
from .render import playback, render
from .route import plan_route
from .studio import Studio, custom_asset, parse_card

PNG = "data:image/png;base64,"
POSES = ("idle", "left", "right", "catch")
PRIVATE = "Private preview only"


def read_json(path, limit=1400000):
    if path.stat().st_size > limit:
        raise ValueError("Input is too large")
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path, data):
    path.write_text(
        json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2) + "\n", encoding="utf-8"
    )


def check_card(card):
    scene = parse_card(card)
    for key, data in card.get("assets", {}).items():
        custom_asset(key, data)
    for text in [
        scene.get(k, "") for k in ("name", "author", "license", "title", "caption", "label")
    ]:
        if len(text.encode("utf-16-le")) > 160:
            raise ValueError("Label exceeds Studio limit")
    if any(len(x.encode("utf-16-le")) > 52 for x in scene["badges"]):
        raise ValueError("Badge exceeds Studio limit")
    if len(json.dumps(scene, ensure_ascii=False, indent=2).encode()) > 1399000:
        raise ValueError("Card exceeds Studio limit")
    return scene


def clean_image(stream, *, reference=False):
    with Image.open(stream, formats=("PNG", "JPEG", "WEBP") if reference else ("PNG",)) as im:
        if im.width * im.height > 16000000 or getattr(im, "is_animated", False):
            raise ValueError("Use one still image up to 16 MP")
        if not reference and im.size not in ((32, 28), (128, 28)):
            raise ValueError("Use 32x28 poses or a 128x28 PNG sheet")
        pixels = ImageOps.exif_transpose(im).convert("RGBA")
        if reference:
            pixels.thumbnail((1280, 1280), Image.Resampling.LANCZOS)
        if not pixels.getbbox():
            raise ValueError("Blank image")
        # Do not ship metadata or hidden RGB values from transparent pixels.
        pixels = Image.frombytes("RGBA", pixels.size, pixels.tobytes())
        pixels.paste(
            (0, 0, 0, 0), mask=pixels.getchannel("A").point(lambda a: 255 if a == 0 else 0)
        )
        return pixels


def sprite(card, slot):
    data = card.get("assets", {}).get(slot)
    if data:
        return custom_asset(slot, data)
    key = parse_card(card)[slot]
    if key == "none":
        return None
    return actor_sheet(key).convert("RGBA")


def prepare(args, out):
    path = args.source
    if path.suffix.lower() == ".json":
        task = read_json(path, 12000000)
        if (
            not isinstance(task, dict)
            or task.get("format") != "pudding-wish/1"
            or set(task) != {"format", "slot", "request", "reference", "card"}
        ):
            raise ValueError("Expected a pudding-wish/1 task, not a finished card")
        card, slot, wish = task["card"], task["slot"], task["request"]
        if args.base or args.slot or args.wish:
            raise ValueError("A task already specifies its base, slot and request")
        ref = task["reference"]
        if not isinstance(ref, str) or not ref.startswith(PNG):
            raise ValueError("Expected an embedded local reference")
        image = clean_image(
            BytesIO(base64.b64decode(ref[len(PNG) :], validate=True)), reference=True
        )
    else:
        if path.stat().st_size > 12000000:
            raise ValueError("Reference exceeds 12 MB")
        image = clean_image(path, reference=True)
        card = (
            read_json(args.base)
            if args.base
            else {"schema": 1, "scene": "coast", "palette": "soda", "vehicle": "post"}
        )
        slot = args.slot or "actor"
        wish = args.wish or ""
    if slot not in ("actor", "partner") or not isinstance(wish, str) or len(wish) > 800:
        raise ValueError("Invalid role or request")
    check_card(card)
    image.save(out / "reference.png")
    write_json(out / "base.json", card)
    old = sprite(card, slot)
    if old is not None:
        old.save(out / "previous.png")
    # Only suggestions; do not assume the most frequent color belongs to the character.
    small = image.copy()
    small.thumbnail((160, 160), Image.Resampling.NEAREST)
    visible = [rgb[:3] for rgb in small.get_flattened_data() if rgb[3] > 96]
    if not visible:
        raise ValueError("Reference has no visible subject")
    sample = Image.new("RGB", (len(visible), 1))
    sample.putdata(visible)
    # Discard near-duplicates before the background crowds out small accents.
    palette = sample.quantize(colors=64, method=Image.Quantize.MAXCOVERAGE).convert("RGB")
    chosen = []
    for _, color in sorted(palette.getcolors(), reverse=True):
        if all(
            sum((u - v) ** 2 for u, v in zip(color, prev, strict=True)) >= 36**2
            for prev in chosen
        ):
            chosen.append(color)
        if len(chosen) == 10:
            break
    colors = ["#" + bytes(color).hex() for color in chosen]
    write_json(
        out / "brief.json",
        dict(
            slot=slot,
            request=wish,
            swatches=colors,
            poses=POSES,
            cell=[32, 28],
            foot_y=27,
            hand=[26, 18],
        ),
    )
    return slot


def join_poses(paths):
    sheet = Image.new("RGBA", (128, 28))
    for n, path in enumerate(paths):
        im = clean_image(path)
        if im.size != (32, 28):
            raise ValueError("Each pose must be 32x28")
        sheet.paste(im, (32 * n, 0))
    return sheet


def patch_pixels(before, changes):
    if before is None or before.size != (128, 28):
        raise ValueError("Patching requires an existing four-frame character")
    result = before.copy()
    if not isinstance(changes, list) or not 0 < len(changes) <= 3584:
        raise ValueError("Expected pixel edits")
    for edit in changes:
        if not isinstance(edit, list) or len(edit) != 4:
            raise ValueError("Each edit must be [pose,x,y,#rrggbb]")
        pose, x, y, color = edit
        if (
            pose not in POSES
            or type(x) is not int
            or type(y) is not int
            or not (0 <= x < 32 and 0 <= y < 28)
            or not isinstance(color, str)
            or not re.fullmatch("#[0-9a-fA-F]{6}([0-9a-fA-F]{2})?", color)
        ):
            raise ValueError("Invalid pixel edit")
        result.putpixel((POSES.index(pose) * 32 + x, y), ImageColor.getcolor(color, "RGBA"))
    return result


def differences(old, new, box):
    if box and not (0 <= box[0] < box[2] <= 32 and 0 <= box[1] < box[3] <= 28):
        raise ValueError("Use a half-open 32x28 local box")
    if old is None or old.size != (128, 28):
        if box:
            raise ValueError("Region checks require a four-frame baseline")
        return None
    counts = dict.fromkeys(POSES, 0)
    for y in range(28):
        for u in range(128):
            if old.getpixel((u, y)) == new.getpixel((u, y)):
                continue
            n, x = divmod(u, 32)
            if box and not (box[0] <= x < box[2] and box[1] <= y < box[3]):
                raise ValueError(f"Outside requested region: {POSES[n]} ({x}, {y})")
            counts[POSES[n]] += 1
    if box and not sum(counts.values()):
        raise ValueError("No pixels changed in the requested region")
    return counts


def inspect_sheet(sheet, scene, slot):
    if sheet.size != (128, 28):
        raise ValueError("Supply four poses in a 128x28 strip")
    flags = []
    bounds = []
    frames = []
    x, y = scene["positions"][slot]
    dx, vy = scene["positions"]["vehicle"]
    for n, pose in enumerate(POSES):
        frame = sheet.crop((32 * n, 0, 32 * n + 32, 28))
        alpha = frame.getchannel("A")
        bound = alpha.getbbox()
        if not bound or alpha.getextrema()[0] != 0:
            raise ValueError(f"{pose}: need transparent space and visible art")
        bounds.append(bound)
        frames.append(frame.tobytes())
        if bound[3] < 27:
            flags.append(f"{pose}: check foot baseline")
        if slot == "actor":
            # The handle spans [vx-22, vx-9], at vy+5..vy+6. Walking lifts one pose.
            grip = alpha.crop(
                (dx - 22 - x, vy + 5 - y + (n == 1), dx - 8 - x, vy + 7 - y + (n == 1))
            )
            if not grip.getbbox():
                flags.append(f"{pose}: check hand against handle")
    if len(set(frames)) == 1:
        raise ValueError("All four poses are identical")
    if frames[1] == frames[2]:
        flags.append("Left and right steps are identical")
    if frames[0] == frames[3]:
        flags.append("Catch matches idle")
    return bounds, flags


def make(args, out):
    if args.job:
        if args.slot:
            raise ValueError("--job already specifies the slot")
        args.slot = read_json(args.job / "brief.json", 12000)["slot"]
        if args.slot not in ("actor", "partner"):
            raise ValueError("Invalid task slot")
        args.base = args.job / "base.json"
    args.slot = args.slot or "actor"
    card = read_json(args.base)
    check_card(card)
    old = sprite(card, args.slot)
    if args.patch:
        if not args.only:
            raise ValueError("Supply --only X0 Y0 X1 Y1 for a patch")
        sheet = patch_pixels(old, read_json(args.patch, 160000))
    elif args.poses:
        sheet = join_poses(args.poses)
    else:
        sheet = clean_image(args.sheet)
    return build_result(card, args.slot, sheet, out, only=args.only, license_id=args.license)


def build_result(base, slot, sheet, out, *, only=None, license_id=None):
    """One rendering path for the CLI and local agent; never mutates the source card."""
    from .creator_proof import proof
    from .delivery import offline_html

    if slot not in ("actor", "partner"):
        raise ValueError("Choose actor or partner")
    card = {**base, "assets": dict(base.get("assets", {}))}
    check_card(card)
    old = sprite(card, slot)
    if sheet.size != (128, 28):
        raise ValueError("Expected a 128x28 strip")
    counts = differences(old, sheet, only)
    data = BytesIO()
    sheet.save(data, format="PNG")
    card.setdefault("assets", {})[slot] = PNG + base64.b64encode(data.getvalue()).decode()
    if slot == "partner" and card.get("partner", "none") == "none":
        card["partner"] = "tabby"
    if license_id:
        if only or str(card.get("license", "")).lower().startswith("private"):
            raise ValueError("Do not relicense a private base or a pixel-only revision")
        card["license"] = license_id
    elif not only:
        card["license"] = PRIVATE
    scene = check_card(card)
    bounds, flags = inspect_sheet(sheet, scene, slot)
    write_json(out / "pudding.json", card)
    sheet.save(out / (slot + ".png"))
    days = demo_calendar()
    stops = plan_route(days)
    mode = card.get("mode", "auto")
    render(days, out, card=card, mode=mode, show_tools=scene.get("show_tools", False))
    frames, delay, start = playback(stops, mode)
    studio = Studio(card, days, stops)
    report = proof(out, studio, frames, delay, start, slot, old, sheet, counts)
    report.update(
        role=slot,
        bounds=bounds,
        changed_pixels=counts,
        region=only,
        warnings=flags,
        visual_review="required",
    )
    write_json(out / "review.json", report)
    offline_html(out)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="cmd", required=True)
    start = commands.add_parser("prepare", help="Extract a local reference or workbench task")
    start.add_argument("source", type=Path)
    start.add_argument("--wish")
    start.add_argument("--base", type=Path)
    build = commands.add_parser(
        "make", help="Insert agent-drawn artwork and inspect the actual GIF"
    )
    bases = build.add_mutually_exclusive_group(required=True)
    bases.add_argument("--base", type=Path)
    bases.add_argument(
        "--job", type=Path, help="Prepared task directory with its original role and recipe"
    )
    build.add_argument(
        "--license",
        choices=("MIT", "CC0-1.0", "CC-BY-4.0"),
        help="Only with confirmed rights for the entire design. Never publishes.",
    )
    inputs = build.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--sheet", type=Path)
    inputs.add_argument("--poses", type=Path, nargs=4)
    inputs.add_argument("--patch", type=Path)
    build.add_argument("--only", type=int, nargs=4, metavar=("X0", "Y0", "X1", "Y1"))
    for cmd in (start, build):
        cmd.add_argument("--slot", choices=("actor", "partner"))
        cmd.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        if args.out.exists() or args.out.is_symlink():
            raise ValueError("Choose a new output directory")
        args.out.parent.mkdir(exist_ok=True, parents=True)
        with TemporaryDirectory(dir=args.out.parent) as work:
            staging = Path(work) / "result"
            staging.mkdir()
            if args.cmd == "prepare":
                slot = prepare(args, staging)
                summary = f"Inspect reference.png. Draw {slot} in four poses; no sprite generated by prepare."
            else:
                report = make(args, staging)
                summary = f"Decoded {report['frames']} frames; {report['score']} contributions. Inspect proof.png. Open Pudding.html to edit."
                for warning in report["warnings"]:
                    print("Review:", warning)
            staging.rename(args.out)
        print(summary)
        return 0
    except (
        ValueError,
        TypeError,
        KeyError,
        OSError,
        RecursionError,
        Image.DecompressionBombError,
    ) as exc:
        print(f"pudding-create: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

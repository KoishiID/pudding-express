"""Create a clean Pages artifact. Never publish repository files or secrets wholesale."""

import argparse
import re
import shutil
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1] / "docs"
SCRIPTS = (
    "media",
    "catalog",
    "community",
    "paint",
    "encode",
    "guide",
    "install",
    "workshop",
    "postbud",
    "creator",
    "delivery",
    "app",
)
CROPS = ("cards", "download", "import", "parts", "save", "mix", "submission")


def build(destination, connect="", submissions=False):
    if destination.exists():
        raise ValueError("Choose a new empty output path")
    html = (ROOT / "index.html").read_text(encoding="utf8")
    if submissions and not connect:
        raise ValueError("Enable a connector before enabling an inbox")
    if connect:
        u = urlsplit(connect)
        if (
            not re.fullmatch(r"https://[a-z0-9][a-z0-9.-]*[a-z0-9]", connect)
            or ".." in connect
            or "." not in u.hostname
            or u.path
            or u.query
        ):
            raise ValueError("Expected a fixed HTTPS origin without path or credentials")
        if html.count("form-action 'none'") != 1:
            raise ValueError("Unexpected form policy")
        # Cross-origin HTML POSTs must carry a non-null Origin for the connector.
        html = html.replace(
            'name="referrer" content="no-referrer"', 'name="referrer" content="strict-origin"'
        )
        html = html.replace("form-action 'none'", "form-action " + connect).replace(
            "<title>", f'<meta name="pudding-connect" content="{connect}">\n    <title>', 1
        )
    if submissions:
        html = html.replace(
            "<title>", '<meta name="pudding-submissions" content="enabled">\n    <title>', 1
        )
    destination.mkdir(parents=True)
    for part in ("studio", "guide"):
        (destination / part).mkdir()
    paths = [
        "studio/style.css",
        "studio/promenade.png",
        *(f"studio/{s}.js" for s in SCRIPTS),
        *(f"guide/{s}.png" for s in CROPS),
    ]
    for name in paths:
        src = ROOT / name
        if src.is_symlink() or not src.resolve().is_relative_to(ROOT):
            raise ValueError("Unexpected asset link")
        shutil.copyfile(src, destination / name)
    if sorted(re.findall(r'<script src="([^"]+)"', html)) != sorted(
        n for n in paths if n.endswith(".js")
    ):
        raise ValueError("Script allowlist out of sync")
    (destination / "index.html").write_text(html, encoding="utf8")
    (destination / ".nojekyll").touch()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--connect", default="")
    parser.add_argument(
        "--submissions",
        action="store_true",
        help="Show the private review queue on a connected site",
    )
    opts = parser.parse_args()
    try:
        build(opts.destination, opts.connect, opts.submissions)
    except (ValueError, OSError) as e:
        parser.error(str(e))

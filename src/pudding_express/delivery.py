"""Bundle an actual render and the offline editor without task inputs or third-party scripts."""

import base64
import hashlib
import json
import re
from pathlib import Path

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
LESSONS = ("cards", "download", "import", "parts", "save", "mix", "submission")


def bundle_root():
    module = Path(__file__).resolve()
    installed = module.with_name("_view")
    if (installed / "index.html").is_file():
        return installed
    # Source checkouts and editable installs share the reviewed static site.
    if module.parent.parent.name == "src" and (module.parents[2] / "pyproject.toml").is_file():
        return module.parents[2] / "docs"
    raise ValueError("Studio assets missing: reinstall the current Pudding Express wheel")


def b64(data):
    return base64.b64encode(data).decode("ascii")


def png(path):
    return "data:image/png;base64," + b64(path.read_bytes())


def offline_html(out):
    root = bundle_root()
    studio = root / "studio"
    page = (root / "index.html").read_text(encoding="utf8")
    if 'name="pudding-connect"' in page or "form-action 'none'" not in page:
        raise ValueError("Expected an offline Studio template")
    content = {
        "card": json.loads((out / "pudding.json").read_text(encoding="utf-8")),
        "gif": "data:image/gif;base64," + b64((out / "pudding.gif").read_bytes()),
        "still": png(out / "pudding.png"),
        "proof": png(out / "proof.png"),
    }
    # Use inert data, never interpolate names or captions into HTML or executable JS.
    blob = b64(json.dumps(content, ensure_ascii=False, allow_nan=False).encode("utf-8"))
    work = hashlib.sha256((out / "pudding.json").read_bytes()).hexdigest()[:24]
    page = page.replace(
        "<body>",
        f'<body>\n<template id="deliveryPayload" data-work="{work}">{blob}</template>',
        1,
    )
    css = (
        (studio / "style.css")
        .read_text(encoding="utf-8")
        .replace("promenade.png", png(studio / "promenade.png"))
    )
    page = page.replace(
        '<link rel="stylesheet" href="studio/style.css" />', "<style>" + css + "</style>"
    )
    shots = {key: png(root / "guide" / (key + ".png")) for key in LESSONS}
    names = []
    hashes = []

    def inline(match):
        name = match[1]
        names.append(name)
        if name not in SCRIPTS:
            raise ValueError("Unexpected Studio script")
        # Do not copy community entries unrelated to the delivered work.
        source = (
            "window.COMMUNITY=[];"
            if name == "community"
            else (studio / (name + ".js")).read_text(encoding="utf8")
        )
        if name == "guide":
            source = "window.LESSON_SHOTS=" + json.dumps(shots) + ";\n" + source
        if "</script" in source.lower():
            raise ValueError("Unexpected script boundary")
        hashes.append("'sha256-" + b64(hashlib.sha256(source.encode("utf8")).digest()) + "'")
        return "<script>" + source + "</script>"

    page = re.sub(r'<script src="studio/([a-z]+)[.]js"></script>', inline, page)
    if (
        tuple(names) != SCRIPTS
        or 'href="studio/' in page
        or 'src="studio/' in page
        or 'id="deliveryPayload"' not in page
    ):
        raise ValueError("Offline editor resources out of sync")
    page = page.replace("script-src 'self'", "script-src " + " ".join(hashes)).replace(
        "img-src 'self' data: blob:", "img-src data: blob:"
    )
    (out / "Pudding.html").write_bytes(page.encode("utf-8"))

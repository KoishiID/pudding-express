"""Build the local, rights-cleared Postbud walkthrough from the project example only."""

import base64
import json
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

from pudding_express.creator import PNG, main

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "skills/pudding-creator/examples/postbud"


def build():
    import runpy

    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        sheet = work / "poses.png"
        draft = work / "first"
        final = work / "final"
        runpy.run_path(str(EXAMPLE / "draw.py"))["main"](sheet)
        if main(
            [
                "make",
                "--base",
                str(EXAMPLE / "base.json"),
                "--sheet",
                str(sheet),
                "--license",
                "MIT",
                "--out",
                str(draft),
            ]
        ):
            raise ValueError("Could not build Postbud")
        if main(
            [
                "make",
                "--base",
                str(draft / "pudding.json"),
                "--patch",
                str(EXAMPLE / "glints.json"),
                "--only",
                "11",
                "11",
                "22",
                "14",
                "--out",
                str(final),
            ]
        ):
            raise ValueError("Could not check Postbud revision")
        with Image.open(EXAMPLE / "reference.png") as ref:
            ref.thumbnail((360, 320))
            buf = BytesIO()
            ref.convert("RGB").save(buf, format="PNG", optimize=True)
        record = json.loads((final / "review.json").read_text(encoding="utf8"))
        if list(record["changed_pixels"].values()) != [2, 2, 2, 0]:
            raise ValueError("Unexpected changes")
        return dict(
            reference=PNG + base64.b64encode(buf.getvalue()).decode(),
            card=json.loads((final / "pudding.json").read_text(encoding="utf8")),
        )


if __name__ == "__main__":
    (ROOT / "docs/studio/postbud.js").write_text(
        "window.POSTBUD=" + json.dumps(build(), separators=(",", ":")) + ";\n", encoding="ascii"
    )

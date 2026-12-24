"""Check the local tools without a model, account or MCP installation."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from pudding_express.agent import Workspace, paint_strip


def drawing():
    return {
        "palette": {"o": "#fa8833", "b": "#1c4052"},
        "rows": ["." * 32] * 7
        + ["." * 8 + "o" * 16 + "." * 8] * 16
        + ["." * 10 + "bb" + "." * 7 + "bb" + "." * 11] * 5,
        "poses": {"left": [[9, 27, "b"]], "right": [[21, 27, "b"]], "catch": [[7, 7, "o"]]},
    }


class AgentTests(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.artist = Workspace(self.root)

    def test_chat_only_returns_original_and_bounded_revision(self):
        first = self.artist.from_chat(
            drawing(), design={"mode": "compact", "name": "Example", "scene": "shrine"}
        )
        self.assertFalse(list((self.root / "inbox").iterdir()))
        self.assertFalse(list((self.root / "jobs").iterdir()))
        original = (first / "pudding.json").read_bytes()
        edits = [["idle", 12, 11, "#fffcee"]]
        with self.assertRaisesRegex(ValueError, "Outside requested"):
            self.artist.revise(first.name, [0, 0, 4, 4], edits)
        self.assertEqual(list(first.parent.iterdir()), [first])
        new = self.artist.revise(first.name, [11, 10, 14, 13], edits)
        self.assertEqual(original, (first / "pudding.json").read_bytes())
        self.assertTrue((new / "Pudding.html").is_file())
        self.assertTrue((new / "compare.png").is_file())
        self.assertEqual(json.loads((new / "pudding.json").read_bytes())["scene"], "shrine")
        self.assertEqual(
            json.loads((new / "review.json").read_bytes())["changed_pixels"]["idle"], 1
        )

    def test_reject_paths_and_non_pixel_instructions(self):
        for source in (
            "../foo.png",
            "sub/actor.png",
            "C:input.png",
            "sub\\actor.png",
            "bad.py",
        ):
            with self.assertRaises(ValueError):
                self.artist.start(source)
        with self.assertRaises(ValueError):
            self.artist.record("../inbox", "works")
        with self.assertRaises(ValueError):
            paint_strip({**drawing(), "run": "not input"})
        with self.assertRaises(ValueError):
            self.artist.from_chat(drawing(), design={"license": "MIT"})
        self.assertEqual(paint_strip(drawing()).size, (128, 28))

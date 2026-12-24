import base64
import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

from pudding_express.creator import PNG, main
from pudding_express.parts import actor_sheet


class CreatorTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.sheet = self.root / "courier.png"
        actor_sheet("pudding").save(self.sheet)
        self.card = {
            "schema": 1,
            "actor": "rabbit",
            "palette": "ink",
            "scene": "coast",
            "mode": "compact",
            "show_tools": True,
            "title": "Keep me",
        }

    def call(self, *argv, ok=True):
        log = io.StringIO()
        with redirect_stderr(log), redirect_stdout(log):
            result = main(list(map(str, argv)))
        self.assertEqual(result, 0 if ok else 1, log.getvalue())
        return log.getvalue()

    def test_agent_receives_slot_and_real_motion_without_shipping_reference(self):
        task = self.root / "wish.json"
        job = self.root / "job"
        out = self.root / "result"
        task.write_text(
            json.dumps(
                dict(
                    format="pudding-wish/1",
                    slot="partner",
                    request="private request",
                    reference=PNG + base64.b64encode(self.sheet.read_bytes()).decode(),
                    card=self.card,
                )
            )
        )
        self.call("prepare", task, "--out", job)
        self.call("make", "--job", job, "--sheet", self.sheet, "--out", out)
        data = (out / "pudding.json").read_text(encoding="utf8")
        card = json.loads(data)
        self.assertNotIn("private request", data)
        self.assertFalse((out / "reference.png").exists())
        self.assertEqual(set(card["assets"]), {"partner"})
        self.assertNotEqual(card["partner"], "none")
        for k, v in self.card.items():
            self.assertEqual(card[k], v)
        report = json.loads((out / "review.json").read_text(encoding="utf8"))
        self.assertEqual(report["score"], 147)
        self.assertEqual(len({s["frame"] for s in report["samples"]}), 4)
        self.assertIn("required", report["visual_review"])
        with Image.open(out / "pudding.gif") as gif:
            self.assertEqual(gif.size, (960, 444))
            self.assertEqual(gif.n_frames, report["frames"])
            for sample in report["samples"]:
                gif.seek(sample["frame"])
                gif.load()
        self.assertTrue((out / "proof.png").is_file())
        html = (out / "Pudding.html").read_text(encoding="utf8")
        self.assertNotIn('src="studio/', html)
        self.assertNotIn("private request", html)
        self.assertIn("form-action 'none'", html)
        self.assertIn("script-src 'sha256-", html)
        payload = (
            html.split('<template id="deliveryPayload"', 1)[1]
            .split(">", 1)[1]
            .split("</template>", 1)[0]
        )
        embedded = json.loads(base64.b64decode(payload))
        self.assertEqual(set(embedded), {"card", "gif", "still", "proof"})
        self.assertEqual(embedded["card"], card)
        self.assertEqual(
            base64.b64decode(embedded["gif"].split(",")[1]), (out / "pudding.gif").read_bytes()
        )

    def test_allow_only_the_requested_pixels_and_never_overwrite(self):
        card = self.root / "card.json"
        out = self.root / "revision"
        pixel = self.root / "edits.json"
        card.write_text(
            json.dumps(
                {
                    **self.card,
                    "assets": {
                        "actor": PNG + base64.b64encode(self.sheet.read_bytes()).decode()
                    },
                }
            )
        )
        pixel.write_text(json.dumps([["idle", 12, 11, "#425700"]]))
        args = ["make", "--base", card, "--patch", pixel, "--out", out, "--only"]
        log = self.call(*args, 1, 1, 5, 5, ok=False)
        self.assertIn("Outside requested region", log)
        self.assertFalse(out.exists())
        self.call(*args, 12, 11, 13, 12)
        report = json.loads((out / "review.json").read_text(encoding="utf8"))
        self.assertEqual(
            report["changed_pixels"], {"idle": 1, "left": 0, "right": 0, "catch": 0}
        )
        self.assertEqual(
            json.loads((out / "pudding.json").read_text(encoding="utf8"))["palette"], "ink"
        )
        self.assertIn("new output directory", self.call(*args, 12, 11, 13, 12, ok=False))

    def test_no_remote_art_or_static_strip_masquerading_as_motion(self):
        card = self.root / "base.json"
        out = self.root / "result"
        card.write_text(
            json.dumps({"schema": 1, "assets": {"actor": "https://example.org/not-local.png"}})
        )
        self.assertIn(
            "embedded PNG",
            self.call("make", "--base", card, "--sheet", self.sheet, "--out", out, ok=False),
        )
        card.write_text(json.dumps(self.card))
        actor_sheet("pudding").crop((0, 0, 32, 28)).save(self.sheet)
        self.assertIn(
            "identical",
            self.call(
                "make", "--base", card, "--poses", *([self.sheet] * 4), "--out", out, ok=False
            ),
        )
        self.assertFalse(out.exists())

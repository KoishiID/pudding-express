import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from tools.build_pages import build


class SiteTests(unittest.TestCase):
    def test_allowlist_and_optional_connector(self):
        with TemporaryDirectory() as temp:
            dst = Path(temp) / "site"
            build(dst)
            files = [x.relative_to(dst).as_posix() for x in dst.rglob("*") if x.is_file()]
            self.assertEqual(len(files), 23)
            self.assertIn("studio/delivery.js", files)
            self.assertIn("studio/creator.js", files)
            self.assertIn("studio/postbud.js", files)
            self.assertIn("guide/submission.png", files)
            self.assertIn("studio/workshop.js", files)
            self.assertIn("studio/promenade.png", files)
            self.assertIn("studio/install.js", files)
            self.assertIn("guide/cards.png", files)
            self.assertFalse(
                any(p.endswith((".json", ".pem", ".py", ".md", ".gif")) for p in files)
            )
            html = (dst / "index.html").read_text(encoding="utf8")
            self.assertIn("form-action 'none'", html)
            self.assertNotIn('name="pudding-connect"', html)
            connected = Path(temp) / "connected"
            build(connected, "https://connect.example.org", submissions=True)
            html = (connected / "index.html").read_text(encoding="utf8")
            self.assertIn("form-action https://connect.example.org", html)
            self.assertIn('name="pudding-submissions" content="enabled"', html)
            self.assertIn('name="referrer" content="strict-origin"', html)
            self.assertIn('name="pudding-connect" content="https://connect.example.org"', html)

    def test_no_untrusted_form_target(self):
        with TemporaryDirectory() as temp:
            for url in [
                "http://example.org",
                "https://example.org/path",
                "https://foo@example.org",
                "https://example.org?x=y",
            ]:
                with self.assertRaises(ValueError):
                    build(Path(temp) / "site", url)

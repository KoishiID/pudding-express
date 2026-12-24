import base64
import json
import re
from html import unescape
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory, gettempdir
from unittest import TestCase
from urllib.parse import parse_qs, urlencode, urlsplit

from PIL import Image, PngImagePlugin

from tools.connect import Connector, Settings
from tools.curate import ROOT, approve, collect, index_text, normalize, queue, review


def sample(name="Mint stop"):
    stream = BytesIO()
    metadata = PngImagePlugin.PngInfo()
    metadata.add_text("Comment", "not-public")
    Image.new("RGBA", (32, 28), "#46c59a").save(stream, format="PNG", pnginfo=metadata)
    return {
        "kind": "actor",
        "card": {
            "schema": 1,
            "author": "sample",
            "name": name,
            "license": "CC-BY-4.0",
            "assets": {
                "actor": "data:image/png;base64," + base64.b64encode(stream.getvalue()).decode()
            },
        },
        "tags": ["mint"],
        "description": "A tiny green box",
        "source": "Drawn for an offline test",
        "consent": True,
    }


class Author:
    def exchange(self, code, verifier):
        return "mock-only"

    def api(self, token, path):
        if path != "user":
            raise AssertionError("No repository API during submission")
        return {"login": "artist"}


class WorkshopTests(TestCase):
    def test_confirm_then_review_then_publish(self):
        scratch = Path(gettempdir()).resolve()
        with TemporaryDirectory(
            dir=ROOT.parent if scratch.is_relative_to(ROOT) else scratch
        ) as td:
            base = Path(td).resolve()
            box = base / "inbox"
            box.mkdir()
            gallery = base / "approved"
            gallery.mkdir()
            pref = Settings(
                "https://studio.example.org",
                "https://connect.example.org",
                "example",
                "client",
                "test",
                inbox=box,
            )
            app = Connector(pref, Author())
            cookie = ""

            def request(path, data):
                nonlocal cookie
                form = urlencode(data).encode()
                get = path == "/callback"
                result = {}
                env = {
                    "PATH_INFO": path,
                    "REQUEST_METHOD": "GET" if get else "POST",
                    "wsgi.url_scheme": "https",
                    "HTTP_HOST": "connect.example.org",
                    "HTTP_ORIGIN": pref.gallery if path == "/submit" else pref.service,
                    "CONTENT_TYPE": "application/x-www-form-urlencoded",
                    "CONTENT_LENGTH": str(len(form)),
                    "wsgi.input": BytesIO(form),
                    "QUERY_STRING": form.decode() if get else "",
                    "HTTP_COOKIE": cookie,
                }
                html = b"".join(
                    app(
                        env,
                        lambda status, headers: result.update(
                            status=status, headers=dict(headers)
                        ),
                    )
                ).decode()
                self.assertNotIn("mock-only", html)
                if "Set-Cookie" in result["headers"]:
                    cookie = result["headers"]["Set-Cookie"].split(";")[0]
                return int(result["status"].split()[0]), html

            status, page = request("/submit", {"submission": json.dumps(sample())})
            self.assertEqual(status, 200)
            link = unescape(
                re.search('href="(https://github.com/login/oauth/authorize[^" ]+)"', page)[1]
            )
            state = parse_qs(urlsplit(link).query)["state"][0]
            status, page = request("/callback", {"code": "example", "state": state})
            self.assertEqual(status, 200)
            self.assertIn("@artist", page)
            self.assertEqual(list(box.iterdir()), [])
            token = re.search('name="ticket" value="([^"]+)"', page)[1]
            status, page = request("/confirm", {"ticket": token})
            self.assertEqual(status, 200)
            self.assertIn("等待审核", page)
            self.assertEqual(collect(gallery), [])
            (item,) = box.glob("*.json")
            self.assertIn(item.stem, page)
            self.assertEqual(request("/confirm", {"ticket": token})[0], 409)
            self.assertEqual(queue(box, normalize(sample(), login="artist")), item.stem)
            digest = review(item, base / "proof")
            self.assertTrue((base / "proof/preview.png").exists())
            with self.assertRaises(ValueError):
                approve(item, "sample", "bad", gallery)
            approve(item, "sample", digest, gallery)
            (entry,) = collect(gallery)
            self.assertEqual(entry["card"]["author"], "artist")
            self.assertEqual(entry["kind"], "actor")
            pixels = base64.b64decode(entry["card"]["assets"]["actor"].split(",")[1])
            self.assertNotIn(b"not-public", pixels)
            self.assertNotIn("<script>", index_text([{"title": "<script>"}]))

    def test_private_and_untrusted_files_are_not_accepted(self):
        a = sample()
        a["card"]["license"] = "Private preview only"
        with self.assertRaises(ValueError):
            normalize(a)
        a = sample()
        a["card"]["assets"]["actor"] = "https://example.org/remote.png"
        with self.assertRaises(ValueError):
            normalize(a)
        a = sample()
        a["consent"] = False
        with self.assertRaises(ValueError):
            normalize(a)

import base64
import json
import re
from html import unescape
from io import BytesIO
from unittest import TestCase
from unittest.mock import patch
from urllib.parse import parse_qs, urlencode, urlsplit

from tools.connect import ROOT, Connector, Settings


class MockHub:
    def __init__(self):
        self.data = None
        self.writes = []
        self.login = "alice"
        self.revision = "1" * 40
        self.calls = 0
        self.workflow = (ROOT / ".github/workflows/profile.yml").read_bytes()

    def exchange(self, code, verifier):
        self.calls += 1
        if code != "example" or len(verifier) < 43:
            raise AssertionError("Missing code / verifier")
        return "test-only-never-log"

    def api(self, token, path, body=None, missing=False):
        if token != "test-only-never-log":
            raise AssertionError("No token")
        if path == "user":
            return {"login": self.login}
        if path == "repos/alice/calendar":
            return {
                "owner": {"login": self.login},
                "full_name": "alice/calendar",
                "private": False,
                "archived": False,
                "fork": True,
                "permissions": {"push": True},
                "default_branch": "main",
                "source": {"full_name": "KoishiID/pudding-express"},
                "id": 37,
            }
        prefix = "repos/alice/calendar/contents/"
        if not path.startswith(prefix):
            raise AssertionError(path)
        name = path[len(prefix) :].split("?")[0]
        if body:
            self.writes.append((path, body))
            self.data = base64.b64decode(body["content"])
            self.revision = "2" * 40
            return {"commit": {"sha": "b" * 40}}
        if name == ".github/workflows/profile.yml":
            data = self.workflow
        elif name == "pudding.json":
            data = self.data
        else:
            raise AssertionError(path)
        if data is None and missing:
            return None
        return {
            "type": "file",
            "encoding": "base64",
            "sha": self.revision,
            "path": name,
            "content": base64.b64encode(data).decode(),
        }


class ConnectorTests(TestCase):
    def setUp(self):
        self.hub = MockHub()
        self.cfg = Settings(
            "https://pages.example.org",
            "https://connect.example.org",
            "example-app",
            "fake-client",
            "test-secret",
        )
        self.service = Connector(self.cfg, self.hub)
        self.cookie = ""

    def send(self, path, form, origin=None):
        raw = urlencode(form).encode()
        get = path == "/callback"
        response = {}
        env = {
            "HTTP_HOST": "connect.example.org",
            "PATH_INFO": path,
            "REQUEST_METHOD": "GET" if get else "POST",
            "CONTENT_TYPE": "application/x-www-form-urlencoded",
            "wsgi.url_scheme": "https",
            "wsgi.input": BytesIO(raw),
            "CONTENT_LENGTH": str(len(raw)),
            "HTTP_ORIGIN": origin
            or (self.cfg.gallery if path == "/preview" else self.cfg.service),
            "HTTP_COOKIE": self.cookie,
            "QUERY_STRING": raw.decode() if get else "",
        }
        data = b"".join(
            self.service(
                env,
                lambda status, headers: response.update(status=status, headers=dict(headers)),
            )
        ).decode()
        self.assertNotIn("test-only-never-log", data)
        self.assertNotIn("test-secret", data)
        self.assertEqual(response["headers"]["Cache-Control"], "no-store")
        if "Set-Cookie" in response["headers"]:
            cookie = response["headers"]["Set-Cookie"]
            self.assertIn("Secure; HttpOnly; SameSite=Lax", cookie)
            self.cookie = cookie.split(";")[0]
        return int(response["status"].split()[0]), data

    def start(self, mode="create", name="Evening"):
        req = dict(
            repository="alice/calendar",
            branch="main",
            mode=mode,
            recipe=json.dumps(
                {"schema": 1, "name": name, "actor": "rabbit", "scene": "canteen"}
            ),
        )
        status, html = self.send("/preview", req)
        self.assertEqual(status, 200)
        href = unescape(
            re.search('href="(https://github.com/login/oauth/authorize[^" ]+)"', html)[1]
        )
        params = parse_qs(urlsplit(href).query)
        self.assertEqual(params["code_challenge_method"], ["S256"])
        self.assertEqual(params["redirect_uri"], [self.cfg.callback])
        return {"code": "example", "state": params["state"][0]}

    def review(self, mode="create", name="Evening"):
        status, html = self.send("/callback", self.start(mode, name))
        self.assertEqual(status, 200, html[:160])
        self.assertIn("data:image/png;base64,", html)
        self.assertNotIn("<script>", html)
        return {"ticket": re.search('name="ticket" value="([^"]+)"', html)[1]}

    def test_first_install_change_and_replay(self):
        confirm = self.review(name="<script>")
        self.assertFalse(self.hub.writes)
        previous = self.cookie
        status, html = self.send("/confirm", confirm)
        self.assertEqual(status, 200)
        self.assertIn("已回读配置提交", html)
        self.assertEqual(len(self.hub.writes), 1)
        path, body = self.hub.writes[0]
        self.assertEqual(path, "repos/alice/calendar/contents/pudding.json")
        self.assertEqual(body["branch"], "main")
        self.assertNotIn("sha", body)
        self.cookie = previous
        self.assertEqual(self.send("/confirm", confirm)[0], 409)
        self.assertEqual(len(self.hub.writes), 1)
        self.assertEqual(self.send("/confirm", self.review("replace", "Mint"))[0], 200)
        self.assertEqual(self.hub.writes[-1][1]["sha"], "2" * 40)
        self.assertIn("配置未变化", self.send("/confirm", self.review("replace", "Mint"))[1])
        self.assertEqual(len(self.hub.writes), 2)

    def test_cancellation_and_concurrent_change(self):
        self.assertEqual(self.send("/cancel", self.review())[0], 200)
        self.assertFalse(self.hub.writes)
        self.hub.data = b'{"schema":1}'
        confirm = self.review("replace")
        self.hub.revision = "3" * 40
        self.assertEqual(self.send("/confirm", confirm)[0], 409)
        self.assertFalse(self.hub.writes)

    def test_expired_or_invalid_authorization_does_not_write(self):
        self.assertEqual(self.send("/preview", {}, origin="https://other.example.org")[0], 403)
        q = self.start()
        q["state"] = "wrong"
        self.assertEqual(self.send("/callback", q)[0], 403)
        self.assertEqual(self.hub.calls, 0)
        q = self.start()
        self.hub.login = "bob"
        self.assertEqual(self.send("/callback", q)[0], 403)
        self.hub.login = "alice"
        confirm = self.review()
        with patch("tools.connect.time.monotonic", return_value=1e12):
            self.assertEqual(self.send("/confirm", confirm)[0], 409)
        self.assertFalse(self.hub.writes)

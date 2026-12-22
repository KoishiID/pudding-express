import base64
import unittest
from unittest.mock import patch

from tools import setup

REPO = "alice/pudding-express"
PROFILE = "alice/alice"
SHA = "a" * 40


class SetupTest(unittest.TestCase):
    def setUp(self):
        self.text = "# Hi! 你好。"
        self.writes = []
        self.variables = {}
        self.success = True
        for p in (
            patch.object(setup, "api", side_effect=self.api),
            patch.object(setup, "gh", side_effect=self.gh),
            patch("builtins.print"),
        ):
            p.start()
            self.addCleanup(p.stop)

    def gh(self, *args):
        if args[:2] == ("variable", "set"):
            self.variables[args[2]] = args[4]
            return ""
        if args[:2] == ("variable", "get"):
            return self.variables[args[2]]
        raise AssertionError(args)

    def api(self, path, method="GET", **body):
        if method != "GET":
            self.writes.append((method, path))
        if path == "user":
            return {"login": "alice"}
        if path in ("repos/" + REPO, "repos/" + PROFILE):
            return {
                "owner": {"login": "alice"},
                "full_name": path[6:],
                "permissions": {"push": True},
                "archived": False,
                "visibility": "public",
                "default_branch": "main",
            }
        if "/contents/" in path:
            name = path.split("/contents/")[1]
            if method == "PUT":
                self.assertEqual(path, "repos/" + PROFILE + "/contents/README.md")
                self.assertEqual(body["sha"], "old")
                self.text = base64.b64decode(body["content"]).decode()
                return {}
            text = (
                self.text
                if name == "README.md"
                else (setup.ROOT / setup.WORKFLOW).read_text(encoding="utf-8")
            )
            return {
                "sha": "old",
                "type": "file",
                "encoding": "base64",
                "content": base64.b64encode(text.encode()).decode(),
                "path": name,
            }
        if path.endswith("/dispatches"):
            return {"workflow_run_id": 42}
        if path.endswith("/profile.yml"):
            return {"state": "active"}
        if path.endswith("/commits/main"):
            return {"sha": SHA}
        if "/actions/variables" in path:
            return {
                "total_count": len(self.variables),
                "variables": [{"name": k, "value": v} for k, v in self.variables.items()],
            }
        if path.endswith("/runs/42"):
            return {
                "head_sha": SHA,
                "head_branch": "main",
                "path": setup.WORKFLOW,
                "event": "workflow_dispatch",
                "conclusion": "success" if self.success else "failure",
            }
        if path.endswith("/jobs"):
            return {"jobs": [{"name": "publish", "conclusion": "success"}]}
        blobs = {"gif": b"GIF89a", "png": bytes.fromhex("89504e470d0a1a0a")}
        if path.endswith("/trees/output"):
            return {
                "tree": [
                    {"path": "pudding." + key, "size": len(value), "mode": "100644", "sha": key}
                    for key, value in blobs.items()
                ]
            }
        if "/blobs/" in path:
            return {"content": base64.b64encode(blobs[path.split("/")[-1]]).decode()}
        raise AssertionError(path)

    def test_plan_dispatch_resume_and_repeat(self):
        setup.plan(REPO)
        self.assertFalse(self.writes)
        setup.apply(REPO, SHA)
        self.assertEqual(len(self.writes), 1)
        self.assertFalse(self.variables)
        setup.apply(REPO, SHA, 42)
        setup.apply(REPO, SHA, 42)
        self.assertTrue(self.text.startswith("# Hi! 你好。"))
        self.assertEqual(self.text.count(setup.START), 1)
        self.assertEqual([item[0] for item in self.writes], ["POST", "PUT"])
        self.assertEqual(self.variables, {"PUDDING_ENABLED": "true"})

    def test_failed_run_and_wrong_owner_stop_before_writes(self):
        self.success = False
        for repo in ("eve/other", REPO):
            with self.assertRaises(ValueError):
                setup.apply(repo, SHA, 42)
        self.assertFalse(self.writes)
        self.assertFalse(self.variables)

    def test_existing_artwork_or_different_account_is_not_overwritten(self):
        for self.text in ["![old](pudding.gif)", setup.START, setup.END + setup.START]:
            with self.assertRaises(ValueError):
                setup.apply(REPO, SHA)
        self.text = "# Test"
        self.variables["PUDDING_USER"] = "someone-else"
        with self.assertRaises(ValueError):
            setup.apply(REPO, SHA)
        self.assertFalse(self.writes)

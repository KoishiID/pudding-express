import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from pudding_express.api import WindowLimit, resolve_image


class CatalogTests(unittest.TestCase):
    def test_pre_generated_variants_only(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            base = "/v1/calendar/A-cat.gif"
            path, kind = resolve_image(root, base + "?theme=cart&show_tools=true")
            self.assertEqual(path, root / "a-cat/cart-auto-tools/pudding.gif")
            self.assertEqual(kind, "image/gif")
            with self.assertRaises(ValueError):
                resolve_image(root, base + "?theme=cart&theme=mint")
            with self.assertRaises(FileNotFoundError):
                resolve_image(root, "/v1/calendar/../secrets.png")
            limiter = WindowLimit(1)
            self.assertTrue(limiter.allow("127.0.0.1"))
            self.assertFalse(limiter.allow("127.0.0.1"))

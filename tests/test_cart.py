import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

from pudding_express.calendar import demo_calendar
from pudding_express.cart import COLORS, CartSkin
from pudding_express.options import settings
from pudding_express.render import draw_frame, render
from pudding_express.route import plan_route


class CartTests(unittest.TestCase):
    def test_skin_and_footer_do_not_change_landing_score(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            Image.new("RGBA", (32, 28), "#ee3366").save(root / "actor.png")
            days = demo_calendar()
            skin = CartSkin(root)
            stops = plan_route(days)
            first = stops[0]
            fixed = skin.background(days)
            for tick, expected in [(24, 0), (25, 26)]:
                image, score = draw_frame(
                    0, (0, tick, first.x), fixed, stops, 147, COLORS, skin
                )
                self.assertEqual(score, expected)
                self.assertEqual(image.getpixel((2 * (first.x - 33), 290)), (238, 51, 102))
            self.assertFalse(settings(None).get("show_tools", False))
            config = root / "settings.json"
            config.write_text(json.dumps({"theme": "cart", "show_tools": True}))
            render(days, root, mode="compact", skin_dir=root, **settings(config))
            for ext in ["gif", "png"]:
                with Image.open(root / f"pudding.{ext}") as image:
                    self.assertEqual(image.size, (960, 444))
                    if ext == "gif":
                        self.assertGreater(image.n_frames, 1)
            Image.new("RGBA", (16, 16)).save(root / "actor.png")
            old = (root / "pudding.gif").read_bytes()
            with self.assertRaisesRegex(ValueError, "actor.png"):
                render(days, root, skin_dir=root, theme="cart")
            self.assertEqual((root / "pudding.gif").read_bytes(), old)

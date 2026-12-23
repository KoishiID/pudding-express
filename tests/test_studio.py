import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageChops

from pudding_express.calendar import demo_calendar
from pudding_express.render import render
from pudding_express.route import plan_route
from pudding_express.studio import Studio, parse_card


class StudioTests(unittest.TestCase):
    def test_pair_and_color_do_not_move_the_score(self):
        days = demo_calendar()
        stops = plan_route(days)
        card = {
            "schema": 1,
            "actor": "rabbit",
            "partner": "whale",
            "scene": "canteen",
            "palette": "honey",
            "vehicle": "post",
            "items": "supplies",
            "positions": {"actor": [-40, 132]},
        }
        studio = Studio(card, days, stops)
        for t, want in [(24, 0), (25, 26)]:
            _, score = studio.draw(0, (0, t, stops[0].x))
            self.assertEqual(score, want)
        pair, _ = studio.draw(0, (0, 25, stops[0].x))
        single, _ = Studio({**card, "partner": "none"}, days, stops).draw(
            0, (0, 25, stops[0].x)
        )
        self.assertIsNotNone(ImageChops.difference(pair, single).getbbox())
        with TemporaryDirectory() as tmp:
            render(days, Path(tmp), card=card, mode="compact")
            with Image.open(Path(tmp) / "pudding.gif") as gif:
                self.assertGreater(gif.n_frames, 1)
                gif.seek(gif.n_frames - 1)
                gif.load()

    def test_no_executable_or_remote_assets(self):
        with self.assertRaises(ValueError):
            parse_card({"schema": 1, "command": "test"})
        with self.assertRaises(ValueError):
            Studio(
                {"schema": 1, "assets": {"actor": "https://example.com/image.png"}},
                demo_calendar(),
                [],
            )

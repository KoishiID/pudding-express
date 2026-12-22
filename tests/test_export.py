import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from PIL import Image

from pudding_express.calendar import Day, demo_calendar
from pudding_express.render import render


class ExportTests(unittest.TestCase):
    def test_demo_and_empty_calendar_decode_end_to_end(self):
        demo = demo_calendar()
        for days in [demo, [Day(d.date, 0, 0) for d in demo]]:
            with TemporaryDirectory() as tmp:
                folder = Path(tmp)
                render(days, folder)
                with (
                    Image.open(folder / "pudding.gif") as gif,
                    Image.open(folder / "pudding.png") as poster,
                ):
                    self.assertEqual(poster.size, (960, 360))
                    self.assertEqual(gif.size, poster.size)
                    self.assertEqual(gif.info["loop"], 0)
                    self.assertGreater(gif.n_frames, 1)
                    first = gif.convert("RGB").tobytes()
                    for i in range(gif.n_frames):
                        gif.seek(i)
                        gif.load()
                        self.assertEqual(gif.info["duration"], 50)
                    self.assertNotEqual(first, gif.convert("RGB").tobytes())

    def test_sparse_animation_delta_does_not_leave_trails(self):
        from pudding_express.gif import encode_gif

        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "demo.gif"
            frames = []
            for offset in (0, 5, 5, 1):
                frame = Image.new("RGB", (10, 8), "#202030")
                frame.paste("#ff8080", (offset, 1, offset + 2, 3))
                frame.putpixel((9 - offset, 6), (255, 128, 128))
                frames.append(frame)
            encode_gif(path, iter(frames), frames[0], [], 70)
            with Image.open(path) as gif:
                self.assertEqual(gif.n_frames, 4)
                for i, expected in enumerate(frames):
                    gif.seek(i)
                    self.assertEqual(gif.convert("RGB").tobytes(), expected.tobytes())
                    self.assertEqual(gif.info["duration"], 70)

    def test_dense_default_uses_compact_and_preserves_final_score(self):
        days = [Day(d.date, 2, 1) for d in demo_calendar()]
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            render(days, folder, theme="twilight")
            with Image.open(folder / "pudding.gif") as gif:
                self.assertLess(gif.n_frames, 650)
                self.assertEqual(gif.info["duration"], 70)
                gif.seek(gif.n_frames - 1)
                gif.load()

    @patch("pudding_express.render.encode_gif", side_effect=OSError("export interrupted"))
    def test_encoding_failure_keeps_previous_pair(self, _encoder):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for name in ["pudding.gif", "pudding.png"]:
                (folder / name).write_bytes(b"previous")
            with self.assertRaises(OSError):
                render(demo_calendar(), folder)
            self.assertEqual(
                [p.read_bytes() for p in folder.iterdir()], [b"previous", b"previous"]
            )

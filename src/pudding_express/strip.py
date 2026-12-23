"""Optional text labels with original pixel badges, not vendor artwork."""

from PIL import Image, ImageDraw

from .art import font


def tools_strip(palette):
    strip = Image.new("RGB", (960, 84), palette["k"])
    pen = ImageDraw.Draw(strip)
    pen.line((0, 1, 959, 1), fill=palette["b"], width=2)
    for i, (name, badge, color) in enumerate(
        [
            ("TypeScript", "TS", "B"),
            ("Node.js", "N", "m"),
            ("Vue", "V", "y"),
            ("DevTools", "<>", "p"),
        ]
    ):
        x = 240 * i
        if i:
            pen.rectangle((x, 26, x + 1, 58), fill=palette["b"])
        pen.rounded_rectangle((x + 25, 24, x + 61, 60), radius=6, fill=palette[color])
        pen.text((x + 43, 42), badge, font=font(17), anchor="mm", fill=palette["k"])
        pen.text((x + 77, 42), name, font=font(23), anchor="lm", fill=palette["w"])
    return strip

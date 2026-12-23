"""Night cart: the renderer owns the score; skins only paint the scene."""

from datetime import timedelta
from functools import lru_cache
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw, ImageFilter

from .art import PALETTE, Canvas, label

COLORS = {
    **PALETTE,
    "a": "#0c2131",
    "k": "#0a1929",
    "s": "#254452",
    "b": "#46716e",
    "f": "#163343",
    "m": "#89e8d3",
    "g": "#439d90",
    "l": "#afd0c3",
    "L": "#4a7779",
    "d": "#321e26",
    "p": "#f6815b",
    "P": "#ffdfa0",
    "w": "#fff3cd",
    "y": "#ffcc61",
    "o": "#e48442",
    "u": "#9c4734",
    "h": "#183645",
    "t": "#abd4ca",
    "B": "#85d2f1",
}
INK = "#0b1724"
PEARL = "#fff2c9"


def read_sprite(path: Path, sizes):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Expected a local PNG file: {path.name}")
    with Image.open(path, formats=["PNG"]) as image:
        if image.size not in sizes or image.is_animated:
            dims = " or ".join(f"{w}x{h}" for w, h in sizes)
            raise ValueError(f"{path.name} must be a single PNG, {dims}")
        return image.convert("RGBA")


def native_item(level):
    image = Image.new("RGBA", (14, 14))
    pen = ImageDraw.Draw(image)
    rect = pen.rectangle
    if level == 1:
        pen.line((1, 12, 12, 1), fill="#844831", width=2)
        for x, y, tint in [(4, 9, "#84db81"), (7, 6, PEARL), (10, 3, "#ff86a0")]:
            pen.ellipse((x - 3, y - 3, x + 2, y + 3), fill=INK)
            pen.ellipse((x - 2, y - 2, x + 2, y + 2), fill=tint)
            pen.point((x - 1, y - 1), "white")
    elif level == 2:
        rect((5, 0, 8, 4), "#fca344")
        rect((4, 2, 9, 3), PEARL)
        pen.ellipse((1, 4, 12, 13), fill="#248f70")
        pen.ellipse((2, 4, 11, 11), fill="#59db8e")
        rect((3, 5, 8, 6), "#aff995")
        rect((6, 6, 7, 11), PEARL)
        rect((4, 8, 9, 9), PEARL)
    elif level == 3:
        pen.line((1, 1, 12, 12), fill=PEARL, width=3)
        for x, y in [(1, 2), (2, 1), (11, 12), (12, 11)]:
            pen.ellipse((x - 1, y - 1, x + 1, y + 1), PEARL)
        pen.ellipse((1, 2, 12, 11), "#a1372d")
        pen.ellipse((2, 2, 11, 9), "#fa7641")
        for x in [5, 8, 11]:
            pen.line((x, 4, x - 3, 7), fill="#b43d28", width=1)
        rect((4, 3, 7, 3), "#ffdc69")
    else:
        pen.polygon([(1, 5), (5, 0), (9, 0), (13, 5), (7, 13)], "#4385d4")
        pen.polygon([(2, 5), (5, 1), (8, 1), (5, 5)], "#defafe")
        pen.polygon([(5, 5), (8, 1), (10, 5), (7, 12)], "#59e5f8")
        rect((3, 5, 11, 5), "#acfaff")
        rect((10, 1, 10, 5), PEARL)
        rect((8, 3, 12, 3), PEARL)
    return image


def _landscape(c):
    d = c.draw
    rng = Random(45)
    for y in range(98, 163):
        n = y - 98
        c.draw.line((0, y, 479, y), fill=(13 + n // 3, 38 + n // 2, 53 + n // 2))
    for x, y in [(74, 108), (215, 121), (330, 108), (282, 116), (428, 123), (29, 109)]:
        c.star(x, y, "y")
    for _ in range(53):
        d.point((rng.randrange(480), rng.randrange(100, 146)), "#78b9b4")
    for r, col in [(17, "#31575a"), (14, "#669683"), (11, "#ffcd79"), (10, "#ffe3a0")]:
        d.ellipse((372 - r, 119 - r, 372 + r, 119 + r), fill=col)
    d.ellipse((367, 113, 370, 116), fill="#ffcf82")
    d.ellipse((376, 117, 378, 119), fill="#ffd17e")
    for x, y, w in [
        (330, 121, 32),
        (375, 124, 26),
        (177, 124, 29),
        (92, 130, 46),
        (253, 123, 17),
    ]:
        d.line((x, y, x + w, y), fill="#80ae9c")
        d.line((x + 11, y + 2, x + w + 9, y + 2), fill="#578981")
    for j, (base, shade, lit) in enumerate(
        [(126, "#37636a", "#53817c"), (137, "#204854", "#2e5a60"), (146, "#133442", "#1c404c")]
    ):
        for x in range(-15, 502, 29):
            y = base + rng.randint(-7, 6)
            d.polygon(
                [
                    (x - 36, y + 32),
                    (x - 12, y + 9),
                    (x - 6, y + 7),
                    (x, y),
                    (x + 3, y + 1),
                    (x + 9, y + 10),
                    (x + 16, y + 14),
                    (x + 41, y + 38),
                    (x + 42, 163),
                    (x - 36, 163),
                ],
                shade,
            )
            d.polygon(
                [(x - 29, y + 26), (x - 9, y + 8), (x, y), (x - 5, y + 11), (x - 11, y + 13)],
                lit,
            )
            if j > 0:
                for dx in (0, 3, 5, 12, 16):
                    top = y - 6 + rng.randrange(9) + dx // 2
                    d.polygon(
                        [(x + dx, top), (x + dx - 3, top + 10), (x + dx + 3, top + 10)], shade
                    )
    for _ in range(46):
        x = rng.randrange(463)
        y = rng.randrange(138, 158)
        d.line(
            (x, y, x + rng.randrange(2, 14), y),
            fill=rng.choice(["#2b5356", "#37636a", "#254952"]),
        )
    for x in (119, 301):
        c.rect(x, 132, x + 1, 151, "k")
        for j in range(3):
            y = 135 + j * 5
            w = 6 + j * 2
            d.polygon(
                [
                    (x - w, y),
                    (x - 3, y - 1),
                    (x, y - 4),
                    (x + 4, y - 1),
                    (x + w, y),
                    (x + w - 2, y + 2),
                    (x - w + 2, y + 2),
                ],
                INK,
            )
            c.rect(x - 3, y + 2, x + 3, y + 3, "k")
            c.rect(x - 2, y + 2, x - 2, y + 2, "o")
            c.rect(x + 2, y + 2, x + 2, y + 2, "y")
    for x in [2, 9, 16, 454, 467, 476]:
        offset = 5 if x < 200 else -5
        d.line((x, 161, x + offset, 99), fill="#0b2633", width=3)
        for j in range(4):
            y = 105 + j * 14
            px = x + round(offset * (161 - y) / 62)
            d.line((px - 1, y, px + 1, y), fill="#467570")
            for side in [-1, 1]:
                dx = side * rng.randint(6, 14)
                d.polygon([(px, y), (px + dx, y - 6), (px + dx // 2, y - 1)], "#0f3440")
                d.polygon([(px, y), (px + dx, y + 1), (px + dx // 2, y + 3)], "#173d45")
    for x in (47, 421):
        for side in [-1, 1]:
            a = x + side * 11
            c.rect(a - 1, 126, a + 1, 161, "u")
            c.rect(a, 127, a, 159, "p")
            c.rect(a - 2, 156, a + 2, 161, "k")
        c.rect(x - 15, 132, x + 15, 133, "u")
        c.rect(x - 15, 132, x + 15, 132, "o")
        c.rect(x - 17, 125, x + 17, 127, "u")
        c.rect(x - 18, 125, x + 18, 125, "p")
        d.line((x - 20, 121, x - 14, 123, x + 14, 123, x + 20, 121), fill=INK, width=3)
        c.rect(x - 2, 126, x + 2, 132, "k")
        c.rect(x - 1, 127, x + 1, 130, "y")
        d.arc((x - 11, 126, x + 11, 139), 0, 180, fill="#dba468")
        for i in [-5, 0, 5]:
            c.rect(x + i, 139, x + i, 141, "P")
    for x in (24, 78, 188, 267, 394, 445):
        c.rect(x - 1, 153, x + 1, 162, "k")
        c.pill(x - 3, 148, 7, 8, "k")
        c.rect(x - 1, 150, x + 1, 153, "o")
        c.rect(x, 150, x, 152, "w")
        c.rect(x - 4, 148, x + 4, 148, "k")
        c.rect(x - 2, 146, x + 2, 147, "k")
    for _ in range(92):
        x = rng.randrange(480)
        y = rng.randrange(157, 163)
        d.polygon(
            [(x - 3, 162), (x - 4, y), (x - 1, 160), (x + 2, y - 1), (x + 2, 162)],
            rng.choice(["#1c424c", "#0f2936", "#3a675b"]),
        )
    c.rect(0, 162, 479, 163, "L")
    c.rect(0, 162, 479, 162, "l")
    c.rect(0, 164, 479, 179, "k")
    for x in range(0, 480, 12):
        c.rect(x, 164, x + 10, 166, "s")
        c.rect(x + 2, 164, x + 5, 164, "b")
        c.rect(x + 5, 168, x + 15, 169, "h")
    for x in range(0, 480, 8):
        d.line((x, 174, x + 2, 176, x + 4, 174, x + 6, 176, x + 8, 174), fill="#375359")
    c.rect(1, 179, 478, 179, "b")


def draw_tabby(c, x, y, step, waiting):
    # Anchor the near paw to the shaft even when the body bobs.
    hop = int(not waiting and step % 6 < 3)
    y -= hop
    c.sprite(x - 4, y + 16, "..dd.." + "/.dyyd./.doyyd/..dooy/..ddoy")
    c.pill(x + 4, y + 13, 15, 12, "k")
    c.pill(x + 5, y + 14, 13, 10, "g")
    c.pill(x + 9, y + 18, 7, 5, "P")
    for i in range(2):
        tx = x + 5 + 9 * i + (0 if waiting else (-2 if (step // 3 + i) % 2 else 2))
        c.pill(tx, y + 23, 5, 4, "k")
        c.rect(tx + 1, y + 24, tx + 3, y + 25, "P")
    c.sprite(
        x + 1,
        y,
        "..kk...........kk./.kyyk.........kyyk/kypyykkkkkkkkkyypyk/kyyyyyyyyyyyyyyyyyk",
    )
    c.pill(x, y + 4, 22, 14, "k")
    c.pill(x + 1, y + 4, 20, 13, "y")
    c.pill(x + 3, y + 8, 17, 9, "w")
    c.pill(x + 7, y + 6, 9, 8, "w")
    for i in (5, 16):
        c.pill(x + i, y + 9, 3, 4, "k")
        c.rect(x + i + 1, y + 9, x + i + 1, y + 9, "w")
    c.sprite(x + 9, y + 12, "..d../.d.d.")
    c.rect(x + 4, y + 17, x + 18, y + 18, "p")
    c.rect(x + 10, y + 18, x + 12, y + 20, "y")
    c.pill(x + 16, y + 19, 7, 4, "k")
    c.pill(x + 17, y + 19, 6, 3, "P")
    for i in (7, 11, 15):
        c.rect(x + i, y + 4, x + i + 1, y + 5, "o")


class CartSkin:
    """Optional local paint overrides. Never import code from a skin directory."""

    def __init__(self, folder: Path | None = None):
        self.actor = self.cart = None
        self.icon = lru_cache(128)(self.icon)
        self.flying_icon = lru_cache(128)(self.flying_icon)
        self.items = [native_item(level) for level in range(1, 5)]
        if folder is None:
            return
        if folder.is_symlink() or not folder.is_dir():
            raise ValueError("Expected a local skin directory")
        self.actor = read_sprite(folder / "actor.png", [(32, 28), (128, 28)])
        if (folder / "cart.png").exists():
            self.cart = read_sprite(folder / "cart.png", [(32, 16)])
        for i in range(4):
            path = folder / f"item-{i + 1}.png"
            if path.exists():
                self.items[i] = read_sprite(path, [(14, 14)])

    def icon(self, level, size, collected=False):
        image = self.items[level - 1].resize((size, size), Image.Resampling.NEAREST)
        if not collected:
            return image
        dim = Image.blend(image, Image.new("RGBA", image.size, "#264a52"), 0.56)
        dim.putalpha(image.getchannel("A"))
        return dim

    def flying_icon(self, level, size):
        image = self.icon(level, size)
        mask = Image.new("L", (size + 8, size + 8))
        mask.paste(image.getchannel("A"), (4, 4))
        tile = Image.new("RGBA", mask.size, INK)
        tile.putalpha(mask.filter(ImageFilter.MaxFilter(9)))
        tile.paste(PEARL, (0, 0, *mask.size), mask.filter(ImageFilter.MaxFilter(5)))
        tile.paste(image, (4, 4), image)
        return tile

    def put_item(self, layer, day, x, y, collected=False, size=7):
        icon = self.icon(day.level, size, collected)
        layer.paste(icon, (x - size // 2, y - size // 2), icon)

    def vehicle(self, c, x, step, waiting, landed, bounce, impact):
        y = 147 + bounce
        c.pill(x - 39, 160, 55, 3, "k")
        c.rect(x - 21, 151, x - 8, 153, "u")
        c.rect(x - 21, 151, x - 8, 151, "P")
        if self.actor is None:
            draw_tabby(c, x - 40, 135, step, waiting)
        else:
            i = (
                (3 if impact is not None and impact < 4 else 0)
                if waiting
                else 1 + (step // 3) % 2
            )
            if self.actor.width == 32:
                i = 0
            actor = self.actor.crop((i * 32, 0, (i + 1) * 32, 28))
            c.image.paste(actor, (x - 45, 134 - int(not waiting and step % 6 < 3)), actor)
        for day, (dx, dy) in zip(
            reversed(landed), [(0, -3), (-9, -4), (9, -4), (-4, -11), (5, -11)], strict=False
        ):
            self.put_item(c.image, day, x + dx, y + dy, size=11)
        if self.cart is not None:
            c.image.paste(self.cart, (x - 16, 146 + bounce), self.cart)
            return
        c.pill(x - 15, y, 31, 10, "d")
        c.rect(x - 15, y, x + 15, y + 1, "y")
        c.rect(x - 14, y + 2, x + 14, y + 7, "u")
        for dx in [-11, -5, 4, 10]:
            c.rect(x + dx, y + 2, x + dx + 1, y + 6, "o")
        c.rect(x - 14, y + 3, x + 14, y + 3, "o")
        c.rect(x - 13, y + 5, x + 13, y + 5, "d")
        for dx in (-9, 9):
            cx = x + dx
            c.pill(cx - 4, 154, 9, 8, "k")
            c.pill(cx - 3, 155, 7, 6, "o")
            c.pill(cx - 2, 156, 5, 4, "d")
            c.rect(cx, 157, cx + 1, 158, "P")
            c.rect(
                cx + (0 if waiting else step % 3) - 1,
                155,
                cx + (0 if waiting else step % 3),
                155,
                "y",
            )
        c.sprite(
            x - 4,
            y + 1,
            "ppppppppp/ppwpwpwpp/ppppppppp/pwpwwwpwp/ppwwwwwpp/ppwwwwwpp/.ppppppp./...ppp...",
        )

    def background(self, days):
        c = Canvas(COLORS["a"], COLORS)
        _landscape(c)
        c.rect(0, 0, 479, 1, "k")
        c.rect(0, 2, 479, 2, "L")
        c.rect(0, 3, 479, 3, "b")
        for x in range(10, 480, 24):
            c.sprite(x, 0, "..L../.LgL./LgmgL/.LgL./..L..")
        for x in [7, 471]:
            c.rect(x, 8, x, 98, "s")
            c.star(x, 10, "y")
            c.star(x, 96, "g")
        for i in range(len(days)):
            col, row = divmod(i, 7)
            c.pill(29 + col * 8, 41 + row * 8, 6, 6, "s")
        for y in [27, 98]:
            c.rect(14, y, 465, y, "s")
        c.pill(383, 11, 83, 15, "s")
        c.star(392, 18, "y")
        c.sprite(
            15,
            11,
            "...yyy.../..yPPPy../.yPPPPPy./yyyyyyyyy/....u..../..ppppp../.ppppppp./ppppppppp/..u...u../..u...u../..u...u..",
        )
        pic = c.image.resize((960, 360), Image.Resampling.NEAREST)

        def write(x, y, text, size, color, anchor="lm"):
            label(pic, x, y, text, size, color, anchor, palette=COLORS)

        write(29, 18, "PUDDING EXPRESS", 20, "P")
        write(268, 18, "CART", 15, "m")
        write(
            378,
            18,
            days[0].date.strftime("%Y.%m") + " - " + days[-1].date.strftime("%Y.%m"),
            13,
            "t",
            "rm",
        )
        for i in range(4):
            icon = self.icon(i + 1, 19)
            pic.paste(icon, (269 + 70 * i, 26), icon)
            write(147 + 35 * i, 18, str(sum(day.level == i + 1 for day in days)), 14, "w")
        prev = None
        for i in range((len(days) + 6) // 7):
            month = min(days[-1].date, days[0].date + timedelta(days=i * 7 + 3)).month
            if month != prev:
                write(
                    29 + i * 8,
                    34,
                    "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()[month - 1],
                    13,
                    "l",
                )
            prev = month
        for i, text in enumerate("MWF"):
            write(20, 52 + 16 * i, text, 12, "t", "mm")
        return pic.convert("RGB")

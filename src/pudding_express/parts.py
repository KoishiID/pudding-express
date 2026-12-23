"""Small, original pixel assets shared by the offline renderer and the gallery."""

from functools import lru_cache
from random import Random

from PIL import Image

from .art import PALETTE, Canvas
from .cart import COLORS, _landscape, draw_tabby, native_item
from .sweets import dessert

# Ink, tiles, type, accent, secondary accent, rule. Scenery has its own lighting.
PALETTES = {
    "berry": ["#1d223e", "#3c4565", "#fff0d2", "#ff93a7", "#ffd273", "#666e8f"],
    "shrine": ["#102633", "#264857", "#fff2ce", "#8ce3c6", "#ffcc6a", "#477478"],
    "mint": ["#123738", "#245452", "#f8fadd", "#9be2b7", "#f5c497", "#4b8881"],
    "dusk": ["#241b3d", "#493566", "#fff0dc", "#e6b6ff", "#ff997a", "#8264a1"],
    "honey": ["#39212a", "#624039", "#ffedca", "#ffd15d", "#ff9061", "#a96348"],
    "soda": ["#c3e7ef", "#97cbd8", "#203554", "#8b3559", "#274584", "#6d9fba"],
    "ink": ["#171b24", "#343b4a", "#edf2f7", "#9cbbff", "#b9ebde", "#626b7c"],
}
ACTORS = ("pudding", "tabby", "rabbit", "whale", "ember", "robot")
SCENES = ("bakery", "shrine", "canteen", "coast")
VEHICLES = ("candy", "wood", "post")
ITEMS = ("treats", "supplies")
INK = "#161b30"
CREAM = "#fff4d7"


@lru_cache(None)
def actor_sheet(name):
    sheet = Image.new("RGBA", (128, 28))
    for pose in range(4):
        c = Canvas(palette=PALETTE)
        d = c.draw
        if name == "tabby":
            draw_tabby(c, 5, 1, [0, 1, 4, 12][pose], pose in (0, 3))
        elif name == "pudding":
            c.cat(7, 3, [0, 1, 4, 12][pose], pose in (0, 3))
        else:
            for side in (-1, 1):
                x = 16 + side * (5 + [0, 2, -2, 0][pose])
                y = 24 - int((pose == 1 and side == 1) or (pose == 2 and side == -1))
                c.pill(x - 2, y, 6, 4, "a")
                c.pill(x - 1, y, 4, 3, "w")
            c.pill(8, 14, 16, 12, "a")
            c.pill(9, 15, 14, 10, "g" if name == "rabbit" else "L")
            c.pill(13, 19, 8, 6, "w")
            c.pill(21, 18, 9, 5, "a")
            c.pill(22, 19, 7, 3, "w")
            if name == "rabbit":
                for x in [9, 19]:
                    c.pill(x, 0, 6, 13, "a")
                    c.pill(x + 1, 1, 4, 10, "w")
                    c.rect(x + 2, 2, x + 3, 7, "p")
                c.pill(6, 7, 22, 13, "a")
                c.pill(7, 8, 20, 11, "w")
                c.rect(10, 19, 23, 20, "p")
                c.rect(15, 19, 17, 21, "y")
            elif name == "whale":
                c.sprite(
                    1, 12, "aaa....aaa/abBaa.aBBa/.abbBaBBa./..abbbba../...aaBaa../....aBaa.."
                )
                d.ellipse((5, 4, 28, 21), fill=INK)
                d.ellipse((6, 5, 27, 20), fill="#529bdd")
                c.pill(9, 13, 17, 7, "w")
                c.rect(12, 7, 17, 7, "B")
                c.sprite(13, 0, "m...m/.m.m./..m../..m..")
                c.pill(3, 14, 8, 5, "B")
            elif name == "ember":
                for x, y, w, h in [
                    (6, 7, 23, 11),
                    (9, 4, 17, 17),
                    (13, 1, 8, 21),
                    (3, 10, 28, 6),
                ]:
                    c.pill(x, y, w, h, "o")
                c.pill(7, 6, 21, 14, "r")
                c.pill(8, 7, 19, 12, "p")
                c.pill(10, 9, 15, 9, "P")
                c.star(15, 5, "y")
            else:
                c.rect(16, 1, 17, 6, "m")
                c.star(16, 2, "y")
                c.pill(5, 5, 24, 16, "k")
                c.pill(6, 6, 22, 14, "m")
                c.pill(8, 8, 18, 10, "a")
                c.pill(4, 10, 3, 6, "g")
                c.pill(27, 10, 3, 6, "g")
            eye = "m" if name == "robot" else "a"
            for x in [12, 22]:
                if pose == 3:
                    c.sprite(x - 1, 12, (".m./m.m" if name == "robot" else ".a./a.a"))
                else:
                    c.rect(x, 11, x + 1, 13, eye)
            c.sprite(16, 15, "a.a/.a." if name != "robot" else "m.m/.m.")
            c.rect(10, 14, 12, 14, "p")
            c.rect(23, 14, 25, 14, "p")
        sheet.paste(c.image.crop((0, 0, 32, 28)), (pose * 32, 0))
    return sheet


@lru_cache(None)
def vehicle(name):
    c = Canvas(palette=COLORS if name == "wood" else PALETTE)
    colors = {"wood": ("u", "o", "y"), "candy": ("r", "p", "P"), "post": ("b", "g", "m")}
    base, face, edge = colors[name]
    c.pill(0, 1, 32, 10, "k")
    c.rect(1, 1, 30, 8, base)
    c.rect(2, 3, 29, 7, face)
    c.rect(0, 1, 31, 2, edge)
    for x in [4, 26]:
        c.rect(x, 2, x + 1, 8, base)
    for x in [7, 25]:
        c.pill(x - 4, 8, 8, 8, "a")
        c.pill(x - 3, 9, 6, 6, edge)
        c.pill(x - 2, 10, 4, 4, "k")
        c.rect(x - 1, 11, x, 12, face)
    if name == "wood":
        c.sprite(12, 3, "w..w..w/..w.w../...w.../..www../.wwwww./.wwwww.")
    elif name == "post":
        c.sprite(12, 3, "wwwwwww/wbwwwbw/wwbwbww/wwwbwww/wwwwwww")
    else:
        c.heart(12, 3)
    return c.image.crop((0, 0, 32, 16))


@lru_cache(None)
def item(kind, level):
    if kind == "supplies":
        return native_item(level)
    return dessert(level, [0, 1, 0, 3][level - 1], 0)


def _kitchen(c):
    d = c.draw
    for y in range(82, 163):
        v = y - 82
        d.line((0, y, 479, y), fill=(70 + 2 * v, 41 + v, 56 + v // 3))
    for x in range(-8, 500, 19):
        h = 112 + int(17 * ((x // 19) % 4) / 3)
        d.polygon([(x - 42, 161), (x, h), (x + 53, 164)], "#753c3c")
        d.polygon([(x, h), (x + 10, h + 6), (x + 23, h + 32)], "#a15340")
    for x in range(0, 480, 33):
        d.rectangle((x, 135, x + 3, 162), "#372230")
        d.line((0, 139, 479, 139), "#582c31", 3)
    for x in [14, 97, 299, 458]:
        d.rectangle((x, 93, x + 6, 162), "#372031")
        d.rectangle((x + 1, 95, x + 3, 162), "#95462f")
        for y in [103, 105, 141, 144]:
            d.line((x - 1, y, x + 7, y), "#d58b4a")
    for x in range(480):
        y = 102 + int(10 * (1 - ((x % 120) - 60) ** 2 / 3600))
        d.point((x, y), "#332133")
        if x % 15 == 6:
            d.polygon(
                [(x - 4, y), (x + 4, y), (x, y + 7)],
                ["#ffca6e", "#d95045", "#69bdb0"][(x // 15) % 3],
            )
    for x in (48, 350, 409):
        d.line((x, 103, x, 128), INK, 1)
        c.pill(x - 5, 119, 11, 14, "d")
        c.pill(x - 4, 120, 9, 12, "o")
        c.pill(x - 2, 121, 5, 10, "y")
        c.rect(x, 123, x, 128, "w")
    for x in (175, 363):
        for j in range(5):
            y = 155 - j * 5
            d.rectangle((x - 16 + j * 2, y, x + 16 - j * 2, y + 6), "#512f35")
            d.line((x - 16 + j * 2, y, x + 16 - j * 2, y), "#b26942")
        c.pill(x - 9, 145, 18, 17, "k")
        c.pill(x - 6, 151, 12, 11, "r")
        c.pill(x - 3, 154, 6, 8, "y")
        d.line((x - 24, 139, x + 23, 139), "#352434", 3)
        d.ellipse((x - 12, 129, x + 13, 142), "#3e222a")
        d.ellipse((x - 11, 129, x + 12, 139), "#e3643e")
        d.line((x - 8, 131, x + 5, 131), "#ffbc5a", 2)
        for i in [-4, 1, 6]:
            d.line((x + i, 133, x + i - 3, 137), "#9a382a", 2)
        for i in [-6, 1, 7]:
            d.line(
                [(x + i, 126), (x + i + 2, 123), (x + i - 1, 121), (x + i + 1, 118)], "#efa876"
            )
    for x in (23, 122, 259, 384, 440):
        c.pill(x, 145, 15, 18, "d")
        c.rect(x + 2, 146, x + 12, 161, "u")
        c.rect(x + 3, 147, x + 4, 160, "o")
        for y in (147, 157):
            c.rect(x, y, x + 14, y + 1, "k")
    d.rectangle((0, 162, 479, 179), "#462434")
    for y in [162, 168, 174]:
        for x in range(-int(y % 11), 480, 41):
            d.rectangle((x, y, x + 39, y + 4), "#975135")
            d.line((x, y, x + 38, y), "#db9053")
            d.point((x + 3, y + 2), INK)


def _coast(c):
    d = c.draw
    for y in range(80, 164):
        delta = y - 80
        d.line((0, y, 479, y), fill=(105 + delta, 181 + delta // 2, 214 + delta // 3))
    d.ellipse((324, 102, 358, 136), "#fff3bb")
    for x, y in [(3, 110), (114, 124), (245, 109), (377, 119)]:
        for dx, dy, r in [(0, 0, 4), (7, -5, 8), (19, -3, 6), (24, 0, 4)]:
            d.ellipse((x + dx - r, y + dy - r, x + dx + r, y + dy + r), "#fffaf0")
        d.line((x - 17, y + 4, x + 40, y + 4), "#fffef9", 3)
    d.rectangle((0, 134, 479, 163), "#439cb5")
    rng = Random(4)
    for _ in range(125):
        x, y = rng.randrange(480), rng.randrange(134, 162)
        d.line(
            (x, y, x + rng.randrange(2, 15), y), rng.choice(["#99e4da", "#287990", "#83d2db"])
        )
    for x in [75, 414]:
        d.polygon([(x - 14, 145), (x + 11, 145), (x + 6, 150), (x - 8, 150)], "#224261")
        d.line((x, 119, x, 146), "#444057", 2)
        d.polygon([(x - 2, 122), (x - 2, 143), (x - 14, 143)], "#fff2cd")
        d.polygon([(x + 2, 128), (x + 2, 143), (x + 10, 143)], "#f07a79")
    for x in range(0, 480, 36):
        d.rectangle((x, 151, x + 4, 162), "#436578")
    d.line((0, 154, 480, 154), "#436578", 2)
    d.rectangle((0, 162, 479, 179), "#b27860")
    for y in [162, 168, 174]:
        d.line((0, y, 480, y), "#ffdfa0", 2)


@lru_cache(None)
def backdrop(name):
    c = Canvas(palette=COLORS)
    if name == "shrine":
        _landscape(c)
    if name == "canteen":
        _kitchen(c)
    if name == "coast":
        _coast(c)
    if name == "bakery":
        c.rect(0, 98, 479, 179, "a")
        c.rect(0, 162, 479, 179, "s")
        c.rect(0, 162, 479, 163, "P")
        for x in range(0, 480, 16):
            c.rect(x + 4, 170, x + 11, 171, "L")
        for x in (19, 78, 175, 231, 347, 462):
            c.star(x, 110 + x % 23, "y")
            c.sprite(
                x - 3, 153, "...y.../..yyy../...y.../...g.../m..g..m/.mmgmm./...g.../...g..."
            )
    return c.image.crop((0, 98, 480, 180))

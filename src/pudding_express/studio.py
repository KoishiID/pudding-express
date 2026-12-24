"""Render a versioned Studio card with the same score and motion as the classic calendar."""

import base64
import io
from datetime import timedelta
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .art import font
from .parts import (
    ACTORS,
    ITEMS,
    PALETTES,
    SCENES,
    VEHICLES,
    actor_sheet,
    backdrop,
    item,
    vehicle,
)
from .route import FLIGHT, position

DEFAULTS = {
    "actor": "pudding",
    "partner": "none",
    "scene": "bakery",
    "palette": "berry",
    "vehicle": "candy",
    "items": "treats",
    "title": "PUDDING EXPRESS",
    "caption": "",
    "label": "STOP",
    "locale": "en",
    "badges": ["TypeScript", "Node.js", "Vue", "DevTools"],
}
# Positions are in logical pixels, independent of export size.
ANCHORS = {
    "title": [16, 15],
    "caption": [16, 91],
    "score": [462, 15],
    "label": [240, 15],
    "calendar": [32, 34],
    "actor": [-45, 134],
    "partner": [-71, 134],
    "vehicle": [0, 146],
    "scene": [0, 98],
}
LIMITS = {
    "title": [1, 479, 4, 174],
    "caption": [1, 479, 4, 174],
    "score": [1, 479, 4, 174],
    "label": [1, 479, 4, 174],
    "calendar": [5, 58, 20, 68],
    "actor": [-112, 68, 101, 152],
    "partner": [-112, 68, 101, 152],
    "vehicle": [-40, 40, 117, 161],
    "scene": [-100, 100, 65, 135],
}
CHOICES = {
    "actor": ACTORS,
    "partner": ("none", *ACTORS),
    "scene": SCENES,
    "palette": tuple(PALETTES),
    "vehicle": VEHICLES,
    "items": ITEMS,
    "locale": ("en", "zh", "ja"),
}
ASSETS = {
    "actor": [(32, 28), (128, 28)],
    "partner": [(32, 28), (128, 28)],
    "scene": [(480, 82)],
    "vehicle": [(32, 16)],
    **{f"item-{i}": [(14, 14)] for i in range(1, 5)},
}


def custom_asset(key, value):
    prefix = "data:image/png;base64,"
    if (
        key not in ASSETS
        or not isinstance(value, str)
        or len(value) > 300000
        or not value.startswith(prefix)
    ):
        raise ValueError("Expected a small, embedded PNG")
    raw = base64.b64decode(value[len(prefix) :], validate=True)
    with Image.open(io.BytesIO(raw), formats=["PNG"]) as im:
        if im.size not in ASSETS[key] or im.is_animated:
            raise ValueError(f"{key}: expected {ASSETS[key]} PNG")
        return im.convert("RGBA")


def parse_card(card):
    if not isinstance(card, dict) or type(card.get("schema")) is not int or card["schema"] != 1:
        raise ValueError("Expected Studio schema 1")
    allowed = set(DEFAULTS) | {
        "schema",
        "positions",
        "assets",
        "name",
        "author",
        "license",
        "colors",
        "mode",
        "show_tools",
    }
    if set(card) - allowed:
        raise ValueError("Unknown Studio field")
    scene = {**DEFAULTS, **card}
    for key, values in CHOICES.items():
        if scene[key] not in values:
            raise ValueError("Unknown " + key)
    for key in ("name", "author", "license", "title", "caption", "label"):
        if not isinstance(scene.get(key, ""), str) or len(scene.get(key, "")) > 80:
            raise ValueError("Bad label: " + key)
    if (
        not isinstance(scene["badges"], list)
        or len(scene["badges"]) != 4
        or not all(isinstance(x, str) and len(x) <= 26 for x in scene["badges"])
    ):
        raise ValueError("Expected four short labels")
    if not isinstance(scene.get("positions", {}), dict) or not isinstance(
        scene.get("assets", {}), dict
    ):
        raise ValueError("Invalid position or assets object")
    for key, point in scene.get("positions", {}).items():
        if (
            key not in ANCHORS
            or not isinstance(point, list)
            or len(point) != 2
            or any(type(n) is not int for n in point)
        ):
            raise ValueError("Invalid anchor")
        x1, x2, y1, y2 = LIMITS[key]
        if not (x1 <= point[0] <= x2 and y1 <= point[1] <= y2):
            raise ValueError("Outside canvas: " + key)
    scene["positions"] = {**ANCHORS, **scene.get("positions", {})}
    colors = scene.get("colors", PALETTES[scene["palette"]])
    if (
        not isinstance(colors, list)
        or len(colors) != 6
        or not all(
            isinstance(v, str)
            and len(v) == 7
            and v[0] == "#"
            and all(c in "0123456789abcdefABCDEF" for c in v[1:])
            for v in colors
        )
    ):
        raise ValueError("Expected six hex colors")
    scene["colors"] = colors
    if (
        scene.get("mode", "auto") not in ("auto", "full", "compact")
        or type(scene.get("show_tools", False)) is not bool
    ):
        raise ValueError("Invalid playback settings")
    return scene


@lru_cache(64)
def face(size):
    for path in [
        "C:/Windows/Fonts/msyh.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc",
    ]:
        if Path(path).is_file():
            return ImageFont.truetype(path, size)
    return font(size)


def text(pic, at, words, size, color, align="lm", limit=870, edge=None):
    if not words:
        return
    d = ImageDraw.Draw(pic)
    words = words.replace("\n", " ").replace("\r", " ")
    f = face(size) if not words.isascii() else font(size)
    while size > 10 and d.textlength(words, font=f) > limit:
        size -= 1
        f = face(size) if not words.isascii() else font(size)
    d.text(
        (at[0] * 2, at[1] * 2),
        words,
        font=f,
        anchor=align,
        fill=color,
        stroke_width=1 if edge else 0,
        stroke_fill=edge,
    )


def paste(pic, sprite, x, y):
    pic.paste(sprite, (round(x), round(y)), sprite)


def actor_pose(index, waiting, impact):
    return (3 if impact < 4 else 0) if waiting else 1 + index // 3 % 2


class Studio:
    def __init__(self, card, days, stops, skin_dir=None):
        self.card = parse_card(card)
        self.pos = self.card["positions"]
        self.colors = self.card["colors"]
        self.stops = stops
        self.images = {
            key: custom_asset(key, val) for key, val in self.card.get("assets", {}).items()
        }
        if skin_dir is not None:
            from .cart import read_sprite

            self.images["actor"] = read_sprite(skin_dir / "actor.png", ASSETS["actor"])
            for name in ("partner", "vehicle", "scene", "item-1", "item-2", "item-3", "item-4"):
                file = skin_dir / ("cart.png" if name == "vehicle" else name + ".png")
                if file.exists():
                    self.images[name] = read_sprite(file, ASSETS[name])
        for key in ["actor", "partner"]:
            if key not in self.images and self.card[key] != "none":
                self.images[key] = actor_sheet(self.card[key])
        self.images.setdefault("vehicle", vehicle(self.card["vehicle"]))
        self.images.setdefault("scene", backdrop(self.card["scene"]))
        for level in range(1, 5):
            self.images.setdefault(f"item-{level}", item(self.card["items"], level))
        self.total = sum(day.count for day in days)
        self.days = days
        self.fixed = self.background()
        self.small = {
            n: self.images[f"item-{n}"].resize((7, 7), Image.Resampling.NEAREST)
            for n in range(1, 5)
        }
        self.credited = {
            n: self.images[f"item-{n}"].resize((10, 10), Image.Resampling.NEAREST)
            for n in range(1, 5)
        }

    def background(self):
        bg, tile, fg, accent, hot, line = self.colors
        gx, gy = self.pos["calendar"]
        im = Image.new("RGB", (480, 180), bg)
        d = ImageDraw.Draw(im)
        paste(im, self.images["scene"], *self.pos["scene"])
        for x in range(480):
            d.point((x, 1), accent if x % 18 < 9 else hot)
        for i in range(len(self.days)):
            col, row = divmod(i, 7)
            x = gx + 8 * col
            y = gy + 8 * row
            d.rounded_rectangle((x - 3, y - 3, x + 2, y + 2), radius=1, fill=tile)
        im = im.resize((960, 360), Image.Resampling.NEAREST)
        last = None
        months = [
            "JAN",
            "FEB",
            "MAR",
            "APR",
            "MAY",
            "JUN",
            "JUL",
            "AUG",
            "SEP",
            "OCT",
            "NOV",
            "DEC",
        ]
        for col in range((len(self.days) + 6) // 7):
            date = min(self.days[-1].date, self.days[0].date + timedelta(days=7 * col + 3))
            if last != date.month:
                word = (
                    months[date.month - 1]
                    if self.card["locale"] == "en"
                    else f"{date.month:02}"
                )
                text(im, (gx - 3 + 8 * col, gy - 8), word, 12, fg)
                last = date.month
        text(im, self.pos["title"], self.card["title"], 21, fg, limit=310)
        text(im, self.pos["caption"], self.card["caption"], 15, accent, limit=876)
        return im

    def footer(self):
        bg, _, fg, accent, _, line = self.colors
        im = Image.new("RGB", (960, 84), bg)
        d = ImageDraw.Draw(im)
        d.line((0, 0, 960, 0), line, 3)
        for i, word in enumerate(self.card["badges"]):
            if i:
                d.line((240 * i, 20, 240 * i, 64), line, 2)
            if word:
                text(im, (60 + i * 120, 21), word, 22, fg if i % 2 else accent, "mm", 201)
        return im

    def draw(self, index, frame):
        station, tick, x = frame
        bg, tile, fg, accent, hot, line = self.colors
        pic = self.fixed.copy()
        layer = Image.new("RGBA", (480, 180))
        d = ImageDraw.Draw(layer)
        gx, gy = self.pos["calendar"]
        dx, vy = self.pos["vehicle"]
        vx = x + dx
        waiting = tick >= 0
        if waiting:
            center = x + gx - 32
            d.rectangle((center - 13, gy - 5, center + 12, gy + 52), outline=accent)
            for y in range(gy + 55, vy - 16, 5):
                d.point((center, y), accent)
        landed = []
        flying = []
        score = 0
        impacts = {}
        for i, stop in enumerate(self.stops):
            for drop in stop.drops:
                px = gx + 8 * drop.column
                py = gy + 8 * drop.row
                if i < station or (i == station and tick >= drop.arrival):
                    shade = (line, accent, hot, fg)[drop.day.level - 1]
                    d.rounded_rectangle((px - 2, py - 2, px + 2, py + 2), radius=1, fill=shade)
                    landed.append(drop.day.level)
                    score += drop.day.count
                    if i == station and tick - drop.arrival <= 8:
                        impacts[tick - drop.arrival] = (
                            impacts.get(tick - drop.arrival, 0) + drop.day.count
                        )
                elif i == station and tick >= drop.launch:
                    age = tick - drop.launch
                    ratio = age / FLIGHT
                    u, v = position(drop, stop, age)
                    u += round((gx - 32) * (1 - ratio) + ratio * dx)
                    v += round((gy - 44) * (1 - ratio) + (vy - 146) * ratio)
                    flying.append((drop.day.level, u, v, age))
                else:
                    paste(layer, self.small[drop.day.level], px - 3, py - 3)
        impact = min(impacts, default=99)
        bounce = [2, 2, 1, -1, 0][impact] if impact < 5 else 0
        pose = actor_pose(index, waiting, impact)
        d.line((vx - 22, vy + 5, vx - 9, vy + 5), hot, 2)
        for key in ("partner", "actor"):
            if key not in self.images:
                continue
            src = self.images[key]
            sx, sy = self.pos[key]
            col = pose if src.width > 32 else 0
            sprite = src.crop((col * 32, 0, col * 32 + 32, 28))
            paste(layer, sprite, x + sx, sy - int(pose == 1))
        for level, (left, top) in zip(
            reversed(landed), [(0, -4), (-9, -4), (9, -4), (-4, -11), (5, -11)], strict=False
        ):
            paste(layer, self.credited[level], vx + left - 5, vy + top - 5 + bounce)
        paste(layer, self.images["vehicle"], vx - 16, vy + bounce)
        for level, u, v, age in flying:
            size = 10 + min(age, FLIGHT - age)
            icon = self.images[f"item-{level}"].resize((size, size), Image.Resampling.NEAREST)
            paste(layer, icon, u - size // 2, v - size // 2)
        paste(pic, layer.resize(pic.size, Image.Resampling.NEAREST), 0, 0)
        text(pic, self.pos["score"], f"{score}/{self.total}", 20, hot, "rm", 170)
        if waiting and self.card["label"]:
            text(
                pic,
                self.pos["label"],
                f"{self.card['label']} {station + 1:02}/{len(self.stops):02}",
                16,
                accent,
                "mm",
                210,
            )
        if impact < 9:
            text(pic, (vx, vy - 25 - impact), f"+{impacts[impact]}", 21, hot, "mm", 160, bg)
        return pic, score

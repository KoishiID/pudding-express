from math import pi, sin
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw

from .art import PALETTE, THEMES, Canvas, background, font, label, outlined_icon
from .calendar import Day
from .cart import COLORS, CartSkin
from .gif import encode_gif
from .route import FLIGHT, FRAME_MS, plan_route, position, timeline
from .strip import tools_strip
from .sweets import draw_dessert


def highlight_pickup(canvas, x):
    canvas.rect(x - 12, 40, x + 11, 95, "f")
    canvas.rect(x - 4, 40, x + 3, 95, "s")
    for y in range(40, 96, 8):
        for dx in (-8, 0, 8):
            canvas.pill(x + dx - 3, y + 1, 6, 6, "b" if not dx else "s")
    for side in [-1, 1]:
        edge = x + 12 * side
        canvas.rect(edge, 39, edge, 96, "m")
        canvas.rect(edge - 1, 39, edge + 1, 40, "w")
        canvas.rect(edge - 1, 95, edge + 1, 96, "w")
    canvas.sprite(x - 3, 34, "yyyyyyy/.yyyyy./..yyy../...y...")
    for y in range(99, 134, 6):
        canvas.rect(x, y, x, y + 1, "g")
    canvas.pill(130, 12, 133, 14, "k")
    canvas.pill(150, 12, 95, 14, "P")


def draw_calendar(layer, pickups, station, tick, paint=draw_dessert):
    landed = []
    flying = []
    score = 0
    for i, stop in enumerate(pickups):
        for drop in stop.drops:
            tx, ty = 32 + 8 * drop.column, 44 + 8 * drop.row
            arrived = i < station or (i == station and tick >= drop.arrival)
            taken = i < station or (i == station and tick >= drop.launch)
            # Only count a dessert after it lands.
            if arrived:
                landed.append(drop.day)
                score += drop.day.count
            if i == station and tick >= drop.launch and not arrived:
                flying.append((drop, tick - drop.launch))
            paint(layer, drop.day, tx, ty, taken, size=7)
    return landed, flying, score


def draw_frame(index, frame, fixed, pickups, total, palette=PALETTE, skin=None):
    station, tick, x = frame
    pic = fixed.copy()
    canvas = Canvas(palette=palette)
    layer = canvas.image
    if tick >= 0:
        pickup = pickups[station]
        highlight_pickup(canvas, x)
    paint = skin.put_item if skin else draw_dessert
    landed, flying, score = draw_calendar(layer, pickups, station, tick, paint)
    impact = None
    if tick >= 0:
        impact = next(
            (tick - drop.arrival for drop in pickup.drops if 0 <= tick - drop.arrival <= 9),
            None,
        )
    bounce = [2, 2, 1, -1, 0][impact] if impact is not None and impact < 5 else 0
    if skin:
        skin.vehicle(canvas, x, index, tick >= 0, landed, bounce, impact)
    else:
        canvas.cat(x - 36, 137, tick if tick >= 0 else index, tick >= 0)
        canvas.cart(x, 0 if tick >= 0 else index, landed, bounce)
    if impact is not None:
        canvas.heart(x - 30, 129 - impact // 2)
        for side in (-1, 1):
            canvas.star(x + side * (14 + impact), 142 - impact, "y")
            canvas.glint(x + side * 17, 145 - impact)
    for drop, age in flying:
        for dt, c in [(5, "L"), (3, "p"), (1, "w")]:
            if age >= dt:
                px, py = position(drop, pickup, age - dt)
                canvas.pill(px - 1, py - 1, 3, 3, c)
    pic.paste(
        layer.resize(pic.size, Image.Resampling.NEAREST),
        (0, 0),
        layer.getchannel("A").resize(pic.size, Image.Resampling.NEAREST),
    )
    if tick >= 0:
        caption = f"STOP {station + 1:02}/{len(pickups):02}  +{sum(drop.day.count for drop in pickup.drops)}"
        label(pic, 197, 19, caption, 16, "k", "mm")
        if impact is not None:
            count = sum(
                drop.day.count for drop in pickup.drops if tick - drop.arrival == impact
            )
            if skin:
                ImageDraw.Draw(pic).text(
                    (x * 2, 244 - 2 * impact),
                    f"+{count}",
                    font=font(22),
                    fill=palette["y"],
                    anchor="mm",
                    stroke_width=2,
                    stroke_fill=palette["k"],
                )
            else:
                label(pic, x, 122 - impact, "+" + str(count), 23, "y", "mm")
    for drop, age in flying:
        px, py = position(drop, pickup, age)
        size = 16 + round(22 * sin(pi * age / FLIGHT))
        icon = skin.flying_icon(drop.day.level, size) if skin else outlined_icon(drop.day, size)
        pic.paste(icon, (px * 2 - icon.width // 2, py * 2 - icon.height // 2), icon)
    counter = f"{score}/{total}"
    label(pic, 461, 19, counter, min(19, 185 // len(counter)), "w", "rm")
    return pic, score


def playback(pickups, mode):
    """The loop starts at the poster, not at the first travel frame."""
    frames = timeline(pickups)
    compact = mode == "compact" or (mode == "auto" and len(frames) > 900)
    if compact:
        frames = timeline(pickups, compact=True)
    frame_delay_ms = 70 if compact else FRAME_MS
    poster_index = len(frames) // 2
    if pickups:
        poster_index = next(
            i
            for i, (station, tick, _) in enumerate(frames)
            if station == len(pickups) - 1 and tick == pickups[-1].last_tick - 5
        )
    return frames, frame_delay_ms, poster_index


def render(
    days: list[Day],
    output: Path,
    *,
    mode="auto",
    theme="strawberry",
    skin_dir=None,
    show_tools=False,
    card=None,
) -> None:
    """Produce a looping GIF and a still without modifying existing files on render failure."""
    if not days:
        raise ValueError("A calendar needs dates, even if all contribution counts are zero")
    pickups = plan_route(days)
    frames, frame_delay_ms, poster_index = playback(pickups, mode)
    if skin_dir is not None and theme != "cart":
        raise ValueError("Local PNG skins require the cart theme")
    total = sum(day.count for day in days)
    if card is not None:
        from .studio import Studio

        studio = Studio(card, days, pickups, skin_dir)
        colors = studio.colors
        strip = studio.footer() if show_tools else None
        paint = studio.draw
    else:
        skin = CartSkin(skin_dir) if theme == "cart" else None
        palette = COLORS if skin else THEMES[theme]
        colors = palette.values()
        fixed = skin.background(days) if skin else background(days, palette)
        strip = tools_strip(palette) if show_tools else None

        def paint(index, frame):
            return draw_frame(index, frame, fixed, pickups, total, palette, skin)

    def compose(index):
        image, score = paint(index, frames[index])
        if strip is None:
            return image, score
        result = Image.new("RGB", (image.width, image.height + strip.height))
        result.paste(image)
        result.paste(strip, (0, image.height))
        return result, score

    poster, score = compose(poster_index)
    if score != total:
        raise ValueError("Route did not collect every contribution")

    def animation():
        for offset in range(len(frames)):
            index = (poster_index + offset) % len(frames)
            yield compose(index)[0]

    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output) as directory:
        staging = Path(directory)
        poster.save(staging / "pudding.png")
        encode_gif(staging / "pudding.gif", animation(), poster, colors, frame_delay_ms)
        for name in ("pudding.png", "pudding.gif"):
            (staging / name).replace(output / name)

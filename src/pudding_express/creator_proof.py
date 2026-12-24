"""Check encoded motion, not just the uncompressed illustration."""

from PIL import Image, ImageDraw, ImageFont

from .studio import actor_pose


def select_frames(studio, frames, start):
    samples = {}
    for logical, (stop, tick, x) in enumerate(frames):
        if x < 130 or x > 350:
            continue
        impacts = (
            [
                tick - drop.arrival
                for drop in studio.stops[stop].drops
                if 0 <= tick - drop.arrival <= 8
            ]
            if tick >= 0
            else []
        )
        pose = actor_pose(logical, tick >= 0, min(impacts, default=99))
        if pose not in samples:
            samples[pose] = ((logical - start) % len(frames), logical, x)
    if len(samples) != 4:
        raise ValueError("Missing an in-view pose in the encoded timeline")
    return samples


def proof(folder, studio, frames, delay, start, slot, before, sheet, counts):
    labels = ["IDLE", "LEFT STEP", "RIGHT STEP", "CATCH"]
    samples = select_frames(studio, frames, start)
    wanted = {v[0] for v in samples.values()}
    stills = {}
    total = 0
    size = (960, 444 if studio.card.get("show_tools") else 360)
    with Image.open(folder / "pudding.png") as poster:
        poster.load()
        if poster.size != size:
            raise ValueError("Wrong still dimensions")
    with Image.open(folder / "pudding.gif") as gif:
        if gif.size != size or gif.n_frames != len(frames) or gif.info.get("loop") != 0:
            raise ValueError("Unexpected animation size, length or loop")
        for i in range(gif.n_frames):
            gif.seek(i)
            gif.load()
            total += gif.info["duration"]
            if i in wanted:
                stills[i] = gif.convert("RGB")
    if total != delay * len(frames):
        raise ValueError("Unexpected loop duration")
    _, score = studio.draw(start, frames[start])
    records = []
    ink = "#21344a"
    paper = "#fff9eb"
    teal = "#156960"
    panel = Image.new("RGB", (1120, 674), paper)
    d = ImageDraw.Draw(panel)
    font = ImageFont.load_default(size=18)
    small = ImageFont.load_default(size=15)
    d.text((24, 16), "PUDDING EXPRESS    /    MOTION PROOF", font=font, fill=teal)
    d.text(
        (1095, 16),
        f"{slot.upper()}   /   {len(frames)} frames   /   {total / 1000:.2f}s",
        font=font,
        fill=ink,
        anchor="ra",
    )
    dx = studio.pos["vehicle"][0]
    ax, ay = studio.pos[slot]
    for pose, name in enumerate(labels):
        x0 = 24 + 270 * pose
        encoded, logical, x = samples[pose]
        d.rounded_rectangle((x0, 56, x0 + 260, 241), radius=9, fill=ink)
        d.text((x0 + 12, 65), name, fill="#ffdf95", font=small)
        actor = sheet.crop((pose * 32, 0, pose * 32 + 32, 28)).resize(
            (160, 140), Image.Resampling.NEAREST
        )
        panel.paste(actor, (x0 + 50, 93), actor)
        d.text(
            (x0, 254),
            f"GIF #{encoded}   /   {encoded * delay / 1000:.2f}s",
            font=small,
            fill=ink,
        )
        # Use the actual in-game scale, with enough room for small position changes.
        center = x + (ax + 16 + dx) // 2
        left = max(0, min(700, 2 * center - 130))
        top = max(0, min(222, ay * 2 - 34))
        region = (left, top, left + 260, top + 138)
        panel.paste(stills[encoded].crop(region), (x0, 282))
        d.text((x0, 433), "INSPECT AT 3x", fill=teal, font=small)
        center_x = (x + ax + 16) * 2
        center_y = (ay + 14 - (pose == 1)) * 2
        crop = (center_x - 43, center_y - 32, center_x + 43, center_y + 32)
        panel.paste(
            stills[encoded].crop(crop).resize((258, 192), Image.Resampling.NEAREST), (x0, 457)
        )
        records.append(
            dict(
                pose=name,
                frame=encoded,
                logical_index=logical,
                ms=encoded * delay,
                region=region,
            )
        )
    panel.save(folder / "proof.png")
    if counts is not None:
        compare = Image.new("RGB", (1088, 560), ink)
        d = ImageDraw.Draw(compare)
        for i, (title, image) in enumerate([("BEFORE", before), ("AFTER", sheet)]):
            d.text((30, 14 + 270 * i), title, fill=paper, font=font)
            face = image.resize((1024, 224), Image.Resampling.NEAREST)
            compare.paste(face, (30, 40 + i * 270), face)
        d.text(
            (1050, 14),
            str(sum(counts.values())) + " changed pixels",
            fill="#ffe398",
            font=font,
            anchor="ra",
        )
        compare.save(folder / "compare.png")
    return dict(
        score=score, frames=len(frames), duration_ms=total, poster_index=start, samples=records
    )

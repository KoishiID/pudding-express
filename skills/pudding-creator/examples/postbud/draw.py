"""Agent-authored interpretation of the Postbud reference, not an image-to-sprite model."""

import sys
from pathlib import Path

from PIL import Image

PALETTE = {
    "K": "#452739",
    "w": "#fff5d5",
    "h": "#ffdb96",
    "p": "#ffa181",
    "e": "#352138",
    "s": "#c96838",
    "o": "#f79038",
    "y": "#ffc254",
    "l": "#fff3a1",
    "r": "#da4b41",
    "t": "#ff7451",
    "b": "#22556a",
    "d": "#143950",
    "u": "#327686",
    "g": "#469468",
    "a": "#86c95b",
}


def draw(pose):
    im = Image.new("RGBA", (32, 28))

    def stamp(x, y, *rows):
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch != ".":
                    im.putpixel((x + dx, y + dy), (*bytes.fromhex(PALETTE[ch][1:]), 255))

    # Navy boots move under the coat; the sleeve stays in contact with the shaft.
    for n, x in enumerate((10, 18)):
        spread = (0, 2, -1, 0)[pose]
        lift = int((pose, n) in ((1, 0), (2, 1)))
        stamp(
            x + (-spread if n == 0 else spread),
            24 - lift,
            "KbbdK",
            "KbbddK",
            "KdddKK",
            ".KKKK.",
        )
    stamp(
        8,
        16,
        "..KKKKKKKKKKK..",
        ".KbbbbbbbbbbbK.",
        "KubbbbbbbbbbbdK",
        "KubbubbbbbbbbddK",
        "KubbubbbbbbbbdK",
        "KbbbbbbbbbbbbdK",
        ".KbbbbbbbbbbddK",
        ".KKdddddddddKK.",
        "...KKKKKKKKK...",
    )
    stamp(5, 18, ".KKK.", "KyooK", "KyoosK", "KossK", ".KKK.")
    stamp(21, 16, ".KKKKKK.", "KbbKyyyK", "KbdKyooK", "KddKossK", ".KKKKKK.")
    stamp(8, 16, ".KKKKKKKKKKKKK.", "KttrrrrrrrrrrtK", "KrrrtttttttrrrK", ".KKKKKKKKKKKKK.")
    stamp(10, 19, "KtrK", "KtrK", "KrrK", "KKK.")
    stamp(14, 20, "KKKKKKKKK", "KowwwwwsK", "KwswwwswK", "KwwwrwwwK", "KKKKKKKKK")
    # The cream facial disk and two pointed ears fit inside the orange hood.
    stamp(
        6,
        2,
        ".KK................KK.",
        ".KyKK............KKyK.",
        ".KyyyKK........KKyyyK.",
        ".KoyyyyyKKKKKKyyyyyoK.",
        ".KKoyyyyyyyyyyyyyyoKK.",
        "..KKooooooooooooooKK..",
    )
    stamp(
        4,
        4,
        "........KKKKKKKK..........",
        ".....KKKyyyyyyyyKKK.......",
        "...KKyyylllyyyyyyyyKK.....",
        "..KoyylllyyyyyyyyyyyyK....",
        ".KoyyyyyyyyyyyyyyyyyyoK...",
        ".KoyyyyyKKKKKKKKyyyyyoK...",
        "KoyyyKKKwwwwwwwwKKKyyyoK..",
        "KoyyKwwwwwwwwwwwwwwKyyoK..",
        "KoyKwwwwwwwwwwwwwwwwKyoK..",
        "KooKwwwwwwwwwwwwwwwwKooK..",
        ".KoKwwwwwwwwwwwwwwwwKoK...",
        ".KsoKwwwwwwwwwwwwwwKosK...",
        "..KsoKhhwwwwwwwwhhKosK....",
        "...KsooKKhhhhhhKKooosK....",
        "....KKssoKKKKKKossKK......",
        "......KKKKKKKKKKKK........",
    )
    # Two asymmetric leaves, the left one flexes on a step.
    stamp(10 - (pose == 2), 1, "KKKK..", "KgggKK.", ".KggagK", "..KKggK", "....KKK")
    stamp(15, 0, "...KKKKK.", "..KaaaaK.", ".KaaagK..", "KaaggK...", "KggKK....", "KKK......")
    # Keep the scarf in front of the hood and clear the eyes from the smile.
    stamp(9, 18, "KrrttttttttrrK", "KtrrrrrrrrrrrK", "KKtrKKKKKKKKK.")
    stamp(9, 14, "pp..........pp")
    if pose == 3:
        stamp(10, 12, ".ee......ee.", "e..e....e..e")
        stamp(15, 14, "ee", "rr")
        stamp(2, 7, ".l.", "lll", ".l.")
    else:
        for x in (11, 19):
            stamp(x, 11, ".e.", "eee", "eee", ".e.")
        stamp(14, 15, "e.e.e", ".e.e.")
    return im


def main(path):
    sheet = Image.new("RGBA", (128, 28))
    for n in range(4):
        sheet.paste(draw(n), (n * 32, 0))
    with path.open("xb") as f:
        sheet.save(f, "PNG")


if __name__ == "__main__":
    main(Path(sys.argv[1]))

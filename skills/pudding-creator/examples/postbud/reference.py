"""Original Postbud character study, MIT. Draw only the reference, not the sprite."""

import sys
from pathlib import Path

from PIL import Image, ImageDraw


def main(destination):
    paper = "#fff2d3"
    ink = "#452739"
    orange = "#f79038"
    gold = "#ffc254"
    white = "#fff5d5"
    leaf = "#469468"
    blue = "#22556a"
    rose = "#ec6551"
    im = Image.new("RGB", (720, 640), paper)
    d = ImageDraw.Draw(im)

    def oval(box, color, stroke=ink, w=10):
        d.ellipse(box, fill=color, outline=stroke, width=w)

    def block(box, r, color, stroke=ink, w=10):
        d.rounded_rectangle(box, r, fill=color, outline=stroke, width=w)

    def shape(points, color, w=10):
        d.polygon(points, fill=color)
        d.line([*points, points[0]], fill=ink, width=w, joint="curve")

    oval((82, 66, 644, 623), "#ffdaad", None)
    oval((148, 533, 567, 586), "#eeb580", None)
    for x in (245, 377):
        block((x, 477, x + 95, 570), 33, blue)
    oval((217, 278, 501, 543), blue)
    block((190, 411, 246, 495), 23, orange)
    block((455, 414, 545, 472), 25, orange)
    block((228, 375, 482, 433), 23, rose)
    block((245, 413, 291, 486), 13, rose)
    shape([(234, 211), (243, 119), (317, 181)], gold)
    shape([(407, 171), (476, 113), (486, 218)], gold)
    oval((174, 154, 536, 405), orange)
    oval((193, 174, 510, 373), gold, None)
    oval((212, 222, 503, 388), white)
    for x in (296, 415):
        oval((x - 14, 268, x + 14, 307), ink, None)
        oval((x - 7, 272, x + 3, 282), white, None)
    for x in (255, 459):
        oval((x - 18, 312, x + 18, 331), "#ffb295", None)
    d.line(
        [(337, 323), (346, 331), (356, 325), (367, 331), (376, 323)],
        fill=ink,
        width=7,
        joint="curve",
    )
    shape([(345, 176), (301, 168), (254, 128), (271, 111), (328, 122), (354, 153)], leaf)
    shape([(349, 168), (366, 111), (416, 81), (463, 82), (448, 118), (403, 151)], "#76bb60")
    d.line([(355, 159), (401, 119)], fill=ink, width=6)
    block((342, 432, 454, 505), 10, white, w=8)
    d.line([(345, 437), (398, 474), (452, 437)], fill=ink, width=7)
    oval((389, 462, 407, 480), rose, None)
    for x, y in [(122, 219), (583, 314), (162, 489), (571, 156)]:
        d.line((x - 16, y, x + 16, y), fill="#d8754f", width=8)
        d.line((x, y - 16, x, y + 16), fill="#d8754f", width=8)
    destination.parent.mkdir(exist_ok=True, parents=True)
    with destination.open("xb") as stream:
        im.resize((540, 480), Image.Resampling.LANCZOS).save(stream, "PNG")


if __name__ == "__main__":
    main(Path(sys.argv[1]))

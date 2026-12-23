"""Build browser sprites and a synthetic playback track from the Python renderer."""

import base64
import io
import json
from pathlib import Path

from pudding_express.calendar import demo_calendar
from pudding_express.parts import (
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
from pudding_express.route import plan_route, timeline
from pudding_express.studio import ANCHORS, ASSETS, DEFAULTS, LIMITS


def data(image):
    out = io.BytesIO()
    image.save(out, format="PNG")
    return "data:image/png;base64," + base64.b64encode(out.getvalue()).decode("ascii")


def build():
    days = demo_calendar()
    stops = plan_route(days)
    return dict(
        actors={n: data(actor_sheet(n)) for n in ACTORS},
        scenes={n: data(backdrop(n)) for n in SCENES},
        vehicles={n: data(vehicle(n)) for n in VEHICLES},
        items={k: [data(item(k, level)) for level in range(1, 5)] for k in ITEMS},
        palettes=PALETTES,
        anchors=ANCHORS,
        limits=LIMITS,
        defaults=DEFAULTS,
        sizes=ASSETS,
        frames=timeline(stops),
        stops=[
            {
                "x": s.x,
                "drops": [
                    [d.column, d.row, d.day.level, d.day.count, d.launch, d.arrival]
                    for d in s.drops
                ],
            }
            for s in stops
        ],
        total=sum(d.count for d in days),
        days=len(days),
    )


if __name__ == "__main__":
    dest = Path(__file__).resolve().parents[1] / "docs/studio/media.js"
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(
        "window.PUDDING=" + json.dumps(build(), separators=(",", ":")) + ";\n", encoding="utf-8"
    )

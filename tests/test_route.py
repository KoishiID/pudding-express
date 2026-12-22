from datetime import date, timedelta
from itertools import combinations
from unittest import TestCase

from pudding_express.art import background
from pudding_express.calendar import Day, demo_calendar
from pudding_express.render import draw_frame
from pudding_express.route import FLIGHT, plan_route, position, timeline


def calendar(weeks, active):
    start = date(2025, 1, 5)
    return [
        Day(start + timedelta(days=i), 3 if i in active else 0, 1 if i in active else 0)
        for i in range(weeks * 7)
    ]


class RouteTests(TestCase):
    def test_empty_middle_is_a_valid_stop(self):
        days = calendar(3, {0, 20})
        (pickup,) = plan_route(days)
        self.assertEqual(pickup.center_column, 1)
        for drop in pickup.drops:
            self.assertLessEqual(abs(position(drop, pickup, FLIGHT)[0] - pickup.x), 6)
        self.assertTrue(all(x == pickup.x for _, tick, x in timeline([pickup]) if tick >= 0))

    def test_minimum_stops_against_independent_small_boards(self):
        windows = [set(range(i, i + 3)) for i in range(5)]
        for mask in range(128):
            active = {w for w in range(7) if mask & (1 << w)}
            minimum = next(
                size
                for size in range(6)
                if any(active <= set().union(*choice) for choice in combinations(windows, size))
            )
            stops = plan_route(calendar(7, {w * 7 for w in active}))
            self.assertEqual(len(stops), minimum)
            self.assertCountEqual(
                [drop.column for stop in stops for drop in stop.drops], active
            )

    def test_dense_calendar_and_partial_last_week(self):
        days = calendar(53, set(range(371)))[:367]
        stops = plan_route(days)
        self.assertEqual(len(stops), 18)
        drops = [drop for pickup in stops for drop in pickup.drops]
        self.assertCountEqual([drop.day for drop in drops], days)
        for pickup in stops:
            self.assertTrue(1 <= pickup.center_column <= 51)
            self.assertTrue(
                all(abs(drop.column - pickup.center_column) <= 1 for drop in pickup.drops)
            )

    def test_compact_mode_keeps_all_arrivals_and_the_center(self):
        stops = plan_route(calendar(53, set(range(365))))
        frames = timeline(stops, compact=True)
        self.assertLess(len(frames), len(timeline(stops)) // 2)
        for i, stop in enumerate(stops):
            ticks = {tick for station, tick, x in frames if station == i and x == stop.x}
            for drop in stop.drops:
                self.assertTrue(
                    {drop.launch, drop.launch + 7, drop.launch + 13, drop.arrival} <= ticks
                )

    def test_points_only_on_landing(self):
        days = demo_calendar()
        stops = plan_route(days)
        fixed = background(days)
        total = sum(day.count for day in days)
        first = stops[0]
        arrival = first.drops[0].arrival
        for tick, expected in [(arrival - 1, 0), (arrival, 26)]:
            _, score = draw_frame(0, (0, tick, first.x), fixed, stops, total)
            self.assertEqual(score, expected)

import unittest
from datetime import date, timedelta
from unittest.mock import patch

from pudding_express.calendar import fetch_calendar, parse_calendar


class CalendarTests(unittest.TestCase):
    def setUp(self):
        self.today = date(2026, 1, 4)
        self.heading = (
            '<h2 id="js-contribution-activity-description">1 contribution in the last year</h2>'
        )
        self.cells = []
        for i in range(365):
            day = self.today - timedelta(days=i)
            count = "1 contribution" if i == 0 else "No contributions"
            self.cells.append(
                f'<td data-date="{day}" data-level="{int(i == 0)}" id="d{i}"></td>'
                f'<tool-tip for="d{i}">{count} on a day.</tool-tip>'
            )

    def test_date_order_and_singular_tooltip(self):
        days = parse_calendar(self.heading + "".join(self.cells), self.today)
        self.assertEqual(days[-1].count, 1)
        self.assertEqual(days[0].count, 0)

    def test_changed_markup_or_inconsistent_count_is_not_zero_activity(self):
        html = self.heading + "".join(self.cells)
        for bad in [
            html.replace("1 contribution in", "2 contributions in"),
            html.replace('for="d3"', 'for="missing"'),
            html[:-500],
        ]:
            with self.assertRaises(ValueError):
                parse_calendar(bad, self.today)

    @patch("pudding_express.calendar.urlopen")
    def test_invalid_login_never_makes_a_request(self, open_url):
        with self.assertRaises(ValueError):
            fetch_calendar("https://example.org/")
        open_url.assert_not_called()

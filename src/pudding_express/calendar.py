import re
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from html.parser import HTMLParser
from urllib.request import Request, urlopen


@dataclass(frozen=True)
class Day:
    date: date
    count: int
    level: int


class ContributionPage(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells = {}
        self.labels = {}
        self.heading = ""
        self.capture = None

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if tag == "td" and "data-date" in fields:
            if not all(fields.get(field) for field in ("id", "data-date", "data-level")):
                raise ValueError("Incomplete calendar cell")
            key = fields["id"]
            if key in self.cells:
                raise ValueError("Duplicate calendar cell")
            self.cells[key] = (
                date.fromisoformat(fields["data-date"]),
                int(fields["data-level"]),
            )
        elif tag == "tool-tip" and "for" in fields:
            self.capture = fields["for"]
        elif tag == "h2" and fields.get("id") == "js-contribution-activity-description":
            self.capture = "heading"

    def handle_data(self, text):
        if self.capture == "heading":
            self.heading += text
        elif self.capture:
            self.labels[self.capture] = self.labels.get(self.capture, "") + text

    def handle_endtag(self, tag):
        if tag in ("tool-tip", "h2"):
            self.capture = None

    def calendar(self):
        days = []
        for key, (day, level) in self.cells.items():
            count = parse_count(self.labels.get(key, ""))
            days.append(Day(day, count, level))
        days.sort(key=lambda entry: entry.date)
        return days, parse_count(self.heading)


def parse_count(text):
    match = re.match(r"(No|[0-9][0-9,]*)\s+contributions?\b", text.strip(), re.I)
    if not match:
        raise ValueError("Missing or unrecognized GitHub contribution count")
    value = match[1].lower().replace(",", "")
    return 0 if value == "no" else int(value)


def validate_calendar(days: list[Day], total: int, today: date) -> None:
    if not 365 <= len(days) <= 371 or days[0].date.weekday() != 6:
        raise ValueError("Expected a full calendar starting on Sunday")
    if abs((today - days[-1].date).days) > 1:
        raise ValueError("Calendar is out of date")
    for index, entry in enumerate(days):
        if (entry.date - days[0].date).days != index:
            raise ValueError("Missing or repeated calendar day")
        if (
            not 0 <= entry.level <= 4
            or entry.count < 0
            or bool(entry.count) != bool(entry.level)
        ):
            raise ValueError("Count and contribution level disagree")
    if sum(entry.count for entry in days) != total:
        raise ValueError("Daily counts do not match GitHub’s displayed total")


def demo_calendar() -> list[Day]:
    """Deterministic, synthetic activity, never a real profile."""
    start = date(2025, 1, 5)
    sample = {
        6: [1, 0, 0, 4, 0, 0, 0],
        7: [0, 0, 2, 0, 0, 0, 1],
        8: [4, 1, 0, 0, 3, 0, 0],
        24: [0, 3, 1, 0, 2, 0, 0],
        25: [4, 1, 0, 2, 0, 3, 0],
        26: [0, 2, 0, 4, 0, 1, 0],
        44: [0, 1, 0, 0, 0, 0, 0],
        45: [0, 3, 0, 2, 0, 0, 0],
        46: [2, 0, 0, 0, 4, 0, 0],
    }
    days = []
    for index in range(365):
        week, row = divmod(index, 7)
        level = sample[week][row] if week in sample else 0
        days.append(Day(start + timedelta(days=index), (0, 1, 4, 9, 16)[level], level))
    return days


def fetch_calendar(username: str) -> list[Day]:
    if not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?", username):
        raise ValueError("Use a GitHub username, not a URL or path")
    request = Request(
        f"https://github.com/users/{username}/contributions",
        headers={
            "User-Agent": "Pudding-Express/1.0",
            "Accept-Language": "en-US",
        },
    )
    with urlopen(request, timeout=30) as response:
        html = response.read().decode("utf-8")
    return parse_calendar(html, datetime.now(UTC).date())


def parse_calendar(html: str, today: date) -> list[Day]:
    page = ContributionPage()
    page.feed(html)
    page.close()
    days, total = page.calendar()
    # Keep the last good images if the calendar is incomplete.
    validate_calendar(days, total, today)
    return days

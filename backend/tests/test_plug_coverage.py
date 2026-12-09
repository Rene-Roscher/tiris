"""Which days the plugs cover completely: new plugs, plugs with short memory, unplugged plugs."""
from datetime import date, timedelta

from tiris.costs import plug_coverage


def days(did, start, n, wh=100):
    return [(did, start + timedelta(days=i), wh) for i in range(n)]


D0 = date(2026, 10, 1)
SEEN = {"old": date(2026, 11, 21), "new": date(2026, 11, 28), "short": date(2026, 11, 21)}


def test_new_plug_does_not_make_older_days_incomplete():
    rows = days("old", D0, 60) + days("new", date(2026, 11, 28), 2)
    complete, _ = plug_coverage(rows, [], SEEN)
    assert date(2026, 10, 15) in complete and complete[date(2026, 10, 15)] == 100   # new plug counts as 0 before
    assert complete[date(2026, 11, 28)] == 200


def test_short_memory_makes_older_days_incomplete():
    rows = days("old", D0, 60) + days("short", date(2026, 11, 1), 29)        # history starts before discovery
    complete, _ = plug_coverage(rows, [], SEEN)
    assert date(2026, 10, 15) not in complete                                 # unknown, not zero
    assert date(2026, 11, 15) in complete


def test_unplugged_plug_counts_as_zero_after_its_last_value():
    rows = days("old", D0, 60) + days("short", D0, 40)                       # 'short' stops on Nov 9
    complete, _ = plug_coverage(rows, [], SEEN)
    assert complete[date(2026, 11, 20)] == 100


def test_complete_from_ignores_new_plugs():
    monthly = [("old", date(2025, 11, 1), 5000), ("new", date(2026, 11, 1), 300)]
    _, complete_from = plug_coverage(days("old", D0, 60) + days("new", date(2026, 11, 28), 2), monthly, SEEN)
    assert complete_from == date(2025, 11, 1)

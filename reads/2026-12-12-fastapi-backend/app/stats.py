from collections.abc import Iterable
from datetime import date, timedelta


def current_streak(days: Iterable[date], today: date) -> int:
    read_days = set(days)
    day = today if today in read_days else today - timedelta(days=1)

    streak = 0
    while day in read_days:
        streak += 1
        day -= timedelta(days=1)
    return streak

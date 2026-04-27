from datetime import date, timedelta

def _to_date(s: str) -> date:
    return date.fromisoformat(s)

def _prev_day(s: str) -> str:
    return (_to_date(s) - timedelta(days=1)).isoformat()

def _days_between(a: str, b: str) -> int:
    return (_to_date(b) - _to_date(a)).days

def current_streak(completions: list, today: str) -> int:
    dates = sorted(set(completions), reverse=True)
    if not dates:
        return 0

    cursor = today if today in dates else _prev_day(today)

    streak = 0
    for d in dates:
        if d == cursor:
            streak += 1
            cursor = _prev_day(cursor)
        elif d < cursor:
            break
    return streak

def longest_streak(completions: list) -> int:
    dates = sorted(set(completions))
    if not dates:
        return 0

    longest = current = 1
    for i in range(1, len(dates)):
        if _days_between(dates[i - 1], dates[i]) == 1:
            current += 1
            longest = max(longest, current)
        else:
            current = 1
    return longest

import pytest
from streaks import current_streak, longest_streak

TODAY = "2026-04-26"
YESTERDAY = "2026-04-25"

class TestCurrentStreak:
    def test_empty_history_returns_zero(self):
        assert current_streak([], TODAY) == 0

    def test_single_entry_today(self):
        assert current_streak([TODAY], TODAY) == 1

    def test_single_entry_yesterday_streak_alive(self):
        assert current_streak([YESTERDAY], TODAY) == 1

    def test_two_consecutive_days_ending_today(self):
        assert current_streak([YESTERDAY, TODAY], TODAY) == 2

    def test_gap_breaks_streak(self):
        assert current_streak(["2026-04-23", TODAY], TODAY) == 1

    def test_consecutive_run_not_including_today_or_yesterday(self):
        assert current_streak(["2026-04-22", "2026-04-23"], TODAY) == 0

    def test_longer_consecutive_run(self):
        dates = ["2026-04-22", "2026-04-23", "2026-04-24", "2026-04-25", TODAY]
        assert current_streak(dates, TODAY) == 5

    def test_duplicate_dates_ignored(self):
        assert current_streak([TODAY, TODAY, TODAY], TODAY) == 1


class TestLongestStreak:
    def test_empty_history_returns_zero(self):
        assert longest_streak([]) == 0

    def test_single_entry(self):
        assert longest_streak([TODAY]) == 1

    def test_two_consecutive_days(self):
        assert longest_streak([YESTERDAY, TODAY]) == 2

    def test_gap_resets_current_but_tracks_longest(self):
        dates = ["2026-04-20", "2026-04-21", "2026-04-22", "2026-04-25", TODAY]
        assert longest_streak(dates) == 3

    def test_all_consecutive(self):
        dates = ["2026-04-22", "2026-04-23", "2026-04-24", "2026-04-25", TODAY]
        assert longest_streak(dates) == 5

    def test_duplicate_dates_ignored(self):
        assert longest_streak([TODAY, TODAY]) == 1

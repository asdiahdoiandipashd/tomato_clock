"""Statistics and persistence module for Pomodoro timer."""

import json
import os
from datetime import datetime
from pathlib import Path


class PomodoroStats:
    """Manages pomodoro statistics and persistence."""

    def __init__(self, stats_file: str = "pomodoro_stats.json"):
        """Initialize statistics manager.

        Args:
            stats_file: Path to the JSON file for storing statistics.
        """
        self.stats_file = stats_file
        self.stats = self._load_stats()

    def _load_stats(self) -> dict:
        """Load statistics from file or return default structure."""
        if os.path.exists(self.stats_file):
            try:
                with open(self.stats_file, "r") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return self._default_stats()
        return self._default_stats()

    @staticmethod
    def _default_stats() -> dict:
        """Return default statistics structure."""
        return {
            "sessions": [],
            "total_pomodoros": 0,
            "current_session": {
                "date": datetime.now().strftime("%Y-%m-%d"),
                "pomodoros_completed": 0,
                "start_time": datetime.now().isoformat(),
            },
        }

    def save_stats(self) -> None:
        """Save statistics to file."""
        try:
            with open(self.stats_file, "w") as f:
                json.dump(self.stats, f, indent=2)
        except IOError as e:
            print(f"Error saving statistics: {e}")

    def increment_pomodoro(self) -> None:
        """Increment completed pomodoro count for current session."""
        self.stats["total_pomodoros"] += 1
        self.stats["current_session"]["pomodoros_completed"] += 1
        self.save_stats()

    def get_today_count(self) -> int:
        """Get pomodoro count for today."""
        today = datetime.now().strftime("%Y-%m-%d")
        if (
            self.stats["current_session"]["date"] == today
        ):
            return self.stats["current_session"]["pomodoros_completed"]
        return 0

    def get_total_count(self) -> int:
        """Get total pomodoro count."""
        return self.stats["total_pomodoros"]

    def reset_session(self) -> None:
        """Save current session and reset for a new one."""
        if self.stats["current_session"]["pomodoros_completed"] > 0:
            self.stats["sessions"].append(self.stats["current_session"])

        self.stats["current_session"] = {
            "date": datetime.now().strftime("%Y-%m-%d"),
            "pomodoros_completed": 0,
            "start_time": datetime.now().isoformat(),
        }
        self.save_stats()

    def get_weekly_stats(self) -> dict:
        """Get statistics for the current week."""
        from datetime import timedelta

        today = datetime.now().date()
        week_start = today - timedelta(days=today.weekday())

        weekly_stats = {}
        for session in self.stats["sessions"]:
            session_date = datetime.fromisoformat(
                session["start_time"]
            ).date()
            if week_start <= session_date <= today:
                date_str = session_date.strftime("%Y-%m-%d")
                if date_str not in weekly_stats:
                    weekly_stats[date_str] = 0
                weekly_stats[date_str] += session["pomodoros_completed"]

        # Add current session if it's from this week
        if (
            week_start
            <= datetime.now().date()
            <= today
        ):
            date_str = datetime.now().strftime("%Y-%m-%d")
            weekly_stats[date_str] = (
                weekly_stats.get(date_str, 0)
                + self.stats["current_session"][
                    "pomodoros_completed"
                ]
            )

        return weekly_stats

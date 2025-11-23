"""Timer logic for Pomodoro application."""

from enum import Enum
from threading import Thread, Event
from typing import Callable, Optional


class SessionType(Enum):
    """Enumeration for session types."""

    WORK = "Work"
    SHORT_BREAK = "Short Break"
    LONG_BREAK = "Long Break"


class PomodoroTimer:
    """Pomodoro timer with session cycling logic."""

    def __init__(
        self,
        work_duration: int = 25,
        short_break_duration: int = 5,
        long_break_duration: int = 30,
        pomodoros_until_long_break: int = 4,
    ):
        """Initialize Pomodoro timer.

        Args:
            work_duration: Work session duration in minutes.
            short_break_duration: Short break duration in minutes.
            long_break_duration: Long break duration in minutes.
            pomodoros_until_long_break: Number of pomodoros before long break.
        """
        self.work_duration = work_duration
        self.short_break_duration = short_break_duration
        self.long_break_duration = long_break_duration
        self.pomodoros_until_long_break = pomodoros_until_long_break

        self.current_session = SessionType.WORK
        self.pomodoros_completed = 0
        self.time_remaining = self.work_duration * 60  # in seconds
        self.total_time = self.work_duration * 60

        self.is_running = False
        self.is_paused = False
        self._stop_event = Event()
        self._timer_thread: Optional[Thread] = None

        self.on_tick: Optional[Callable[[int, int, SessionType], None]] = None
        self.on_session_complete: Optional[Callable[[SessionType], None]] = None

    def start(self) -> None:
        """Start the timer."""
        if self.is_running:
            return

        self.is_running = True
        self.is_paused = False
        self._stop_event.clear()
        self._timer_thread = Thread(target=self._run_timer, daemon=True)
        self._timer_thread.start()

    def pause(self) -> None:
        """Pause the timer."""
        if self.is_running and not self.is_paused:
            self.is_paused = True

    def resume(self) -> None:
        """Resume the paused timer."""
        if self.is_running and self.is_paused:
            self.is_paused = False

    def stop(self) -> None:
        """Stop the timer."""
        self.is_running = False
        self._stop_event.set()
        if self._timer_thread:
            self._timer_thread.join(timeout=1)

    def reset(self) -> None:
        """Reset the timer to initial state."""
        self.stop()
        self.current_session = SessionType.WORK
        self.pomodoros_completed = 0
        self.time_remaining = self.work_duration * 60
        self.total_time = self.work_duration * 60
        self.is_paused = False

    def reset_to_next_session(self) -> None:
        """Move to next session in the cycle."""
        if self.current_session == SessionType.WORK:
            self.pomodoros_completed += 1

            if (
                self.pomodoros_completed
                % self.pomodoros_until_long_break
                == 0
            ):
                self.current_session = SessionType.LONG_BREAK
                self.total_time = self.long_break_duration * 60
            else:
                self.current_session = SessionType.SHORT_BREAK
                self.total_time = self.short_break_duration * 60
        else:
            self.current_session = SessionType.WORK
            self.total_time = self.work_duration * 60

        self.time_remaining = self.total_time

        if self.on_session_complete:
            self.on_session_complete(
                SessionType.WORK
                if self.current_session == SessionType.WORK
                else None
            )

    def _run_timer(self) -> None:
        """Run the timer in a separate thread."""
        while self.is_running and not self._stop_event.is_set():
            if not self.is_paused:
                if self.time_remaining > 0:
                    self.time_remaining -= 1

                    if self.on_tick:
                        self.on_tick(
                            self.time_remaining,
                            self.total_time,
                            self.current_session,
                        )

                    if self.time_remaining == 0:
                        self.reset_to_next_session()

            self._stop_event.wait(1)

    def set_work_duration(self, minutes: int) -> None:
        """Set work session duration."""
        self.work_duration = max(1, minutes)

    def set_short_break_duration(self, minutes: int) -> None:
        """Set short break duration."""
        self.short_break_duration = max(1, minutes)

    def set_long_break_duration(self, minutes: int) -> None:
        """Set long break duration."""
        self.long_break_duration = max(1, minutes)

    def get_formatted_time(self) -> str:
        """Get formatted time remaining (MM:SS)."""
        minutes = self.time_remaining // 60
        seconds = self.time_remaining % 60
        return f"{minutes:02d}:{seconds:02d}"

    def get_progress_percentage(self) -> float:
        """Get progress percentage for current session."""
        if self.total_time == 0:
            return 0
        return (self.total_time - self.time_remaining) / self.total_time * 100

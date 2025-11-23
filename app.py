"""Main Pomodoro Timer Application using CustomTkinter."""

import customtkinter as ctk
from PIL import Image, ImageDraw, ImageFont
import io
import threading
from typing import Optional

from timer import PomodoroTimer, SessionType
from stats import PomodoroStats
from sound_manager import SoundManager


class SettingsWindow(ctk.CTkToplevel):
    """Settings dialog for configuring timer durations."""

    def __init__(self, parent, timer: PomodoroTimer):
        """Initialize settings window.

        Args:
            parent: Parent window.
            timer: PomodoroTimer instance to configure.
        """
        super().__init__(parent)
        self.title("Settings")
        self.geometry("400x350")
        self.timer = timer
        self.result = None

        # Make window modal
        self.transient(parent)
        self.grab_set()

        # Work duration
        ctk.CTkLabel(self, text="Work Duration (minutes):", font=("Arial", 12)).pack(
            pady=(20, 5), padx=20, anchor="w"
        )
        self.work_entry = ctk.CTkEntry(self)
        self.work_entry.insert(0, str(timer.work_duration))
        self.work_entry.pack(pady=5, padx=20, fill="x")

        # Short break duration
        ctk.CTkLabel(
            self, text="Short Break Duration (minutes):", font=("Arial", 12)
        ).pack(pady=(15, 5), padx=20, anchor="w")
        self.short_break_entry = ctk.CTkEntry(self)
        self.short_break_entry.insert(0, str(timer.short_break_duration))
        self.short_break_entry.pack(pady=5, padx=20, fill="x")

        # Long break duration
        ctk.CTkLabel(
            self, text="Long Break Duration (minutes):", font=("Arial", 12)
        ).pack(pady=(15, 5), padx=20, anchor="w")
        self.long_break_entry = ctk.CTkEntry(self)
        self.long_break_entry.insert(0, str(timer.long_break_duration))
        self.long_break_entry.pack(pady=5, padx=20, fill="x")

        # Pomodoros until long break
        ctk.CTkLabel(
            self,
            text="Pomodoros until Long Break:",
            font=("Arial", 12),
        ).pack(pady=(15, 5), padx=20, anchor="w")
        self.pomodoros_entry = ctk.CTkEntry(self)
        self.pomodoros_entry.insert(0, str(timer.pomodoros_until_long_break))
        self.pomodoros_entry.pack(pady=5, padx=20, fill="x")

        # Buttons frame
        button_frame = ctk.CTkFrame(self)
        button_frame.pack(pady=20, padx=20, fill="x")

        ctk.CTkButton(
            button_frame,
            text="Save",
            command=self.save_settings,
            fg_color="#4CAF50",
            hover_color="#45a049",
        ).pack(side="left", padx=5, expand=True, fill="x")

        ctk.CTkButton(
            button_frame,
            text="Cancel",
            command=self.cancel,
            fg_color="#757575",
            hover_color="#616161",
        ).pack(side="left", padx=5, expand=True, fill="x")

    def save_settings(self) -> None:
        """Save settings and close window."""
        try:
            work = int(self.work_entry.get())
            short_break = int(self.short_break_entry.get())
            long_break = int(self.long_break_entry.get())
            pomodoros = int(self.pomodoros_entry.get())

            if work < 1 or short_break < 1 or long_break < 1 or pomodoros < 1:
                return

            self.timer.set_work_duration(work)
            self.timer.set_short_break_duration(short_break)
            self.timer.set_long_break_duration(long_break)
            self.timer.pomodoros_until_long_break = pomodoros

            self.result = True
            self.destroy()
        except ValueError:
            pass

    def cancel(self) -> None:
        """Cancel settings and close window."""
        self.result = False
        self.destroy()


class PomodoroApp(ctk.CTk):
    """Main Pomodoro Timer Application."""

    def __init__(self):
        """Initialize the Pomodoro application."""
        super().__init__()

        self.title("Pomodoro Timer")
        self.geometry("600x700")
        self.resizable(False, False)

        # Set appearance
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        # Initialize components
        self.timer = PomodoroTimer()
        self.stats = PomodoroStats()
        self.sound_manager = SoundManager()

        # Timer callbacks
        self.timer.on_tick = self._on_timer_tick
        self.timer.on_session_complete = self._on_session_complete

        # UI state
        self.is_flashing = False

        # Create GUI
        self._create_widgets()

    def _create_widgets(self) -> None:
        """Create all GUI widgets."""
        # Main frame
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Title
        title_label = ctk.CTkLabel(
            main_frame,
            text="Pomodoro Timer",
            font=("Arial", 32, "bold"),
            text_color="#FF6B6B",
        )
        title_label.pack(pady=(0, 10))

        # Session type display
        self.session_label = ctk.CTkLabel(
            main_frame,
            text="Work Session",
            font=("Arial", 18),
            text_color="#FFA500",
        )
        self.session_label.pack(pady=10)

        # Timer display
        self.timer_label = ctk.CTkLabel(
            main_frame,
            text="25:00",
            font=("Arial", 80, "bold"),
            text_color="#FF6B6B",
        )
        self.timer_label.pack(pady=20)

        # Progress bar
        self.progress_bar = ctk.CTkProgressBar(main_frame, height=20)
        self.progress_bar.set(0)
        self.progress_bar.pack(pady=10, fill="x")

        # Statistics frame
        stats_frame = ctk.CTkFrame(main_frame, fg_color="#1a1a1a")
        stats_frame.pack(pady=20, fill="x")

        stats_info_frame = ctk.CTkFrame(stats_frame)
        stats_info_frame.pack(pady=10, padx=10)

        ctk.CTkLabel(
            stats_info_frame,
            text="Today's Pomodoros:",
            font=("Arial", 12),
        ).pack(side="left", padx=5)

        self.today_count_label = ctk.CTkLabel(
            stats_info_frame,
            text="0",
            font=("Arial", 16, "bold"),
            text_color="#4CAF50",
        )
        self.today_count_label.pack(side="left", padx=5)

        ctk.CTkLabel(
            stats_info_frame,
            text=" | Total:",
            font=("Arial", 12),
        ).pack(side="left", padx=5)

        self.total_count_label = ctk.CTkLabel(
            stats_info_frame,
            text="0",
            font=("Arial", 16, "bold"),
            text_color="#2196F3",
        )
        self.total_count_label.pack(side="left", padx=5)

        # Controls frame
        controls_frame = ctk.CTkFrame(main_frame)
        controls_frame.pack(pady=20, fill="x")

        self.start_button = ctk.CTkButton(
            controls_frame,
            text="Start",
            command=self._start_timer,
            fg_color="#4CAF50",
            hover_color="#45a049",
            font=("Arial", 14),
        )
        self.start_button.pack(side="left", padx=5, expand=True, fill="x")

        self.pause_button = ctk.CTkButton(
            controls_frame,
            text="Pause",
            command=self._pause_timer,
            fg_color="#FF9800",
            hover_color="#F57C00",
            font=("Arial", 14),
            state="disabled",
        )
        self.pause_button.pack(side="left", padx=5, expand=True, fill="x")

        self.resume_button = ctk.CTkButton(
            controls_frame,
            text="Resume",
            command=self._resume_timer,
            fg_color="#2196F3",
            hover_color="#1976D2",
            font=("Arial", 14),
            state="disabled",
        )
        self.resume_button.pack(side="left", padx=5, expand=True, fill="x")

        self.reset_button = ctk.CTkButton(
            controls_frame,
            text="Reset",
            command=self._reset_timer,
            fg_color="#757575",
            hover_color="#616161",
            font=("Arial", 14),
        )
        self.reset_button.pack(side="left", padx=5, expand=True, fill="x")

        # Settings button
        ctk.CTkButton(
            main_frame,
            text="Settings",
            command=self._open_settings,
            fg_color="#9C27B0",
            hover_color="#7B1FA2",
            font=("Arial", 12),
        ).pack(pady=10, fill="x")

    def _start_timer(self) -> None:
        """Start the timer."""
        self.timer.start()
        self._update_button_states()

    def _pause_timer(self) -> None:
        """Pause the timer."""
        self.timer.pause()
        self._update_button_states()

    def _resume_timer(self) -> None:
        """Resume the timer."""
        self.timer.resume()
        self._update_button_states()

    def _reset_timer(self) -> None:
        """Reset the timer."""
        self.timer.reset()
        self._update_button_states()
        self._update_display()

    def _open_settings(self) -> None:
        """Open settings window."""
        if self.timer.is_running:
            self.timer.pause()

        settings_window = SettingsWindow(self, self.timer)
        self.wait_window(settings_window)

        if self.timer.is_paused:
            self.timer.resume()

    def _update_button_states(self) -> None:
        """Update button states based on timer state."""
        if self.timer.is_running:
            self.start_button.configure(state="disabled")
            if self.timer.is_paused:
                self.pause_button.configure(state="disabled")
                self.resume_button.configure(state="normal")
            else:
                self.pause_button.configure(state="normal")
                self.resume_button.configure(state="disabled")
            self.reset_button.configure(state="normal")
        else:
            self.start_button.configure(state="normal")
            self.pause_button.configure(state="disabled")
            self.resume_button.configure(state="disabled")
            self.reset_button.configure(state="normal")

    def _on_timer_tick(
        self, time_remaining: int, total_time: int, session_type: SessionType
    ) -> None:
        """Handle timer tick event."""
        self.after(0, self._update_display)

    def _on_session_complete(self, session_type: Optional[SessionType]) -> None:
        """Handle session completion event."""
        if session_type is None:
            self.stats.increment_pomodoro()

        self.sound_manager.play_notification()
        self.after(0, self._flash_window)
        self.after(0, self._update_display)

    def _flash_window(self) -> None:
        """Flash the window when timer completes."""
        if self.is_flashing:
            return

        self.is_flashing = True
        original_color = self.timer_label.cget("text_color")

        for _ in range(3):
            self.timer_label.configure(text_color="#FFEB3B")
            self.update()
            self.after(200)
            self.timer_label.configure(text_color=original_color)
            self.update()
            self.after(200)

        self.is_flashing = False

    def _update_display(self) -> None:
        """Update the display with current timer state."""
        # Update timer label
        self.timer_label.configure(text=self.timer.get_formatted_time())

        # Update session label and colors
        session_text = self.timer.current_session.value
        self.session_label.configure(text=session_text)

        if self.timer.current_session == SessionType.WORK:
            self.session_label.configure(text_color="#FF6B6B")
            self.timer_label.configure(text_color="#FF6B6B")
            self.progress_bar.configure(fg_color="#FF6B6B")
        elif self.timer.current_session == SessionType.SHORT_BREAK:
            self.session_label.configure(text_color="#4CAF50")
            self.timer_label.configure(text_color="#4CAF50")
            self.progress_bar.configure(fg_color="#4CAF50")
        else:  # LONG_BREAK
            self.session_label.configure(text_color="#2196F3")
            self.timer_label.configure(text_color="#2196F3")
            self.progress_bar.configure(fg_color="#2196F3")

        # Update progress bar
        progress = self.timer.get_progress_percentage()
        self.progress_bar.set(progress / 100)

        # Update statistics
        self.today_count_label.configure(text=str(self.stats.get_today_count()))
        self.total_count_label.configure(text=str(self.stats.get_total_count()))

    def _center_window(self) -> None:
        """Center the window on screen."""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def run(self) -> None:
        """Run the application."""
        self._update_display()
        self.mainloop()


def main():
    """Main entry point."""
    app = PomodoroApp()
    app.run()


if __name__ == "__main__":
    main()

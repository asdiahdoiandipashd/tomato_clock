"""Sound management for Pomodoro timer."""

import threading
from typing import Optional
import sys


class SoundManager:
    """Manages sound notifications for the Pomodoro timer."""

    def __init__(self):
        """Initialize sound manager."""
        self.sound_enabled = True
        self.is_playing = False

    def play_notification(self) -> None:
        """Play notification sound when timer completes."""
        if not self.sound_enabled:
            return

        if self.is_playing:
            return

        # Play sound in a separate thread to avoid blocking UI
        thread = threading.Thread(target=self._play_sound, daemon=True)
        thread.start()

    def _play_sound(self) -> None:
        """Play the notification sound."""
        try:
            self.is_playing = True

            # Try using winsound on Windows
            if sys.platform == "win32":
                try:
                    import winsound

                    winsound.Beep(1000, 500)
                    return
                except ImportError:
                    pass

            # Try using playsound as fallback
            try:
                from playsound import playsound

                # Create a simple beep sound or use system sound
                # For now, we'll try to use a system notification
                playsound("/System/Library/Sounds/Glass.aiff")
            except Exception:
                # Final fallback: use print to indicate sound would play
                # This is better than crashing
                self._fallback_alert()

        finally:
            self.is_playing = False

    def _fallback_alert(self) -> None:
        """Fallback alert when no sound system is available."""
        try:
            if sys.platform == "darwin":  # macOS
                import os

                os.system("afplay /System/Library/Sounds/Glass.aiff")
            elif sys.platform == "linux":
                import os

                os.system("paplay /usr/share/sounds/freedesktop/stereo/complete.oga")
        except Exception:
            pass

    def toggle_sound(self, enabled: bool) -> None:
        """Toggle sound notifications.

        Args:
            enabled: Whether to enable sound notifications.
        """
        self.sound_enabled = enabled

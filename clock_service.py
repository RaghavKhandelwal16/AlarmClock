"""
clock_service.py - Background thread that polls and fires due alarms.

Also contains Notifier: a cross-platform sound alert using stdlib only.
No external dependencies required.
"""

import os
import platform
import subprocess
import threading
import time
from datetime import datetime

from alarm import Alarm
from alarm_manager import AlarmManager


class Notifier:
    """Cross-platform terminal sound alert using stdlib only.

    Strategy per platform:
      - macOS:   `afplay /System/Library/Sounds/Glass.aiff` (built-in)
      - Windows: `winsound.Beep(frequency, duration)`       (stdlib)
      - Linux:   `paplay` or `aplay` system beep via subprocess
      - Fallback: ASCII bell character `\\a` printed to terminal
    """

    _SYSTEM = platform.system()

    def beep(self, count: int = 3, interval: float = 0.4) -> None:
        """Plays `count` beeps separated by `interval` seconds.

        Args:
            count:    Number of beeps to play.
            interval: Pause in seconds between beeps.
        """
        for i in range(count):
            self._single_beep()
            if i < count - 1:
                time.sleep(interval)

    def _single_beep(self) -> None:
        """Plays one beep using the best available method for the OS."""
        try:
            if self._SYSTEM == "Darwin":
                # macOS: use built-in Glass sound (non-blocking subprocess)
                subprocess.run(
                    ["afplay", "/System/Library/Sounds/Glass.aiff"],
                    timeout=2,
                    check=False,
                )
            elif self._SYSTEM == "Windows":
                import winsound  # stdlib, Windows only
                winsound.Beep(1000, 300)  # 1000 Hz for 300 ms
            else:
                # Linux: try paplay (PulseAudio), fall back to terminal bell
                result = subprocess.run(
                    ["paplay", "/usr/share/sounds/freedesktop/stereo/bell.oga"],
                    timeout=2,
                    check=False,
                )
                if result.returncode != 0:
                    print("\a", end="", flush=True)
        except Exception:
            # Final fallback: ASCII terminal bell — always works
            print("\a", end="", flush=True)


class ClockService:
    """Runs a background daemon thread that checks for due alarms every second.

    When an alarm fires:
      - Notifier plays a repeating beep pattern.
      - A visible alert is printed to the terminal.
      - One-shot alarms are removed; recurring alarms are rescheduled.
    """

    POLL_INTERVAL: float = 1.0  # seconds

    def __init__(self, manager: AlarmManager) -> None:
        self._manager  = manager
        self._notifier = Notifier()
        self._running  = False
        self._thread   = threading.Thread(target=self._run, daemon=True)

    def start(self) -> None:
        """Starts the background polling thread."""
        self._running = True
        self._thread.start()

    def stop(self) -> None:
        """Signals the background thread to stop."""
        self._running = False

    def _run(self) -> None:
        """Main polling loop. Runs on the background thread."""
        while self._running:
            now = datetime.now()
            due_alarms = self._manager.pop_due_alarms(now)

            for alarm in due_alarms:
                self._fire(alarm)

            time.sleep(self.POLL_INTERVAL)

    def _fire(self, alarm: Alarm) -> None:
        """Plays a sound alert and prints a visible notification.

        Args:
            alarm: The alarm that has just fired.
        """
        border    = "=" * 46
        time_str  = alarm.trigger_time.strftime("%I:%M %p")
        recur_tag = "  🔁 Repeats daily" if alarm.recurring else ""

        # Play 3 beeps on a separate thread so it doesn't block the REPL
        threading.Thread(
            target=self._notifier.beep,
            kwargs={"count": 3, "interval": 0.4},
            daemon=True,
        ).start()

        print(f"\n{border}")
        print(f"  🔔  ALARM  [{alarm.short_id}]  —  {time_str}")
        print(f"  {alarm.label}{recur_tag}")
        print(f"{border}")
        print("  (Type 'list' to see remaining alarms)\n> ", end="", flush=True)

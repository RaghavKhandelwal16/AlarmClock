"""
alarm_manager.py - Manages all alarm state with thread safety.
"""

import threading
from datetime import datetime

from alarm import Alarm


class AlarmManager:
    """Owns and manages all in-memory alarms.

    All public methods are thread-safe via an internal lock,
    since the CLI (main thread) and ClockService (background thread)
    both access alarm state concurrently.
    """

    def __init__(self) -> None:
        self._alarms: dict[str, Alarm] = {}
        self._lock = threading.Lock()

    def add_alarm(
        self,
        time_str:  str,
        period:    str,
        label:     str,
        recurring: bool = False,
    ) -> tuple[bool, str]:
        """Creates and stores a new alarm.

        Args:
            time_str:  Time in HH:MM (12-hour) format, e.g. '07:30'.
            period:    Either 'AM' or 'PM' (case-insensitive).
            label:     Human-readable description for the alarm.
            recurring: If True, the alarm reschedules itself daily after firing.

        Returns:
            A tuple of (success: bool, message: str).
        """
        # --- Validate AM/PM period ---
        period = period.upper()
        if period not in ("AM", "PM"):
            return False, f"Invalid period '{period}'. Use AM or PM."

        # --- Validate time format ---
        combined = f"{time_str} {period}"
        try:
            parsed_time = datetime.strptime(combined, "%I:%M %p")
        except ValueError:
            return False, (
                f"Invalid time '{time_str}'. Use HH:MM format "
                f"(e.g. 07:30 AM, 12:00 PM)."
            )

        # --- Build trigger datetime for today ---
        now = datetime.now()
        trigger = now.replace(
            hour=parsed_time.hour,
            minute=parsed_time.minute,
            second=0,
            microsecond=0,
        )

        # --- Reject past times ---
        if trigger <= now:
            display = f"{time_str} {period}"
            return False, f"Time {display} has already passed today. Alarm not set."

        alarm = Alarm(trigger_time=trigger, label=label, recurring=recurring)

        with self._lock:
            self._alarms[alarm.id] = alarm

        display_time  = alarm.trigger_time.strftime("%I:%M %p")
        recur_notice  = "  (repeats daily 🔁)" if recurring else ""
        return True, f"Alarm set for {display_time}  [{alarm.short_id}]{recur_notice}"

    def list_alarms(self) -> list[Alarm]:
        """Returns all pending alarms sorted by trigger time."""
        with self._lock:
            return sorted(self._alarms.values(), key=lambda a: a.trigger_time)

    def delete_alarm(self, short_id: str) -> tuple[bool, str]:
        """Deletes an alarm by its short ID.

        Args:
            short_id: The 6-character prefix of the alarm's UUID.

        Returns:
            A tuple of (success: bool, message: str).
        """
        with self._lock:
            for alarm_id, alarm in list(self._alarms.items()):
                if alarm.short_id == short_id:
                    del self._alarms[alarm_id]
                    return True, f"Alarm [{short_id}] cancelled."

        return False, f"No alarm found with ID '{short_id}'."

    def pop_due_alarms(self, now: datetime) -> list[Alarm]:
        """Removes one-shot due alarms and reschedules recurring ones.

        Called by ClockService on every tick.
        - One-shot alarms are removed from the store.
        - Recurring alarms are rescheduled +24 hours and kept in the store.

        Args:
            now: The current datetime.
        """
        due: list[Alarm] = []

        with self._lock:
            for alarm_id, alarm in list(self._alarms.items()):
                if alarm.is_due(now):
                    due.append(alarm)
                    if alarm.recurring:
                        alarm.reschedule()          # stays in store, fires tomorrow
                    else:
                        del self._alarms[alarm_id]  # one-shot: remove after firing

        return due

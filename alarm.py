"""
alarm.py - Alarm data model
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
import uuid


@dataclass
class Alarm:
    """Represents a single scheduled alarm.

    Attributes:
        trigger_time: The datetime when this alarm should fire.
        label:        A short description for the alarm.
        recurring:    If True, the alarm reschedules itself daily after firing.
        id:           Unique identifier (UUID4), auto-generated.
    """

    trigger_time: datetime
    label: str
    recurring: bool = False
    id: str = field(default_factory=lambda: str(uuid.uuid4()))

    @property
    def short_id(self) -> str:
        """Returns the first 6 characters of the UUID for display."""
        return self.id[:6]

    def is_due(self, now: datetime) -> bool:
        """Returns True if the alarm's trigger time has been reached.

        Args:
            now: The current datetime to compare against.
        """
        return now >= self.trigger_time

    def reschedule(self) -> None:
        """Advances trigger_time by exactly 24 hours.

        Called by AlarmManager after a recurring alarm fires,
        so it stays in the store and fires again tomorrow.
        """
        self.trigger_time += timedelta(hours=24)

    def __str__(self) -> str:
        time_str  = self.trigger_time.strftime("%I:%M %p")
        recur_tag = " 🔁" if self.recurring else ""
        return f"[{self.short_id}]  {time_str}  —  {self.label}{recur_tag}"

"""
main.py - Entry point for the Alarm Clock CLI application.

Wires together all components and starts the application:
  1. AlarmManager   — owns alarm state
  2. ClockService   — background thread that fires alarms
  3. CLIHandler     — blocking REPL for user interaction

Usage:
    python main.py
"""

from alarm_manager import AlarmManager
from clock_service import ClockService
from cli_handler import CLIHandler


def main() -> None:
    """Initialises and starts the alarm clock application."""
    manager = AlarmManager()

    clock = ClockService(manager)
    clock.start()

    cli = CLIHandler(manager)
    cli.run()  # blocks until user quits

    clock.stop()


if __name__ == "__main__":
    main()

"""
cli_handler.py - REPL loop that handles all user-facing commands.
"""

from alarm_manager import AlarmManager


HELP_TEXT = """
Commands:
  add HH:MM AM|PM [--recurring] [label]
                         Set a new alarm
                         Examples:
                           add 07:30 AM Wake up
                           add 09:00 AM --recurring Daily standup
  list                   Show all pending alarms
  delete <id>            Cancel an alarm by its short ID
  help                   Show this help message
  quit                   Exit the alarm clock
"""


class CLIHandler:
    """Provides a blocking REPL loop for the alarm clock CLI.

    Reads user input line by line, parses the command, and delegates
    to AlarmManager. Rendering (print) is handled here, not in the manager.
    """

    def __init__(self, manager: AlarmManager) -> None:
        self._manager = manager

    def run(self) -> None:
        """Starts the blocking REPL. Exits on 'quit' or Ctrl+C."""
        print("🕐 Alarm Clock  |  Type 'help' for commands.\n")

        while True:
            try:
                raw = input("> ").strip()
            except (KeyboardInterrupt, EOFError):
                print("\nGoodbye.")
                break

            if not raw:
                continue

            parts   = raw.split()
            command = parts[0].lower()

            if command == "add":
                self._handle_add(parts[1:])
            elif command == "list":
                self._handle_list()
            elif command == "delete":
                self._handle_delete(parts[1:])
            elif command in ("help", "?"):
                print(HELP_TEXT)
            elif command in ("quit", "exit", "q"):
                print("Goodbye.")
                break
            else:
                print(f"Unknown command '{command}'. Type 'help' for usage.")

    # ------------------------------------------------------------------
    # Command handlers
    # ------------------------------------------------------------------

    def _handle_add(self, args: list[str]) -> None:
        """Parses and executes the 'add' command.

        Usage: add HH:MM AM|PM [--recurring] [label]

        The --recurring flag can appear anywhere after the period.

        Args:
            args: Tokenised arguments after the 'add' keyword.
        """
        if len(args) < 2:
            print(
                "Usage: add HH:MM AM|PM [--recurring] [label]\n"
                "  e.g. add 07:30 AM Wake up\n"
                "       add 09:00 AM --recurring Daily standup"
            )
            return

        time_str = args[0]
        period   = args[1]

        # Parse --recurring flag and remaining label tokens
        remaining = args[2:]
        recurring = "--recurring" in remaining
        label_tokens = [t for t in remaining if t != "--recurring"]
        label = " ".join(label_tokens) if label_tokens else "Alarm"

        success, message = self._manager.add_alarm(
            time_str, period, label, recurring=recurring
        )
        print(message)

    def _handle_list(self) -> None:
        """Displays all pending alarms sorted by trigger time.

        Recurring alarms are indicated with a 🔁 tag in their row.
        """
        alarms = self._manager.list_alarms()

        if not alarms:
            print("No alarms set.")
            return

        print(f"\n  {'ID':6}  {'TIME':8}  LABEL")
        print("  " + "-" * 38)
        for alarm in alarms:
            print(f"  {alarm}")
        print()

    def _handle_delete(self, args: list[str]) -> None:
        """Parses and executes the 'delete' command.

        Usage: delete <short_id>

        Args:
            args: Tokenised arguments after the 'delete' keyword.
        """
        if not args:
            print("Usage: delete <id>  (use 'list' to see alarm IDs)")
            return

        short_id = args[0]
        success, message = self._manager.delete_alarm(short_id)
        print(message)

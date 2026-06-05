<h2>Overview</h2>
Alarm Clock CLI solves the problem of needing a lightweight, terminal-native alarm system that works on any platform without external dependencies. It demonstrates how Python's standard library alone can handle concurrency, cross-platform I/O, and real-time scheduling.
The application runs two concurrent execution paths:<br><br>

A blocking REPL on the main thread that accepts user commands.<br>
A background daemon thread that polls every second and fires alarms when they become due.<br>

Both paths share in-memory alarm state safely through a threading lock managed by AlarmManager.

<h2>Features</h2>

⏰ <b>Set one-shot alarms</b> — fires once at the specified time and is automatically removed.<br>
🔁 <b>Set recurring alarms</b> — reschedules itself +24 hours after firing, continuing daily without user intervention.<br>
📋 <b>List all pending alarms</b> — displays alarms sorted by trigger time with their short IDs, labels, and recurrence tags.<br>
🗑️ <b>Delete alarms by ID</b> — cancel any alarm using its 6-character short ID shown in list.<br>
🔔 <b>Cross-platform audio alerts</b> — plays a system sound on macOS (afplay), Windows (winsound.Beep), and Linux (paplay), with an ASCII terminal bell (\a) as a universal fallback.<br>
🖥️ <b>Visual terminal notification</b> — prints a clearly bordered alert block to the terminal when an alarm fires, including the label, time, and recurrence status.<br>
🔒 <b>Thread-safe state management</b> — all alarm reads and writes are protected by a threading.Lock, preventing race conditions between the REPL and the clock thread.<br>
🆔 <b>Short alarm IDs</b> — each alarm is assigned a UUID4; the first 6 characters serve as a user-friendly display ID.<br>
✅ <b>Input validation</b> — time format (HH:MM), AM/PM period, and past-time detection are all validated before an alarm is accepted.<br>

<h2>Installation</h2>
<h3>Prerequisites</h3>
Python 3.10 or higher<br>
No third-party packages required<br>

<h3>Setup</h3>
1. Clone the repository
git clone https://github.com/RaghavKhandelwal16/alarm-clock-cli.git<br>
cd alarm-clock-cli

2. (Optional) Create a virtual environment - 
python -m venv venv

 Activate on macOS / Linux - source venv/bin/activate

 Activate on Windows - venv\Scripts\activate

3. No dependencies to install — stdlib only<br>
 pip install -r requirements.txt  ← not needed

4. Run the application
python main.py


<h2>Usage</h2>
<b>Add a one-shot alarm:</b> add 07:30 AM Wake up<br>
<b>Add a recurring daily alarm:</b> add 09:00 AM --recurring Daily standup<br>
<b>List all pending alarms:</b> list<br>
<b>Delete an alarm by ID:</b> delete [ID]<br>
<b>View help:</b> help<br>
<b>Quit the application:</b> quit

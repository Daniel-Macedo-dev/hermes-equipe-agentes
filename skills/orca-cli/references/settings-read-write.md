# Orca settings: read from disk, change through the Settings UI

Use when the user asks to check or change an Orca setting (default agent, experimental toggles, keep-awake).

Read (verify without the GUI):
- Orca stores settings in `%APPDATA%\orca\profiles\local-default\profile-state.db`, table `profile_state_documents(domain, payload)`; the `settings` row is JSON (keys such as `defaultTuiAgent`, `experimentalTerminalAttention`).
- Open it read-only (`sqlite3.connect('file:profile-state.db?mode=ro', uri=True)`, Python `-I`) and print only the keys you need; never dump the whole document.
- Use this after any GUI change to prove the value was saved, since a computer_use click returns "effect not verified".

Change:
- No orca CLI command edits settings; do not write the db while Orca runs. Change through Settings > Agents / Experimental etc. with computer_use.
- Settings sidebar items below the fold (Experimental, Plugins) need a scroll or a type into the search box. If the Chromium window drops background scroll/type events, click the item by element index from `capture mode=ax` (the AX tree lists off-screen items with bounds) rather than scrolling; if that still cannot reach it, hand the toggle to the user as one click and say where, instead of taking the foreground without his OK.
- Re-capture after each click before the next one; repeats can toggle a setting twice.

Status check for a project team from outside (leader tab): `hermes kanban --board <p> list`, process list for `opencode.exe`/`agy.exe` start times, and the leader tab's screen tail (`scripts/screen_tail.py`); running cards plus fresh opencode processes prove the fronts are really executing, not just scheduled.

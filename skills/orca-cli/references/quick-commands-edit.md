# Fix or edit an existing Quick Command

When the user asks to fix a Quick Command, the job is that one record: diagnose, edit, read back, report. Do not explore CLI alternatives or other launchers on the way. If the fix stalls, stop and report instead of exploring.

## Paths inside Orca shells

Orca terminals run with `USERPROFILE=<TOOLS_ROOT>\orca\home`. `HOME` and `LOCALAPPDATA` follow it, and `APPDATA` probably does too. The Windows shell is `cmd.exe` (setting `terminalWindowsShell`). A body like `cd /d "%USERPROFILE%\Ferramentas compartilhadas" && launcher` therefore aborts at the `cd`, and the `&&` skips the launcher. Write absolute `<USER_HOME>\...` paths in every Quick Command body and in every native-storage path you read.

The active store is `<USER_HOME>\AppData\Roaming\Orca\profiles\local-default\profile-state.db` (WAL; open it with `file:...?mode=ro`, `uri=True`). Query: `SELECT domain, json_extract(payload,'$.terminalQuickCommands') FROM profile_state_documents`. Each record has `id`, `label`, `scope` (`global` or `repo`+`repoId`), `action`, `command` and `appendEnter`.

## Procedure

1. Read the saved body read-only from the store and resolve each path from inside an Orca shell, as above.
2. Validate the corrected body without starting a session. Write it to a scratch `.cmd` with the agent subcommand swapped for `--version` (add `echo CWD=%CD%`), then run `cmd.exe /d /c <file>`. Do not trigger the Quick Command itself; that would open another coordinator.
3. Edit through Settings with `computer_use`. Use foreground delivery from the first click. Background clicks open Settings, but clicking a Settings sidebar section that way closes the page. Settings reopens on the last section it showed.
   - Find `Edit <exact label>` in the capture's `elements_file`, since the visible list is truncated.
   - In the edit dialog, `set_value` on the `Command` edit works (ValuePattern); `Search settings` has no ValuePattern.
   - Change only Command. The Label field opens with its text selected, so never type while it has focus.
   - Capture once to check body, Append Enter and Scope before saving.
4. Click Save in the foreground, then re-read the record from the store: same `id`, new `command`, unchanged label, scope and `appendEnter`. Return with Back to app.
5. Report the saved body and the `--version` check, and say that the real launch is the user's click. If the current session itself was opened by hand after the broken command, note which profile it is actually running on.

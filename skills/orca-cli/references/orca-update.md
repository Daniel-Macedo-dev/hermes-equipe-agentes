# Orca update: do running sessions close, and applying an authorized update

(moved verbatim from `orca-cli/SKILL.md` on)

## Answer whether an Orca update closes running sessions

Inspect before answering.
1. List Orca's processes with `powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/orca_procs.ps1 | grep -v -E 'hints=(gpu-process|crashpad-handler|utility|renderer)'`. It prints name, PID, parent, start time, folder and role hints, never command lines.
2. Find the terminal host. Terminals run in a daemon-host copy per Orca version under `%LOCALAPPDATA%\Orca\daemon-host-profiles\…\<version>\`, outside the install folder.
   - An update replaces the app, not a running host. A previous version's host can keep serving its terminals.
   - `terminal list --json` shows the terminals of every live host.
3. Read the rendered screen of each agent that matters. A working timer or `esc to interrupt` means busy. Recommend updating while they are idle.
4. Tell the user what to expect:
   - The window closes and reopens; the terminals keep running and reappear.
   - An agent in an Orca terminal, this session included, cannot receive messages while the window is closed.
   - Processes outside Orca's tree are unaffected.
   - A tab can come back late, and Orca resumes recognized Codex agents in their own tabs. Before recovering anything, follow "Reopen every session after an Orca restart or reboot" below.

## Apply an authorized Orca update

When the user has already authorized the update (for example "Orca por último"), run it at the safe point. Do not ask again for the click: the click is execution, not a new authorization. Say that the window will restart briefly, then go ahead.

1. **Safe point:** coordinate with the panes that matter. None may be mid-turn with an approval dialog open, and no M8-style window may be armed.
2. **Snapshot before:**
   - `terminal list --json`, saved to the evidence folder;
   - PIDs of the gateway, the services and the daemon host (`Get-CimInstance Win32_Process`, without command lines);
   - the installed `ProductVersion`.
   The terminals live in `%LOCALAPPDATA%\Orca\daemon-host-profiles\…\<version>\Orca.exe`, separate from the UI, so a UI restart keeps them.
3. **Return path:** if your own session sits under that UI's tree, arm a finite watcher first. Launch it outside the gateway and job tree, through `Invoke-CimMethod Win32_Process Create`. It waits until the old UI PID is gone and the CLI answers again, then sends `send_pointer.sh` to the coordinator's pane, also on timeout.
   - Hard-code the absolute `orca.exe` path in the watcher, because a WMI-started process has no Orca terminal PATH.
   - Test PID liveness with PowerShell `Get-Process -Id <pid> -ErrorAction SilentlyContinue`.
   - Do not use `tasklist //FI`: in a bash started by WMI it errors out, and grep reads that as "process gone" too early.
4. **Click:** do not use the status-bar "Update ready" pill. It is missing from the UIA tree and does not react to synthetic clicks, in the background or the foreground.
   - Open Settings (sidebar gear) and put `update` in Search settings with `computer_use set_value` on the Edit element (it works in the background). General then shows the update buttons.
   - If it shows "Download Update (x.y.z)", the new version was never downloaded: an installer left in `orca-updater\pending` can be the current version. Click Download once, capture again until the button reads "Restart to Update (x.y.z)", then click that once.
   - Do not use "Quit and Stop All Sessions" for the update itself. A UI restart leaves the terminal host on the old version until every terminal closes (observed, 1.4.273 UI on a 1.4.272 host). Move the host only at a safe point the user authorized, with no running card, resume ids recorded and the coordinator's own tab included, because stopping the host ends the coordinator's TUI client too.
5. **Verify after:**
   - `(Get-Item "$env:LOCALAPPDATA\Programs\orca\Orca.exe").VersionInfo.ProductVersion`;
   - a diff of terminals against the snapshot, matched by `ptyId` (from `result.terminals`), not by handle or title. A UI-only restart kept the same PTYs and handles; titles drift with spinners;
   - the `orphaned` field of each terminal. Right after the restart, PTYs whose workspace the new UI has not mounted yet show `orphaned=true` with a `recordedPaneKey`. They clear when the workspace is opened. Report two separate claims: "N PTYs alive and connected, same handles" (proved by the list) and "visual tab association" (proved only for mounted workspaces; list the still-orphaned handles and their workspaces). Do not open other projects' workspaces just to mount them, because that moves the user's view;
   - the daemon-host, gateway and service PIDs still alive;
   - `agentIdentity` of the panes. A stale label (a Hermes pane tagged claude/"Codex ready") was re-detected on its own after the update.

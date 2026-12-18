---
name: orca-cli
description: >-
  Operate Orca-managed worktrees, folder contexts, terminals, repos, automations, artifacts,
  skill sharing, worktree comments, and Orca's embedded browser through the `orca` CLI. Use
  when the user says "$orca-cli", "Orca worktree", "child worktree", "spawn codex/claude in a
  worktree", "read/wait/send Orca terminal", "handoff" / "handover" / "give this to another
  agent", "Orca browser", "orca artifacts", or "share skills". Prefer it over raw git
  worktree, ad hoc PTYs, or Computer Use when Orca state is involved. Use Computer Use only
  when a visible window needs GUI control that a CLI, filesystem, or API cannot do.
---

# Orca CLI

<!-- This SKILL.md is Orca's discovery stub (https://github.com/stablyai/orca, MIT, Copyright (c) 2026 Lovecast Inc.; see LICENSES/orca-MIT.txt and NOTICE.md). The references/ folder next to it is ours. -->

This discovery stub loads the version-matched guide from the Orca executable used for this session.

## Resolve the CLI for this session

Choose the executable once and reuse it for every later command:

- If the `ORCA_CLI_COMMAND` environment variable is set, use its value. Orca exports this
  for managed WSL sessions.
- Otherwise, in a dev checkout whose session exposes `ORCA_DEV_REPO_ROOT`, use `orca-dev`.
- Otherwise, on Linux outside an Orca-managed terminal, use `orca-ide`. Never run bare
  `orca` there — outside Orca's terminals it normally resolves to the
  GNOME Orca screen reader (`/usr/bin/orca`) and starts speech on the user's machine.
- Otherwise, use `orca`.

Below, `ORCA` is a placeholder for the executable you resolved. Substitute it before
running anything; do not create a shell variable or run `ORCA` literally. This works the
same way in POSIX shells, PowerShell, and cmd.exe.

If the selected executable cannot run, report its exact error and stop. Do not fall through
to another executable, which could silently target a different Orca build.

## Protect terminal previews during inventory

Treat `terminal list/show` and `worktree ps` as potentially sensitive output: metadata responses
can include `preview.lastLines`, a plain `preview` string, `lastMeaningfulLine`, and PTY credentials or
OAuth codes. For lifecycle inventory, parse JSON programmatically and print only
allowlisted handles, process/activity state and titles; omit all preview fields
before any tool output or artifact. When a targeted `terminal read --screen` is necessary,
filter account fields and unrelated transcript text before printing; inspecting an idle prompt
does not require exporting the whole status screen. Do not read an OAuth/login pane to check
completion; use the native exit result and opaque auth-file existence instead.

## Match the surface to the acceptance requirement

Distinguish Orca's structured Chat UI from a CLI running in an Orca terminal before declaring an integration blocked. When the user's requirement is a particular response origin and local capabilities, do not invent an additional requirement for the structured panel. Explain a surface-specific limitation briefly; once the user accepts the terminal, evaluate the same backend/tools there rather than carrying the old panel limitation forward as a blocker. A working terminal is not proof that the structured panel works, and changing the surface never authorizes changing the inference route.

When the user asks whether an agent tab (a consultant) should move to Orca's Chat UI, answer per tab, not globally. Keep the terminal surface for every pane that a script or the coordinator drives with `terminal send/read` (a reply extractor script, `send_pointer.sh`, resume rows in `abas.json`), for panes started by a custom launcher or home (bridge consultants, `consultant-launch.cmd`, read-only Codex homes), whose flags the chat launch may not carry, and for Hermes panes, which Orca does not open as chat. Offer Chat only for a consultant the user reads by hand, as a reversible pilot through live switching, verified afterwards for same session, model, effort and read-only permission. `ORCA agent launch --surface chat|terminal` overrides the per-agent setting for one launch.

For a deliberately isolated pilot, check the installed launcher's account/home resolution before relying on inherited `CODEX_HOME`. If the accepted terminal surface supports it, use `terminal create` with an explicit native shell and command-scoped home, then verify the child's effective runtime. Do not change global agent environment/arguments or switch managed accounts just to expose the pilot, because those changes can affect habitual sessions. Keep the native Codex preflight in the `codex` skill as the runtime acceptance gate.

## Preserve continuity when replacing a session


For Antigravity (`agy -p` headless consultant, third-family reviewer, GPT stand-in) use `docs/coordenador.md` (section Antigravity); it is an orchestrated read-only lane, not a human-driven tab, and nobody sends prompts by hand.

## Verify which Orca version is installed and running

A report that Orca was updated through its own updater is a claim to check: the update may never have been downloaded or applied. Do not reinstall; report the divergence and leave the update to the user through Orca's updater.
1. `orca --version` resolves to `%LOCALAPPDATA%\Programs\orca\resources\bin\orca`, the CLI shipped with the installed app, so it reports the installed version.
2. Read the running processes and the file, with a single-quoted PowerShell body when called from bash: `Get-Process -Name Orca | Where-Object { $_.Path } | ForEach-Object { "{0} {1} {2}" -f $_.Id, $_.StartTime, $_.MainModule.FileVersionInfo.ProductVersion }` and `(Get-Item "$env:LOCALAPPDATA\Programs\orca\Orca.exe").VersionInfo.ProductVersion`. The start time shows whether Orca restarted after the claimed update.
3. `%LOCALAPPDATA%\orca-updater\pending\` holds the last installer the updater downloaded (`update-info.json` and `orca-windows-setup.exe`). If that installer's ProductVersion equals the installed one, the newer version was never downloaded.
4. `%LOCALAPPDATA%\Orca\daemon-host-profiles\<id>\<version>\` lists the terminal-host versions present.

## Open a local web app inside Orca from outside it

`orca.exe tab create --url <url> --worktree "path:<worktree>" --json` works from a process outside Orca's terminals, for example a desktop-shortcut launcher. This was tested through wscript, then a hidden PowerShell 5.1, with Orca running. The CLI is `%LOCALAPPDATA%\Programs\orca\resources\bin\orca.exe`. It writes a crashpad warning to stderr, so call it from PowerShell 5.1 with `Start-Process -Wait -PassThru -RedirectStandardError <file>`. With `$ErrorActionPreference='Stop'`, a plain `2>$null` turns that warning into a terminating error. If the exit code is non-zero, fall back to the default browser. Keep the launcher pattern in your own coordinator notes.

## Confirm in the UI what an API write changed

Use when a write through an API or MCP (a card description, a checklist, a doc) must be shown to render, without touching the user's tabs.
1. Open your own page in the project worktree: `tab create --url <url> --worktree "path:<worktree>" --json` and keep the returned `browserPageId`.
2. Read rendered text with `eval --page <id> --expression "document.body.innerText" --json` and test for marker strings from the new content and for strings of the old one. `snapshot` returns only the accessibility frame and misses long bodies.
3. When a deep link 404s, load the list route and open the item by clicking the element whose trimmed text is exactly its key, from an `eval` (`[...document.querySelectorAll('body *')].filter(e=>e.textContent.trim()==='<KEY>-<n>')[0].closest('[role=button],button,li,article,div[draggable]').click()`). tracker: `/<workspace>/<KEY>/issues/<n>` and similar paths 404; `/<workspace>/<KEY>` then the card click opens the detail.
4. Close the page by `--page` and check that the user's page count is back to what it was. An editor's "edited" timestamp is not proof of content.

## Capture product evidence without repeating the job

Use the stable page ID and worktree selector for `screenshot`; decode the complete JSON/base64 payload in a bounded local collector. Verify the actual PNG/JPEG signature before choosing an extension or encoder, because requested format/echoed metadata alone is not byte-format validation.

Bring the already-rendered target panel into the viewport before capture, then inspect the saved frame: a top-of-page screenshot does not prove that an offscreen form or notice is visible. Keep capture scoped to the product page, excluding terminal previews and personal browser chrome.

If the deliverable is a video assembled from sampled real screenshots, label it as sampled/illustrative, not a screencast of the original execution. Preserve frame hashes and sampling timestamps; use the existing encoder, then verify duration, decoded frame count and codec. A configured form proves readiness, not another successful job; do not trigger research again for the recording.

## Load the version-matched guide before running Orca commands

```text
ORCA skills get orca-cli
```

Prefer `--json`. Before filtering a response, inspect its envelope and unwrap a successful `result` object when present; do not default a missing top-level `tabs` or other collection to an empty list, because that can falsely report absence. Filter the actual collection and reconcile its declared count. Use the selected executable's `--help` for commands or flags the guide does
not cover. If a command reports that Orca is not running, start it with `ORCA open --json`
and retry only when the active request authorizes opening or operating it. For a read-only
post-closure check, report that state without reopening the application. If it fails with `runtime_access_denied`, your sandbox blocked the connection:
re-run it with escalated permissions, and do not run `ORCA open` or restart Orca. If
`skills get` is unknown, explain that updating Orca restores the guide; use `--help` for
read-only discovery and do not guess unsupported commands.

## Detailed procedures (moved verbatim to references on)

Load the matching file when the task needs it. The full original is in your team repo's git history.

- [references/tui-input-retry.md](references/tui-input-retry.md): Reading the rendered TUI before retrying input.
- [references/orca-update.md](references/orca-update.md): Orca update: do running sessions close, and applying an authorized update.
- [references/post-task-cleanup.md](references/post-task-cleanup.md): Focal post-task cleanup.
- [references/quick-commands-inspect-create-verify.md](references/quick-commands-inspect-create-verify.md): Quick Commands: inspect, create, verify.
- [references/settings-read-write.md](references/settings-read-write.md): Reading Orca settings from profile-state.db, changing them via Settings UI, and checking a project team is really executing.
- [references/slash-commands-in-open-tab.md](references/slash-commands-in-open-tab.md): Sending `/new` or `/skin` to another leader's open tab.

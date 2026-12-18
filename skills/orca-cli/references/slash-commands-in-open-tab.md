# Slash commands in another leader's open Orca tab

- Send the text and Enter as TWO calls: `orca terminal send --terminal <full handle> --text "/new" --json`, sleep 1, then `--text $'\r'`. It needs the full handle (`term_<uuid>`) from `orca terminal list --json` (`result.terminals[].handle` / `preview`).
- Only when the tab is idle (the preview shows the empty prompt). If the agent is mid-work, the text lands as a message to it.
- `/new` in the tab starts a new session in the SAME tab: find the new id in the profile's `state.db` (`sessions`, source `cli`, newest `started_at`). The old row keeps `ended_at` NULL, so do not use it to prove the switch.
- Then update the `abas.json` manifest (old session to `fechadas`, new id on the row), commit the team repo, and run `religar_inscricoes.py --board <b> --perfil <p> --antiga <old> --nova <new>` in the background (use the full python path).
- Theme: `/skin <name>` in an already-open classic-mode tab repaints it; `hermes -p <profile> config set display.skin <name>` only covers new sessions.

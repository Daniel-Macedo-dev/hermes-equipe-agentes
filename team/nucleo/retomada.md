# Resumption without resending the prompt

| Situation | What happens (native) | Proof (rehearsal, `t_xxxxxxxx`) |
|---|---|---|
| Worker crashes (process dies) | the dispatcher detects it by PID + birth identity, ends the attempt as `crashed` and returns the card to `ready` | see `[private evidence, not published]` |
| New attempt | new `run_id`; the card's context (body, previous attempts with summary/error, comments) is re-injected by the system | same |
| Old owner tries to complete | `kanban_complete`/`block`/`request_review` require the current `run_id` (CAS); the old one is refused | same |
| Old owner tries a heartbeat | the old claim does not renew the new one | same |
| Old owner comments | **allowed** (a comment does not check the run) — only noise, does not change state | same |
| Operator forces the resumption | `hermes kanban reclaim <id>` kills the worker before releasing | — |
| Planned pause | `schedule` → `scheduled` (does not dispatch, does not count a block); `unblock` → `ready`, or `todo` with an open parent (`kanban_db.py`, `schedule_task`/`unblock_task`). A repeated `kanban_block` of the same kind → `triage` | `ferramentas/sonda_triage.py` |
| Stuck without dying | `kanban.dispatch_stale_timeout_seconds` (default 14400 s = 4 h on v0.23.1, config_defaults.py; 0 = off); the panel marks **sem sinal recente (verificar)** (no recent signal, check) when the heartbeat passes 15 min (lack of signal, not proof of a hang) | — |

## What the card needs for resumption to be safe

- **Idempotence per step**: the worker records progress (e.g. `estado.json`) after each effect and skips steps already done. The window between effect and record exists: external effects (push, e-mail, payment) do not go in a worker.
- **Exclusive staging** per card; the new attempt continues on the same staging.
- **Retry limit**: `kanban.failure_limit` (default 2) blocks the card after consecutive crashes; while it is `ready` with 2+ failures, the panel shows **falhas repetidas** (repeated failures), and after it is blocked without a kind, **bloqueado (motivo a verificar)** (blocked, reason to check).

## Pause and resumption

- **On a pause, the leader:** parks every open card with the native planned pause `schedule` (it adds no block count, so a later `needs_input` block never sends the card to `triage`), reason `PAUSE_USER=<date> [decisor: user] pausa de <date>`. Puts `ESTADO: PAUSA` in `PENDENCIAS.md`, which silences the alarm clock (`despertador`); `retorno_oc` ignores a `scheduled` card without `OC_RUN=`. A card already in `scheduled` with `OC_RUN=` keeps its state, and the single coordinator cron `retorno-oc` (every 1 min) re-wakes it on every board whose toml has no `pausado` line: a whole-project pause is the toml's `pausado = "<reason>"` (`ferramentas/pausas.py`), resume = delete the line; no per-leader cron to pause. Syntax: `hermes kanban --board <b> schedule <id> "PAUSE_USER=<date> [decisor: user] pausa de <date>"`; on return `hermes kanban --board <b> unblock <id>`. Never pause with `block`. It writes at the top the **RETOMAR** (RESUME) block: for each card, where it stopped, the last commit or the uncommitted files, the last `.oc/N` and the next step; then, the critical path. It commits the vault and replies `PAUSA_OK <project> <sha>`.
- **Leader's own pause of one card:** `schedule` the card and post a comment that opens with `LEADER PAUSE` and says what releases it (or put `LEADER_PAUSE=<what releases it>` in the schedule reason). The parked-card watcher (`estacionado.py`) stays silent for 12 h, then alarms again, and any newer comment ends the pause. Release it with `unblock`.
- **Before shutting the PC down:** the board must have 0 `running` cards (schedule the running ones at a safe point). The gateway starts with the PC and its dispatcher re-runs any card left `running`, and their completion notices wake the pause session of the leader headless (no TUI, invisible to the user).
- **First minutes of a resumption:** start Docker Desktop (it does not start at login; `docker desktop start` asks for approval, use `Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe"`); after an unclean stop, search each profile's `logs/` for `paused: unknown_execution` since the boot: a session you are keeping stays stopped until `hermes -p <profile> sessions discard <id> --yes` (it drops the interrupted turn, so send that last request again; then see its queue move); check `running` on every board and each leader's pause session in state.db (new messages = it is working headless: reattach with `abrir_perfil.cmd lider-<p> <board> chat --resume <id>`, `/queue clear`, Ctrl+C). The coordinator never waits on `clarify` or an approval at boot: Anything typed goes to the composer queue behind the open prompt.
- **On resumption, always a new session**, for the coordinator and for the leader, with no `--resume` or `-c`. The leader starts only from the RETOMAR block, the board and Git. The coordinator re-links the subscriptions (section below) and unblocks only the cards of that pause.

## New leader session: re-link the board's subscriptions

When a leader's session is replaced, every subscription of an open card must point to the new session, or the wakes go to the dead session (on, 7 scheduled Project C cards were still only on the old session). For each open card: `hermes kanban --board <b> notify-subscribe <id> --platform local --chat-id <new session> --user-id <same as the old subscription> --chat-type dm --notifier-profile lider-<p> --delivery-mode notify+wake` and `hermes kanban --board <b> notify-unsubscribe <id> --platform local --chat-id <old session>`. Check with `hermes kanban --board <b> notify-list`.

Shortcut: `py -3.12 -I -X utf8 ferramentas/religar_inscricoes.py --board <b> --perfil lider-<p> --antiga <old session> [--nova <new session>] [--seco]` runs the two commands above for every open card and exits with 1 if any subscription is left on the old one.

**After a PC boot:** the gateway resumes the previous leader session headless and replays its queued notices and composer input (after the boot `local-xxxxxxxx` was woken 45 times and applied a stale PAUSE). Open the new leader session and run `religar_inscricoes.py` before the GO; never reattach the old TUI. Exit 1 = stop and tell the coordinator, release nothing. Evidence: `[private evidence, not published]`, section 3a.

# Holding the board, pauses and triage

## Pausing or holding cards (restart, infra window, a request from the user, subscription limit)

The dispatcher dispatches `ready` cards and requested reviews by itself as soon as a slot opens; agreeing "do not dispatch" is not enough.
- Pause with `hermes kanban --board <b> schedule <id> --ids <others> "pausa: <reason>"` (or `kanban_schedule(board=…, task_id=…, reason=…)`) on every `todo`/`ready` that has not started: the card becomes `scheduled` and is neither promoted nor dispatched.
- A card parked for a known time or event (quota reset, a window end, a follow-up check) gets `--until <ISO8601>` on the same `schedule` call: the dispatcher promotes it by itself when the time passes, with no leader wake. A pause the user asked for has no `--until`.
- Never pause with `kanban_block`: in Hermes the 2nd block of the same kind sends the card to `triage` (`kanban_db.py`, `BLOCK_RECURRENCE_LIMIT = 2`), and the counter survives `unblock`. `kanban_block(needs_input)` is only for a real question.
- `schedule` refuses `review`: a review in progress finishes, or falls at a restart as `crashed` and the board redoes it.
- Resume with `hermes kanban --board <b> unblock --reason '<resume note>' <id> [<id> ...]`: back to `ready`, or `todo` while a parent is open. The `--reason` is posted as a comment on every card, so one call carries the shared resume instructions (merge the current main first, worker limits) to all of them. Pass it for a single card too, and say in it that the pause is over: the comments left at the pause ("the pause is in force", "not started") are the last thing the new run reads, and a worker that obeys them parks again. Before unblocking, write the pending send-back comments (expected, observed, class, fix, test first, already tried, n/2) so the first run after the resume reads them.
- Raise the critical-path cards' priority (`hermes kanban --board <b> edit <id> --priority <n>`) BEFORE the mass unblock: the dispatcher fills the cap by priority on its next tick.
- **A review card reclaimed or parked mid-review comes back `ready` on `revisor-<p>` with no implementer recorded** (a reviewer running it as a worker is the pitfall in `wake-cases.md`). Put it back in the review lane: `hermes kanban --board <b> reassign <id> executor-<p>`, then `request-review <id> --reviewer revisor-<p> --summary "<the implementer's last HANDOFF summary>" --metadata '<that run's metadata JSON>'` (read both from `show <id> --json` runs[]). A summary that only says "resume the review" is rejected by the goal judge (no acceptance evidence) and leaves the card `ready` on the executor.
- Stopping by order: write `ESTADO: PAUSA <reason>` as line 1 of `PENDENCIAS.md` in the same turn (`ESTADO: ATIVO` with open items makes `despertador_lider` ring).

**Pause notice to running workers:** "Do not request review because of the pause. Commit WIP, write the HANDOFF and stop. Request review only if build + the test suite are green on this HEAD." Never invite them to rush a review request.

## Infra window (Hermes update, cleanup)

Create no cards. Let what is running finish; integrate and push only what is approved. Write the vault state note (what is ready, what was left half-done with ids, the exact next step) and end with the line `PAUSA_OK <project>`, the signal the coordinator waits for. A review still running does not prevent `PAUSA_OK`: record it as "em revisão na pausa".

## Pause for a subscription limit

Let the run in progress finish by itself (killing it throws the work away). Approved verdict: do not integrate when the integration runs a long suite; note "integrar na retomada" on the card. Returned: do not open the next round. Record the stopping point on the card and in the vault (what was approved, what is missing, the next step), answer the coordinator in one line, and move on to the next independent card or front that needs no quota (specs, reads, local tests). Tell the coordinator when there is no live implementer and which card can safely fall (its body redoes it). The coordinator does not touch the leader's cards.

## A card that already fell into `triage`

The CLI has no direct way back without an LLM (`hermes kanban specify` rewrites the body through the auxiliary model and breaks the frozen body).
- Replaced or out of scope: `hermes kanban --board <b> archive <id>`.
- Still valid: relink its children to the successor (`hermes kanban --board <b> link`/`unlink`; check in `kanban_list` that no `todo` waits for a parent that will not close), archive it, and create the successor with the same body and the BASE on `wt/<old id>`.
- The dashboard PATCH (port 9119) bypasses Hermes's lock and is not a routine path. Probe: `ferramentas/sonda_triage.py`, rc 0.

## Protected agent-instruction file refused (AGENTS.md, CLAUDE.md in the project repo)
The public defaults keep `security.protected_instruction_files: true` (papeis/padrao.toml), so the native gate refuses a write to AGENTS.md/CLAUDE.md/SOUL.md. Do not retry and do not wait: put the exact text or a unified diff in a card comment and send `avisar_coordenador.py`; the coordinator (or a person) applies it. Teams that turn the protection off (opt-in, see docs/modo-autonomo.md) edit AGENTS.md/CLAUDE.md like code and list them in `[revisao].r2_caminhos` so they merge only under the R2 rule, on the exact SHA. SOUL.md, profile homes and Hermes config stay out of bounds for leaders either way.

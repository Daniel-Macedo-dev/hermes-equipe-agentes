# Wake cases: detail

## gave_up (the dispatcher gave up after N `worker_lost`)

The card stays `blocked`, with no verdict, and does not come back by itself. Diagnose read-only and leave the facts in a comment for the infra:
- the card's `task_events` (`worker_lost` with the reason, `reclaimed`, `gave_up` with `failures`/`effective_limit`);
- the reviewer's `state.db` (`mode=ro`): did the run sessions record any model message or tool call? None = it fell before the first step;
- the reviewer's `logs/agent.log`, each run's window (`ws accepted` -> `ws closed … code=1005` -> `Managed worker lost`).
- `credential pool: no available entries` appears on every `codex_app_server` profile start: it does not prove an exhausted quota (check `/status` of a Codex client of the same account).
- `codex app-server method thread/start timed out`: host load (heavy I/O, 4-5 cards in parallel), not quota or a card defect; the local patch `codex-thread-start-timeout` raises the deadline to 60 s. With the patch applied, notify the infra with the time and the cards and requeue once through the review lane; if it falls again, leave it blocked.
- Do not unblock to "try again" before the cause is clear: each repetition spends the reviewer's quota. Unblocking and redispatching is the coordinator's decision.

## Blocked by the reviewer for an environment reason, no defect

Its sandbox does not reach Docker, Git Bash/MSYS or a local service. Do not ask to widen the sandbox or wait for the infra. Run the card's deterministic commands on the exact SHA in the card's worktree, with `git status --porcelain` empty before and after and the logs in `.oc/lider_verif/`. Comment SHA, commands, exits and logs path; tell the reviewer to give the verdict on its static reading plus these logs without retrying the denied access; `unblock` (back to `review`). If the suite imports the project package through the cwd, run pytest without `-I` from the worktree (with `-I` collection fails with `ModuleNotFoundError`). Rule: `nucleo/revisao_integracao.md` item 6.

## Containers left by a review

A reviewer that may not remove containers names them in its comment, and they can hold the port the next run needs. Before removing: exact name, creation time and compose working directory belong to that finished review, and the project's rules let you touch them. Remove by exact name with the volume (a reused compose project would otherwise start with old data), never by filter. Then say on the card that the port is free.

## Blocked for work that needs the user's hands

Before passing the user the steps, check them: the file exists at the path, the service answers with the expected value, the program is installed, and no running card uses the same port or compose project. Record in `PENDENCIAS.md` what must stay up until the user answers. Write the message by `reply-to-owner.md`, keep the other fronts moving, then quote the answer on the card and `unblock`.

## Resumption, repeated wake or lost turn near integration

`kanban_show` of the card -> look for the `INTEGRANDO`/receipt comment with `t_id` and sha -> check whether the SHA is in the target (`git merge-base --is-ancestor <sha> <target>`; PR flow: `gh pr view <n> --json state,mergeCommit`).
- Merged, no receipt: only write the receipt comment.
- Neither: integrate (local flow) or handle the exception (PR flow), and write it.
- Both: do nothing.
At each session start, handle `done` or `review` cards without a receipt for more than 30 min by this rule.

## Other notices

- A coordinator message with "DONE WHEN" is a board state: if it says only "question asked" and you already have the answer in the turn, move to end point (a).
- Recurrence probe for section 0: `<TEAM_REPO>/ferramentas/sonda_promessa.py` (rc 0 = no promise without action on the board followed by a chase from the user).
- The workers' command guard may block `python -c`; the worker then runs the same code as a `.py` and records the deviation in the HANDOFF. Accept it if the code is literal; you or the reviewer run the literal.

## Review-lane traps

- **Never create a `ready` card signed by `revisor-<p>`** (e.g. `[leitura]`, explain-back): it runs in the implementation lane, where the Codex app-server dies at `initialize` on Windows. Work from another family goes by route R-B (`routes-and-quota.md`) or through the review lane.
- **A review card is born on the implementer.** A card created with `assignee=revisor-<p>` and sent to review without an implementer run records `implementer=null`, and `request_changes` refuses ("no valid implementer provenance"). Repair without touching the database: `hermes kanban --board <b> assign <id> <executor of the toml>`; if `blocked`, `unblock <id>`; then `hermes kanban --board <b> reopen-review <id> --reason "<findings>"` (to `ready`, assignee kept). `unblock` alone does not dispatch.
- **Read-only report from a reviewer in a sandbox:** it writes only in the root of its own review workspace (`<board>/workspaces/<id>-review-<run>`); an output path outside it makes it block with no report. Ask for the file "in the writable root of your review workspace" and copy it yourself (with sha256) after the verdict. A card already blocked by this: comment the right path and `unblock`.
- **Codex reviewer per-turn deadline:** Hermes cuts the Codex turn at `turn_timeout` (local patch `codex-turn-timeout` raises it to 1800 s) and takes the last progress message as final; the dispatcher records `protocol_violation` and retries. Look for `turn reached deadline` in the reviewer's `logs/agent.log`; with the patch applied, notify the infra with time and card. Do not duplicate the worker. A review that does not fit one turn is split into cards or runs, reusing evidence (`docs/coordenador.md`, sections on review routing and new profiles).

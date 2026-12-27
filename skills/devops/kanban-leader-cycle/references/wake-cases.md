# Wake cases: detail

## gave_up (the dispatcher gave up after N `worker_lost`)

The card stays `blocked`, with no verdict, and does not come back by itself. Diagnose read-only and leave the facts in a comment for the infra:
- the card's `task_events` (`worker_lost` with the reason, `reclaimed`, `gave_up` with `failures`/`effective_limit`);
- the reviewer's `state.db` (`mode=ro`): did the run sessions record any model message or tool call? None = it fell before the first step;
- the reviewer's `logs/agent.log`, each run's window (`ws accepted` -> `ws closed … code=1005` -> `Managed worker lost`).
- `credential pool: no available entries` appears on every `codex_app_server` profile start: it does not prove an exhausted quota (check `/status` of a Codex client of the same account).
- `codex app-server method thread/start timed out`: host load (heavy I/O, 4-5 cards in parallel), not quota or a card defect; the local patch `codex-thread-start-timeout` raises the deadline to 60 s. With the patch applied, notify the infra with the time and the cards and requeue once through the review lane; if it falls again, leave it blocked.
- Do not unblock to "try again" before the cause is clear: each repetition spends the reviewer's quota. Unblocking and redispatching is the coordinator's decision.

## Comment after the claim

A returned card is claimed again within seconds. The worker reads the comments when it starts, and a later one is delivered to it between two tool calls; while an OpenCode round or a suite runs, it waits. So a comment written after the claim can miss the round in progress. When its `created_at` is later than `started_at` of the newest run, look at the newest `.oc/<n>/prompt.md` or `.oc/prompt<n>.md` in the worktree once the round is launched:
- your points are in it: nothing to do;
- no round launched and `git status --porcelain` is empty: `reclaim <id> --reason "<why>"`; the next run reads all comments;
- a round runs without them: let it finish. The worker can read the comments between two rounds, so look once at the prompt of the next round, if there is one, before you treat the points as lost. When the HANDOFF arrives, check its `ack` and the diff, then settle each missed point on the card before the review ends: withdraw it, or ask the reviewer to probe it and say which result is a `must`.

## Run ended by time (`timed_out`, or `blocked` for lack of runtime)

The runtime is set when the card is created and `edit` cannot change it, so the next run gets the same limit. A `timed_out` card is claimed again by itself; a `blocked` one needs `unblock`.
1. Read the last comment, `git status --porcelain` and `git log` of the worktree, `.oc/<n>/oc_run.log` and `.oc/pre_revisao.log`.
2. Look for a `pre_revisao.py` or `pytest` of the old run: it survives the end of the worker, and a second suite on the same test database would drop the tables under it. Let it finish. Its result is valid while HEAD is the SHA in `.oc/pre_revisao.json`; tell the new run on the card not to repeat it.
3. Comment the order of work for the new run: commit what is on disk first if its tests passed, one short OpenCode round only for what is missing, the final check once, HANDOFF. On a card that already blocked, say that a second block goes to `triage`: anything not verified goes in the HANDOFF instead.
4. Find what used the time. If it is the length of the full suite, the waiting cards will hit the same limit: correct their bodies while they are `todo` (`card-creation.md`, "Code cards").

## Blocked by the reviewer for an environment reason, no defect

Its sandbox does not reach Docker, Git Bash/MSYS or a local service. Do not ask to widen the sandbox or wait for the infra. Run the card's deterministic commands on the exact SHA in the card's worktree, with `git status --porcelain` empty before and after and the logs in `.oc/lider_verif/`. Comment SHA, commands, exits and logs path; tell the reviewer to give the verdict on its static reading plus these logs without retrying the denied access; `unblock` (back to `review`). If the suite imports the project package through the cwd, run pytest without `-I` from the worktree (with `-I` collection fails with `ModuleNotFoundError`). Rule: `nucleo/revisao_integracao.md` item 6.

## Containers left by a review

What a reviewer may remove itself is in `nucleo/revisao_integracao.md` item 3: one plain command per call, on a Compose project named `<project>-<card id>`, so ask for that name on the card. When its guard still refuses, it names the project in the verdict and looks for no other way. You then use only the forms in your own `command_allowlist` (project toml); a volume, network or image that they do not cover goes to the coordinator in one line. Leftover containers can hold memory and the port the next run needs. Before removing: exact name, creation time and compose working directory belong to that finished review, and the project's rules let you touch them. Remove by exact name with the volume (a reused compose project would otherwise start with old data), never by filter. Then say on the card that the port is free.

## Blocked for work that needs a person's hands (the user, or the coordinator at a desktop program)

Before anyone drives a desktop program with the mouse, look for the vendor's own command-line tools or MCP server for it (we have not yet tested one for this).

Before passing on the steps, read them whole and check them: the file exists at the path, the service answers with the expected value, every program that a step opens is installed, and no running card uses the same port or compose project. Correct the steps file yourself instead of sending it with a gap, because a visit that stops half way costs a second one and the card has only one block:
- a manual edit of a file (one cell of a workbook, one line of a setting) becomes a copy of a variant that you made beforehand by script, from the committed file, with a check that exactly one place changed; this also removes the need for a program that is not installed;
- put every step that can change the project (a comparison of two forms, a setting to try) before the steps that freeze it (pictures, exported or packaged file), and write what to do for each outcome, for example which files to copy when the second form wins. A file saved before the choice holds the rejected form and costs another visit. Ask the person to tell you about a defect before the final file is saved;
- read the worker's open points and settle them before the visit, with one query on the data where a number decides, because a change of the project after the visit makes the pictures and the packaged file old;
- say on the card which steps you changed and which variant belongs to which result, so that the next worker compares with the right one.

The coordinator can also get the notice of the block and start at once with the steps as they are. If you must change them, send one line first ("steps of <card> are being corrected, wait"), then correct, then send the path. After the answer, check which version of the steps was followed before you rely on the change.

**A second visit on the same card** (the pictures showed something to correct): decide all corrections at once, let the next run make them and write the new steps file, and tell the worker how to stop, because the ordinary ways are closed: a second `kanban_block` can send the card to `triage`, and `kanban_schedule` is refused on a goal-mode card. It writes one comment ("[decisor: <who>] <steps file>, HEAD <sha>") and ends the run without asking for review; the goal judge then leaves the card `blocked`, which wakes you. Say on the card that after this visit nothing in the project changes, and that a small defect seen then is only named.

**An acceptance item that you waive or move:** the goal judge compares the handoff with the body and does not see your comments, so it refuses the review request. Tell the worker to quote your decision, with its date, in the `summary` of `kanban_request_review`.

Record in `PENDENCIAS.md` what must stay up until the answer. For the user, write the message by `reply-to-owner.md`; for the coordinator, one `avisar_coordenador.py` message with the path of the steps, what to do if a step fails and how the card is released. Keep the other fronts moving, then quote the answer on the card and `unblock`.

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

---
name: kanban-leader-cycle
description: Use when a leader wakes on a card, verdict or SHA.
version: 2.0.0
author: equipe (consolidated from lider-projeto-a lider-ciclo-kanban 0.1.0 and lider-projeto-b kanban-leader-cycle 0.1.0)
license: MIT
metadata:
  hermes:
    tags: [kanban, lider, integracao, revisao]
    related_skills: [sdlc-review, portao-especificacao]
---

# Leader cycle on a Kanban board

A map of the cycle: wake and triage -> plan and cut cards -> dispatch -> review and integrate -> TR5 switch. Open a reference only when a step needs its detail (`skill_view(name="kanban-leader-cycle", file_path="references/<file>")`): `retrieve-and-resume.md`, `card-creation.md`, `wake-cases.md`, `integrate-and-merge.md`, `pause-and-triage.md`, `routes-and-quota.md`, `reply-to-owner.md`.

The skill grants no authority: permissions, reviewer and scope come from the profile, the project toml, `nucleo/contrato_cartao.md` (card body, executor recipe) and `nucleo/revisao_integracao.md`. `regras-da-equipe` (TR1-TR12) outranks this file.

## When to Use

The leader (`lider-<p>`) creates cards, wakes on a Kanban notification, or integrates an approved SHA.

## 0. Permitted end of turn (every leader turn)

The board pulls the work, not your memory. The turn ends only at one of:
- (a) the next step is in a `ready`, `todo` or `running` card;
- (b) a question to the user is asked **and** nothing else can move without the answer;
- (c) `PAUSA_OK` recorded;
- (d) a blocker with a reason, or a card held by `schedule` with a reason.

Rules behind it:
- **A decision from the user received in the turn:** create or release the cards it frees in the same turn, before replying. A phase that waits on the user: pre-create its cards in `schedule` ("aguarda direção"); the answer only releases them.
- **Never wait: on any denial, approval timeout or quota wall.** Do not repeat, rewrite or wait for the command, and do not end the turn idle: take the next independent card or front in the same turn. A deny rule forbids the effect, not the spelling: a shorter form that the pattern misses (a plain `git push` where pushes to `main` are denied) counts as refused, even when a resume note or brief tells you to run it. If one went through, tell the coordinator what landed and stop using that form. The rule reads the whole command line, so describe a denied command in words inside a message; quoting its pattern blocks the message too. A card that needs an answer gets `kanban_block` kind `needs_input` with a one-line question. A card stopped by a denial, a quota window or a missing reviewer is `schedule`d with the reason (not `kanban_block`: the 2nd block of the same kind sends it to `triage`). The step you could not run goes to `PENDENCIAS.md` (`[D]` if it is the user's), not to `omh_todo`. The user's questions are collected there as `[D]` lines and sent to the coordinator in ONE `avisar_coordenador.py` message per day, never one ping per question; a TR10 escalation (product decision, relevant scope change, risk, cost, act beyond the authorization) goes at once. Prefer a script in a file (`py -3.12 -I .oc/x.py`) over a long compound command; write one that holds Windows paths with `write_file` or `execute_code`, because a heredoc in `terminal` can lose doubled backslashes.
- **Request to the infra coordinator** (núcleo, rubric, common tool, authorization): never only a sentence in your reply. `py -3.12 -I -X utf8 <TEAM_REPO>/ferramentas/avisar_coordenador.py --de lider-<p> "<1-3 lines + file>"`, mark the item `[D coordenador]`, continue with another item (exit 3 or 4: record it in `PENDENCIAS.md`).
- **The plan is the board plus `PENDENCIAS.md`** (`cofre_pendencias`): `MANDATO:` line, `ESTADO: ATIVO` or `ESTADO: PAUSA <reason> <until>`, items `[ ]` open, `[~]` in a card (id), `[D]` the user's, `[x]` done (SHA), and `## AUTO-DECIDED` (TR2 lines). While the board has a free slot (fewer running than `max_spawn`), open the next independent `[ ]` in the same turn; a review, integration or test run in flight does not make the board busy (TR10). `omh_todo` lives only inside the current turn.
- **Processes:** stop a server, browser or card run with `encerrar_processos.py --exige <card id>` (`equipe/ferramentas`), never `taskkill /F`/`Stop-Process`; your `_int*` worktree's servers are yours to stop.
- On any notice, read the board and `PENDENCIAS.md` before replying "nothing new to do".

## Objective GO (TR10)

The user, through the coordinator, authorizes a whole objective with limits; then no card needs a GO.
- **Ledger = `PENDENCIAS.md`:** `MANDATO: <objective> | LIMITS: <scope, end state, budget, dates, environments> | GO <date> via coordinator`; one item per front, `[ ] F1 <front>: <done when>` -> `[~] F1 (t_…)` -> `[x] F1 <sha>`, naming the specialty it needs (creative director, research, reviewer, judges).
- **Fronts are card graphs and `parents`** (section 1), no umbrella card. A blocked, `[D]` or failing front parks only itself (`schedule` its cards with the reason); the others continue in the same turn.
- **Inside the GO, without asking:** review, fix, integrate (section 5), push branches. The user's (TR2): publishing (a merge that deploys, store), money, accounts, credentials, real money or production data, anything beyond LIMITS: mark `[D]`, escalate, keep the rest moving.
- **Report to the coordinator only at four points** (`avisar_coordenador.py --de lider-<p> "<one line + file>"`): (1) a TR10 escalation (product decision, relevant scope change, risk, cost, act beyond the authorization) with your recommendation; (2) objective done, with the evidence path; (3) a session switch; (4) an infra need. No per-card or progress pings.
- **Critical path:** the chain of the milestone the user names gets priority on the board, in review and in integration; side cards run behind it.
- **Overlap the last steps of a release; do not queue them.** A chain of small serial steps reads as slow to the user. As soon as a card is in its final checks, start the next one from its branch (`references/card-creation.md`, "Card stacked on a branch in review"), and run what needs no code (video, release files) beside both. Near the end only a `must` returns a card; `should` and `nice` go on one list for the next small version.

## Wake and triage: classify by the board, not by the notification text

- **TR1, skills first:** on every wake that creates, changes or judges work, `skill_view` the matching `mapa-lider` skills (`skills_list` only when no line fits) in your own session, even under a "keep context low" brief (that covers suites, logs and code, never skills). Open a skill before you pin it.
- **Keep each turn short:** push long scans, research and multi-step loops into `delegate_task` children; never stay in one turn for 20+ minutes, because Kanban notices and coordinator orders arrive only between turns. The coordinator may steer a busy leader by typing into its turn (native Hermes steering). Still check a child's result with one command before you use it, even where the Hermes tool text says never to re-test it.
- `kanban_list(board=...)`, then `kanban_show(task_id)`; the notification is truncated and may be late. A repeated wake does not redo work. An order or `[resposta]` completed before the newest `RETOMAR-OK`/`PAUSA` line or before this session started is history: mention it, act on nothing.
- **Session start and checkpoints:** `hermes kanban --board <b> diagnostics --severity error` and `hermes -p <profile> usage` (low window = slow the fronts, tell the coordinator, never paid usage); PR-flow repos: `gh pr list --state open`, and a failed required check is a fix card (TR9).
- **New session, model or harness:** read beyond RETOMAR (`references/retrieve-and-resume.md`).

## 1. Create the graph (one turn, then end)

0. **Spec gate** with `portao-especificacao`: a gated delivery enters only with the spec `APROVADA` (body cites `SPEC <link> v<n>` and its RF; Acceptance ids from the coverage matrix); a waived gate is one line `Portão dispensado: 0 sinais`.
1. **Retrieve before you decide:** before a visual or product card, a gate or an approval, read the project's current-decisions note (plus its research index for look or motion) and name it (`Read: <file>, <date>`); record each new decision of the user there in the same turn (`references/retrieve-and-resume.md`).
2. `kanban_list(board, include_archived=true)`: reconcile with an existing card instead of creating; canaries stay out. PR-flow repo: first fast-forward the checkout (`git fetch origin`, `git merge --ff-only origin/<default>`: reviewer merges land only on GitHub). Collect the BASE read-only (`git rev-parse HEAD`, empty `git status --porcelain`, `sha256sum TAREFA.md`, toml sha12).
3. **Parallel by default:** split each front into `[impl]` cards with disjoint write scope and create at once every card that can move, up to Kanban's caps (no serial default, no filler cards). `parents` only when the child needs code or a decision the parent creates, or the parent rewrites the very lines the child changes. Cards that only share a file, a folder or `package.json` start now: name the file under "known conflicts"; if main then conflicts, the one that merges second runs `git merge origin/main` (regenerates a lock file) and goes back to review. A dependent child is created **now** with `--parent` on the running parent. Cast roles with `classe = cartao` are cards of the same batch (contract first, siblings, leaf verifiers: `references/card-creation.md`, "Specialty lanes"); never their work in your turn.
4. **Create complete, never born blocked.** Write the full body (contract format, English) to a file and create in one call: `kanban_create` with the full `body` (signs `created_by`; plugin `base-do-cartao` branches at the `## BASE` sha) or `hermes kanban --board <b> create "<title>" --body-file <file> --assignee <p> [--parent <id>] [--skill <s>]` (CLI: `git branch` first, then `--branch`, and check `notify-list`; a batch of waiting children: `references/card-creation.md`). Never park a card `blocked` for a body, decision or SHA you can produce now; a card waiting on an external event carries the exact trigger in its reason (`references/card-creation.md`).
5. **Executor cards run in goal mode:** `--goal --goal-max-turns 8 --max-runtime 45m`; the done-when names the test command and asks the worker to end its reply with that command's output and the commit SHA (the judge sees only the reply and the first 2000 characters of title plus body: what the PR's CI judges is said there). A goal card never parks itself on OpenCode; `auxiliary.goal_judge` is Claude Sonnet (`papeis/padrao.toml`), not GPT.
6. Every card: `workspace_kind=worktree`, `workspace_path=<checkout>`, no model/provider, 1-3 pins the assignee can load, `idempotency_key=<tarefa>:<papel>:g<g>`. Graph = E1 `[impl]` + E2 `[doc]`, then J `[juncao]` with `parents=[E1,E2]` and `reviewer="revisor-<p>"`; a small linear task = one card that requests review itself. Never write product code in your own turn, never `kanban_complete` your own card.
7. **Process (TR9):** card = goal + scope + done-when; OpenCode writes while looking at the render; changed tests, then build + full suite once on the final commit (in CI, where the toml makes CI the full gate); one reviewer pass plus one render at the project's screen sizes; approve -> integrate -> CI green -> done; a break is a fix card; page scores by the two blind judges (TR4). Screen cards: by page, direction approved first (`references/card-creation.md`). Non-code work: size checks by risk (`references/card-creation.md`, "Verification by risk").
8. `kanban_list` to check, then end the turn. Do not wait or loop.

## 2. Dispatch and each card event

The dispatcher runs `ready` cards and reviews by itself: react to the notifier, never poll. Long checks: `terminal(background=true, notify=true)`, never `sleep`/`process_manage wait`.
- **E1/E2 completed:** read-only, `wt/<id>` == `metadata.commit_sha` and the diff inside the role's scope; J is promoted by itself.
- **review_requested:** read the HANDOFF in the last comment and in the `summary` of the newest finished run (`runs[]` of `show --json`): workers use either place, and the questions for you may be only in the summary. Answer any leader-owned item it names, on the card, now, numbered as there. A line like "seen, not investigated" about a number is yours too: settle it with one read-only query on the data and write the result, so that the reviewer does not chase it. When you look at the captures of a screen, zoom with `vision_analyze` `region` (a whole page is scaled down until its text cannot be read) and compare the figures with the other surfaces that show the same data. For a generated file (workbook, PDF source, report), confirm a visual defect in the file itself (cell alignment, format, font, read by a short script) before you report it, because the program that made the picture can draw a correct file wrong; say which of the two you checked. What you find goes to the reviewer as `should` or `must`, and the review does not wait for it. An answer that a later card must match (how a report counts, a name, a gap left open) also goes into that card's body and its body file while it is `todo`: a comment on this card does not reach the later worker. When a deliverable moves to that later card, also take it out of the files that its `## BASE` first step requires, because the card would block on a file that only it can make. PR-flow repo: nothing to push or open, the reviewer's run does it as its first step (R2: it also starts the cross-family review at once). Do not integrate or approve.
- **crashed:** a new run exists and `wt/<id>` did not change; record a failure only if the retry fails.
- **timed_out, or blocked for lack of runtime:** the work is usually done; keep it and finish it, do not restart it (`references/wake-cases.md`, "Run ended by time").
- **gave_up:** stays `blocked`; diagnose read-only, comment the facts for the infra, never unblock to "try again" (`references/wake-cases.md`).
- **changes_requested:** comment expected, observed, scope, requested fix, **already tried (do not repeat)**, n/2; the fix covers the **class** (variation test first, contract step 9); same implementer, no new card, no amendments of yours. When the verdict asks you to confirm accepted limits, check the reasons in the report and answer on the card at once, because the next round is claimed within seconds or minutes and the second family opens again whatever nobody closed; a limit that a later card must handle goes into that card's body too. Same finding rejected twice: escalate the decision.
- **Blocked by the reviewer for an environment reason, no defect:** run the deterministic commands on the exact SHA yourself, comment SHA, exits and logs, `unblock` (`references/wake-cases.md`).
- **Approved:** local flow: sections 3-5 in the same turn (TR9). PR flow (`fluxo_integracao = "pr"`): the reviewer already armed auto-merge, so you only handle exceptions (section 5, item 3).
- **Resumption near integration:** find the `INTEGRANDO` comment and check whether the SHA is already in the target before acting (`references/wake-cases.md`).
- **Vault:** after integrating, deciding, stopping or blocking on the user, update the state and log notes (`nucleo/estados.md`, "Record in the owning vault and Kanban", its 4 moments) unasked; the `PENDENCIAS.md` line does not replace them. Commit the vault; where your profile denies the push, stop there and the coordinator publishes it (tell the coordinator only when something must be on GitHub soon).

## 3-4. Read the verdict and check before writing

- `hermes kanban --board <b> show <id> --json` (OMH `kanban_show` truncates; in `execute_code`, redirect `--json` to a scratch file and load that, because long `terminal()` output is compacted and stops being valid JSON; give the file its full `C:/...` path, because `$TMPDIR` in the shell can be `/tmp`, which native Python cannot open). G-1: the reviewer run's `reviewed_commit_sha`, `base`, `tarefa_sha256`, `contrato` equal the implementer's. Cover each `could_not_assess` item yourself.
- Run the check block (`references/integrate-and-merge.md`); any divergence = do not integrate, comment it, ask for a new review.
- Code card HANDOFF: `executor: opencode`, `oc_receipt` with `end_reason: ok` and `model_check.ok: true`; `executor_fallback` only in the contract's three closed cases.

## 5. Integrate (TR9 + TR11) and record

1. **R2 guard:** `py -3.12 -I -X utf8 <TEAM_REPO>/ferramentas/portoes.py --guarda-r2 --board <p> --cartao <t_id> --sha <S> --base <base> --worktree <checkout>`; quote its `revisao_modelo=` line. **R1** integrates on the `revisor-<p>` (Claude) approval. **R2** (`revisao=R2`, a toml R2 path, or a high-risk diff: auth, persisted data, privacy/legal, payments, security headers, secrets, build/CI, shared contracts) needs another family's approval on the exact SHA: an Antigravity verdict (`agy_verdict__<model>__<sha12>.json`, attached or named in a reviewer's `AGY-VERDICT <path>` comment), or a Codex verdict (`codex_verdict__<model>__<sha12>.json`, `CODEX-VERDICT <path>` comment; the reviewer switches agy <-> Codex on quota by itself); it runs in parallel with the Claude review on the same SHA, not after it, and a second Claude review does not count while one of them has quota. Both really out: the reviewer comments `BOTH-OUT <full sha> agy <reset> codex <reset>` and the Claude review plus green CI merges it; you list the PR as `second look when quota is back` and nothing waits for that (not in a project that handles real money; `revisao_integracao.md` step 5). `INTEGRABLE=no`: do not merge, follow its message, keep other cards moving.
2. Comment `INTEGRANDO <t_id> sha=<S>` (plus `pr=<n>`) before merging.
3. **PR flow (TR11; repos whose ruleset requires a PR, e.g. Project D): not your step.** `revisor-<p>` pushes `wt/<id>`, opens the PR at review start and arms `gh pr merge <n> --auto --merge --match-head-commit <S>` on approval (R2: only after the cross-family verdict on the same SHA, in parallel with its own review, or `BOTH-OUT` when neither other family has quota). The reviewer completes the card once GitHub shows the PR `MERGED` (so children start on a `main` with the parent's code); you never hold it for CI. **You handle only exceptions:** a failed required check or CI broken after the merge = fix card (TR9); a conflict; R2 parked for a cross-family verdict (record it, run the guard of item 1, arm, `unblock`). Commands: `references/integrate-and-merge.md`.
4. **Local flow** (no PR route, or a `LIMITS`/the user order to integrate locally): `git merge --ff-only $S`, `HEAD == $S`, `HEAD^{tree} == $S^{tree}`; on a pure ff quote `.oc/pre_revisao.json` instead of rerunning (G-5).
5. `kanban_comment`: reviewed and integrated SHAs (or PR number) and the checks run; no receipt format or signal table (TR9); no follow-up cards for a closed task, except one for a `should` product defect that a person would meet on an ordinary path or that can show wrong money, lose data or expose it (the others stay listed in the approval; the same rule for what an executor reports), and at once, first in line and before the next release, for each one listed as `OLDER, SERIOUS`. A small `should` in a file that a waiting `todo` card already owns needs no card: `edit` that body (and its body file) with the exact place, the reason and what stays unchanged, after checking its Scope.
6. **Authorship and push:** author and committer: the human maintainer's Git identity, no AI author or co-author; scan the diff for secrets; no `--force`, history rewrite, tag, release or new repository; the worker never pushes. A MANDATO `LIMITS` line or a later order from the user overrides the routine, never the limits in this item.
7. **Cleanup** once the SHA is in the target: end those of the HANDOFF's `claude_pids` whose command line still belongs to this card (Windows reuses PIDs, so a listed number can be another project's process by now), `git worktree remove .worktrees/<id>`, `git branch -D <card branch>`.

## 6. Session switch (TR5)

At the TR5 band and a safe point (no half-done integration, no subagent running): rewrite RETOMAR in `PENDENCIAS.md` (`ORDERS: regras-da-equipe rev 6`, MANDATO, fronts with card ids, pending approvals, critical path, open `[D]`), commit the vault, send `"SESSION SWITCH ready: old=<id>; RETOMAR at <commit>"` with `avisar_coordenador.py`, end. The new session's first turn runs `religar_inscricoes.py --board <b> --perfil lider-<p> --antiga <old>` (exit 1 = stop, tell the coordinator; when the coordinator says the notices were already moved, only confirm with `notify-list` that every open card, waiting ones included, has the new session and not the old one), acts on the events since the RETOMAR commit, sends `"SESSION SWITCH done: new=<id>"`, ends (`references/retrieve-and-resume.md`).

## Pitfalls

- **Hold or pause cards with `schedule`, never `kanban_block`** (the 2nd block of a kind sends the card to `triage`; the count survives `unblock`); resume with `unblock`. Two limits: a worker cannot `kanban_schedule` its own goal-mode card, and a `scheduled` card sends you no notice, so never make that the way in which a worker calls you (`references/wake-cases.md`, "Blocked for work that needs a person's hands"). Stopping by order: `ESTADO: PAUSA <reason>` as line 1 of `PENDENCIAS.md`. Infra window, quota pause, leaving `triage`: `references/pause-and-triage.md`.
- **A parent in `triage` or `blocked` holds its child; an `archived` parent releases it at once:** relink children before archiving or replacing a parent.
- **Never create a `ready` card signed by `revisor-<p>`, nor a review card already assigned to the reviewer** (no implementer recorded): `references/wake-cases.md`. The reviewer completes J, not the leader.
- Model routes and quota: `references/routes-and-quota.md`.

## Reply to the user

Start or progress report: at most 6 short lines that a person outside the board understands: what is running, what comes next, what depends on the user (or that nothing does); say what each piece of work gives them, not card ids or role names. In a long turn, send such a line as soon as the first cards run and again when a result or the plan changes, not only at the end: silence reads as a project that is stuck.

Plain, short Portuguese, no markdown: verdict, integrated SHA (or PR) and exits; where the receipt is; next event. Never ask the user to carry messages. Decisions for the user: from the product user's view, with your recommendation, unless the stated goal already decides it (`references/reply-to-owner.md`).

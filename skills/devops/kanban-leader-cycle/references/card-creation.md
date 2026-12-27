# Card creation detail

The body format, native fields and the executor recipe are in `nucleo/contrato_cartao.md`; this file holds only what the leader decides when cutting cards.

## Fields and language

- Title, body and comments in English (the OMH router only matches English triggers); only replies to the user and the user's notepad are in the user's language (TR8).
- Pins: 1-3 skills from the card's phase line in `mapa-lider` that the assignee can load (its role catalog minus `skills.disabled`). A name found outside the map may be leader-only; an unloadable pin refuses the turn or is dropped silently. Code card: `opencode-executor` plus what the task needs.
- Write each path of `May touch:` in backticks (`src/x.py`, `tests/x/**`): the scope check of `pre_revisao.py` reads the paths from there, and bare names in prose come back as "out of scope", which costs the worker a second gate run.
- State the card's own limits in its body in one line (runtime cap, goal-turn budget, model/effort, parallel cap it runs under), so the worker plans to them instead of meeting them as a silent stop.
- `kanban_create` in the leader's session signs `created_by`. The `hermes kanban` CLI is also used for `create --body-file`, reading (`show --json`) and state changes (`schedule`, `unblock`, `archive`, `assign`, `reopen-review`, `edit` before the 1st claim).

## BASE through the card's branch

The dispatcher checks out an existing card branch as it is and makes a missing one from the checkout's HEAD; it never reads the `## BASE` text. The leader profile's `base-do-cartao` plugin does: on `kanban_create` of a worktree card whose `## BASE` has `sha: <sha>`, it creates the branch at that sha inside the same call (comment `BASE-BRANCH <branch> created at <sha>`). The call answers `status: blocked` because the plugin creates the card blocked, makes the branch and unblocks it: read the board before you treat it as a problem. `BASE-BRANCH FAILED` = the card stays blocked: `git -C <checkout> branch <branch> <sha>` and unblock. The CLI bypasses tool hooks: create the branch yourself, then `hermes kanban create ... --branch <branch>`; when the checkout HEAD already is the BASE sha, no branch is needed, because the dispatcher cuts `wt/<id>` from that HEAD (confirm with `git worktree list` after the claim). Long bodies go through the CLI with `--body-file`, so that the text is not written twice. Write a real sha in `## BASE` (PR flow: the literal `at-promotion`, below).

**Child that must start from its parent's code** (not just after it): create it complete with `--parent`.
- **PR flow (`fluxo_integracao = "pr"`; the reviewer completes the parent only after MERGED):** do not block it; the parent link holds it and it starts alone. Write `## BASE` `sha: at-promotion`: the word is not a hex sha, so the plugin skips the card and the dispatcher cuts `wt/<id>` from the checkout HEAD at promotion. That HEAD can lack the parent's code, because the merge happened on GitHub. So the worker's first step, written under `## BASE`, corrects the base: "First step, before anything else, in your own worktree: `git fetch origin`, then `git merge --ff-only origin/<default>`. Then check that these exist: <2-5 files that the parents create or, for a parent that only edits, a text to find in its file>. The `base` in your metadata is the HEAD after this step. If a command is refused or fails, or a file is missing, write no code: `kanban_block` with the command and its output." `pre_revisao.py` still finds the right base (merge-base with `origin/<default>`).
- **Local flow:** the one card that waits blocked, with the exact trigger in its reason (`waits <parent id> SHA`): when the parent is approved, write the integrated SHA in its `## BASE` and unblock: the plugin makes the branch. Creating a card `blocked` adds no block count.
- A leaf verifier is created unblocked in both flows (its step-1 ancestry check blocks on a stale HEAD).
- To release cards that were born blocked: `edit --body` with the first step, `unblock` one, check that it shows `todo` (held by the link) and not `ready`, then the others.

**Several waiting children at once (PR flow):** keep one body file per card and create them in a loop with the CLI, parents first, so that each later card can use the returned ids: `hermes kanban --board <b> create "<title>" --body-file <f> --assignee executor-<p> --workspace worktree:<checkout> --completion-contract <c> --goal --goal-max-turns 8 --max-runtime 45m --skill <s> --parent <id>... --idempotency-key <k> --created-by lider-<p> --json`. The parent links hold them; in the PR flow the first step of "Child that must start from its parent's code" takes care of an old base. `<f>` holds the body without the `# title` line; write a stripped copy to the scratch directory by its full path, because a relative path, or a fallback when `TMPDIR` is unset in `execute_code`, lands in the checkout, which must stay clean. Then compare `notify-list` with a card made by `kanban_create`: a card that is missing there does not wake you, so subscribe it with the same chat id (`notify-subscribe --platform local --chat-id <id> --notifier-profile lider-<p> --delivery-mode notify+wake <card>`). `<c>` is `local-only` while the default branch has no required check, because Hermes refuses to complete a PR-contract card without one.

**Spec that gets a new version while a card runs or is in review:** save the old version beside it (`SPEC_v<n>.md`) before you edit, and comment on each open card which version judges it and that later additions are not findings. The reviewer opens the path in the body, finds the new text and would return a correct candidate. What the new version adds to finished work goes in its own small card.

**Body changed after the claim:** `edit` is clean only before the first claim. If the worker started on the old body: `hermes kanban --board <b> reclaim <id> --reason "<why>"`, `edit <id> --body "$(cat <file>)"`, then check that `wt/<id>` is still at the BASE sha. A comment does reach a running worker, between two of its tool calls, so a decision that only adds to or narrows the body can go in a comment that says it wins over the body; it waits while a long call runs (an OpenCode round, a suite). Use `reclaim` when the work already done follows the wrong body.

**Child whose body depends on the parent's decision:** it is promoted the moment the parent is `done`, with the old body. Reread and rewrite it before it is claimed.

**Card stacked on a branch in review (PR flow):** when a card needs only the content of the one before it, do not wait for that merge.
1. Check first that everything the new card needs is really committed on `wt/<parent>`; a file that a report calls ready can be missing from the branch, for a good reason.
2. While the card is `todo`, `edit` its body: first step `git fetch origin`, then `git merge --ff-only wt/<parent>` (a local branch of the same repository), and the files to check; last step before the review `git fetch origin`, `git merge origin/<default>`, checks again. Add that the parent's files are not to be touched, and that the reviewer merges this PR only after the parent's.
3. Only then `unlink` the parent: the card becomes `ready` and is claimed at once, with the body as it is.

Use the same form for a small text that must go into files under review (a link, a title): a stacked card with the exact words, instead of returning the review for it. Say in it how little there is to review.

**Input that is not a card** (CI artifact, download, a run you trigger): no parent link, it would release the child before the input exists. Write `[ ] after <event>: create <card>` in `PENDENCIAS.md` and create it then, with the path in the body.

## Graph and J

- E1 `[impl]` and E2 `[doc]` in the same reply, then J `[juncao]` with `parents=[E1,E2]` using the returned ids.
- J: `reviewer="revisor-<p>"` explicit; metadata with `tarefa_sha256`, `contrato` and `pais`; the correction rule (contract, Rules, "Corrections") in the same card; the finding format of `nucleo/revisao_integracao.md` item 3 copied into the body (the reviewer reads the body, not the núcleo): per finding `id`, `severity` (`must|should|nice`), `case` (input or state -> observed vs expected), `evidence` (`file:line` or command + output), `change`, `verify`; the report ends with `Not checked:`. Also valid on a single linear card.
- Linear card: its own acceptance ids; Delivery = `kanban_request_review(reviewer="revisor-<p>", metadata={commit_sha, base, verificacoes})`.
- A high return rate is a board bottleneck: put the reviewer's recurring findings in the next cards' bodies before the 1st run, and the worker checks them before `request_review`.

## Code cards ([impl], or J that fixes code)

- Execution section: `code: opencode claude-agent/sonnet#high` (`opus#high` only with a written reason), the `edit` paths (= Scope), and a `bash` list that is exact and without `*`: the project's build + suite commands plus one per-file test command for each test file in `edit` (the role's `opencode_bash` in the toml; Project F only via `ferramentas/pytest_seguro.py <files>`). A missing test command costs an OpenCode round to `permission.rejected`.
- Full suites enter `bash` only behind `ferramentas/vaga_suite.py` (`preparar_oc.py` does it: 2 slots per host, exit 75 = host busy, not a red test).
- **Siblings that will run together get their joints from the parent's card:** write in the parent's body the names, signatures and formats both sides will use (entry function, option parser, list a sibling may change before it is written, shared test fixture and where it lives, test command in CI that already collects later folders). When several siblings show the same things to a person (screen, report, page), the joints include the words themselves in each language, the colour of each meaning, the number format and the small lookups they all need (last closed period, date of the data). Host ports: each card that can run beside another gets its own (test database, API, preview), named in its body and checked against the system's reserved ranges; one shared test port makes parallel cards wait for each other. A taken port is never freed by stopping what holds it. Otherwise each sibling invents its own, or needs a file that the other one owns. When writing a later card shows that an earlier one lacks a name or helper it needs (a function to apply the schema, a fixture writer), `edit` the earlier body and its Scope while it is still `todo`, and list that file in the later card's first-step check.
- **A card that adds dependencies carries measured pins:** install them with all the project's pins in a scratch venv, run `pip check` and a small script that uses the feature, and write versions and result under `## Facts`. A test plugin is measured in one pytest session together with the kinds of test the project already has, because its side effects reach the tests that run after it (Playwright's sync fixtures keep an event loop running, so a later `asyncio.run()` fails, while FastAPI's `TestClient` and Streamlit's `AppTest` still work). For a vendored file, write its URL, size and SHA-256. From `execute_code`, start the venv's Python with `PYTHONPATH`, `PYTHONHOME` and `VIRTUAL_ENV` removed from its environment: the kernel sets `PYTHONPATH` to Hermes' own packages, so pip takes those as installed and reports versions the project will not get.
- **An acceptance that can only be proven after the merge is split in two:** GitHub starts `workflow_dispatch` only for a workflow that is already on the default branch, so neither the worker nor the reviewer can show the real run. The card proves the logic before the merge (the real script with a fake `gh` first in PATH, a test that reads the YAML) and says that the missing real run is not a finding; the real run is a leader line in `PENDENCIAS.md`. Make several real runs from one background script, one after the other: note the newest run id (`gh run list --workflow <file> -L 1`), dispatch, wait until the id changes, `gh run watch` it, print its jobs and the outside effect (Issue, file), then dispatch the next. Dispatched together, runs of one `concurrency` group do not all happen, because GitHub keeps only one waiting.
- **A packaged file saved by a desktop program (`.pbix`, Office file, installer) is searched from the inside before its first commit to a public repository:** user name, computer name, home folder, internal paths, in UTF-8 and UTF-16. Such a program can write its own work folder into the file, and a compressed inner part hides it from a search of the file or of the zip entries, so decompress that part first. A neutral data folder does not help, because the path is the program's own. Put this search in the card that makes the file, before the pictures and the pages that link to it, and write what is delivered if no clean file is possible; a new account or another change to the user's PC is the user's decision.
- **A generated proof file that covers several data sets** (comparison, checks): the card that writes it again names every section that must still be there, because a run on one data set silently drops the others.
- **Check a new top-level folder name against Python's standard library** before it enters the Scope (`site`, `code`, `platform`, `calendar`): the standard module wins or gets hidden, and `python -m <name>` fails. A rename also changes the card list and the coverage matrix of the spec.
- **Compare the measured time of the full suite with the card's runtime before you create it:** the OpenCode round, the suite and the HANDOFF must fit in one run, and the runtime cannot be edited later. Database suites grow with each card, so take the time from the last HANDOFF, not from the first card. When it does not fit, set a longer runtime at creation. Ask for a commit after each part whose tests pass, so that a run that ends early loses nothing.
- **CI test job that gets too long:** split it into parallel groups that name whole test files, plus one catch-all group that ignores exactly those files, so that a new test file always runs without a change to the workflow; a test of the YAML keeps the two lists equal. Rebalance by moving files out of the catch-all before the next cards add tests to it. Keep the group names, because a ruleset binds the required checks to them. Read the times of more than one run first: the same job can differ by minutes between runners.
- What OpenCode cannot reach goes on the card: files to delete as `apagar:` (`preparar_oc.py --apagar`); a card that changes `DESIGN.md` or the visual system carries the project's meter and round (e.g. `web/scripts/medir-dom.mjs`) in its Scope.
- The one build + suite run on the final commit is `pre_revisao.py`; do not list the `[verificacao]` commands as separate steps. Delivery = commit + HANDOFF citing captures by path; no attachment on a card with a commit.
- Product code is never written in the leader's own turn (`nucleo/papeis.md`).

## Cards without code ([doc], research)

`code: worker, no code`. With no commit, the Delivery orders each deliverable copied to `[private evidence, not published]` before `kanban_request_review` (a worker cannot `hermes kanban attach` its own card; `anexos` lists the copied paths): Hermes deletes a clean worktree, `.oc/` included, the moment the card is `done`. Read the report from that folder, never from the worktree.

## Screen cards

- Cut by page (an existing app moving to the kit, TR12: a group of like pages, several groups at once, each page still tested), never "all screens" in one card. The common file (global CSS, tokens) goes in a small card that the page cards wait for as `parent`.
- Screen skills go by name in the OpenCode prompt, outside the `skills` field; check the `skill` event in `.oc/<n>/events.jsonl`.
- A site page gets a code card only after the direction step 0 is picked and approved by the creative director (the creative-director model; contract Rules). The user only gets the non-blocking gallery.
- **A visual fix is not a visual leap.** Say in the plan and the report which one the card is. A visual front plans the redesign of the whole screen with the whole kit (approved direction, reference in view, acceptance by the two blind judges of `revisao_integracao.md` item 7); a content-only fix with cropped captures reads as "nothing changed".
- **Motion enters the scope when the reference is animated:** record it on video or frame by frame, describe each animation (what moves, duration, curve, trigger), use the approved motion libraries and respect `prefers-reduced-motion`.
- **Before/after gallery:** `GALERIA.html` in the evidence folder with pairs of whole screens side by side at 2x; open it for the user (`powershell Start-Process <path>`) and send the full path. He may open it on a phone: viewport meta, one column under 700 px, each image labelled (never "left/right").

## Specialty lanes (own cards)

A cast role with `classe = "cartao"` is a worker: create its card in the same batch as the impl cards. Never do its work in your turn or in a `delegate_task` child. Several cards of one area run at once on disjoint scope; all count against `max_spawn`. Card fields per `forma`: `nucleo/contrato_cartao.md`.

- **`contrato` (`[arquitetura]`):** create it first. Its consumers list it as their only shared parent, and you remove the impl->impl edges it replaces. Before creating, compare the critical path (longest parent chain) of the batch with and without it: create it only if the path gets shorter. Scope = the contract files only (types, DTO fields, props, route stubs, ADR), one card <= 45 min.
- **`irmao` (`[doc]`, `[pesquisa]`):** no edge to impl cards; a closing card that already exists may list it.
- **`folha` (`[dominio]`, `[produto]`, `[qa]`):** read-only verifiers. Parents = the cards they check. **Never list a leaf as a parent.** Create them with the batch, `priority=-1`, no goal mode, no `completion_contract`, `## BASE` `sha: at-promotion`. A leaf writes a `fix-<n>.md` body (contract format) per must-finding to `[private evidence, not published]`; create each with `--body-file`. A `[qa] live:` card (isolated stack: one e2e per host) lists the previous `[qa] live:` card as parent.
- **Batch check (one line in your reply):** `ready width <n> (target >= 4), critical path <n> (target <= 4)`. A path longer than 4 = look for a contract card or a same-file-only edge to unlink (`hermes kanban unlink`) before creating.
- Pins come from the cast line. OMH `omh_agent_board(lane_role=...)` may prepare the card: contrato = builder, `[doc]` = docs, `[dominio]`/`[produto]` = verifier, `[qa]` = qa. `idempotency_key=<tarefa>:<area>:<n>`.

## Parallel limits

The ceiling is Kanban's (`max_spawn` 6 per board, `max_in_progress` 10 on the host) and the subscription's. Only integration is serial (one SHA at a time). On a subscription 429, reduce and notify the coordinator, with no retry loop. Before killing a `claude.exe` from a receipt, check its `CommandLine` (`--session-id` of the run itself).

## Verification by risk (non-code work; code projects keep TR9, R1/R2 and CI unchanged)

| Change class | Check |
|---|---|
| Read-only | No gate |
| Reversible, homogeneous (same recipe over many items) | 1 baseline/restore point + 1 check per batch; no per-item deploy |
| Expensive boundary (deploy, merge, generators) | Check once per batch, at the boundary |
| Irreversible (user data, runtime changes, money, publishing, credentials) | Existing gate / the user |

Why: per-item checks cost more than they catch when the change is reversible and uniform.

# Card creation detail

The body format, native fields and the executor recipe are in `nucleo/contrato_cartao.md`; this file holds only what the leader decides when cutting cards.

## Fields and language

- Title, body and comments in English (the OMH router only matches English triggers); only replies to the user and the user's notepad are in the user's language (TR8).
- Pins: 1-3 skills from the card's phase line in `mapa-lider` that the assignee can load (its role catalog minus `skills.disabled`). `omh_recommend` suggestions are often leader-only; an unloadable pin refuses the turn or is dropped silently. Code card: `opencode-executor` plus what the task needs.
- `kanban_create` in the leader's session signs `created_by`. The `hermes kanban` CLI is also used for `create --body-file`, reading (`show --json`) and state changes (`schedule`, `unblock`, `archive`, `assign`, `reopen-review`, `edit` before the 1st claim).

## BASE through the card's branch

The dispatcher checks out an existing card branch as it is and makes a missing one from the checkout's HEAD; it never reads the `## BASE` text. The leader profile's `base-do-cartao` plugin does: on `kanban_create` of a worktree card whose `## BASE` has `sha: <sha>`, it creates the branch at that sha inside the same call (comment `BASE-BRANCH <branch> created at <sha>`). `BASE-BRANCH FAILED` = the card stays blocked: `git -C <checkout> branch <branch> <sha>` and unblock. The CLI bypasses tool hooks: create the branch yourself, then `hermes kanban create ... --branch <branch>`. Write a real sha in `## BASE` (PR flow: the literal `at-promotion`, below).

**Child that must start from its parent's code** (not just after it): the only card that waits blocked, with the exact trigger in its reason (`waits <parent id> SHA`). Create it complete with `--parent`. **Local flow:** when the parent is approved, write the integrated SHA in its `## BASE` and unblock: the plugin makes the branch. **PR flow (`fluxo_integracao = "pr"`; the reviewer completes the parent only after MERGED):** write `## BASE` `sha: at-promotion` and create it `blocked` (`waits <parent id> MERGED`). The word is not a hex sha, so the plugin skips the card and the dispatcher cuts `wt/<id>` from the checkout HEAD at promotion; that HEAD holds the parent only after you fast-forward it (`SKILL.md` section 1 step 2). On the parent's `done`: fast-forward the checkout, then unblock. No SHA to write. Creating a card `blocked` adds no block count. A parent link alone would release the child before any branch or checkout HEAD holds the parent's code. A leaf verifier is the exception: create it unblocked (its step-1 ancestry check blocks on a stale HEAD).

**Body changed after the claim:** `edit` is clean only before the first claim. If the worker started on the old body: `hermes kanban --board <b> reclaim <id> --reason "<why>"`, `edit <id> --body "$(cat <file>)"`, then check that `wt/<id>` is still at the BASE sha. A comment alone does not reach a running worker.

**Child whose body depends on the parent's decision:** it is promoted the moment the parent is `done`, with the old body. Reread and rewrite it before it is claimed.

**Input that is not a card** (CI artifact, download, a run you trigger): no parent link, it would release the child before the input exists. Write `[ ] after <event>: create <card>` in `PENDENCIAS.md` and create it then, with the path in the body.

## Graph and J

- E1 `[impl]` and E2 `[doc]` in the same reply, then J `[juncao]` with `parents=[E1,E2]` using the returned ids.
- J: `reviewer="revisor-<p>"` explicit; metadata with `tarefa_sha256`, `contrato` and `pais`; the correction rule (contract, Rules, "Corrections") in the same card; the finding format of `nucleo/revisao_integracao.md` item 3 copied into the body (the reviewer reads the body, not the núcleo): per finding `id`, `severity` (`must|should|nice`), `case` (input or state -> observed vs expected), `evidence` (`file:line` or command + output), `change`, `verify`; the report ends with `Not checked:`. Also valid on a single linear card.
- Linear card: its own acceptance ids; Delivery = `kanban_request_review(reviewer="revisor-<p>", metadata={commit_sha, base, verificacoes})`.
- A high return rate is a board bottleneck: put the reviewer's recurring findings in the next cards' bodies before the 1st run, and the worker checks them before `request_review`.

## Code cards ([impl], or J that fixes code)

- Execution section: `code: opencode claude-agent/sonnet#high` (`opus#high` only with a written reason), the `edit` paths (= Scope), and a `bash` list that is exact and without `*`: the project's build + suite commands plus one per-file test command for each test file in `edit` (the role's `opencode_bash` in the toml; Project F only via `ferramentas/pytest_seguro.py <files>`). A missing test command costs an OpenCode round to `permission.rejected`.
- Full suites enter `bash` only behind `ferramentas/vaga_suite.py` (`preparar_oc.py` does it: 2 slots per host, exit 75 = host busy, not a red test).
- What OpenCode cannot reach goes on the card: files to delete as `apagar:` (`preparar_oc.py --apagar`); a card that changes `DESIGN.md` or the visual system carries the project's meter and round (e.g. `web/scripts/medir-dom.mjs`) in its Scope.
- The one build + suite run on the final commit is `pre_revisao.py`; do not list the `[verificacao]` commands as separate steps. Delivery = commit + HANDOFF citing captures by path; no attachment on a card with a commit.
- Product code is never written in the leader's own turn (`nucleo/papeis.md`).

## Cards without code ([doc], research)

`code: worker, no code`. With no commit, the Delivery orders each deliverable copied to `[private evidence, not published]` before `kanban_request_review` (a worker cannot `hermes kanban attach` its own card; `anexos` lists the copied paths): Hermes deletes a clean worktree, `.oc/` included, the moment the card is `done`. Read the report from that folder, never from the worktree.

## Screen cards

- Cut by page, never "all screens" in one card. The common file (global CSS, tokens) goes in a small card that the page cards wait for as `parent`.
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

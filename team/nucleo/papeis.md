# Roles by level

| Level | Role | Who | Coordinates with | Writes | Does not do |
|---|---|---|---|---|---|
| 0 | **Infra coordinator** | `Hermes — coordenador`, profile `workshop`, neutral cwd `Ferramentas compartilhadas` (with `AGENTS.md`). Not a mandatory passage: the user may talk directly with each project's leader; for an objective GO (`regras-da-equipe` TR10) it is the user's single point of contact for that objective | tracker (priorities; may be paused, see `estados.md`), Kanban (creates front cards), Obsidian | priorities, decisions, front cards | does not write a product checkout; does not implement |
| 1 | **Project owner** | persistent session per project (`projetos/<p>.toml → responsavel`) | the project board's Kanban; `delegate_task` one task per call; OMH DAG in the TUI; Codex CLI | checkout **only to integrate** the reviewed candidate (workers write only their own card's staging); promotions, cards, the project's tracker/Obsidian | does not leave a long unit inside its own turn |
| 2 | **Executor** | Kanban worker of the profile `[papeis.executor].perfil` in the toml (`executor-<p>` where it exists, otherwise `lider-<p>`; **no** override on the card): orchestrates and verifies. **Product code** is written by OpenCode (`claude-agent/sonnet#high`), which the worker launches through `ferramentas/oc_run.py` in its own worktree (recipe in `contrato_cartao.md`, "Code execution"). Fallback (the worker writes the code) only in the contract's three closed cases (`no-route` after `service start`, diverging model/effort, `oc_run` exit 4 from setup), recorded as `executor_fallback: <case>`; a failure that persists after what step 8 of the contract lets the worker resolve = `kanban_block` | — | only the workspace declared on the card (worktree; or staging in the fallback) | does not integrate, does not use `memory`/`skill_manage`; another model only through `oc_run.py` |
| 2 | **Reviewer** | `revisor-<p>` in the `review` lane (R-A); `revisor-codex` manual only in R-B. A fresh session that did not write the code; a different model family is added on R2 (risky) diffs | — | only the verdict | does not edit code |
| 2 | **Consultant** | consultant tabs | via file + comment | opinion | does not dispatch |
| — | **Dispatch** | the Kanban dispatcher in the gateway (**root** config, read at boot) | — | lifecycle | — |

## The leader decides alone and records

Why: the user should not receive technical or scope choices that the documentation and the plan already cover. Without this list, the leader blocks on `needs_input` over reversible things.

The leader (or the coordinator, in the infra) decides without asking:
- a technical choice within the card's already-approved scope;
- order of cards of the same priority;
- a retry after a passing failure (network, quota or worker crash), without circumventing a limit;
- model and effort within the current matrix (R4.2), without touching quota, fallback or plan;
- opening a successor card `g+1` with the same scope when a finding came back twice;
- pausing and resuming cards with `schedule`/`unblock`, and archiving a card that was replaced or stuck in `triage` by opening the successor (`kanban-leader-cycle`, Pitfalls).

Each decision becomes a dated line in the project vault's Record. That way the user can see afterwards what was decided on their behalf.

**Stays with the user** (closed list; the rest of the routine proceeds without asking, as in `AGENTS.md`, "The user decides"): money, accounts, publishing and push to `main` (pushing the integration branch is routine), real operation, priority between projects, reversing one of the user's own decisions, the direction gallery before the code of a site page (`contrato_cartao.md`) and a page that failed twice with the visual judges (`revisao_integracao.md` item 7).

## When a Kanban card, when `delegate_task`

- **Kanban card:** a unit > ~20 min, that must survive the user's turn, be resumed after a crash, or go through review by another family. The result stays on the card and on disk.
- **`delegate_task`:** short reasoning that the user consumes in the same turn. One task per call.
- **OMH DAG:** inside a delivery with several dependent parts, conducted by the user in a TUI (never by a Kanban worker).
- **OpenCode (code executor):** every card with product code. The card's worker builds the prompt, launches and waits for `oc_run.py`, runs the role's checks and delivers. The leader, in its own turn, does not write product code: it creates a card. The Orca OpenCode tab is for the user to follow or chat; code through it only in the worktree of a card with its `opencode.json`, delivered through the card. Without code (docs, cards, integration): the worker does it alone.

## Concurrency ceiling

- Kanban: `kanban.max_in_progress` and `kanban.max_spawn` of the **root** (the whole host, all boards).
- Claude: the limit is the native runtime (`delegate_task`, 10 children) and the subscription quota, with heavy tests in series; there is no team ceiling of its own.
- Workers on `openai-codex` (ChatGPT subscription) do not take a Claude slot.

## Promoting a project lesson to the common base

- **Who proposes:** the executor records the finding in the card's HANDOFF or receipt. It does not use `memory` or `skill_manage`.
- **Where it lives first:** the project owner may keep the lesson as a local skill of its profile (`profiles/lider-<p>/skills`). It holds for that project.
- **Who admits it to the common base:** only the coordinator. It reads the leaders' local skills and compares them with the base and the hub.
- **Criterion:** the lesson must hold for another project without bringing private context (product names, mandate, SOUL, memory). If it is a procedure, it goes to `skills-base/<category>/<name>` (this repo, commit). If it is a rule common to all profiles, it goes to `%LOCALAPPDATA%/hermes/skills-compartilhadas`.
- **How to admit:**
  - Consolidate the versions (a single skill, with the origin author in the frontmatter) and commit.
  - Preserve the project's local copy and put in it a pointer to the common one (`related_skills` and a line at the top). Without the pointer, the leader's session picks the local skill, which is narrower, and never reaches the common one: that is what the proof showed.
  - The common one's description must cover the triggers of the local versions.
  - Write what the lesson is valid for and what it replaces.
- **Proof:** a new session of another profile loads and uses the skill through `skill_view`, with the receipt in the vault's Record. The file existing does not prove shared learning.

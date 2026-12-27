# Hermes: a per-project agent team (configuration and way-of-working manual)

This repository is a **manual with ready-made files** for setting up a Hermes agent team: one coordinator and, per project, a leader, an executor and a reviewer.
It ships configs, SOULs, skills, the card contract, the tools that render profiles from a project registry, and an infrastructure diagram.
Only private data was removed (project names, paths, ids, secrets, memories); the structure is the real one. The detailed docs are in Brazilian Portuguese, except [how we audit](docs/melhoria.en.md); the Portuguese version of this page is [README.md](README.md).

## How to use it

> **The team works in parallel, not as a queue.** The leader splits an objective into independent cards and runs them at once (up to 6 per board, 10 on the host), each with its own executor, git worktree and OpenCode run; review is per card and starts as soon as that card finishes, and an approved card is merged right away. Timeline, caps and rules (in Portuguese): [docs/modelo-da-equipe.md#paralelismo-como-o-time-trabalha-ao-mesmo-tempo](docs/modelo-da-equipe.md#paralelismo-como-o-time-trabalha-ao-mesmo-tempo).

> **How do you audit the agents' work?** Each task is a card, the reviewer is never the writer, and the aim is to measure every rule change. Short answer, numbers and a checklist to copy: **[How we audit](docs/melhoria.en.md)**.

**Who it is for:** whoever answers for one or more software projects and wants to delegate the work to Hermes agents without losing control of money, accounts and publication. You are the **responsible person**: the agents decide and log the rest.

**Four steps to start:**

1. **Read** the 8-line model below, [docs/modelo-da-equipe.md](docs/modelo-da-equipe.md) and [docs/seguranca.md](docs/seguranca.md) (what is a real boundary and what is only an instruction).
2. **Install** Hermes and pick a provider ([docs/tecnologias.md](docs/tecnologias.md), [hermes/providers.md](hermes/providers.md)). The shipped defaults ask for confirmation before dangerous commands.
3. **Create the profiles of your first project** from the templates (quick start A below; B for the full setup, [docs/novo-projeto.md](docs/novo-projeto.md)).
4. **Give the first objective to the coordinator** (session opened in `hermes/infra-cwd/`). It creates the board, the leader plans the cards, the executor writes code in the card's worktree, the reviewer gives the verdict. You are consulted only about money, accounts, publication and priority.

| I want to... | Go to |
|---|---|
| understand roles and the card flow | [docs/modelo-da-equipe.md](docs/modelo-da-equipe.md), [team/nucleo/](team/nucleo/) |
| configure a profile | [hermes/templates/](hermes/templates/), [hermes/profiles/](hermes/profiles/) (rendered examples) |
| register a project | [team/projetos/](team/projetos/), [team/papeis/projeto_modelo.toml](team/papeis/projeto_modelo.toml) |
| read the team rules and skills | [skills/](skills/README.md), especially `regras-da-equipe` |
| operate as the coordinator | [docs/coordenador.md](docs/coordenador.md) |
| know how we audit the work and whether the team is improving | [docs/melhoria.en.md](docs/melhoria.en.md) |
| update Hermes, OMH, OpenCode and the CLIs without breaking the team | [docs/coordenador.md, section 9](docs/coordenador.md#9-janela-de-atualização-de-ferramentas) (in Portuguese) and the [reference versions](docs/tecnologias.md#versões-de-referência) |
| run without confirmations (optional, risky) | [docs/modo-autonomo.md](docs/modo-autonomo.md) |
| know what each technology does | [docs/tecnologias.md](docs/tecnologias.md), [docs/omh.md](docs/omh.md), [docs/integracoes.md](docs/integracoes.md) |

> **Security warning.** The shipped defaults keep approvals **on** (`approvals.mode: smart` or `manual`), protected instruction files **on**, and **no auto-approval** for turns nobody can answer (a dangerous command is **refused** there). Agents with a terminal can delete or change files on your machine: run them as a user or in a container without access to what matters. **The reviewer is read-only by instruction, not by sandbox.** The `deny` command lists compare strings and do **not** stop the same effect through a script or the file tools. Likewise, the `deny` rules of external consultants (for example `agy --settings`) block writes and command execution, **not reads**: run them with a verified settings file in an isolated folder that exposes only approved material ([docs/coordenador.md](docs/coordenador.md)). For a real boundary, see [docs/seguranca.md](docs/seguranca.md). The unattended mode we run is an **optional, risky** choice, documented in [docs/modo-autonomo.md](docs/modo-autonomo.md): read it before turning any confirmation off. `team/ferramentas/oc_run.py` refuses to start without an `opencode.json` with explicit `edit`/`bash` permissions in a worktree under `.worktrees/`; it is a convenience envelope, **not a sandbox**.

> **Never publish evidence.** Receipts, transcripts, screenshots, evidence bundles and session/Kanban databases can hold paths, names, tokens and customer data. The `.gitignore` here already excludes them; keep it in your own team repo and review every file before `git add`.

![Overview of the agent team](docs/visao-geral.en.png)

Detailed diagram (all fields and rules): [PNG](docs/arquitetura.png) · [SVG](docs/arquitetura.svg) · editable [draw.io](docs/arquitetura.drawio). The overview also comes as [SVG](docs/visao-geral.en.svg) and [draw.io](docs/visao-geral.en.drawio); the Portuguese version is [docs/visao-geral.png](docs/visao-geral.png).

## The model in 8 lines

1. One **coordinator** profile owns the shared infrastructure and talks to the responsible person.
2. Each project has its own profile set: `lider-<project>`, `executor-<project>`, `revisor-<project>`, with its own **Kanban board**, checkout, SOUL, memory and OMH home.
3. The **leader** plans and cuts **independent cards that run in parallel**. The **executor** is the card's Kanban worker and drives **OpenCode**, which writes the code in the card's git worktree.
4. The **reviewer** gives a verdict on the exact SHA. Ordinary (R1) reviews run in a fresh session that did not write the code (Claude, in our setup); R2 (risky) cards add a different model family.
5. Approved work lands through a **pull request** (the reviewer opens it and arms auto-merge without editing code; the card completes only on `MERGED`) or a local fast-forward.
6. **External consultants** (Claude Code, Codex CLI, Antigravity CLI) read and give opinions only, by instruction.
7. State lives in **Obsidian** (one vault per project) and Git, not in chat history. Sessions are switched around **250k tokens** from a `RETOMAR` block.
8. The **responsible person** decides money, accounts, publication, priority and the reversal of their own decisions; agents decide and log everything else (an `AUTO-DECIDED` line with the reason and how to undo).

Details: [team/README.md](team/README.md) and [docs/modelo-da-equipe.md](docs/modelo-da-equipe.md).

## Layout

| Path | Content |
|---|---|
| `hermes/root`, `hermes/templates`, `hermes/profiles` | Commented root config; per-role config + SOUL templates; rendered examples (`coordinator`, `*-projeto-a`, `*-projeto-b`, `revisor-codex`). |
| `hermes/providers.md` | Providers: our optional local route and the standard Anthropic/OpenAI alternatives. |
| `hermes/infra-cwd/AGENTS.md` | Neutral folder where the coordinator opens its session. |
| `team/` | Team core: `nucleo/` rules, `papeis/` role defaults + project template, `projetos/` registry (two examples), `ferramentas/` renderer, onboarding, OpenCode envelope, cron return loop. |
| `skills/` | The skills (team rules, leader map, kanban-leader-cycle, spec gate, sdlc-review, opencode-executor, reviewer copies...). See `skills/README.md`. |
| `docs/` | Diagram (`.drawio`, `.png`, `.svg`), `tecnologias.md`, `omh.md`, `integracoes.md`, `novo-projeto.md`, `modelo-da-equipe.md`, `coordenador.md`, `seguranca.md`, `modo-autonomo.md`, `melhoria.md` (how to know if the team is improving). |
| `LICENSES/` | Third-party license texts (see `NOTICE.md`). |

## Quick start

**A. Hermes configuration only:** install Hermes (see https://hermes-agent.nousresearch.com/docs), run `hermes model`, create the profiles
(`hermes profile create lider-<p>` / `executor-<p>` / `revisor-<p>`; avoid `--clone`, it copies `.env`), run `python hermes/render_examples.py`
(edit the `PROJECTS` list), copy the rendered `config.yaml` + `SOUL.md` into `<HERMES_HOME>/profiles/<profile>/` and fill the remaining `<PLACEHOLDERS>`.
Create the board with `hermes kanban boards create <p>` and pass `--board` in every Kanban call.

The templates ship with confirmations on (`approvals.mode: smart`; `-q`, cron and Kanban sessions that nobody can answer **refuse** a dangerous command). If a card stops on a refusal, adjust the card or approve that step by hand; only turn confirmations off after reading [docs/modo-autonomo.md](docs/modo-autonomo.md). The templates use `provider: anthropic` for the strong model and `provider: openai-codex` for the other family; swap in what you have: [hermes/providers.md](hermes/providers.md).

**B. Full setup:** copy `team/` as your team repo, set `ORCH_TEAM`, `ORCH_LAB`, `ORCH_PROJECTS`, `HERMES_HOME`, add a `projetos/<key>.toml`
(start from `projeto-a.toml` or `projeto-b.toml`, or run `team/ferramentas/onboarding.py <key> --dry-run`), then
`python team/ferramentas/catalogo_por_papel.py --tudo --projeto <key>` (dry run), `--aplicar` to write (backs up first, `--desfazer <stamp>` restores).
Install the tools you want from [docs/tecnologias.md](docs/tecnologias.md) (how each one plugs in: [docs/integracoes.md](docs/integracoes.md), [docs/omh.md](docs/omh.md)). Open the coordinator session in the neutral folder (`hermes/infra-cwd/`) and the leader sessions with `team/ferramentas/abrir_perfil.cmd` (or `.sh`).

The raw outputs of `oc_run.py` (`events.jsonl`, `stderr.txt`, `run.diff`, evidence bundles) are not safe to publish.

## You provide

Your own subscriptions/API keys (kept in each profile's `.env` or OAuth store, never in files), your own paths (`<HERMES_HOME>`, `<REPO_ROOT>` for this repository, `<TEAM_REPO>` for your team core, `<PROJECTS_ROOT>`, `<VAULT_ROOT>`), your projects, repositories and Obsidian vaults, and, for the PR flow, a GitHub account that the reviewer profile is signed in to.

## NOT included

`preparar_oc.py` (imported by `oc_run.py`; you supply your own, and `oc_run.py` refuses to start without it); credentials of any kind; agent memories, session and Kanban databases, logs, OMH/Orca state; local Hermes patches and the local subscription-route plugin; private projects (the `projeto-a`/`projeto-b` examples are invented); the PC rebuild snapshot; skills tied to internal studies; a few private reference files (marked "not published"). Everything was cleaned by automatic rules and checked with a search for sensitive patterns before publication.

## Caveats

Skill and tool texts mention the profile `workshop` (the coordinator) and the coordinator board (`infra` by default; set `ORCH_INFRA_BOARD` to change it): rename the profile. Part of the skills and core documents is in Portuguese; what agents read is in English (team rule TR8). Model names (`claude-opus-5-6`, `claude-sonnet-5-6`, `gpt-6.3-astra`...) are the ones used at the diagram date; replace them with yours. In our team today, the coordinator, leaders and reviewers run on Claude Opus 5.6 and the executors on Claude Sonnet 5.6; another model family comes in on risky (R2) cards. The examples under `hermes/` ship the reviewer on another family on purpose. The versions of the tools the team runs (Hermes, OMH, OpenCode, Orca, the CLIs) are listed in [docs/tecnologias.md](docs/tecnologias.md#versões-de-referência). The examples were only checked with a dry-run of the renderer against an empty Hermes home. Card ids in examples (`PROJ-123`, `t_xxxxxxxx`) are fictional.

## License

MIT for our material (see `LICENSE`). Third-party material keeps its license and credits: `NOTICE.md` and `LICENSES/`.

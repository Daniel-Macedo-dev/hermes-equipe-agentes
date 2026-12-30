# Hermes: a per-project agent team

This repository is a manual, with the files, for setting up a team of AI agents that builds software on [Hermes Agent](https://hermes-agent.nousresearch.com/docs). You give a goal; the agents split the work into tasks, write the code, review each other and record what they did. You decide money, accounts, publication and priority.

The structure is the one we use. Private data was removed, and [some scripts were left out](#before-you-copy).

**Português:** [README.md](README.md). The detailed docs are in Brazilian Portuguese, except [how we audit](docs/melhoria.en.md).

**On this page:** [in a few words](#in-a-few-words) · [words](#words-used-here) · [when to use it](#when-to-use-the-team-and-when-not-to) · [who does what](#who-does-what) · [how a card travels](#how-a-card-travels) · [safety](#safety-read-this-before-you-run-it) · [quick start](#quick-start) · [how we know if it improves](#how-we-know-whether-the-team-improves) · [map](#repository-map)

## In a few words

It is like a small company, except that the staff are AIs.

- **You are the owner:** you say what you want and decide money, accounts and what goes live.
- **The coordinator is the manager:** this is who you talk to.
- **Each project has a leader,** who splits the work into small tasks.
- **The executor** takes one task and writes the code.
- **The reviewer** checks it. If it is not good, it goes back. Whoever did the work never approves it.

The tasks sit on a board, much like Trello. Each task opens a new AI, which does only that and closes.

In one sentence: one AI plans, another builds, another checks, and you decide.

## Words used here

- **Kanban, board and card:** the task board of Hermes. Each project has a board; a **card** is one task, with a goal, what may change and how to tell that it is done.
- **Profile:** a separate setup inside Hermes, with its own configuration, instructions and memory.
- **OpenCode:** a terminal program that writes code with AI. The executor drives it.
- **CI:** the automatic tests that run on GitHub for each change.
- **R1 and R2:** an ordinary review (R1) and the review of a risky change (R2), which asks for a second opinion from another AI family.
- **OMH:** Oh My Hermes, a Hermes plugin with workflow skills and tools.
- **Orca:** an optional program that organizes terminal tabs and working copies.

## When to use the team and when not to

| Situation | Use |
|---|---|
| A question, a small change, a one-off task | **one agent directly**, in a chat |
| You are still finding out what you want | **one agent directly**; bring it to the team when the goal is clear |
| Several independent parts that can move together | **the team** |
| Work of several days that needs review, memory and a record | **the team** |

Every card pays a fixed price: read, prepare, test, review. For one small task that price is not worth it. This table is our practice, not the result of a study.

## Who does what

| Role | What it does | Model we use (30/12/2026) |
|---|---|---|
| **Owner** (you) | Decides money, accounts, publication and priority. Can talk to the coordinator or directly to a leader. | a person |
| **Coordinator** (only one) | Looks after what everyone shares: profiles, boards, rules. Passes the goal to the leaders. | Claude Opus 5.6 |
| **Leader** (one per project) | Plans, creates the cards and handles the exceptions. | Claude Opus 5.6 |
| **Executor** (one per card) | Drives OpenCode, tests and delivers the commit. Never touches the main branch. | Claude Sonnet 5.6 |
| **Reviewer** (one per card) | Approves or returns. Does not edit the code. | Claude Opus 5.6 |
| **Second review** (R2 only) | Another opinion on the same commit. | another family: Gemini (Antigravity CLI) or GPT (Codex CLI) |

Each project has its own set of profiles, board, memory and Obsidian notes vault. The state lives on the board, in Git and in the vault, not in the chat history: a new session continues where the last one stopped.

## How a card travels

![Overview: you talk to the coordinator, who passes the goal to the leader of each project. The leader creates cards on the Kanban board. Each card has an executor, which uses OpenCode to write the code, and a reviewer in a fresh session. Risky cards also go through another AI family. The pull request is merged after approval and CI.](docs/visao-geral.en.png)

![Path of one card: the card has written acceptance lines, the run tests and proves each line, the review is done by another profile in a new session and the merge waits for CI. A risky change goes through another model family on the same commit. A serious finding sends the same card back.](docs/caminho-do-cartao.en.png)

1. The **leader** splits the goal into small cards that do not depend on each other. The aim is about 100 product lines per card; the writer stops at 200.
2. Each card gets its own **executor** and its own working copy (a *git worktree*). **OpenCode** writes the code; the executor tests it, commits and asks for review. Each acceptance line needs a proof, but a new permanent test only stays when it catches a fault the executor can name. Money, dates, permissions, saved data and migrations always keep their tests.
3. The **reviewer** opens a new session and checks that exact commit. Only a serious finding returns the card. After the second return there is no third full round: the leader merges the good part and puts the rest in a small card, or splits the card.
4. If the change is risky (login, data, money, CI: **R2**), another AI family also reads the same commit. Its opinion is advice: our reviewer checks each finding, and only what our reviewer confirms as serious returns the card. In a project that handles real money, the other family has to approve. If both other families we use are out of quota, that review happens after the merge, except in a project that handles real money.
5. With the approval and a green CI, the pull request is merged: by auto-merge where the repository allows it; where it does not, the reviewer merges after seeing CI green. In a project without PRs, the leader integrates.

**Who opens the pull request** is an option of each project. By default the reviewer sends the branch and opens it, as the first step of the review. **On trial** in two projects since 29/12/2026: the executor sends its own card branch, opens the pull request, reads the CI result (it waits at most 25 minutes per round) and only then asks for review. In both cases the reviewer is the one who arms the merge.

Cards run **in parallel**. The limit is a setting, not a rule: today (30/12/2026) ours is 10 per board and 10 on the whole computer. On 29/12 alone the limit per board moved between 6 and 10, with the free memory of the PC and the subscription quota. Start lower. The review of one starts as soon as it ends, without waiting for the others. Example with a timeline (in Portuguese): [Paralelismo](docs/modelo-da-equipe.md#paralelismo-como-o-time-trabalha-ao-mesmo-tempo).

**You do not approve card by card.** You authorize a whole goal, with limits. The team decides the rest and logs each decision with the reason and how to undo it. In the files here, a dangerous command with nobody to confirm it is refused, and the card stops with the reason. Our team runs with fewer confirmations, a choice that has risks: [unattended mode](docs/modo-autonomo.md) (in Portuguese).

More detail (in Portuguese): [the team model](docs/modelo-da-equipe.md).

## Safety: read this before you run it

> **Agents with a terminal can delete and change files on your computer.** Run them as a system user or in a container without access to what matters.
>
> - Confirmations ship **on** (`approvals.mode: smart` or `manual`), and the instruction files are protected. When nobody can answer, a dangerous command is **refused**.
> - The lists of denied commands (`deny`) compare text. They do **not** stop the same effect through a script or the file tools.
> - The reviewer is read-only **by instruction, not by sandbox**. `oc_run.py`, which runs OpenCode, is **not a sandbox** either.
> - For the external consultants (for example, `agy --settings`), `deny` blocks writes and command execution, **not reads**. Use a verified settings file and an isolated folder with only the approved material ([how](docs/coordenador.md)).
>
> What is a real boundary: [docs/seguranca.md](docs/seguranca.md). Before you turn any confirmation off, read [docs/modo-autonomo.md](docs/modo-autonomo.md).

> **Never publish evidence.** Receipts, transcripts, screenshots, `oc_run.py` outputs and session or Kanban databases can hold paths, names, tokens and customer data. The `.gitignore` here already excludes them. Keep it in your own repository and review every file before a `git add`.

## Quick start

**Read first:** this repository does not give you a team that is ready to run. The executor only writes code through `oc_run.py`, and that script needs a `preparar_oc.py` that we **do not publish**: you write your own. We also have not followed these steps on a clean Hermes.

**You need:** a subscription or key from an AI provider, a Git repository, OpenCode and, for the PR flow, a GitHub account with `gh` signed in on the reviewer profile. Keys stay in each profile's `.env` or login, never in the team's files.

### A) The profiles in Hermes

The templates use `anthropic` for the strong model and `openai-codex` for the reviewer, on purpose: that way the reviewer is from another family. In our team the reviewer is Claude, and the other family comes in on R2 cards. Swap in what you have: [hermes/providers.md](hermes/providers.md).

The leader and executor templates and the coordinator example turn OMH on and read `<USER_HOME>/.omh/skills`. Install OMH ([docs/tecnologias.md](docs/tecnologias.md)) or remove those lines.

```bash
# 1. Install Hermes (docs/tecnologias.md) and pick a provider
hermes model
# 2. Create the coordinator and the profiles of your first project (avoid --clone: it copies .env)
hermes profile create coordinator
hermes profile create lider-my-project
hermes profile create executor-my-project
hermes profile create revisor-my-project
# 3. Generate the files (first edit the PROJECTS list at the top of the script)
python hermes/render_examples.py
# 4. Copy config.yaml and SOUL.md from hermes/profiles/<profile>/ to <HERMES_HOME>/profiles/<profile>/
#    (the coordinator's come ready) and replace the <PLACEHOLDERS> that are left
# 5. Check the provider and the sign-in of each profile (repeat for all four)
hermes -p lider-my-project model
# 6. Take what you want from hermes/root/config.yaml into your root config.yaml.
#    If you copy kanban.dispatch_profiles, list YOUR profile names: a card for any other does not run
# 7. Create the board and pass --board in every Kanban call
hermes kanban boards create my-project
# 8. Start the gateway: the card dispatcher runs inside it
hermes gateway run
```

### B) What is left for the full team

Part A creates the profiles. The `SOUL.md` files and the skills point to the `team/` folder (`<TEAM_REPO>`), so also do this:

1. Copy `team/` into a Git repository of your own and set the variables of [caminhos.py](team/ferramentas/caminhos.py): `ORCH_TEAM`, `ORCH_LAB`, `ORCH_PROJECTS` and `HERMES_HOME`.
2. Write your own `preparar_oc.py` in `team/ferramentas/`. `oc_run.py` also imports `encerrar_processos.py`, not included, to clean up processes at the end: from reading the code, on Windows its absence becomes a warning in the receipt; on Linux and macOS the run breaks at the end.
3. Register the project in `team/projetos/<key>.toml`, starting from one of the two examples. Step by step: [docs/novo-projeto.md](docs/novo-projeto.md).
4. Generate the profiles: `python team/ferramentas/catalogo_por_papel.py --tudo --projeto <key>` is only a dry run; with `--aplicar` it writes, after a backup. `--tudo --desfazer <stamp>` goes back.
5. Install the other tools you want: [what each one does](docs/tecnologias.md) and [how they fit together](docs/integracoes.md).
6. Open the coordinator in the `hermes/infra-cwd/` folder and each leader with `team/ferramentas/abrir_perfil.cmd` (or `.sh`). Give the first goal to the coordinator and start with one small card.

`oc_run.py` only starts with an `opencode.json` that says what may be edited and run, in a worktree under `.worktrees/`.

## How we know whether the team improves

![Cycle of one change: measure, choose only one, write down the expected number and the limit first, run, read at the planned count and decide to keep, undo or leave open.](docs/ciclo-de-mudanca.en.png)

We change one rule at a time, with the expected result written first. What does not help goes.

**What card size changes**, in our own numbers (two projects, 23 to 27/12/2026). This compares small cards with large ones, not before with after:

| Product lines changed (without tests) | Approved at first review | Agent time per card (median) | Agent time per 100 lines |
|---|---|---|---|
| up to 300 | 67 of 79 | 34 min | 43 min |
| over 300 | 13 of 43 | 85 min | 10 min |

The small card passes more often, but each line costs more. **This does not show a gain in total time**, and part of the difference is easier work. A comparison with similar pages, not the same ones, is half done (29/12/2026): it will give a hint, not proof. No result yet.

**Why the aim is now 100 lines:** in one project, 04 to 29/12/2026, 127 of 147 cards under 100 lines passed at first review, against 38 of 66 from 100 to 300 and 20 of 99 above that. It is an aim, not a proven gain: our trial of 100-line cards in another project stopped at 5 of 9 approved first, and the mark was 7 of 10. [All the trials and their results](docs/melhoria.en.md#what-we-tried-from-28-to-30122026).

The method, its limits and a checklist to copy: [how we audit](docs/melhoria.en.md).

## Repository map

| I want to... | Go to |
|---|---|
| understand roles, cards and review | [docs/modelo-da-equipe.md](docs/modelo-da-equipe.md) and the rules in [team/nucleo/](team/nucleo/) |
| configure a profile | [hermes/templates/](hermes/templates/) (templates), [hermes/profiles/](hermes/profiles/) (ready examples), `hermes/root/` (root config) |
| register a project | [docs/novo-projeto.md](docs/novo-projeto.md), [team/projetos/](team/projetos/), [projeto_modelo.toml](team/papeis/projeto_modelo.toml) |
| read the agents' rules and skills | [skills/](skills/README.md), starting with [regras-da-equipe](skills/devops/regras-da-equipe/SKILL.md) |
| work as the coordinator | [docs/coordenador.md](docs/coordenador.md) |
| update the tools without breaking the team | [update window](docs/coordenador.md#9-janela-de-atualização-de-ferramentas) and [reference versions](docs/tecnologias.md#versões-de-referência) |
| know what each technology does | [docs/tecnologias.md](docs/tecnologias.md), [docs/omh.md](docs/omh.md), [docs/integracoes.md](docs/integracoes.md) |
| see the team's scripts | [team/ferramentas/](team/ferramentas/), explained in [docs/novo-projeto.md](docs/novo-projeto.md#ferramentas-de-teamferramentas) |
| see the diagram with every detail (in English) | [PNG](docs/arquitetura.png) · [SVG](docs/arquitetura.svg) · [draw.io](docs/arquitetura.drawio) |

The pictures on this page are also in SVG and draw.io, in the `docs/` folder.

## Before you copy

- **Not included:** credentials, memories, session and Kanban databases, logs, our local Hermes patches, the local subscription-route plugin, the private projects and several files that the skills and rules mention. Not all of them are marked "not published". Among the missing scripts: `preparar_oc.py`, `encerrar_processos.py`, `pre_revisao.py` and `portoes.py`. Where a rule says to run one of them, write your own or remove the step.
- **Names to change:** the profile `workshop` in the texts is the coordinator (`coordinator` in the examples). Its board is `infra`; change it with `ORCH_INFRA_BOARD`. `projeto-a`, `projeto-b` and the card ids are invented.
- **AI models:** the names are the ones we use on the date above. Replace them with yours.
- **Language:** almost everything the agents read is in English; part of the skills and rules is in Portuguese.
- **How far it was tested:** the examples only passed a dry run of the generator on an empty copy of Hermes. Try them on a new profile first.

## License and credits

MIT for our own material: [LICENSE](LICENSE). Third-party material keeps its original license and credits: [NOTICE.md](NOTICE.md) and [LICENSES/](LICENSES/).

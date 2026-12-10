# States and IDs across the surfaces

**an issue tracker, if you run one, may be PAUSED (keep a final dump in `<BACKUP_ROOT>/`, stop the containers, keep the volumes).** Kanban is the operational source (goal = the `MANDATO:` line and fronts of `PENDENCIAS.md` plus the card graph, `kanban-leader-cycle` "Objective GO"); the owning Obsidian vault records why, direction and decisions. Do not create or mirror records in tracker. Existing keys (`PROJ-63`, `PROJ-n`, `PROJ-n`) are labels only. A responding service or restored MCP connector does not lift the pause.

## IDs

| Object | ID | Source of truth | Who updates |
|---|---|---|---|
| Goal / priority | `MANDATO:`, fronts and Kanban card graph | `PENDENCIAS.md` and the explicit board | accountable leader or coordinator within the authorized objective |
| Execution unit | Kanban `t_xxxxxxxx` (+ `run`) | the project board's `kanban.db` | dispatcher (lifecycle); worker (heartbeat, handoff); owner (create, complete, reopen) |
| Link | explicit board + `t_…`; keep any legacy key as a label | Kanban and the owning vault where cited | whoever records the link |
| Integration (Git) | reviewed and integrated SHA in the card metadata/comment; record `origem → resultado` when they differ | the checkout's Git + card | owner, when integrating |
| Decision and reason | Obsidian note, citing the affected card or existing reference when applicable | vault | owner, at the four moments below |
| Session | Orca tab titled by role; `session_id` | Orca + `state.db` | owner |

## Human states (what the user needs to see)

The state names in bold are the labels `painel_equipe.py` prints, in Portuguese; they stay verbatim, with an English gloss in parentheses.

| State | Rule over Kanban | Historical tracker mapping (reference only; do not sync) |
|---|---|---|
| **em execução** (running) | `running`, heartbeat ≤ 15 min ago | Em andamento / Em teste |
| **sem sinal recente (verificar)** (no recent signal, check) | `running` with heartbeat > 15 min ago or no timestamp — lack of signal, not proof of a hang | Em andamento |
| **aguarda revisão** (awaiting review) | `review` | Em teste |
| **aguarda o responsável** (awaiting the user) | `blocked` with `block_kind = needs_input` **and** an owner declared for the user: the block reason (`blocked` event, `reason` field) starts with `[decisor: user]` | Esperando o responsável |
| **aguarda informação (responsável a confirmar)** (awaiting information, owner to confirm) | `blocked` with `needs_input` without that marker (includes the old blocks): information is missing, but the panel does not know from whom — neutral state | Esperando (confirmar o responsável) |
| **aguarda dependência** (awaiting dependency) | `blocked` with `block_kind = dependency` | A fazer |
| **bloqueio técnico** (technical block) | `blocked` with `block_kind = capability` or `transient` (missing capability or transient failure; not a hung process) | Em andamento + comment |
| **bloqueado (motivo a verificar)** (blocked, reason to check) | `blocked` without `block_kind` or with an unknown value (e.g. a card stopped by the failure limit, with no kind) | Em andamento + comment |
| **pausado** (paused) | `scheduled`: pause or waiting for a window (`schedule`); returns with `unblock` | A fazer |
| **em triage (ação do líder)** (in triage, leader action) | `triage`: 2nd block of the same kind (`block_loop_detected`); leaves as `kanban-leader-cycle` says (Pitfalls) | Em andamento + comment |
| **sem capacidade** (no capacity) | `ready` and the host's `running` cards already occupy `kanban.max_in_progress` | A fazer |
| **falhas repetidas** (repeated failures) | `ready` with 2+ consecutive failures (`consecutive_failures`); it is a failure count, not proof of a hang | Em andamento + comment |
| **na fila** (queued) | `ready` with a free slot (the dispatcher picks it up on the next 60 s cycle) / `todo` waiting for parents | A fazer |
| **feito** (done) | `done` (with a verdict from another family and the integrated sha in the metadata) | Entra (em uso) / Concluído |

`ferramentas/painel_equipe.py` applies these rules to all boards and shows them per project; `scheduled` and `triage` still show up in it as **na fila** (`sonda_triage.py` flags the triage caused by a pause).

## How the user is declared

Kanban does not record *who* should answer a `needs_input`. The panel only says "aguarda o responsável" when whoever blocks declares it in the reason itself, a native field: `kanban_block(kind="needs_input", reason="[decisor: user] <what to decide>")`. Only for a real question: a pause uses `schedule`, because the 2nd block of the same kind sends the card to `triage` (`kanban-leader-cycle`, Pitfalls; proof `ferramentas/sonda_triage.py` rc 0). The panel reads the `reason` of the last `blocked` event (read-only, same `mode=ro` connection) and requires the event's kind to be the card's current `block_kind`. With no marker, no event or an unreadable payload, the state is "aguarda informação (responsável a confirmar)". The panel only reads. The marker is a convention of whoever blocks; "declared for the user" serves triage and is neither authorization nor a decision made.

The free-text reason only appears with `--mostrar-motivo` (up to 80 characters, after hiding as `[oculto]` passwords, tokens, keys, e-mails and URLs with credentials; a heuristic, not a guarantee). The title (up to 60 characters) always goes through the same hiding. The JSON carries `so_owner_decide` (declared for the user; name kept for compatibility, it is not authorization) and `aguarda_informacao`.

## Record in the owning vault and Kanban (without waiting for a request)

Each owner maintains the Obsidian vault of their scope: the leader, in the toml's `[contexto].cofre`; the coordinator, in `<VAULT_ROOT>/InfraestruturaAgentes`. They write **without waiting for a request** at four moments:

1. **Milestone closed:** a card integrated, or a group of cards that delivers something.
2. **Decision or change of course:** a decision by the user or the team, an ADR or a scope change, with date, reason and the ID (`PROJ-n`).
3. **Stop:** a pause for a limit, end of session, before a reboot or `/new`.
4. **Block that depends on the user**, with the exact action needed.

What to write:
- In the state note (`[contexto].cofre_estado`), a short state: what is ready, what is missing and the next step.
- In the record note (`[contexto].cofre_registro`), a dated line with the card IDs and the SHAs.
- **Record by appending only, without reading the note first** (U-CONTEXTO item 9). A note that grows at the end (the infra's): `py -3.12 -I -X utf8 <TEAM_REPO>/ferramentas/registrar.py --nota <vault>/<cofre_registro> "<text>"`. A note whose record sits in a section in the middle (Project C `Progresso.md`, "Registro do site"): `patch` anchored on the section title, without reading the whole note. Read the record note only to look up history, and by excerpt.

Keep execution detail and evidence on the existing Kanban card, on its explicit board; do not copy whole card comments into the vault. Record relevant infra work without a card in the infra vault. The pre-pause practice of mirroring the four moments and checking `lastActivityAt` in tracker is historical, not a checkpoint requirement. Use the vault's dated note and the corresponding Kanban event where there is a card.

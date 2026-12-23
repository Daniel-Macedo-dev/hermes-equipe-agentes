# Team glossary

| Term | What it is | What it is **not** | Where it shows |
|---|---|---|---|
| **Profile** (Hermes) | identity + configuration + memory + skills + sessions, in one folder (`default` = root; `workshop`; `revisor-codex`) | not a process, does not multiply subscription quota, does not isolate the operating system | `hermes profile list` |
| **Session** | a conversation (one `session_id`) of a profile | not a permanent agent; closing the tab does not delete the session | Orca tab; `/status` |
| **Owner** (responsável) | a persistent session with a fixed role in a project (sole writer of the checkout, integrator) | does not execute long slices inside its own turn | tab "Hermes — <project>" |
| **Card** (Kanban) | durable unit of work: body = contract, `assignee` = profile, native states | not the product's goal (that lives in the MANDATO of the project's PENDENCIAS.md) | Panel 9119 → Kanban; `hermes kanban show` |
| **Board** | one Kanban board per project (`infra` for the coordinator, `projeto-a`, `projeto-b`, …) | has no dispatcher of its own: the dispatcher sweeps all of them | `hermes kanban boards list` |
| **Worker** | the process that executes **one attempt** of a card; temporary; its own session | not a resident "bot" | Panel 9119 → Kanban (active workers) |
| **Attempt (run)** | one execution of a card, with a `run_id`; a crash generates another attempt with the card's context | does not resend the prompt by anyone's hand | `hermes kanban runs <id>` |
| **`delegate_task` child** | a short subagent inside the user's turn; the result only comes back **between turns** | does not outlive the user; not for a long unit | the user's `⛓ N` bar |
| **Graph (OMH DAG / `dag-ulw`)** | dependencies and conditions **inside one delivery**, conducted by the user in a TUI | not coordination between projects; `omh_team` refuses to run inside a Kanban worker | OMH HUD |
| **Consultant** | opinion service from another family, tied to a task (request and verdict in a file + comment on the card) | does not dispatch or write code | tabs "Consultor …" |
| **Bot Mode** | a Hermes 0.22.5 profile feature (Bot Chat with an exact title, `message_agent` between bots). **Proven:** it exists in the code and the documentation, and it worked for a period (8 deliveries). It probably stopped because each TR5 session switch creates a new session without the "Bot Chat" title (PROPOSTA_CONSOLIDADA §3.7); validation V4 is pending. Using it in Orca: `hermes -p <profile> chat -c "Bot Chat" --create-if-missing` | not a K1 route; sessions named per project inside the same bot do not receive `message_agent` and mix the history (r6 §2.2) | — |

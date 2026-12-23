# Shared tools: agent infrastructure

This folder is the neutral cwd of the INFRA COORDINATOR (Hermes profile `coordinator`) and of on-demand infra consultants.
It belongs to no product. Put it anywhere (we call ours "Shared tools") and start the coordinator tab here.

## Start here (new session, no history)
1. The infra vault entry note, block "new session — start here". It lists the sources and the reading order.
2. State comes from those durable sources and from live state (Kanban, Git), NOT from chat history. Do not use `session_search` as a state source.
3. The next action comes ONLY from "Pendências vigentes" in the ESTADO VIGENTE block of the state note. Old handoffs, scripts and receipts are history, not pending work.

## Roles
- **Coordinator:** the shared core, profile/board creation, gateway, cross-project priorities. On an authorized objective it is the user's single point of contact; leaders escalate with `avisar_coordenador.py`.
- **Project leader:** profile `lider-<p>`, board `<p>`, own checkout, SOUL and memory.
- **Reviewer:** profile `revisor-<p>`, a fresh session that did not write the code (R2 adds another model family); gives the verdict only.
- **On-demand consultant** (Claude Code, Codex CLI, Antigravity CLI): gives an opinion and only reads. Does not dispatch, does not edit.
- **The user decides:** money, accounts, publication/push, real operation, priority, and the reversal of their own decisions. The user is not a messenger between agents.

## Rules
- Explicit board in every Kanban tool (`--board` / `board=`). The gateway filters the client's `HERMES_KANBAN_BOARD` and the default board is not the infra's.
- Routine results are published on their original Kanban cards. When a direct handoff is needed, batch related items for one recipient into ONE substantive `avisar_sessao.py --para <profile>` Kanban delivery. No second copy through the terminal, no receipt-only ping.
- Moving a tab in Orca changes neither SOUL, memory, cwd nor session.
- Never copy credentials, homes or histories between profiles. Never run `hermes auth status`.
- Local patches of Hermes live in a separate maintenance folder with a BASE file and the post-patch hash of each one.

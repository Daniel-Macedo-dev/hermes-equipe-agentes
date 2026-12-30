# Retrieve before you decide, new session, project pause, TR5 switch

## Retrieve before you decide

The team's preferences and decisions are recorded, but a leader that reads only the state file and the brief never meets them. Before you plan a visual or product card, write a card body, set a gate or approve a SHA, read these in order and name what you read in the card body or receipt (`Read: <file>, <date>`):
1. **Current decisions of the project:** the project vault's current-decisions note  and the `### standing rules` block under the MANDATO in `cofre_pendencias`. Global preferences: `<VAULT_ROOT>/InfraestruturaAgentes/Preferencias.md`.
2. **Research index of the project** when the card touches look, motion or a reference .
3. **Your own recall:** `memory`/USER.md is already in your prompt; `session_search` with the topic words finds earlier reasons; `omh_memory(action="recall", query=...)` returns records only if your profile runs `memory.provider: omh` with a store (`omh_memory(action="status")`). The coordinator's OMH store is not yours. An empty recall means "not stored here", not "no decision": rely on 1 and 2.
4. **Skills:** the `mapa-lider` skills (`skills_list` only when no line fits).

A screen card's release block names the current-decisions note, the research index and one guard line: "a green build, tests or a11y run is not visual quality; progress is the rendered page judged by the two blind judges".

**Recording a decision:** when the user states, or the coordinator relays, a preference or decision, write in the same turn one dated line with its source in the current-decisions note (edit the line it supersedes in place and mark it superseded), and in the standing-rules block if every card must carry it. A rule for all projects goes to the coordinator (`avisar_coordenador.py`) for `Preferencias.md`. Do not use `omh_remember` to share: it writes your own store.

## New session, new model or new harness

Read beyond the RETOMAR block; a model switch loses everything that is not in these files:
1. The top of `cofre_pendencias` down to its first `## HISTORY`/`## PAUSA` heading (`grep -n '^## ' <file>`): RETOMAR, MANDATO, standing rules, OWED, AUTO-DECIDED. Never `head -c` the whole file.
2. The current-decisions note and the research index.
3. `cofre_estado` and the last 20 lines of `cofre_registro`.
4. The brief and GO files the MANDATO names.
5. `kanban_list` and `git log -5`.

The first turn of a new leader session ends after `religar_inscricoes.py`, the release and the coordinator notice; successor cards, galleries and investigations go to the next turns or to subagents (a long first turn queues the wakes behind it).

## Session switch (TR5), full procedure

1. Trigger: the TR5 band (the `contexto_sessoes.py` alert reaches you through the coordinator as a card, or your own count) at a safe point: no integration half-done, no subagent running; cards may keep running.
2. Rewrite the RETOMAR block at the top of `PENDENCIAS.md`: `ORDERS: regras-da-equipe rev 7`, the MANDATO line, each front with card ids and state, what to integrate on each pending approval, the critical path, the open `[D]`. Rewrite, do not append: keep only what the next session must act on, aim at 15,000 characters, and move the rest in the same turn (the old text to a dated archive file whose first line says that nothing in it is an order). Then check by script that every card id in the new text exists on the board and that each open card is named.
3. Commit the vault; send `py -3.12 -I -X utf8 <TEAM_REPO>/ferramentas/avisar_coordenador.py --de lider-<p> "SESSION SWITCH ready: old=<your session id>; RETOMAR at <commit>"`; end the turn. Once "ready" is sent, the old session acts on no further wake. **The result of a `delegate_task` child comes back only to the session that started it,** so start no helper when the switch is near.
4. The coordinator opens the new session and records it in `abas.json` (see `docs/coordenador.md`, section Sessions); `avisar_sessao.py` and `contexto_sessoes.py` find you only through it.
5. The new session's first turn: `religar_inscricoes.py --board <b> --perfil lider-<p> --antiga <old>` (exit 1 = stop and tell the coordinator; your own id is in `$HERMES_SESSION_ID`, the old one in `hermes -p lider-<p> sessions list`), check by id, in one script, that every card not `done` or `archived` shows the new session in `notify-list` (a count of lines does not name the card that is missing, and that card would never wake you), send `"SESSION SWITCH done: new=<id>"` the same way, end.
6. **An event that arrives around the switch can be handled by both sessions.** Before the new session writes a comment, a body or the vault for it, read again the card's last comments and `git log -3` of the vault. A newer leader comment or commit that is not yours means that the old session acted: check its answers, add only what is missing or wrong, and do not post them again.

## Pause and resume of a project

Whoever closes or opens it; no new script.
- **Pause**, after `ESTADO: PAUSA` and `PAUSA_OK`: for each Orca workspace of the project (checkout, int and card worktrees) `orca worktree set --worktree path:<dir> --workspace-status todo --comment "PAUSADO desde <data>: <motivo>. Retomar: status in-progress + relaunch_from_manifest.sh"`. Close with `orca terminal close --terminal <h> --tab` only idle shells with no row in `abas.json` and no service, one at a time; never `worktree rm`.
- **Resume:** `--workspace-status in-progress --comment ""` on the same workspaces, then reopen only that project's tabs from `abas.json` with `bash <TEAM_REPO>/skills-base/orca-cli/scripts/relaunch_from_manifest.sh <tabId>` (a leader gets a new session: `orca-cli` `references/relaunch-after-pause.md`, first turn `religar_inscricoes.py`).
- A paused project keeps the SOUL text of its pause day: on resume run `py -3.12 -I -X utf8 <TEAM_REPO>/ferramentas/catalogo_por_papel.py --tudo --diff`, read its delta, then the "New session" list above.

---
name: mapa-lider
description: Use when a leader picks a skill. Situation to skill map.
version: 0.7.0
author: Hermes workshop
license: MIT
metadata:
  hermes:
    tags: [leader, skills, routing, map]
    related_skills: [kanban-leader-cycle, portao-especificacao]
---

# Leader map: situation -> skill

- First restate the user's request (if it is not in English) as ONE English task sentence and pick the skills from the lines below with it (OMH 7 has no `omh_recommend` tool and its skills are not in the prompt index; every one still loads by name with `skill_view`). If no line fits, `skills_list`; optional second opinion from the CLI: `omh --hermes-home "$HERMES_HOME" recommend --limit 3 "<English sentence>"` (it prints catalog ids, not skill names: `code-review` is `omh-code-review`; load only a name `skills_list` shows). Reply to the user in the user's language.
- Then find the matching line(s) below and open each skill with `skill_view` (bare name, no category).
- Woke on a card, verdict, SHA, BLOCK, crash, triage, coordinator answer -> `kanban-leader-cycle`
- Plan a phase, write or split cards, acceptance criteria, run fronts in parallel -> `portao-especificacao`, `design-doc`, `omh-plan`, `intent-driven-development`, `ulw-work`, `before-you-code` (the executor auto-loads it: do not pin; quote its six answers in the card)
- Vague request -> `ulw-interview`; high-stakes plan -> `ulw-plan`, `omh-adversarial-consensus`; decided refactor -> `omh-refactor-plan`; uncertain choice -> `omh-decision-prototype`; decision for the user -> `omh-decide`, `decision-questionnaire`
- The user asks to stress-test a plan -> `grill-me`
- Dispatch to OpenCode, executor brief -> `opencode-executor`; Orca tabs and worktrees -> `orca-cli`
- Screen, UI, design replica, match a reference, design tokens -> `design-md`, `claude-design`, `omh-frontend`, `ui-ux-pro-max-local-web` 
- Polish, premium feel, "it looks bad", animation or motion against a reference, award-level look -> `make-interfaces-feel-better`, `omh-visual-qa` (critique rubric and award weights in its `references/`), `claude-design`
- Before writing a visual card, open the matching design skills and name in the card body which skill drives which step (the assignee only uses skills it can load: pin or quote the checklist); no page-by-page CSS from memory.
- `kanban_create skills=`: 1-3 focused skills from the card's phase line(s), minus lane pins (`opencode-executor`, `sdlc-review`, the project delivery skill, the executor's auto_load) and what the `--tela` extract already covers (`nucleo/skills_por_tipo.json` `cobre`; tela-web: make-interfaces-feel-better, frontend-design, senior-frontend). Every pin is preloaded in full into the conductor and reviewer sessions. A suggestion, not a gate.
- Pin only what the assignee can load (`hermes -p <assignee> skills list`); `portoes.py --checar-pins --board <p>` checks a board. Never pin `opencode-executor` on a review card. Reviewers do not see `~/.omh/skills`: on a review card pin only the review set in `skills/reviewer` (`omh-code-review`, `omh-verification-gate`, `omh-visual-qa`, `omh-accessibility-audit`, `omh-failure-signal-audit`, `omh-security-safety-review`) plus the stack skill (site `senior-frontend` and `replica-diff`, Project E `ecc-criterios-revisao`, Project F `fastapi-review`, Project D `senior-frontend`).
- Process (SOFTWARE projects): card = goal + scope + done-when; the executor has OpenCode write while looking at the render; build + test suite once on the final commit; one reviewer pass on the diff plus one render at the project's screen sizes; approve -> integrate -> CI green -> done; if it breaks, a fix card; page scores by the two blind judges at page level (regras-da-equipe TR4, TR9).
- Process (non-software projects): follow the project's domain skill and plan for the shape of the work (batching, order, when to test); harness rules (permissions, review independence, the user's decisions) still apply.
- Check a rendered screen, screenshot, visual diff, before/after gallery -> `omh-visual-qa`
- Screen reader, keyboard, focus, contrast, a11y, WCAG -> `omh-accessibility-audit`
- Bug, failing or flaky test, crash, "it does not work" -> `systematic-debugging`, `omh-app-debugging`, `test-driven-development`; slow or leaking -> `ulw-perf`; hostile scenarios -> `ulw-qa`
- CI, build or pipeline broke -> `omh-build-failure-triage`
- Agent or worker stuck, looping, card parked with nothing running -> `omh-agent-debug`
- Review a diff, PR or executor code -> `omh-code-review`, `requesting-code-review`, `omh-failure-signal-audit`; merge conflict or bad commit -> `omh-git-workflow`; commit message or PR body -> `omh-commit-pr-authoring`; mechanical code rule (raw hex, empty catch) -> `ast-grep` (executor and reviewer only: pin it)
- Ready to merge or integrate, final acceptance -> `omh-verification-gate`
- Security, secrets, agent permissions, MCP -> `omh-security-safety-review`
- Slow query, schema, migration -> `omh-relational-db`; API, server, endpoint -> `omh-backend`
- Unknown repo or debt to rank -> `omh-codebase-onboarding`, `improve`, `omh-tech-debt-audit`
- Research with sources, compare tools, read web docs -> `omh-web-research`, `ulw-research` (deep, before a spec), `grounded-citations`, `navegacao-agentes` (403/paywall: `blocked-page-recovery`); current library version -> `registry-version-check`; investigation, counterpoint or consulting by another family -> Antigravity first, Codex only at critical gates or when agy fails (route R-B; kanban-leader-cycle, Efficiency and routes); Antigravity headless (`agy -p`, the user) is the default orchestrated read-only consultant, third-family reviewer and GPT stand-in, only through a verified silent-deny settings file in an isolated folder (`docs/coordenador.md`) (also a calibrated v4 visual judge since, `nucleo/rubrica_visual.md`); the Gemini web app and NotebookLM stay the user's by hand
- Vault note, record, pending list, documentation -> `obsidian`; tracker project plan -> `tracker-project-plan`
- Cut a release, tag, ship -> `omh-release-cut` (push and publishing: The user decides)
- Hermes config, profile, command -> `hermes-agent`; vet a new skill, repo or plugin -> `skill-scouting`
- Project domain skills: your project's auto-loaded skill (projeto-c-delivery, projeto-e-kanban-cards, entrega-projeto-d, projeto-f-leader-routines) holds its phase -> skill map, section "Phase -> skill map". Open that section when planning cards.

# Model routes and quota

## Route by task nature first; quota is not the trigger

- Sonnet implements and takes suitable delegations; Opus leads, designs and judges hard calls; Fable only where creative direction truly benefits.
- **Antigravity** (`agy -p` read-only, with a verified deny settings file and an isolated folder: `docs/coordenador.md`) is the default for independent read-only investigation, consulting, counterpoint and second reviews, and its attached verdict counts as the other-family approval for R2.
- **GPT/Codex** takes those only at critical gates (security, money, publication, irreversible), where agy cannot (web `--search`, images `-i`, `image_gen`), or when agy fails or its quota ends (route R-B: `codex exec -m gpt-6.3-astra -s read-only --skip-git-repo-check`; recipe and the `mxc` override in skill `codex`). Save the opinion next to the spec.
- Codex writes product code only after its integration is validated; until then infra code, tests and investigations. Spend Codex on the independent reviews that need it (the `revisor-<p>` lane, critical gates), never on busywork.
- Fable and consultants run as direct children: `omh_delegate_route` deep-work route on a `delegate_task` child, not an Opus child that runs `claude -p`. At first use check the child's session row shows `model=claude-fable-5-2`.

## Quota thresholds are contingency, applied without asking

- Before opening a batch of cards read Max with `echo /usage | claude -p --max-turns 1 --tools "" --output-format json` (no cost), Codex with `scripts/rollout_limits.py <rollout>` of skill `codex`, agy with `agy -p "/usage"`.
- Max week at 70% or more: move the remaining investigations and second opinions to Antigravity first (Codex only if agy is out); start no Fable run unless its own week is under 70%.
- At 90%: keep the critical path and `schedule` the rest with `pausa: cota Max`.
- Codex at 25% or less left: keep it for cross-family reviews.
- After a plan change, measure the new limits from real use. Never touch API credits, Extra Usage or another account.

## Efficiency

- Report results as structured `metadata` on `kanban_complete` (commit SHA, base, checks run) instead of narrating them in comments.

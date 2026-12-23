# Tests: each check covers a risk or contract

**Process:** TR9, one text for every project, in `contrato_cartao.md` (paragraph "Process").

| Check | Risk/contract it covers | When it runs | Reuse the evidence? |
|---|---|---|---|
| Focal tests of the touched files | local regression | inside OpenCode's loop, while it writes | not applicable |
| Build + full test suite | interaction between modules | ONCE, by the executor, on the final commit | yes at review; again at integration only if the base changed |
| Lint/types/guard (`ruff`, `basedpyright`, `commit_guard`) | mechanical errors, secrets | with the build + suite run, and at integration | no: cheap, always run at integration |
| Independent review (R2 adds another family) | the implementer's reasoning error | one pass on the diff + one render at the project's screen sizes | yes, if `sha256(patch)` is equal; if it changed, a focal review of the delta |
| CI on the integrated commit | the integrated tree builds and passes | after integration | no: green CI = done; red CI = a fix card |
| Resumption (crash + new attempt) | duplicated effect, old owner | once per change in the dispatch mechanism | yes (rehearsal `t_xxxxxxxx`) until the Hermes version or the Kanban config changes |

No mutation runs, no probe rows, no per-round reruns (TR9).

Rule: rerun only with a written justification (what changed since the previous evidence). The project's mandatory checks (`projetos/<p>.toml → validacao`) are never waived.

**Full suite on the host:** at most 2 full product suites run at once on the whole host (13 cards in parallel made vitest time out at 5 s on files outside the diff and froze the gateway). Every full suite (`npm --prefix web run check`, `run test`, full vitest) goes through `py -3.12 -I -X utf8 <TEAM_REPO>/ferramentas/vaga_suite.py [--rotulo <card>] -- <command>`: it waits for a free slot (a progress line every 30 s), runs the command, releases the slot and exits with the command's code. **Exit 75 = host busy for 45 min, not a red test:** wait and run again; never report it as a test failure. Focal runs (one test file, `vitest run <file>`, `pytest_seguro.py <files>`, typecheck, lint, build) are not throttled. `preparar_oc.py`, `pre_revisao.py` and `rodada.py` already do this; `vaga_suite.py --status` shows who holds the slots.

# Integrate and merge: detail

## Checks before writing (one command block)

```
cd <checkout> && S=<sha>
sha256sum <toml> | cut -c1-12            # == contrato
sha256sum TAREFA.md                       # == tarefa_sha256
git rev-parse HEAD                        # == base (local flow)
git rev-parse wt/<id>                     # == S
git cat-file -e $S^{commit}
git -C .worktrees/<id> status --porcelain # empty
git status --porcelain                    # empty
git merge-base --is-ancestor HEAD $S && echo ff   # local flow
git diff --name-only <base> $S            # contained in the allowed paths
```

If anything diverges, do not integrate: comment the field, the reviewed value and the current one, and ask for a new review. `compileall` creates `__pycache__/`: check `.gitignore` covers it (`git status --porcelain --ignored`) before claiming a clean checkout.

## PR flow (TR11)

For repositories whose default branch requires a pull request (a GitHub ruleset with required status checks; Project D: PR required, 0 approvals, required checks Backend/Frontend/E2E, auto-merge and delete-branch-on-merge on). The reviewer's approval is recorded on the Kanban card; GitHub needs no approving review. **Since the leader is out of this path:** `revisor-<p>` runs steps 1-2 itself (`nucleo/revisao_integracao.md`, "PR flow"), and the native `completion_contract` holds `kanban_complete` until the required checks are green on the exact head. Each `git`/`gh` command is its own plain call (no `&&`, pipe, variable or wrapper: the OMH PR-delivery guard refuses a forge command it cannot read).

1. **At review start** (the writer, right after its final commit, where the project toml has a SEND step in `[papeis.executor].entrega`, an option on trial; else the reviewer, who also sends what the writer could not; you only if it was missed): `git -C <checkout> push origin <card branch>`, then `gh pr create --repo <owner>/<repo> --base <default> --head <card branch> --title "<card title>" --body "Kanban <t_id>; base <base>"`. Comment `PR <n>` on the card. CI runs during the review.
2. **At approval** (reviewer), after the R2 guard (R2: `AGY-VERDICT <path>`, `CODEX-VERDICT <path>` or `BOTH-OUT` comment, then `INTEGRABLE=yes`): check `gh pr view <n> --json headRefOid` == `S` (a newer push means the reviewed SHA is not the PR head: ask for a new review), then
   - required checks on the repo: `gh pr merge <n> --repo <owner>/<repo> --auto --merge --match-head-commit <S>`: GitHub merges with a merge commit when the required checks pass;
   - no required checks: `gh pr merge <n> --repo <owner>/<repo> --merge --match-head-commit <S>`, at once.
   The reviewer completes the card once the PR shows `MERGED` (TR9: no extra hold for the leader).
3. **Your exceptions.** A required check fails (`gh pr list --state open`, `gh pr checks <n>`): auto-merge stays pending and nothing merges; open a fix card on the same branch, or send the card back if the failure is its own. **CI red after the merge:** a fix card (TR9). R2 parked (`scheduled`, or `needs_input` on a goal-mode card) for a cross-family verdict: record it (`AGY-VERDICT <path>` / `CODEX-VERDICT <path>` comment, or `hermes kanban attach <card> agy_verdict__<model>__<sha12>.json` / `codex_verdict__<model>__<sha12>.json`), run the R2 guard, arm as in step 2 on `INTEGRABLE=yes`, then `unblock`; the reviewer's next run waits for the merge and completes. The reviewer completes the card only once the PR is `MERGED`, so children start from a `main` with the parent's code. A conflict: `git merge origin/<default>` in the card worktree (no rebase: the branch is already published) and request a new review.
   **After each merge, read `mergeable` of the other open PRs, the approved ones too** (`gh pr list --state open --json number,mergeable`). In the first seconds GitHub answers `UNKNOWN`: that is no result, ask again.
4. **Local checkout (yours, not the reviewer's: its deny list forbids merge/pull/checkout and the leader is the checkout's single writer).** The merge lands only on GitHub, and new card worktrees are cut from the checkout's HEAD. Before you cut new cards or read their BASE: `git -C <checkout> fetch origin`, then `git -C <checkout> merge --ff-only origin/<default>` (never reset or force); then cleanup of merged cards.
5. **Proof that exists only on GitHub** (a manual workflow run that the card leaves to you): run it after the merge, not before, because it must run the merged code. First read the workflow on the default branch and its switches (`gh variable list`, Pages state) to be sure that the run publishes nothing that is not authorized. Then `gh workflow run <file> --ref <default>`, `gh run list --workflow <file> --limit 1 --json databaseId,headSha,status` (`headSha` == the merge commit), and one background `gh run watch <id> --exit-status` with `notify=true` that also covers the CI runs of the merge, because no card event reports the end of a remote run. The proof is the artifact opened and checked, not the green run; only then write the link in the spec and on the card.
6. Receipt comment (reviewer or you): PR number, reviewed SHA `S`, merge mode (auto or immediate) and, once merged, the merge commit.

A merge that deploys or publishes (e.g. a Pages site) follows that project's publish gate (TR2) and is **not** armed by the reviewer: only a project that declares `fluxo_integracao = "pr"` and has no publish gate gets this flow (example: `projeto-b`; the shared default is `papeis/padrao.toml` `[fluxo_pr.revisor.config]`, a project turns it on with `fluxo_integracao = "pr"` in its toml); a MANDATO `LIMITS` line or a later order of the user's can keep integration local (e.g. Project C integrates only into a LOCAL `int/refazer` and pushes nothing).

## Local flow

For repositories with no GitHub PR route, or where the project chose local integration.
- G-2: `git merge --ff-only $S`; confirm `git rev-parse HEAD == $S` and `HEAD^{tree} == $S^{tree}`. Only here is SHA identity declared.
- G-5: after a pure ff with equal trees, quote the card's `.oc/pre_revisao.json` (`head == $S`, `ok: true`) instead of rerunning: same tree, no new signal. Run the toml's exact commands yourself, with exit codes, only when the integration is not a pure ff, the receipt is missing or red, or the toml commands changed after it. Run the literal `python -I -B -c ...` even when the worker ran the per-file equivalent.
- A red full suite is classified, not rerun whole: `nucleo/revisao_integracao.md` (the `pre_revisao.py` classes; never "passed on retry").
- Push of the integration branch where no limit stands: routine, after the receipt.

## Push and authorship

Author and committer: the human maintainer's Git identity, no Claude or Codex author or co-author (no `Co-Authored-By` trailer or "Generated with"). Before any push, scan the diff for secrets (common API-key prefixes, `Bearer`, `password=`, `api_key=`, `.env`) and check authors with `git log origin/<branch>..<branch> --format='%an|%ae|%cn'`. No `--force`, history rewrite, tag, release, PR to an upstream or new repository, and no merge to `main` outside the PR flow or an agreed order. The card's worker pushes only its own branch, and only by the toml's SEND step. Scan each commit (`git log -p origin/<default>..<branch>`), not only the final diff: a real name, number or secret that a later commit removed still enters the history of the default branch with the merge.

## Cleanup after integrating

With the SHA in the target (`git merge-base --is-ancestor <sha> <target>`, or an empty `git diff <integrated> <branch>` on the card's paths after a cherry-pick): end those of the HANDOFF's `claude_pids` whose command line still belongs to this card (parent `opencode.exe`; they hold the worktree; the list can include other runs' processes and Windows reuses PIDs), `git worktree remove .worktrees/<id>`, `git branch -D <card branch>`. Each worktree is an Orca item and takes disk. In PR flow GitHub deletes the remote branch on merge.

Right after the card completes, the worktree can already be gone or half removed: `worktree remove` says that its `.git` does not exist, or `branch -D` says that the branch is still used by it. Do not force and do not delete the folder recursively: run `git worktree list` again, and once the entry is gone, `git branch -D <card branch>` and `rmdir .worktrees/<id>` (it refuses a folder that is not empty, so nothing unseen is lost).

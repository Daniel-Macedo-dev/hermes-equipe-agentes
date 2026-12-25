# skills/reviewer: reviewer-only skill copies

These are adapted copies of review skills from the Oh My Hermes pack (https://github.com/rlaope/oh-my-hermes, MIT, Copyright (c) 2026 oh-my-hermes contributors; license text in `LICENSES/oh-my-hermes-MIT.txt`, notice in `NOTICE.md`). Why copies: the reviewer profile does
NOT load the full OMH skill folder (keeps its catalog small), but a reviewer card kept asking for these skills, so they are mounted
as a separate folder.

**Mount this folder ONLY on reviewer profiles** (`skills.external_dirs` of `revisor-<project>`; the renderer adds it from
`team/papeis/padrao.toml`, key `skills.external_dirs+`). Hermes refuses a skill name that shows up twice across skill dirs, so never add
it to a leader or executor profile that already loads the OMH folder.

Each folder is the upstream folder (references included) with one local adaptation: the frontmatter `description` is shortened and the original trigger text is moved inline into the body of `SKILL.md`. Upstream version used: OMH 5.0.3 (tag `v5.0.3`, commit `27aa09f`). The team now runs OMH 7.0.0, whose installed skill bodies differ from these copies; the copies were left as they are, so the hashes below still match. To refresh, re-copy from your OMH install
(`<USER_HOME>/.omh/skills/...`) and repeat that adaptation; do not edit anything else here. Since OMH 7.0.0 the upstream `SKILL.md` carries `fallback_for_tools: [skill_view]`: also delete that line in the copy, or the skill disappears from the reviewer's index. The 5.0.3 copies still name `omh-design-quality-gate`, which OMH 7.0.0 merged into `omh-visual-qa`.

| skill | SKILL.md sha256 (at export time) |
|---|---|
| omh-accessibility-audit | `b053cba4e25806bcbaa712c11311b145021b421db0b7d2cffc6fbcb04f409500` |
| omh-code-review | `61197abfed7738625336594181f7c4d8626774bb297809f42c645f12a287b029` |
| omh-failure-signal-audit | `5ac3f4f0f45b7397c6cb99d4937900065cd9e2208fd181f248b1b4322e42941a` |
| omh-security-safety-review | `c6fe6edc0dd4658bccbb752479c74c419faa538f72de600e4a1851c2366d46aa` |
| omh-verification-gate | `34b555164e4c50312679788af15a475e59e56b6ba80b10f2ad883b0ad2181d6b` |
| omh-visual-qa | `550b8e7ef4a96f6d7f2f7b530135ce5e982877bf19345a5fc21c1e7f9663a3fe` |

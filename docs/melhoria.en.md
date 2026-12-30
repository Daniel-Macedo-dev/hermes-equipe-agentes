# How we audit, and how to know if the team is improving

> Portuguese (original): [melhoria.md](melhoria.md).

## How we audit, in short

- **Each task is a card** on the Kanban board, with its acceptance written down. The runs, the verdict and the commit are recorded.
- **The reviewer is never the writer:** another profile, in a new session, checks the evidence on the exact commit. Only a serious finding returns the card ([the path of one card](#how-one-card-is-audited-from-evidence-to-verdict)).
- **A risky change** gets a [second look](#second-look-by-another-model-family) from another model family.
- **We count [five numbers](#the-five-numbers)**, taken from the board and from Git, and [compare](#how-to-compare) cards of similar size.
- **We change one thing at a time**, with an expected number and a way to undo it. What does not help goes.
- **The reading** is requested by the person responsible; the coordinator counts on the board and in Git and checks against the notes.
- **Where we are** (two projects, 23 to 27/12/2026): 80 of 122 cards approved at first review; up to 300 lines, 67 of 79; above that, 13 of 43 ([details](#reading-of-27122026-by-card-size)). We cannot say we are above average. After that came the [trials of 28 to 30/12](#what-we-tried-from-28-to-30122026).

Changing a rule, a model or a tool without counting the effect is guessing. This is the method: few numbers, from the board and Git, one change at a time.

## The five numbers

| Number | How to count it | What it is for |
|---|---|---|
| **Approved at first review** | cards approved with no `changes_requested` ÷ cards that got a verdict | the executor understands the card and tests what it delivers |
| **Returns per card** | total `changes_requested` ÷ cards that got a verdict | size of the rework (one card returned 4 times weighs more than 4 returned once, and the approval rate does not show it) |
| **Agent hours per card** | sum of executor and reviewer run time on each finished card, without runs cut off by the plan limit; median and mean. Leader and coordinator hours are not counted, nor is the time a card sits parked | time spent. If the mean rises and the median does not, a few cards are very expensive |
| **Fixes after merge** | of the pull requests merged in the period, how many were later fixed for something they brought in themselves | what the review let through |
| **Share of work that is fixing** | fix pull requests ÷ merged pull requests | how much of the effort becomes new product |

Where the data is:

```bash
hermes kanban --board <project> list --json      # the cards
hermes kanban --board <project> show <id>        # events: change requests and approval
hermes kanban --board <project> runs <id> --json # each run: profile, outcome and duration
gh pr list --state merged --limit 500 --json number,title,mergedAt,files   # check the list did not stop at the limit
```

"This pull request fixes something that one brought in" is a reading, made by a person or an agent over the diff. Write down who read it and how sure they were, and give two numbers: the sure one and the one with doubtful cases. Recently merged pull requests have not had time to show a defect.

**Cost, if you want to track it.** Tokens of the executor, reviewer, leader, the program that writes the code and the helper calls (such as context summaries), times each model's public price, divided by the cards reviewed and finished in the period. The coordinator is counted separately. On a subscription this is not money paid: it only compares periods. Our first figures were too low because they left out the summary calls and used old prices.

## How one card is audited, from evidence to verdict

![Path of one card: card, run with tests, review in a new session, second look on risky changes and merge, with what is recorded at each step](caminho-do-cartao.en.png)

1. **The executor delivers with proof.** It runs the tests on the final commit and, for each acceptance line that describes a behaviour, names its proof: an existing test, the result of a command, a temporary test, a screenshot or `file:line`. A new permanent test stays only when it catches a fault the executor can name and no other test catches. Money, dates, permissions, saved data and migrations always keep theirs.
2. **A separate session reviews.** A different profile from the writer, read-only, on the exact commit. The executor's summary is a claim to check, not proof. The reviewer reads the diff, compares each acceptance line with the evidence and, for a screen, looks at the screen. It does not rerun the whole suite; where there is CI, it must pass before the merge.
3. **There is one verdict.** What returns a card is defined in [the team model, section 4](modelo-da-equipe.md#4-revisão-e-integração-r1--r2) (in Portuguese). A suggestion does not return it; neither does a missing piece of proof alone, when the reviewer's own check shows the product is right.
4. **Each finding can be reproduced:** the case (input or state, observed and expected), where it is, the smallest fix and how to check it. The report ends with what was not checked.
5. **A returned card is the same card.** The next round checks the finding and what changed since the last verdict. After the second return there is no third full round: the leader decides.

**To audit the audit,** take an approved card and check three things: the verdict did not come from the writer; it names the same commit that was merged; the evidence it cites exists.

## Second look by another model family

It is another opinion on the same commit, required on risky changes. Since 29/12/2026 its verdict is advice: the other family has to read the commit, our reviewer checks each finding, and only what our reviewer confirms as serious returns the card. A project that handles real money still needs the other family's approval. When it applies and what happens without quota is in [the team model, section 4](modelo-da-equipe.md#4-revisão-e-integração-r1--r2) (in Portuguese).

For the audit it also measures the reviewer: record the commit, the family and the number of serious findings. On four of our already merged changes (December 2026) it found 5, 4, 2 and 0. Too few to be a rate. On 23/12 at 10:12, 29 pull requests merged since the day before were still waiting for this look, so we do not claim that defects went down.

## How to compare

![Cycle of one change: measure, choose one, write it down, run, read at the planned count and decide to keep or undo](ciclo-de-mudanca.en.png)

1. **Group cards by the start of the writer's first run.** Each card then belongs to the rules it was born under.
2. **One change at a time.** With two together you cannot tell which one worked. Start with removals: taking out a check that finds nothing is the cheapest gain.
3. **Before turning it on, write down** (in the project notes): what changes, the expected number, **how many cards or pull requests will be read** and the limit that makes you go back.
4. **Every change has a written undo:** the backup file, the commit to revert.
5. **Read at the promised count.** Do not restart the count with each new change, and do not stop early because the start was good.
6. **Quality and time together.** A change that buys speed with more defects goes back.
7. **Before removing a check, look for a native option** that keeps what it finds and drops the rest. Example: run only the tests linked to the changed files (`vitest --changed`) and leave the whole suite to CI.

## Cautions when reading

- Small groups (20 to 50 cards) vary a lot by themselves: a difference of a few points says nothing.
- Smaller cards improve every number. Compare cards of similar size and type.
- If the definition of what returns a card changed, the approval rate goes up without the code getting better.
- After switching models, check in the new sessions which context window they got. A smaller window makes a session summarise itself in mid-work and read again what it had already read.
- **There is no fair market average** for "approved at first review": each team counts in its own way, with cards of another size. The two nearest outside figures we found are about 70% and 73% (December 2026), measured differently; ours is ordinary. Compare the team with itself.

## Example (one project, three periods in a row)

A: 18/12 to 22/12/2026 06:36. B: 22/12 06:36 to 18:30. C: the first 50 cards from 22/12 18:30.

| Period | Cards with a verdict | Approved first | Returns per card | Agent hours per card (median / mean) |
|---|---|---|---|---|
| A | 46 | 59% | 0.65 | 0.78 / 0.92 |
| B | 27 | 30% | 1.37 | 1.55 / 2.22 |
| C | 50 | 76% | 0.32 | 0.68 / 0.80 |

Period C beats A on all three numbers. Part of the gain, though, came from smaller cards, and the definition of what returns a card changed along the way: the table alone does not prove which change did what. That is why each change has its own count. Some stayed (one single definition of what returns a card; the executor naming the test that proves each acceptance line). Others were removed for giving no gain: telling the agent to read the card again and warning that the search through the end-to-end tests did not mean running them locally (22/12), and writing the expected results before the code (23/12: followed in 3 of 5 cases, the agreed minimum was 4). Before that, on 18/11, removing process checks gave the clearest gain so far, seen in two projects.

## What we tried from 28 to 30/12/2026

Two projects. Where a mark is given, it was written before the trial started. "Approved first" means approved at the first review.

| Change | Result | Status on 30/12 |
|---|---|---|
| Cards cut to 300 lines (one project) | 2 of 8 approved first; the mark was 8 of 10. About 48 agent minutes per 100 lines; the limit was 21 | mark missed; replaced by the next line |
| Cards of about 100 lines, stop at 200 (same project) | 5 of 9 approved first; the mark was 7 of 10. Three of the four returns came only from the second AI family | mark missed; the size stays as an aim, for the reason below |
| The second family advises, our reviewer decides (same project) | 7 of the first 8 approved first (mark: 7 of 10). In 3 of them the old rule would have returned the card; 4 had no second reader, because the quota was out | adopted, except with real money. We still have to look for defects one week after the merges |
| Three review rules: a small first card; only a serious finding holds a card; the leader decides after the second return | in one project, 9 of 15 small cards approved first and 21% of agent time spent on returns; the mark was 15% (with 2 cards that were split and archived: 9 of 17 and 34%) | kept by decision of the person responsible; the count does not prove that they help |
| The writer reads the CI of its own pull request | first reading, one project: 27 of 28 cards had green CI when they asked for review; median of 15 minutes from pull request to review request | on trial, no verdict |
| Fewer permanent tests | 2 old cards run again, 12 runs: 330 to 241 test lines, and no deciding check failed | in use; too early to say it is safe on real cards |
| Writer with medium effort instead of high | two cards came back for behaviour that the card stated, which was the limit written before | undone: high stays |
| Test database that does not wait for the disk, in CI | 15.2 minutes with it, 15.4 without (5 runs each) | no gain; it stays as an option |

**By size, 28/12 22:18 to 30/12 00:06:** up to 300 lines, 68 of 92 cards approved first; over 300, 3 of 15. Here size is the lines that the card added to the product, so do not join these numbers with the table below.

**Why the aim is 100 lines.** One project, 04 to 29/12/2026: under 100 lines, 127 of 147 approved first (86%); 100 to 300, 38 of 66 (58%); over 300, 20 of 99 (20%). This shows that small cards pass more often, not that cutting a big card in pieces makes the whole faster. Several of these changes ran on the same days, so no line above isolates one cause.

## Reading of 27/12/2026, by card size

Two projects, cards merged from 23/12 04:42 to 27/12 16:00, with a verdict and at least one product line. Product lines = lines of code and CSS added plus removed, no tests or documents. Agent minutes = all executor and reviewer runs of the card.

| Size | Cards | Approved first | Returns per card | Agent minutes per card (median / mean) | Agent minutes per 100 lines |
|---|---|---|---|---|---|
| up to 300 lines | 79 | 67 (85%) | 0.20 | 34 / 46 | 43 |
| over 300 lines | 43 | 13 (30%) | 0.86 | 85 / 111 | 10 |

- **The small card passes more often and ends sooner, but each line costs more**, because every card pays a fixed price (read, prepare, test, review). This does **not** show a gain in total time.
- **Part of the difference is easier work:** many small cards are fixes, and most large ones are screens.
- **Size is measured afterwards:** a returned card grows while it is corrected.
- **Comparison half done (29/12/2026):** similar pages, not the same ones. The page cut in 3 slices is finished; the pages grouped in one card had not started. Other changes came in during it, so what comes out will be a hint, not proof. There is no result yet.

## Reading of 23/12/2026, by card size

Product lines = lines added plus removed in the merged pull request, product code only (no tests or documents). Hours = median per finished card.

| Size | 18/12 to 22/12 06:36 | 23/12 04:42 to 15:20 |
|---|---|---|
| up to 300 lines | 16 of 21 at first review (76%) · 0.33 returns · 0.68 h | 35 of 40 (87.5%) · 0.12 · 0.49 h |
| over 300 lines | 3 of 14 (21%) · 1.43 · 1.45 h | 3 of 12 (25%) · 0.83 · 1.17 h |

- **The ordinary card got better; the large one, little.** Large cards come back fewer times but still mostly fail the first review. Ten of the twelve rebuilt a whole page: 2 of 10 passed first, against 36 of the other 42 cards.
- **Part of the overall gain is size:** 14 of 35 cards were over 300 lines before, 12 of 52 after.
- **After the merge** (one reader, moderate to low confidence): of 215 pull requests from 01 to 23/12, 26 (12%) fixed something another one in the period had brought in; 41 (19%) with the doubtful ones.
- The [cautions above](#cautions-when-reading) apply: it is one project only, and several changes landed on the same dates, despite the one-at-a-time rule.

## Checklist to copy

The method above as a list.

```text
BEFORE TURNING A CHANGE ON
[ ] What changes (one thing)
[ ] Expected number
[ ] How many cards or PRs will be read
[ ] Limit that makes you go back
[ ] How to undo it (backup file, commit)

ON EVERY CARD
[ ] Acceptance as lines that can be checked
[ ] A proof named for each line (test, command result, screenshot)
[ ] Commit and test results in the review request
[ ] Reviewer is not the writer: new session, same commit
[ ] Returned only for a serious finding, with case, place and check
[ ] Risky change: another model family, or noted for later

AT THE READING
[ ] Read at the promised count
[ ] Group by the start of the writer's first run
[ ] Compare by size
[ ] Same return rule in both periods? If not, say so
[ ] Did the PR list come back whole?
[ ] Decision written: keep, undo or still open
```

| Period | Change under test | Size | Cards with a verdict | Approved first | Returns per card | Hours (median / mean) | Cost per card | Fixed after merge (sure / with doubtful) |
|---|---|---|---|---|---|---|---|---|
| __ to __ | before | up to 300 lines | | | | | | |
| __ to __ | before | over 300 | | | | | | |
| __ to __ | after | up to 300 lines | | | | | | |
| __ to __ | after | over 300 | | | | | | |

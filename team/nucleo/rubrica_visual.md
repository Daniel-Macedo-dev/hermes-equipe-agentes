# Visual rubric v4

- **Scope:** page-level judging only (public pages, both widths). It replaces §1–3 of v3.1 for that use. It adds no per-card check, receipt, wait or script that an agent runs each round (team rule TR3). The packet is built by the capture step that already exists, and each judge makes one pass per page.
- **Validated on:** 21 CAL-AW award anchors, blind, 2 judges × 2 widths × 2 sessions. Spearman vs award tier is 0.82–0.83, against 0.10–0.33 for v3.1 on the same pages. 2–7% of winner cells carry a blocking defect, against 95–98% of winners failing a v3.1 gate. A round takes 2–3 min, against 6–10 min. Numbers and limits are in `RESULTADO.md`.

## 1. What changes from v3.1, and why

| v3.1 item | v4 | why (evidence: `RESULTADO.md` §1–§3) |
|---|---|---|
| F1–F12 hard gates: any failure = rejected | **Four Awwwards axes** (Design 40, Usability 30, Creativity 20, Content 10) plus **4 blocking defects** that cap the page at 6.4 instead of rejecting it | The award winners failed gates as often as the controls did (95–98%), so the gates did not discriminate. Both judges classed most of the failures as capture artefacts or as items that do not fit award-level sites. |
| F3 bug-like | **B1**, confirmed in a 1:1 *settled* frame. Seams, loaders, consent boxes, repeated sticky headers and mid-transition frames are logged as `capture` and are not defects. | Fable classed F3 as stimulus on all 7 anchors where it had failed it (plus one T and one D on top); astra on 6 of 8 (the other 2: D). |
| F4 placeholder | **B2** (unchanged in substance; the "one notice per page" counter is dropped) | Both judges: keep. |
| F2 / F5 / F1 | Folded into **Design**. F2 survives as **B4** only for essential text. | They describe craft quality, not a reason to reject. |
| F6 ≤ 2 families, F7 ≤ base + 2 hues | Folded into **Design** as "control, not counts" | Both judges: rubric error (R). Extrafazant (F6, F7) and Grail (F7) failed these on counts. |
| F8 composition | Folded into **Design**, plus **B3** for real overlap or overflow | F8 failures were mostly stitched-frame repeats (S). |
| F9 hero: h1 + value sentence + button-form CTA | **Usability:** "a visible way forward: button, nav or scroll cue". The button rule moves to the product brief (§5). | It was the most frequent failure. Fable classed 4 of its F9 failures as R and 3 as S; astra classed all 7 as R. Brand and studio winners do not use a button CTA in the first screen. |
| F10 "AI pattern" | **Creativity:** "generic / template look", judged on authored decisions. Serif, cream, rules, cards, arrows and uppercase labels are never generic on their own. Placement on the ladder below L3 = generic. | Both judges proposed this rewrite. Under v3.1, type used as a 3D scene (Santal), a colour and lettering system (Later) or a film mask (Bulletproof) all counted as "a font / a colour panel / the logo". |
| F11 presence (image share ≥ 20%, product screen by fold 2, no scroll-reveal, footer wordmark) | Folded into **Creativity** and **Content**. The product-screen clause moves to the product brief (§5). | Astra classed all 8 F11 failures as R and Fable 6 of its F11 failures as S. Blank or loader heroes made the pages "read empty". |
| F12 reads as an app | Moves to the product brief (§5) | It is a brief requirement for our site, not a quality criterion (astra: drop; Fable: keep, scoped to our pages). |
| First-fold cap (Q1 "belongs only to this product", Q2 "swap for another app in the same category", Q3 "stop a feed") | **Dropped as a cap.** Specificity is scored inside Creativity and Content. | Q2 is meaningless outside one narrow category, and Q1 counted type and colour treatments as "none". Both judges: rewrite or drop. |
| Anchors 0–10 with 8 = our own case-study frames; pass ≥ 7.5 | **The Awwwards jury scale** (HM ≥ 6.5; SOTD 7.24–7.73 in our sample) and a **ladder of 3 labelled award pages** | The published SOTD jury scores for our anchors are 7.24–7.73 (Awwwards pages read). So v3.1's pass mark of 7.5 and its "8 = reference" anchor sat above most real Sites of the Day. |
| Side-by-side vs our reference frames (−3…+3) | **Ladder placement** vs L1 (SOTD), L2 (HM), L3 (nominee) on role-matched frames | Pairwise and reference-anchored judging is better supported for MLLM judges than absolute scores (`RESULTADO.md` §2). It costs one rung label per page. |
| Stimulus: one stitched page up to 9000 px, reduced motion | **Page packet** (§2) | Claude's high-resolution tier caps the long edge at 2,576 px, so a 1440×9000 page reaches the judge at about 29% of its size. That is the "about a third" both judges reported. Black or loader heroes came from reduced-motion captures. |

## 2. Stimulus: the page packet (built by the capture step, no agent work)

Per page, for each width:
- **1440:** `P1` = the settled first screen (normal motion, about 6 s after load, consent dismissed) at 1:1 + one scroll frame at about 25% of the page at 1:1 + the full page downscaled to 300 px wide, labelled **MAP ONLY**. `P2` = scroll frames at about 55% and 85% at 1:1 + four motion thumbnails (t ≈ 1.5 s, 3.5 s, 6 s, and after one scroll).
- **390:** one image: the settled first screen + four scroll frames at CSS 1:1 + three motion frames.
- Every packet image stays under 2,576 px on its long edge. A frame whose grey standard deviation is below 3 counts as blank and is replaced by the next frame.
- **Tools:** `scripts/cap_motion.mjs` (motion frames) and `scripts/pacote_v4.py` (assembly), on top of the existing viewport-frame capture. Folding both into the capture tool the team already runs is a one-time tool change, not a per-round step.
- **Our own pages:** the frames can be cut from the existing stitched capture, as in this study's `preparar_direcao_v4.py`. Add the motion frames when the page has motion.

## 3. Judge copy (what the judge receives)

`RUBRICA_v4_juiz.md` is the exact text used in the validation: §0 reading the packet, §1 four axes, §2 blocking defects B1–B4, §3 scale, §4 ladder. Do not edit it without re-running the validation. Its sha256 is in `chave/SELO.json`.

**Ladder:** frozen packets of `delta-cafes` (SOTD, jury score 7.33), `vakantiehuis-coquelicots` (HM) and `le-saint-georges` (nominee, no award), as built in `rodadas_v4/*/juiz/escada/`. They are captured once and reused. Replace them only if a re-validation is run.

**Output row** (one per page and width): `| page | width | capture | rung | D | U | C | Ct | weighted | blocking | top fix |`, plus up to 5 improvement points per page and width (`| where | what is wrong | change | axis | est. gain |`).

## 4. Decision rule at page level

- **Page gate:** each independent judge must reach, on its own, its own award median under THIS v4 rubric from the calibration run (Fable 7.22 at 1440 / 6.87 at 390; astra 7.17 / 7.14). Corrected: the earlier numbers (Fable 6.62/6.95, astra 6.08/6.12, Sonnet 5.38) were v3.1 medians, a different scale. v4 calibration (`[private evidence, not published]`, same 21 anchors, keys and script): Sonnet 5.5 high 7.03 / 6.92 (valid; 390 marginal: run sessions A and B at 390); Gemini `gemini-4-neon-high` via agy headless 7.12 / 6.83 (valid, third family; 390 marginal: run A and B at 390). Run sessions A and B for the least repeatable judge. Sonnet drives the executor, so on any page built through the Sonnet executor it took part in the implementation: its score there is advisory only, like Fable's on pages Fable directed, and never counts toward the gate. Every judge score is an auxiliary instrument and never replaces looking at the rendered page), at both widths, with no confirmed blocking defect. The mean of the judges is never a gate and never compensates one judge below its median; it is reported only.
  - Validation note kept for reference: on the 21 anchors a mean floor of 6.6/6.7 passed 86% of winners and 0% of nominees; the ensemble award medians are 7.20 (1440) and 7.04 (390).
- **Which second judge (coordinator under TR4; when the GPT quota runs out):** default pair = Fable 5.2 + Gemini `gemini-4-neon-high` via agy headless (own medians 7.12 / 6.83; run sessions A and B at 390; ~10-13 min per round). GPT `gpt-6-astra` (own medians 7.17 / 7.14) is the fallback when agy fails, its 5-hour or weekly quota is under ~15%, or Antigravity/Gemini took part in the page (`AGY-*` objectives). Each judge still passes its own median and the two must be families that took no part in the page.
- **"Site of the Day level":** both judges place the page at rung A or A+ and each judge is ≥ 7.2. This is reported, not a gate. It is the same 7.0–7.4 band the scale uses.
- A cell marked `unjudgeable` is not a fail: it triggers a recapture of that width, never a score.
- **Independence:** a model that took part in the concept, creative direction or implementation of a page does not judge it. When Fable directed a page, its score on that page is advisory (guides refinement) and never counts toward the gate. The gate needs two judges that took no part in that page, from two different model families. No tolerance band (e.g. within 0.5) replaces independence.

## 5. Product brief checks (Project C only; same pass, one column; not part of the award score)

These were v3.1 gates written around our own site. They stay as brief requirements and are answered in the same judge pass, in an extra `brief` column, only for our pages:
- **P1 (former F9):** a primary action in button form in the first screen at both widths. On `/app/*` screens, the screen title with its main state and the main action in button form.
- **P2 (former F11 product clause):** a real product screen, framed and readable, by the second screen at both widths.
- **P3 (former F12):** the public page reads as a website, not as the app.

A brief miss is reported to the leader as a fix. It does not change the award score. Whether it blocks publishing is the leader's call.

## 6. Cost

One pass per page per judge, both judges in parallel. Validation rounds of 21 pages ran in 2.4–2.9 min (Fable high) and 2.0–2.5 min (astra high), against 7.1–9.8 and 5.6–9.2 min for v3.1. Fable's output tokens fell by about 60%. Its image input rose: the client cost estimate went from 3.6 to 5.4 at 1440 and from 3.5–3.8 to 3.3 at 390. Astra used 200k tokens at 1440 (238–240k under v3.1) and 91–98k at 390 (92–94k).

## 7. Known limits

- The validation pool is small: 21 anchors, 14 winners and 7 nominees, plus 3 ladder pages from the same pool, which are excluded from the metrics.
- Eight of the 21 anchors were used in the unblinded debrief that shaped v4. Those 8 are the hardest winners, so the "held-out 13" subset is easier, not a clean generalisation test. A fresh anchor set from new Awwwards days would be the real check.
- Award labels are noisy ground truth (astra's point): SOTD versus HM depends on the day's competition.
- Motion is judged only from 4 frames. Hover, sound and scroll feel are not observed.
- Our own pages were judged from static captures: no motion frames and one session, so no A/B.

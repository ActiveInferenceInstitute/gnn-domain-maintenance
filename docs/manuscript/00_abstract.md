# Abstract

**Context.** Open-source maintenance networks: which review prevents a queue from stalling? This study addresses **Which review prevents a queue from stalling?** within the Active Inference Institute GNN program, field: Software ecosystems.

**Approach.** - 10 synthetic repositories (6 train / 4 held out), 48 pull requests each over
  a 30-day arrival window with a 45-day observation horizon. Four anonymized
  reviewers cover four required skills; service time is task size for a
  matching reviewer and task size + 2 for a mismatch.
- Right-censored historical FIFO logs fit a **Kaplan-Meier** survival baseline
  on training repositories and replay/evaluate it on held-out repositories.
- Routing policy replay on matched held-out PR streams: `fifo`,
  `spt` (shortest task first), `expertise` (matching-skill first).

**Findings.** - **Repository-held-out split disjoint:** 6 train / 4 held out; **480**
  historical observations, with **39/249** train censored and **24/168**
  held-out censored; all PRs accounted per policy/repo; KM replay deterministic.
- KM mean absolute survival gap at days 1/3/7/14/30 between train and held-out
  logs: **0.0397** (largest gap 0.0868 at day 7).
- Held-out mean policy results: FIFO **42 responded, 6 censored, 10.23 d
  response, 28.75 long waits, 0.746 mismatch**; SPT **44, 4, 7.01 d, 14.00,
  0.708**; expertise **48, 0, 4.95 d, 11.25, 0.167**. Load HHI is ~0.252–0.254
  for all policies, so no large concentration difference appears.
- Full tables: evidence/report.md (`evidence/report.md`), analysis.json (`evidence/analysis.json`).

**Scope.** Synthetic PR streams and anonymized modeled reviewer availability; GH Archive
was not ingested. Routing comparisons are hypothetical replays, not causal
effects observed in real logs, and no individual reviewer ranking is produced.
See docs/review.md (`docs/review.md`).

**Outlook.** The verified pilot and manuscript provide a reproducible baseline for follow-up analyses under the stated gate and release boundary. See [@fig:design], [@fig:results], [@fig:sensitivity] and [@fig:checks].

**Keywords:** software ecosystems; paired simulation; evidence registry; reproducibility

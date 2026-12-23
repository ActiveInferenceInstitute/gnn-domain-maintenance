# Discussion

## What the evidence supports

- **Repository-held-out split disjoint:** 6 train / 4 held out; **480**
  historical observations, with **39/249** train censored and **24/168**
  held-out censored; all PRs accounted per policy/repo; KM replay deterministic.
- KM mean absolute survival gap at days 1/3/7/14/30 between train and held-out
  logs: **0.0397** (largest gap 0.0868 at day 7).
- Held-out mean policy results: FIFO **42 responded, 6 censored, 10.23 d
  response, 28.75 long waits, 0.746 mismatch**; SPT **44, 4, 7.01 d, 14.00,
  0.708**; expertise **48, 0, 4.95 d, 11.25, 0.167**. Load HHI is ~0.252–0.254
  for all policies, so no large concentration difference appears.
- Full tables: evidence/report.md (`evidence/report.md`), analysis.json (`evidence/analysis.json`).

The comparison is bounded by the recorded gate and release boundary: Publish an anonymized queue replay. Group repeat notifications by underlying change and model incomplete event histories. Keep individuals out of rankings and distinguish observed latency from hypothetical routing improvements.

## Relation to prior work and program context

The anchors recorded for this study @anchor14x1 provide the domain framing; methodological and provenance practice follows [@morris2019simulation; @nosek2018preregistration; @gnnsoftware; @ontologyvfive; @fepsoftware]. The pilot does not claim empirical or field validation beyond its synthetic or constructed fixtures.

## Threats to validity and limitations

Synthetic PR streams and anonymized modeled reviewer availability; GH Archive
was not ingested. Routing comparisons are hypothetical replays, not causal
effects observed in real logs, and no individual reviewer ranking is produced.
See docs/review.md (`docs/review.md`).

## Implications and next tests

The study's scale path is: Model one repository, then shared maintainers, dependencies and release cycles across projects. Connect changes in source structure to the social process of review. Next tests should preserve the committed gate, separate synthetic fixtures from empirical data, and evaluate acquisition, inference or policy alternatives under matched budgets.

## Conclusion

Open-source maintenance networks is a verified, reproducible local study. Its headline results, gate checks and limitations are recorded in the committed evidence and summarized in the results; empirical and deployment claims remain outside this pilot unless independently validated.

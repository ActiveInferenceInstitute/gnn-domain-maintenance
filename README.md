# Open-source maintenance networks: which review prevents a queue from stalling?

[Read the archived paper](paper/gnn-domain-maintenance.pdf) · [Manuscript source](docs/manuscript/) · [Reproduce the work](docs/release.md) · [Evidence](evidence/) · [Source release v2026.12.23](https://github.com/ActiveInferenceInstitute/gnn-domain-maintenance/tree/v2026.12.23)

Daniel Ari Friedman · Active Inference Institute · [daniel@activeinference.institute](mailto:daniel@activeinference.institute)

**Preprint** · [DOI 10.5281/zenodo.25580017](https://doi.org/10.5281/zenodo.25580017) · [Concept DOI 10.5281/zenodo.25580016](https://doi.org/10.5281/zenodo.25580016) · [Zenodo record 25580017](https://zenodo.org/records/25580017) · [alphaXiv AI Track discussion](https://www.alphaxiv.org/abs/2612.open-source-maintenance-review-queues) · [Source release v2026.12.23](https://github.com/ActiveInferenceInstitute/gnn-domain-maintenance/releases/tag/v2026.12.23) · [Archived offline HTML](paper/gnn-domain-maintenance.html) · [Source on main](https://github.com/ActiveInferenceInstitute/gnn-domain-maintenance/tree/main)

**Status: published research preprint; DOI [10.5281/zenodo.25580017](https://doi.org/10.5281/zenodo.25580017) · Source release [v2026.12.23](https://github.com/ActiveInferenceInstitute/gnn-domain-maintenance/tree/v2026.12.23).** Publication-ready manuscript for Open-source maintenance networks in the Active Inference Institute GNN domain series, with the verified pilot code, pinned evidence, tests, historical receipt, six-chapter manuscript and tracked PDF, HTML and offline receipt.

This checkout includes the same-day response correction. The archived PDF, HTML, receipt, and DOI identify the original release. See the corrected manuscript source and evidence below.

## Question

Which review prevents a queue from stalling?

## Findings

- **Repository-held-out split disjoint:** 6 train / 4 held out; **480**
  historical observations, with **39/288** train censored and **24/192**
  held-out censored; all PRs accounted per policy/repo; KM replay deterministic.
- KM mean absolute survival gap at days 1/3/7/14/30 between train and held-out
  logs: **0.0351** (largest gap 0.0712 at day 7).
- Held-out mean policy results: FIFO **42 responded, 6 censored, 10.23 d
  response, 28.75 long waits, 0.746 mismatch**; SPT **44, 4, 7.01 d, 14.00,
  0.708**; expertise **48, 0, 4.95 d, 11.25, 0.167**. Load HHI is ~0.252–0.254
  for all policies, so no large concentration difference appears.
- Full tables: evidence/report.md (`evidence/report.md`), analysis.json (`evidence/analysis.json`).

## Reproduce

```sh
PYTHON=python3.15 sh run.sh check
PYTHON=python3.14 sh run.sh check
PYTHON=python3.15 sh run.sh evidence
PYTHON=python3.15 sh run.sh paper   # requires TEMPLATE_ROOT pinned Template checkout
```

`sh run.sh check` runs the pilot tests plus publication checks. `sh run.sh evidence` verifies the committed evidence manifest and source hashes. The tracked artifacts are `paper/gnn-domain-maintenance.pdf`, `paper/gnn-domain-maintenance.html` and `paper/receipt.json`.

## Scope and boundary

Publish an anonymized queue replay. Group repeat notifications by underlying change and model incomplete event histories. Keep individuals out of rankings and distinguish observed latency from hypothetical routing improvements.

See `docs/review.md` and `docs/claims.md` for limitations and claim provenance. Data and software provenance follow citation and FAIR-data practice.

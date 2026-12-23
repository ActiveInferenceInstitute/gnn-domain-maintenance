# Results

Primary evidence is shown in [@fig:results], secondary comparison in [@fig:sensitivity] and gate verification in [@fig:checks].

Local exploratory synthetic queue replay for GNN Research Study 14. No remote write or public release occurred.

## Gate checks

- Repository-held-out split disjoint: **True** (6 train / 4 held out).
- Historical censored logs present: train **39** censored of 288; held out **24** censored of 192.
- All PRs accounted per policy/repo: **True**; KM replay deterministic: **True**.

## Censoring-aware Kaplan-Meier baseline

| Grid day | Train KM survival | Held-out KM survival | Absolute gap |
|---:|---:|---:|---:|
| 1 | 0.9792 | 0.9896 | 0.0104 |
| 3 | 0.9201 | 0.9271 | 0.0069 |
| 7 | 0.7465 | 0.8333 | 0.0868 |
| 14 | 0.4306 | 0.5052 | 0.0747 |
| 30 | 0.1837 | 0.2035 | 0.0198 |

Mean absolute survival gap across grid: **0.0397**.

## Routing policy replay on held-out repositories (4 matched repos)

| Policy | Mean responded | Mean censored | Mean time to first response (days) | Mean long waits | Mean rework mismatch | Mean load HHI |
|---|---:|---:|---:|---:|---:|---:|
| fifo | 42.00 | 6.00 | 10.23 | 28.75 | 0.746 | 0.252 |
| spt | 44.00 | 4.00 | 7.01 | 14.00 | 0.708 | 0.252 |
| expertise | 48.00 | 0.00 | 4.95 | 11.25 | 0.167 | 0.254 |

## Interpretation boundary

Synthetic PR streams and anonymized modeled reviewer queues; GH Archive was not ingested. Reviewer availability and alternatives are modeled, unlike real event logs; causal effects on real repository queues remain out of scope. The observed-log baseline uses Kaplan-Meier survival with right-censoring; routing comparisons are hypothetical replay simulations, not policy effects observed in the historical logs.

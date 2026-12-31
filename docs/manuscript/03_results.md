# Results

Primary evidence is shown in [@fig:results], secondary comparison in [@fig:sensitivity] and gate verification in [@fig:checks].

Exploratory replay of synthetic queues for GNN Research Study 14.

## Gate checks

- Repository-held-out split disjoint: **True** (6 train / 4 held out).
- Historical censored logs present: train **39** censored of 288; held out **24** censored of 192.
- All PRs accounted per policy/repo: **True**. KM replay deterministic: **True**.
- Policies replayed the same PR inputs: **True**. Pilot gate satisfied: **True**.

## Censoring-aware Kaplan-Meier baseline

| Grid day | Train KM survival | Held-out KM survival | Absolute gap |
|---:|---:|---:|---:|
| 1 | 0.8854 | 0.8802 | 0.0052 |
| 3 | 0.8264 | 0.8177 | 0.0087 |
| 7 | 0.6528 | 0.7240 | 0.0712 |
| 14 | 0.3368 | 0.3958 | 0.0590 |
| 30 | 0.0270 | 0.0586 | 0.0316 |

Mean absolute survival gap across grid: **0.0351**.

## Routing policy replay on held-out repositories (4 matched repos)

| Policy | Mean responded | Mean censored | Mean time to first response (days) | Mean long waits | Mean rework mismatch | Mean load HHI |
|---|---:|---:|---:|---:|---:|---:|
| fifo | 42.00 | 6.00 | 10.23 | 28.75 | 0.746 | 0.252 |
| spt | 44.00 | 4.00 | 7.01 | 14.00 | 0.708 | 0.252 |
| expertise | 48.00 | 0.00 | 4.95 | 11.25 | 0.167 | 0.254 |

## Interpretation boundary

Synthetic PR streams and anonymized modeled reviewer queues; GH Archive was not ingested. Reviewer availability and alternatives are modeled, unlike real event logs; causal effects on real repository queues remain out of scope. The observed-log baseline uses Kaplan-Meier survival with right-censoring; routing comparisons are hypothetical replay simulations, not policy effects observed in the historical logs.

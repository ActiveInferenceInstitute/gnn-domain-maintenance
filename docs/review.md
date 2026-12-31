# Protocol, review and gate disposition

- **Question:** Which review routing prevents a repository queue from stalling?
- **Pinned synthetic protocol:** 10 repositories (train 0–5, held out 6–9),
  48 PRs/repo, arrivals days 0–29, horizon 45 days, seeds 14000+repo*100, four
  reviewers with skills 0–3. FIFO/SPT/expertise routing; service days = size
  for matching skill, size+2 otherwise; right-censoring at horizon.
- **Censoring-aware baseline:** Kaplan-Meier product-limit survival on raw
  time-to-first-response/censor records. Estimate separate curves for
  repos 0–5 (train) and repos 6–9 (held out) at grid days 1/3/7/14/30. Same-day
  responses enter the survival product at time zero. Tied censorings leave
  the risk set after events at that time. Both splits contain events and
  censored PRs.
- **Findings:** SPT reduces mean time to first response (10.23 → 7.01 d) and
  long waits (28.75 → 14.00) vs FIFO; expertise routing nearly eliminates
  censoring (6 → 0), lowers rework proxy (0.746 → 0.167) and mean response
  (10.23 → 4.95 d), with one held-out repo slightly favoring SPT on mean time.
  Load concentration HHI is essentially flat (~0.252–0.254).
- **Pilot gate:** require a disjoint repository split and censored observations
  in both splits. Compare each policy's PR identities and inputs with the
  original stream, check response and censoring counts for every policy and
  repository, and replay both survival curves from the observed rows.
- **Out of scope:** GH Archive ingestion, real reviewer availability/alternatives,
  real rework labels, individual rankings, and causal policy effects. No
  remote/public/archive action; prior receipts preserved.

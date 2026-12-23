# Introduction

Publish an anonymized queue replay. Group repeat notifications by underlying change and model incomplete event histories. Keep individuals out of rankings and distinguish observed latency from hypothetical routing improvements.

This paper reports **Open-source maintenance networks** in the GNN program's Independent evidence track at stage `Extend`. The motivating question is: **Which review prevents a queue from stalling?** The study tests the comparison "Compare first-in-first-out, shortest-task and expertise-based routing. Predict time to first response on future repositories. Simulate assignment changes and measure long waits, rework and load concentration." in a bounded local design.

**Research questions and contributions.** The pilot builds: - 10 synthetic repositories (6 train / 4 held out), 48 pull requests each over
  a 30-day arrival window with a 45-day observation horizon. Four anonymized
  reviewers cover four required skills; service time is task size for a
  matching reviewer and task size + 2 for a mismatch.
- Right-censored historical FIFO logs fit a **Kaplan-Meier** survival baseline
  on training repositories and replay/evaluate it on held-out repositories.
- Routing policy replay on matched held-out PR streams: `fifo`,
  `spt` (shortest task first), `expertise` (matching-skill first). It retains all local evidence and reports limitations and release boundaries explicitly.

## Relation to prior work

The study is anchored in the sources recorded with the proposal @anchor14x1 and follows simulation-study, preregistration, FAIR-data and software-citation practice [@morris2019simulation; @nosek2018preregistration; @gnnsoftware; @ontologyvfive; @fepsoftware]. These sources provide domain context and methodological discipline; they do not validate the synthetic pilot or imply field performance.

## Design at a glance

The study design is summarized in [@fig:design].

| Element | Choice |
|:---|:---|
| Question | Which review prevents a queue from stalling? |
| Field / program | Software ecosystems / Independent evidence |
| Mechanism | Estimate task difficulty, queue pressure and reviewer availability from public event histories. Assign a simulated review, request clarification or batch changes. Prefer timely review without concentrating load. |
| Comparison | Compare first-in-first-out, shortest-task and expertise-based routing. Predict time to first response on future repositories. Simulate assignment changes and measure long waits, rework and load concentration. |
| Data | Bounded GH Archive snapshots joined by immutable repository and change IDs, with timestamp normalization, event coverage and redaction rules. |

The remainder describes the protocol and methods (Section 2), reports the committed results (Section 3), discusses validity boundaries and next tests (Section 4), and records reproduction and claim provenance (Section 5).

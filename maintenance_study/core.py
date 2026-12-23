"""Synthetic anonymized maintenance queues and censoring-aware KM baseline."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

N_REPOS = 10
TRAIN_REPOS = tuple(range(6))
HELD_OUT_REPOS = tuple(range(6, 10))
REVIEWERS = tuple(f"R{i}" for i in range(4))  # one reviewer per required skill
REVIEWER_SKILL = {reviewer: index for index, reviewer in enumerate(REVIEWERS)}
N_PRS = 48
ARRIVAL_DAYS = 30
HORIZON_DAYS = 45
SEEDS = {repo: 14000 + repo * 100 for repo in range(N_REPOS)}
POLICIES = ("fifo", "spt", "expertise")
LONG_WAIT_DAYS = 7.0
KM_GRID = (1, 3, 7, 14, 30)


@dataclass(frozen=True)
class PullRequest:
    repo_id: int
    pr_id: str
    arrival_day: int
    size: int
    required_skill: int


@dataclass(frozen=True)
class Observation:
    repo_id: int
    pr_id: str
    arrival_day: int
    size: int
    required_skill: int
    event: int  # 1 observed first response, 0 right-censored at horizon
    time: float  # time to first response or censor time


def generate_stream(repo_id: int) -> list[PullRequest]:
    rng = random.Random(SEEDS[repo_id])
    items = []
    for index in range(N_PRS):
        arrival = rng.randint(0, ARRIVAL_DAYS - 1)
        size = rng.randint(1, 5)
        skill = rng.randint(0, 3)
        items.append((arrival, index, size, skill))
    items.sort(key=lambda row: (row[0], row[1]))
    return [
        PullRequest(repo_id, f"repo{repo_id}-pr{index:02d}", arrival, size, skill)
        for index, (arrival, _orig, size, skill) in enumerate(items)
    ]


def all_streams() -> dict[int, list[PullRequest]]:
    return {repo: generate_stream(repo) for repo in range(N_REPOS)}


def run_policy(stream: list[PullRequest], policy: str) -> dict:
    if policy not in POLICIES:
        raise ValueError(f"Unknown policy {policy}")
    waiting: list[PullRequest] = []
    reviewers = {
        reviewer: {"busy_until": 0, "skill": REVIEWER_SKILL[reviewer], "load": 0}
        for reviewer in REVIEWERS
    }
    records: list[Observation] = []
    next_index = 0
    mismatch = 0
    assigned_count = 0
    for day in range(HORIZON_DAYS):
        while next_index < len(stream) and stream[next_index].arrival_day <= day:
            waiting.append(stream[next_index])
            next_index += 1
        for reviewer in REVIEWERS:
            state = reviewers[reviewer]
            if state["busy_until"] > day or not waiting:
                continue
            if policy == "fifo":
                chosen = min(waiting, key=lambda pr: (pr.arrival_day, pr.pr_id))
            elif policy == "spt":
                chosen = min(waiting, key=lambda pr: (pr.size, pr.arrival_day, pr.pr_id))
            else:
                matching = [pr for pr in waiting if pr.required_skill == state["skill"]]
                pool = matching if matching else waiting
                chosen = min(pool, key=lambda pr: (pr.arrival_day, pr.pr_id))
            waiting.remove(chosen)
            match = chosen.required_skill == state["skill"]
            if not match:
                mismatch += 1
            service = chosen.size if match else chosen.size + 2
            delay = float(day - chosen.arrival_day)
            records.append(
                Observation(
                    chosen.repo_id,
                    chosen.pr_id,
                    chosen.arrival_day,
                    chosen.size,
                    chosen.required_skill,
                    1,
                    delay,
                )
            )
            state["busy_until"] = day + service
            state["load"] += 1
            assigned_count += 1
    # Any not-yet-arrived or waiting PR is right-censored at the horizon.
    handled = {record.pr_id for record in records}
    for pr in stream:
        if pr.pr_id in handled:
            continue
        censor_time = max(0.0, float(HORIZON_DAYS - pr.arrival_day))
        records.append(
            Observation(
                pr.repo_id, pr.pr_id, pr.arrival_day, pr.size, pr.required_skill, 0, censor_time
            )
        )
    if len(records) != len(stream):
        raise AssertionError("PR accounting mismatch")
    times = [record.time for record in records if record.event == 1]
    censored = sum(1 for record in records if record.event == 0)
    total = len(records)
    load_counts = [state["load"] for state in reviewers.values()]
    hhi = sum((count / assigned_count) ** 2 for count in load_counts) if assigned_count else 0.0
    return {
        "policy": policy,
        "records": records,
        "metrics": {
            "prs": total,
            "responded": len(times),
            "censored": censored,
            "mean_time_to_response": round(sum(times) / len(times), 9) if times else None,
            "long_waits": sum(delay > LONG_WAIT_DAYS for delay in times),
            "rework_mismatch_fraction": round(mismatch / assigned_count, 9) if assigned_count else 0.0,
            "reviewer_load_hhi": round(hhi, 9),
            "reviewer_loads": {reviewer: state["load"] for reviewer, state in reviewers.items()},
            "max_reviewer_share": round(max(load_counts) / assigned_count, 9) if assigned_count else 0.0,
        },
    }


def kaplan_meier(records: list[Observation], grid: tuple[int, ...] = KM_GRID) -> dict[str, float]:
    """Product-limit survival estimates handling right-censored observations."""
    times = sorted(set(record.time for record in records if record.time > 0))
    survival = 1.0
    at_risk = len(records)
    curve = []
    for time in times:
        events = sum(1 for r in records if r.time == time and r.event == 1)
        censored_here = sum(1 for r in records if r.time == time and r.event == 0)
        if events and at_risk > 0:
            survival *= 1.0 - events / at_risk
        curve.append({"time": time, "events": events, "censored": censored_here, "at_risk": at_risk, "survival": round(survival, 9)})
        at_risk -= events + censored_here
    result = {}
    for t in grid:
        value = 1.0
        for point in curve:
            if point["time"] <= t:
                value = point["survival"]
            else:
                break
        result[str(t)] = round(value, 9)
    return result


def observed_logs(streams: dict[int, list[PullRequest]]) -> list[Observation]:
    logs = []
    for repo in sorted(streams):
        logs.extend(run_policy(streams[repo], "fifo")["records"])
    return logs

"""Reproducible exploratory pilot for Study 14 (open-source maintenance)."""

from __future__ import annotations

import argparse
import hashlib
import json
import statistics
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any

from .core import (
    ARRIVAL_DAYS,
    HELD_OUT_REPOS,
    HORIZON_DAYS,
    KM_GRID,
    N_PRS,
    N_REPOS,
    Observation,
    PullRequest,
    POLICIES,
    REVIEWERS,
    SEEDS,
    TRAIN_REPOS,
    all_streams,
    kaplan_meier,
    observed_logs,
    run_policy,
)

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE_DIR = ROOT / "evidence"


def json_bytes(value: Any) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(json_bytes(value))


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def collect_protocol() -> dict[str, Any]:
    return {
        "schema": "maintenance-pilot-protocol/v1",
        "study": "GNN Research Study 14: Open-source maintenance networks",
        "date": "2026-12-22",
        "release_boundary": "Local exploratory synthetic anonymized queue replay only. No remote writes, publication, merge or deposit. No causal effect claim about real repositories or reviewer ranking.",
        "generator": {
            "repositories": N_REPOS,
            "train_repositories": list(TRAIN_REPOS),
            "held_out_repositories": list(HELD_OUT_REPOS),
            "pull_requests_per_repo": N_PRS,
            "arrival_window_days": ARRIVAL_DAYS,
            "observation_horizon_days": HORIZON_DAYS,
            "seeds": {str(k): v for k, v in SEEDS.items()},
            "reviewers": list(REVIEWERS),
            "reviewer_skills": {reviewer: index for index, reviewer in enumerate(REVIEWERS)},
            "pr_size_range": [1, 5],
            "required_skill_range": [0, 3],
        },
        "policies": {
            "fifo": "idle reviewer takes earliest-arriving waiting PR",
            "spt": "idle reviewer takes smallest task size, tie arrival, then PR id",
            "expertise": "idle reviewer first takes earliest-arriving waiting PR matching their skill; otherwise earliest-arriving",
        },
        "service_model": {
            "matching_reviewer_service_days": "task size",
            "mismatched_reviewer_service_days": "task size + 2",
            "rework_proxy": "mismatched reviewer assignment",
            "long_wait_threshold_days": 7.0,
            "load_concentration": "Herfindahl index of review counts across the four reviewers",
            "censoring": "unassigned PRs are right-censored at horizon minus arrival day",
        },
        "baseline": {
            "method": "Kaplan-Meier product-limit survival on right-censored historical logs",
            "grid_days": list(KM_GRID),
            "note": "train KM on repositories 0..5; evaluate KM on held-out repositories 6..9. Same-day responses enter the product at time zero; censorings at the same time leave the risk set after events.",
        },
        "limitations": [
            "Synthetic PR streams and modeled reviewer capacity; GH Archive was not ingested.",
            "Reviewer availability state and alternatives are supplied by the simulator, unlike real event logs; causal policy effects on real repositories remain out of scope.",
            "Anonymized synthetic queues only; no individual performance ranking is produced.",
            "Four held-out repositories provide descriptive paired comparisons, not a population inference.",
        ],
    }


def run_all() -> dict[str, Any]:
    streams = all_streams()
    logs = observed_logs(streams)
    observed_rows = [
        {
            "repo_id": record.repo_id,
            "pr_id": record.pr_id,
            "arrival_day": record.arrival_day,
            "size": record.size,
            "required_skill": record.required_skill,
            "event": record.event,
            "time": record.time,
            "split": "train" if record.repo_id in TRAIN_REPOS else "held_out",
        }
        for record in logs
    ]
    train_records = [r for r in logs if r.repo_id in TRAIN_REPOS]
    held_records = [r for r in logs if r.repo_id in HELD_OUT_REPOS]
    km_train = kaplan_meier(train_records)
    km_held = kaplan_meier(held_records)
    baseline = {
        "train": {
            "repositories": list(TRAIN_REPOS),
            "observations": len(train_records),
            "events": sum(r.event for r in train_records),
            "censored": sum(1 - r.event for r in train_records),
            "km_survival": km_train,
        },
        "held_out": {
            "repositories": list(HELD_OUT_REPOS),
            "observations": len(held_records),
            "events": sum(r.event for r in held_records),
            "censored": sum(1 - r.event for r in held_records),
            "km_survival": km_held,
        },
        "grid_days": list(KM_GRID),
        "absolute_survival_gap_by_day": {
            str(t): round(abs(km_train[str(t)] - km_held[str(t)]), 9) for t in KM_GRID
        },
        "mean_absolute_survival_gap": round(
            statistics.fmean(abs(km_train[str(t)] - km_held[str(t)]) for t in KM_GRID), 9
        ),
    }
    policy_rows = []
    policy_records = {}
    for repo in HELD_OUT_REPOS:
        stream = streams[repo]
        for policy in POLICIES:
            result = run_policy(stream, policy)
            policy_records[repo, policy] = result["records"]
            policy_rows.append(
                {
                    "repo_id": repo,
                    "policy": policy,
                    **result["metrics"],
                }
            )
    return {
        "streams": streams,
        "observed_rows": observed_rows,
        "baseline": baseline,
        "policy_rows": policy_rows,
        "policy_records": policy_records,
    }


def check_pilot(bundle: dict[str, Any]) -> dict[str, bool | int]:
    baseline = bundle["baseline"]
    rows = bundle["policy_rows"]
    streams = bundle["streams"]
    results = bundle["policy_records"]
    expected_pairs = {(repo, policy) for repo in HELD_OUT_REPOS for policy in POLICIES}
    complete_pairs = set(results) == expected_pairs and Counter(
        (row["repo_id"], row["policy"]) for row in rows
    ) == Counter(expected_pairs)

    def stream_signature(records: list[Observation] | list[PullRequest]) -> Counter:
        # Exclude policy-dependent event and time from the paired inputs.
        return Counter(
            (r.repo_id, r.pr_id, r.arrival_day, r.size, r.required_skill) for r in records
        )

    shared = complete_pairs and all(
        stream_signature(records) == stream_signature(streams[repo])
        for (repo, _policy), records in results.items()
    )
    accounted = complete_pairs and all(
        row["responded"] + row["censored"] == row["prs"] == N_PRS
        and row["responded"] == sum(r.event == 1 for r in results[row["repo_id"], row["policy"]])
        and row["censored"] == sum(r.event == 0 for r in results[row["repo_id"], row["policy"]])
        for row in rows
    )
    replay_records: dict[str, list[Observation]] = {"train": [], "held_out": []}
    for row in reversed(bundle["observed_rows"]):
        replay_records[row["split"]].append(
            Observation(
                row["repo_id"], row["pr_id"], row["arrival_day"], row["size"],
                row["required_skill"], row["event"], row["time"],
            )
        )
    replayed = all(
        kaplan_meier(records) == baseline[split]["km_survival"]
        and len(records) == baseline[split]["observations"]
        and sum(r.event == 1 for r in records) == baseline[split]["events"]
        and sum(r.event == 0 for r in records) == baseline[split]["censored"]
        for split, records in replay_records.items()
    )
    required = {
        "repository_split_disjoint": set(TRAIN_REPOS).isdisjoint(HELD_OUT_REPOS),
        "censored_observations_present": all(baseline[s]["censored"] > 0 for s in replay_records),
        "policy_streams_shared": shared,
        "all_prs_accounted_per_policy_repo": accounted,
        "km_replay_deterministic": replayed,
    }
    return {
        **required,
        "train_repositories": len(TRAIN_REPOS),
        "held_out_repositories": len(HELD_OUT_REPOS),
        "train_events": baseline["train"]["events"],
        "train_censored": baseline["train"]["censored"],
        "held_out_events": baseline["held_out"]["events"],
        "held_out_censored": baseline["held_out"]["censored"],
        "pilot_gate_satisfied": all(required.values()),
    }


def summarize(bundle: dict[str, Any]) -> dict[str, Any]:
    baseline = bundle["baseline"]
    rows = bundle["policy_rows"]
    policies: dict[str, Any] = {}
    lookup = {}
    for policy in POLICIES:
        selected = [row for row in rows if row["policy"] == policy]
        lookup[policy] = {row["repo_id"]: row for row in selected}
        metrics = {}
        for key in (
            "responded",
            "censored",
            "mean_time_to_response",
            "long_waits",
            "rework_mismatch_fraction",
            "reviewer_load_hhi",
            "max_reviewer_share",
        ):
            values = [row[key] for row in selected]
            metrics[f"mean_{key}"] = round(statistics.fmean(values), 9)
            metrics[f"total_{key}"] = round(sum(values), 9)
        policies[policy] = {
            "by_repo": {
                str(row["repo_id"]): {k: row[k] for k in row if k not in ("repo_id", "policy")}
                for row in selected
            },
            "summary": metrics,
        }
    pairs = {}
    for left, right in (("spt", "fifo"), ("expertise", "fifo"), ("expertise", "spt")):
        metric_diffs = {}
        for key in (
            "responded",
            "censored",
            "mean_time_to_response",
            "long_waits",
            "rework_mismatch_fraction",
            "reviewer_load_hhi",
        ):
            diffs = []
            for repo in HELD_OUT_REPOS:
                a = lookup[left][repo][key]
                b = lookup[right][repo][key]
                if a is None or b is None:
                    continue
                diffs.append(a - b)
            metric_diffs[key] = {
                "mean_difference_left_minus_right": round(statistics.fmean(diffs), 9) if diffs else None,
                "by_repo": {
                    str(repo): (
                        round(lookup[left][repo][key] - lookup[right][repo][key], 9)
                        if lookup[left][repo][key] is not None and lookup[right][repo][key] is not None
                        else None
                    )
                    for repo in HELD_OUT_REPOS
                },
            }
        pairs[f"{left}_minus_{right}"] = metric_diffs

    gate = check_pilot(bundle)
    return {
        "schema": "maintenance-pilot-analysis/v1",
        "unit_of_analysis": "held-out repository (4) with deterministic PR streams; descriptive paired policy replay",
        "baseline": baseline,
        "policies": policies,
        "pairwise": pairs,
        "gate_checks": gate,
    }


def write_report(path: Path, analysis: dict[str, Any]) -> None:
    gate = analysis["gate_checks"]
    base = analysis["baseline"]
    lines = [
        "# Open-source maintenance networks pilot",
        "",
        "Exploratory replay of synthetic queues for GNN Research Study 14.",
        "",
        "## Gate checks",
        "",
        f"- Repository-held-out split disjoint: **{gate['repository_split_disjoint']}** ({gate['train_repositories']} train / {gate['held_out_repositories']} held out).",
        f"- Historical censored logs present: train **{gate['train_censored']}** censored of {gate['train_events'] + gate['train_censored']}; held out **{gate['held_out_censored']}** censored of {gate['held_out_events'] + gate['held_out_censored']}.",
        f"- All PRs accounted per policy/repo: **{gate['all_prs_accounted_per_policy_repo']}**; KM replay deterministic: **{gate['km_replay_deterministic']}**.",
        f"- Policies replayed the same PR inputs: **{gate['policy_streams_shared']}**.",
        f"- Pilot gate satisfied: **{gate['pilot_gate_satisfied']}**.",
        "",
        "## Censoring-aware Kaplan-Meier baseline",
        "",
        "| Grid day | Train KM survival | Held-out KM survival | Absolute gap |",
        "|---:|---:|---:|---:|",
    ]
    for t in KM_GRID:
        lines.append(
            f"| {t} | {base['train']['km_survival'][str(t)]:.4f} | "
            f"{base['held_out']['km_survival'][str(t)]:.4f} | {base['absolute_survival_gap_by_day'][str(t)]:.4f} |"
        )
    lines.extend(
        [
            "",
            f"Mean absolute survival gap across grid: **{base['mean_absolute_survival_gap']:.4f}**.",
            "",
            "## Routing policy replay on held-out repositories (4 matched repos)",
            "",
            "| Policy | Mean responded | Mean censored | Mean time to first response (days) | Mean long waits | Mean rework mismatch | Mean load HHI |",
            "|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for policy in POLICIES:
        s = analysis["policies"][policy]["summary"]
        lines.append(
            f"| {policy} | {s['mean_responded']:.2f} | {s['mean_censored']:.2f} | "
            f"{s['mean_mean_time_to_response']:.2f} | {s['mean_long_waits']:.2f} | "
            f"{s['mean_rework_mismatch_fraction']:.3f} | {s['mean_reviewer_load_hhi']:.3f} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation boundary",
            "",
            "Synthetic PR streams and anonymized modeled reviewer queues; GH Archive was not ingested. Reviewer availability and alternatives are modeled, unlike real event logs; causal effects on real repository queues remain out of scope. The observed-log baseline uses Kaplan-Meier survival with right-censoring; routing comparisons are hypothetical replay simulations, not policy effects observed in the historical logs.",
            "",
        ]
    )
    path.write_text("\n".join(lines), encoding="utf-8")


def generate_all(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=False)
    bundle = run_all()
    analysis = summarize(bundle)
    write_json(out_dir / "protocol.json", collect_protocol())
    write_json(out_dir / "observed-logs.json", bundle["observed_rows"])
    write_json(out_dir / "baseline-km.json", bundle["baseline"])
    write_json(out_dir / "policy-results.json", bundle["policy_rows"])
    write_json(out_dir / "analysis.json", analysis)
    write_report(out_dir / "report.md", analysis)
    manifest_files = {}
    for path in sorted(out_dir.rglob("*")):
        if path.is_file() and path.name != "manifest.json":
            manifest_files[path.relative_to(out_dir).as_posix()] = {
                "sha256": sha256_file(path),
                "bytes": path.stat().st_size,
            }
    code_files = {}
    for folder in ("maintenance_study", "tests", "tools"):
        for path in sorted((ROOT / folder).glob("*.py")):
            code_files[path.relative_to(ROOT).as_posix()] = sha256_file(path)
    code_files["run.sh"] = sha256_file(ROOT / "run.sh")
    write_json(
        out_dir / "manifest.json",
        {
            "schema": "maintenance-manifest/v1",
            "created_by": "maintenance_study.study",
            "evidence_files": manifest_files,
            "code_files": code_files,
        },
    )


def verify_existing() -> dict[str, Any]:
    existing = EVIDENCE_DIR
    if not existing.is_dir():
        raise ValueError("Evidence directory missing")
    manifest = json.loads((existing / "manifest.json").read_text(encoding="utf-8"))
    for relative, expected in manifest["evidence_files"].items():
        if sha256_file(existing / relative) != expected["sha256"]:
            raise ValueError(f"Evidence changed: {relative}")
    for relative, expected in manifest["code_files"].items():
        if sha256_file(ROOT / relative) != expected:
            raise ValueError(f"Code changed: {relative}")
    with tempfile.TemporaryDirectory(prefix="maintenance-replay-") as folder:
        replay = Path(folder) / "evidence"
        generate_all(replay)
        for relative in (
            "protocol.json",
            "observed-logs.json",
            "baseline-km.json",
            "policy-results.json",
            "analysis.json",
            "report.md",
        ):
            if (existing / relative).read_bytes() != (replay / relative).read_bytes():
                raise ValueError(f"Replay mismatch: {relative}")
    return {
        "ok": True,
        "evidence_files_checked": len(manifest["evidence_files"]),
        "replayed_files": 6,
        "manifest_sha256": sha256_file(existing / "manifest.json"),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    run_parser = sub.add_parser("run")
    run_parser.add_argument("--out", type=Path, default=EVIDENCE_DIR)
    sub.add_parser("verify")
    args = parser.parse_args()
    if args.command == "run":
        target = args.out.resolve()
        if target.exists():
            raise SystemExit(f"Refusing to overwrite {target}")
        generate_all(target)
        print(f"Wrote evidence to {target}")
    else:
        print(json.dumps(verify_existing(), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

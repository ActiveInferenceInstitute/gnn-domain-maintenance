import math
import unittest

from maintenance_study.core import (
    HELD_OUT_REPOS,
    KM_GRID,
    N_PRS,
    N_REPOS,
    Observation,
    POLICIES,
    TRAIN_REPOS,
    all_streams,
    generate_stream,
    kaplan_meier,
    observed_logs,
    run_policy,
)


class MaintenanceCoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.streams = all_streams()
        cls.logs = observed_logs(cls.streams)

    def test_streams_deterministic_and_split_disjoint(self):
        self.assertEqual(set(self.streams), set(range(N_REPOS)))
        self.assertTrue(set(TRAIN_REPOS).isdisjoint(HELD_OUT_REPOS))
        for repo in range(N_REPOS):
            stream = self.streams[repo]
            self.assertEqual(len(stream), N_PRS)
            self.assertEqual(stream, generate_stream(repo))
            arrivals = [pr.arrival_day for pr in stream]
            self.assertEqual(arrivals, sorted(arrivals))
            self.assertTrue(all(0 <= d < 30 for d in arrivals))
            self.assertTrue(all(1 <= pr.size <= 5 for pr in stream))
            self.assertTrue(all(0 <= pr.required_skill <= 3 for pr in stream))

    def test_policies_account_for_every_pr(self):
        for repo in (0, 6):
            for policy in POLICIES:
                result = run_policy(self.streams[repo], policy)
                metrics = result["metrics"]
                self.assertEqual(metrics["prs"], N_PRS)
                self.assertEqual(metrics["responded"] + metrics["censored"], N_PRS)
                self.assertGreaterEqual(metrics["rework_mismatch_fraction"], 0.0)
                self.assertLessEqual(metrics["rework_mismatch_fraction"], 1.0)
                self.assertGreaterEqual(metrics["reviewer_load_hhi"], 0.25 - 1e-6)
                self.assertLessEqual(metrics["reviewer_load_hhi"], 1.0)
                self.assertEqual(sum(metrics["reviewer_loads"].values()), metrics["responded"])
                if metrics["mean_time_to_response"] is not None:
                    self.assertTrue(math.isfinite(metrics["mean_time_to_response"]))
        with self.assertRaises(ValueError):
            run_policy(self.streams[0], "unknown")

    def test_observed_logs_have_events_and_censoring(self):
        train = [r for r in self.logs if r.repo_id in TRAIN_REPOS]
        held = [r for r in self.logs if r.repo_id in HELD_OUT_REPOS]
        self.assertGreater(sum(r.event for r in train), 0)
        self.assertGreater(sum(1 - r.event for r in train), 0)
        self.assertGreater(sum(r.event for r in held), 0)
        self.assertGreater(sum(1 - r.event for r in held), 0)
        self.assertEqual(len(self.logs), N_REPOS * N_PRS)

    def test_kaplan_meier_handles_censoring_and_is_reproducible(self):
        records = [r for r in self.logs if r.repo_id in TRAIN_REPOS]
        first = kaplan_meier(records)
        second = kaplan_meier(records)
        self.assertEqual(first, second)
        self.assertEqual(set(first), {str(t) for t in KM_GRID})
        for value in first.values():
            self.assertGreaterEqual(value, 0.0)
            self.assertLessEqual(value, 1.0)
        # Naive uncensored mean would differ from the survival product-limit.
        self.assertLess(first["30"], first["1"])

    def test_kaplan_meier_processes_immediate_events_before_tied_censoring(self):
        records = [
            Observation(0, "immediate", 0, 1, 0, 1, 0.0),
            Observation(0, "censored_at_zero", 0, 1, 0, 0, 0.0),
            Observation(0, "responded_day_one", 0, 1, 0, 1, 1.0),
            Observation(0, "censored_day_two", 0, 1, 0, 0, 2.0),
        ]
        # All four are at risk for the time-zero response. Two remain at day one.
        self.assertEqual(
            kaplan_meier(records, (0, 1, 2)), {"0": 0.75, "1": 0.375, "2": 0.375}
        )

    def test_expertise_reduces_mismatch_and_spt_reduces_long_waits(self):
        fifo = run_policy(self.streams[6], "fifo")["metrics"]
        spt = run_policy(self.streams[6], "spt")["metrics"]
        expertise = run_policy(self.streams[6], "expertise")["metrics"]
        self.assertLess(expertise["rework_mismatch_fraction"], fifo["rework_mismatch_fraction"])
        self.assertLess(spt["long_waits"], fifo["long_waits"])
        self.assertLessEqual(expertise["censored"], fifo["censored"])


if __name__ == "__main__":
    unittest.main()

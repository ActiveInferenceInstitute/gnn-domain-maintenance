import json
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from maintenance_study import study
from maintenance_study.core import HELD_OUT_REPOS, POLICIES, TRAIN_REPOS


class MaintenanceStudyTests(unittest.TestCase):
    def test_protocol_defines_split_and_policies(self):
        protocol = study.collect_protocol()
        self.assertEqual(protocol["generator"]["train_repositories"], list(TRAIN_REPOS))
        self.assertEqual(protocol["generator"]["held_out_repositories"], list(HELD_OUT_REPOS))
        self.assertEqual(set(protocol["policies"]), set(POLICIES))
        self.assertIn("GH Archive", " ".join(protocol["limitations"]))
        self.assertIn("right-censored", protocol["baseline"]["method"])

    def test_pilot_gate_detects_a_different_policy_input_with_same_counts(self):
        bundle = study.run_all()
        records = bundle["policy_records"][HELD_OUT_REPOS[0], "spt"]
        records[0] = replace(records[0], size=records[0].size + 1)

        gate = study.summarize(bundle)["gate_checks"]

        self.assertTrue(gate["all_prs_accounted_per_policy_repo"])
        self.assertFalse(gate["policy_streams_shared"])
        self.assertFalse(gate["pilot_gate_satisfied"])

    def test_pilot_gate_detects_a_baseline_that_cannot_be_replayed(self):
        bundle = study.run_all()
        baseline = bundle["baseline"]["held_out"]["km_survival"]
        baseline["30"] = 1.0

        gate = study.summarize(bundle)["gate_checks"]

        self.assertFalse(gate["km_replay_deterministic"])
        self.assertFalse(gate["pilot_gate_satisfied"])

    def test_generate_and_verify_evidence(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "evidence"
            study.generate_all(target)
            analysis = json.loads((target / "analysis.json").read_text())
            gate = analysis["gate_checks"]
            self.assertTrue(gate["pilot_gate_satisfied"])
            self.assertTrue(gate["repository_split_disjoint"])
            self.assertTrue(gate["censored_observations_present"])
            self.assertTrue(gate["all_prs_accounted_per_policy_repo"])
            self.assertEqual(
                analysis["baseline"]["train"]["observations"] + analysis["baseline"]["held_out"]["observations"],
                480,
            )
            old = study.EVIDENCE_DIR
            try:
                study.EVIDENCE_DIR = target
                result = study.verify_existing()
                self.assertTrue(result["ok"])
                self.assertEqual(result["replayed_files"], 6)
            finally:
                study.EVIDENCE_DIR = old


if __name__ == "__main__":
    unittest.main()

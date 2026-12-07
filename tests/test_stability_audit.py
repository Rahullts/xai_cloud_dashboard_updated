import os
import unittest
from pathlib import Path
from flask import Flask

import api
from dashboard import app as dashboard_app
from root_cause import determine_root_cause
from temporal_features import extract_features_from_sequence


class StabilityAndFunctionalAuditTests(unittest.TestCase):
    """Regression suite covering temporal stability, post-healing continuity, and verification state transitions."""

    @classmethod
    def setUpClass(cls):
        cls.app = Flask(__name__)
        cls.app.register_blueprint(api.api_bp)
        cls.client = cls.app.test_client()
        cls.dash_client = dashboard_app.test_client()
        api.init_api_model()

    def setUp(self):
        self.log_path = Path(api.__file__).with_name("recovery_log.txt")
        self._orig_log = self.log_path.read_bytes() if self.log_path.exists() else None

    def tearDown(self):
        if self._orig_log is not None:
            self.log_path.write_bytes(self._orig_log)
        elif self.log_path.exists():
            self.log_path.unlink()

    def _run_sim(self, scenario: str, sid: str, max_steps: int = 25):
        resp = self.client.post(
            "/api/simulate/start",
            json={"scenario": scenario, "sid": sid, "max_steps": max_steps},
        )
        self.assertEqual(resp.status_code, 202)
        run_id = resp.get_json()["run_id"]
        for _ in range(100):
            st = self.client.get(
                f"/api/simulate/status?sid={sid}&run_id={run_id}&since=0"
            ).get_json()
            if st["status"] == "completed":
                return st["steps"]
        self.fail(f"Simulation did not complete for scenario={scenario}")

    def test_normal_baseline_100_steps_never_triggers_false_healing(self):
        """Full 100-step normal baseline (including noisy s17/s27-28/s88-89) must not execute false healing."""
        sid = "audit_normal_100"
        executed = []
        low_cats = set()
        med_cats = set()
        for step in range(100):
            d = self.client.get(f"/api/scan?scenario=normal&sid={sid}").get_json()
            if d["healing"]["status"] == "Executed":
                executed.append((step + 1, d["prediction"]["risk_score"]))
            if d["prediction"]["status"] == "LIVE":
                if d["prediction"]["risk_level"] == "LOW":
                    low_cats.add(d["root_cause"]["category"])
                elif d["prediction"]["risk_level"] == "MEDIUM":
                    med_cats.add(d["root_cause"]["category"])
        self.assertEqual(executed, [])
        self.assertEqual(low_cats, {"No Active Failure"})
        self.assertEqual(med_cats, {"Elevated Variance"})

    def test_post_healing_sequence_has_no_disk_cliff_or_false_rebound(self):
        """Post-healing frames for recovered/inconclusive runs must not spike back to HIGH/CRITICAL Disk Exhaustion."""
        expected_ver = {
            "cpu_spike": "RECOVERED",
            "memory_leak": "RECOVERED",
            "disk_full": "RECOVERED",
            "network_issue": "INCONCLUSIVE",
        }
        for idx, (sc, exp_ver) in enumerate(expected_ver.items()):
            with self.subTest(scenario=sc):
                steps = self._run_sim(sc, sid=f"audit_post_{idx}")
                heal_indices = [
                    i for i, s in enumerate(steps) if s["healing"]["status"] == "Executed"
                ]
                self.assertGreater(len(heal_indices), 0)
                first_heal = heal_indices[0]
                self.assertEqual(steps[first_heal]["healing"]["verification"], exp_ver)
                # Verify subsequent steps (after splice) stay smooth and below HIGH
                post_steps = steps[first_heal + 1 :]
                self.assertGreaterEqual(len(post_steps), 2)
                for ps in post_steps:
                    self.assertIn(ps["prediction"]["risk_level"], ("LOW", "MEDIUM"))
                    self.assertNotEqual(ps["root_cause"]["category"], "Disk Exhaustion")
                    prev_disk = steps[first_heal]["telemetry"]["disk_percent"]
                    # Normal post-healing walk or initial splice starts near baseline, never drops artificially >15% vs recovered_seq
                    if ps is post_steps[-1] and len(post_steps) >= 2:
                        self.assertLess(
                            abs(ps["telemetry"]["disk_percent"] - post_steps[0]["telemetry"]["disk_percent"]),
                            5.0,
                        )

    def test_combined_failure_continues_live_monitoring_and_reaches_combined_category(self):
        """NOT_RECOVERED on combined failure must continue streaming through full sequence and identify Combined Failure."""
        steps = self._run_sim("combined", sid="audit_combined", max_steps=25)
        self.assertEqual(len(steps), 25)
        heal_idx = next(
            (i for i, s in enumerate(steps) if s["healing"]["status"] == "Executed"),
            None,
        )
        self.assertIsNotNone(heal_idx)
        self.assertEqual(steps[heal_idx]["healing"]["verification"], "NOT_RECOVERED")
        self.assertEqual(steps[-1]["root_cause"]["category"], "Combined Failure")
        self.assertIn("did not recover", steps[-1]["decision"]["reason"])
        self.assertIn("Combined Failure", steps[-1]["decision"]["reason"])
        if self.log_path.exists():
            log_text = self.log_path.read_text(encoding="utf-8", errors="ignore")
            self.assertIn("ESCALATION:", log_text)

        # Subsequent steps in full 25-step scan must remain LIVE & CRITICAL
        sid = "audit_combined_full"
        all_25 = [
            self.client.get(f"/api/scan?scenario=combined&sid={sid}").get_json()
            for _ in range(25)
        ]
        post_heal = all_25[heal_idx + 1 :]
        self.assertTrue(len(post_heal) >= 5)
        for s in post_heal:
            self.assertEqual(s["prediction"]["status"], "LIVE")
            self.assertEqual(s["prediction"]["risk_level"], "CRITICAL")
        self.assertIn("Combined Failure", {s["root_cause"]["category"] for s in post_heal})

    def test_root_cause_detects_multi_resource_combined_failure_with_moderate_disk_lead(self):
        """Combined Failure must be inferred when multiple resources surge meaningfully even if Disk leads modestly."""
        attrs = [
            {"feature": "disk_percent_std_5", "contribution": 1.76},
            {"feature": "disk_percent_delta_10", "contribution": 1.58},
            {"feature": "memory_percent_mean_10", "contribution": 1.95},
            {"feature": "memory_percent_slope_10", "contribution": 0.81},
            {"feature": "cpu_percent_mean_10", "contribution": 1.21},
            {"feature": "cpu_percent_mean_5", "contribution": 0.94},
        ]
        cat, scores = determine_root_cause(attrs)
        self.assertEqual(cat, "Combined Failure")
        self.assertTrue(scores["CPU"] > 0.20 and scores["Memory"] > 0.25 and scores["Disk"] > 0.35)

    def test_all_6_scenarios_are_deterministic_and_repeatable(self):
        """Running each scenario twice in fresh sessions without retraining must yield identical traces."""
        for sc in ("normal", "cpu_spike", "memory_leak", "disk_full", "network_issue", "combined"):
            with self.subTest(scenario=sc):
                r1 = self._run_sim(sc, sid=f"rep_a_{sc}", max_steps=25)
                r2 = self._run_sim(sc, sid=f"rep_b_{sc}", max_steps=25)
                sig1 = [
                    (s["prediction"]["risk_score"], s["prediction"]["risk_level"], s["healing"]["verification"])
                    for s in r1
                ]
                sig2 = [
                    (s["prediction"]["risk_score"], s["prediction"]["risk_level"], s["healing"]["verification"])
                    for s in r2
                ]
                self.assertEqual(sig1, sig2)

    def test_dashboard_html_contains_expected_incident_hold_and_no_syntax_errors(self):
        """Dashboard HTML renders cleanly and contains Step 2 incident preservation guard without duplicate curHeal."""
        resp = self.dash_client.get("/")
        self.assertEqual(resp.status_code, 200)
        html = resp.get_data(as_text=True)
        self.assertIn("holdMitigatedIncident", html)
        self.assertEqual(html.count("const curHeal ="), 1)
        self.assertEqual(html.count("const stepHeal ="), 1)

    def test_prediction_horizon_is_strictly_t_plus_1_to_t_plus_10(self):
        """Target failure_within_10 must inspect strictly future [t+1, t+10], excluding current t and t+11."""
        def make_seq(length, fail_indices):
            seq = []
            for t in range(length):
                seq.append({
                    "sequence_id": "horizon_check",
                    "timestep": t,
                    "timestamp": f"2026-01-01T00:{t:02d}:00",
                    "cpu_percent": 30.0,
                    "memory_percent": 40.0,
                    "disk_percent": 35.0,
                    "net_bytes_sent_rate": 5.0,
                    "net_bytes_recv_rate": 8.0,
                    "scenario": "synthetic_horizon",
                    "failure_status": 1 if t in fail_indices else 0,
                })
            return seq

        # Current step t=9 failing with future [10..19] nominal -> target_failure_within_10 at t=9 MUST be 0
        feats_cur = extract_features_from_sequence(make_seq(25, fail_indices={9}))
        by_t_cur = {r["timestep"]: r["target_failure_within_10"] for r in feats_cur}
        self.assertEqual(by_t_cur[9], 0)

        # Future step t+10 (=19 from t=9) failing -> target at t=9 MUST be 1
        feats_t10 = extract_features_from_sequence(make_seq(25, fail_indices={19}))
        by_t_10 = {r["timestep"]: r["target_failure_within_10"] for r in feats_t10}
        self.assertEqual(by_t_10[9], 1)

        # Future step t+11 (=20 from t=9) failing -> target at t=9 MUST be 0, at t=10 MUST be 1
        feats_t11 = extract_features_from_sequence(make_seq(32, fail_indices={20}))
        by_t_11 = {r["timestep"]: r["target_failure_within_10"] for r in feats_t11}
        self.assertEqual(by_t_11[9], 0)
        self.assertEqual(by_t_11[10], 1)


if __name__ == "__main__":
    unittest.main()

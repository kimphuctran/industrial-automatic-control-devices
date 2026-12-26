"""Numerical baselines, state-machine boundaries and a CLI smoke test."""

import contextlib
import csv
import io
import json
from pathlib import Path
import tempfile
import unittest

from device_labs import calibration, capstone, monitor, sequence, speed
from device_labs.__main__ import main


class CalibrationTests(unittest.TestCase):
    def test_validation_is_held_out(self):
        rows, summary = calibration.run()
        train = {r["reference_kg"] for r in rows if r["split"] == "calibration"}
        test = {r["reference_kg"] for r in rows if r["split"] == "validation"}
        self.assertTrue(train.isdisjoint(test))
        self.assertEqual(len(test), 4)
        self.assertAlmostEqual(summary["slope_ma_per_kg"], 0.791)
        self.assertAlmostEqual(summary["max_corrected_error_kg"], .008/.791)
        self.assertTrue(summary["accepted"])

    def test_span_drift_fails_acceptance(self):
        self.assertFalse(calibration.run(1.0)[1]["accepted"])

    def test_constant_reference_is_unidentifiable(self):
        with self.assertRaises(ValueError):
            calibration.fit_line([5, 5], [6.1, 6.2])


class SequenceTests(unittest.TestCase):
    def test_travel_feedback_observation_deadline(self):
        for travel, success_state in [("EXTENDING", "RETRACTING"), ("RETRACTING", "READY")]:
            for elapsed in (80, 81):
                with self.subTest(travel=travel, elapsed_ms=elapsed):
                    ctl = sequence.Diverter(timeout_ms=80)
                    ctl.scan(sequence.Inputs(10, 10, reset=True))
                    ctl.scan(sequence.Inputs(20, 20, start=True))
                    ctl.scan(sequence.Inputs(30, 30, part=True))
                    if travel == "RETRACTING":
                        ctl.scan(sequence.Inputs(40, 40, home=False, extended=True))
                    self.assertEqual(ctl.state, travel)
                    now = ctl.entered_ms + elapsed
                    ctl.scan(sequence.Inputs(now, now, home=travel == "RETRACTING",
                                             extended=travel == "EXTENDING"))
                    self.assertEqual(ctl.state, success_state if elapsed == 80 else "HOLD")
                    self.assertEqual(ctl.reason, "" if elapsed == 80 else "travel_timeout")

    def test_jam_and_nominal_have_distinct_outcomes(self):
        nominal, healthy = sequence.run("nominal")
        jammed, jam = sequence.run("jam")
        self.assertEqual(healthy["hold_reasons"], [])
        self.assertEqual(jam["hold_reasons"], ["travel_timeout"])
        self.assertEqual(nominal[4]["state"], "EXTENDING")
        self.assertEqual(jammed[12]["state"], "HOLD")
        self.assertEqual(jammed[12]["extend_command"], 0)

    def test_timestamp_bounds(self):
        for age, expected in [(30, "STOPPED"), (31, "HOLD"), (-1, "HOLD")]:
            with self.subTest(age=age):
                ctl = sequence.Diverter()
                ctl.scan(sequence.Inputs(100, 100-age, reset=True))
                self.assertEqual(ctl.state, expected)

    def test_held_start_blocks_reset(self):
        ctl = sequence.Diverter()
        ctl.scan(sequence.Inputs(0, 0, reset=True, start=True))
        ctl.scan(sequence.Inputs(10, 10, reset=True))
        self.assertEqual(ctl.state, "HOLD")
        ctl.scan(sequence.Inputs(20, 20))
        ctl.scan(sequence.Inputs(30, 30, reset=True))
        self.assertEqual(ctl.state, "STOPPED")

    def test_interlocks_override_extension(self):
        for failure in ({"permit": False}, {"good": False}, {"home": True, "extended": True}):
            with self.subTest(failure=failure):
                ctl = sequence.Diverter()
                ctl.scan(sequence.Inputs(10, 10, reset=True))
                ctl.scan(sequence.Inputs(20, 20, start=True))
                self.assertTrue(ctl.scan(sequence.Inputs(30, 30, part=True)))
                self.assertFalse(ctl.scan(sequence.Inputs(40, 40, **failure)))
                self.assertEqual(ctl.state, "HOLD")


class SpeedTests(unittest.TestCase):
    def test_actuator_bounds_and_release(self):
        rows, score = speed.run()
        self.assertTrue(all(0 <= r["duty"] <= 1 for r in rows))
        self.assertEqual(len(rows), 480)
        self.assertAlmostEqual(score["conditional"]["recovery_settling_s"], 1.45)
        self.assertAlmostEqual(score["plain"]["recovery_settling_s"], 3.20)
        self.assertLess(score["conditional"]["recovery_iae_rpm_s"], score["plain"]["recovery_iae_rpm_s"])


class MonitorTests(unittest.TestCase):
    def test_denominators_and_first_detection(self):
        rows, s = monitor.run()
        self.assertEqual((s["calibration_n"], s["heldout_total"], s["heldout_eligible"]), (20, 70, 64))
        self.assertEqual((s["detected_fault_samples"], s["fault_eligible"]), (14, 17))
        self.assertEqual((s["false_positive_samples"], s["healthy_eligible"]), (0, 47))
        self.assertEqual(s["first_alarm_s"], 51)
        self.assertTrue(all(r["condition_alarm"] == 0 for r in rows if not r["eligible"]))
        self.assertEqual(rows[56]["condition_alarm"], 0)
        self.assertEqual(rows[57]["condition_alarm"], 1)

    def test_wider_age_gate_still_blocks_future_and_bad_quality(self):
        rows, _ = monitor.run(5)
        self.assertEqual(rows[54]["eligible"], 1)
        self.assertEqual(rows[77]["eligible"], 0)
        self.assertEqual(rows[28]["eligible"], 0)


class CapstoneTests(unittest.TestCase):
    def test_baseline_acceptance(self):
        _, reports = capstone.run()
        self.assertTrue(all(r["accepted"] for r in reports.values()))
        self.assertEqual(reports["baseline"]["completed_cycles"], 3)
        self.assertEqual(reports["age_challenge"]["completed_cycles"], 2)

    def test_challenge_at_age_limit_does_not_demonstrate_trip(self):
        _, reports = capstone.run(fault_age_ms=30)
        case = reports["age_challenge"]
        self.assertFalse(case["accepted"])
        self.assertFalse(case["checks"]["stale_blocks_output"])
        self.assertTrue(reports["baseline"]["accepted"])


class CliTests(unittest.TestCase):
    def test_all_writes_parseable_outputs(self):
        with tempfile.TemporaryDirectory() as tempdir, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(main(["all", "--out", tempdir]), 0)
            folder = Path(tempdir)
            summaries = json.loads((folder/"summary.json").read_text(encoding="utf-8"))
            for name in summaries:
                with (folder/(name+".csv")).open(newline="", encoding="utf-8") as handle:
                    self.assertGreater(len(list(csv.DictReader(handle))), 0)
            self.assertEqual(set(summaries), {"calibration", "sequence", "speed", "monitor", "capstone"})


if __name__ == "__main__":
    unittest.main()

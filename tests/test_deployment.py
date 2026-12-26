"""Appendix B checks for command timing and continuous store-and-forward service."""

import unittest

from extension.deployment import standby, telemetry


class DeploymentTests(unittest.TestCase):
    def test_command_gap_uses_last_applied_output(self):
        rows, result = standby()
        self.assertEqual([r["since_failure_ms"] for r in rows], [-3, 0, 8, 12, 17, 19])
        self.assertEqual(result["failure_to_new_output_ms"], 19)
        self.assertEqual(result["applied_output_gap_ms"], 22)
        self.assertFalse(result["meets_gap_limit"])

    def test_inclusive_gap_boundary(self):
        for age, expected in [(0.999, True), (1, True), (1.001, False)]:
            with self.subTest(age_ms=age):
                self.assertEqual(standby(age_ms=age, limit_ms=20)[1]["meets_gap_limit"], expected)
        with self.assertRaises(ValueError):
            standby(transfer_ms=-1)

    def test_default_outage_budget_and_clearance(self):
        rows, result = telemetry()
        samples = {r["elapsed_s"]: r for r in rows}
        self.assertEqual(result["backlog_at_reconnect_bytes"], 9216000)
        self.assertEqual(result["outage_buffer_with_reserve_bytes"], 11520000)
        self.assertEqual(result["clearance_after_reconnect_s"], 450)
        self.assertEqual(samples[900]["backlog_bytes"], 9216000)
        self.assertEqual(samples[1320]["backlog_bytes"], 614400)
        self.assertEqual(samples[1350]["backlog_bytes"], 0)

    def test_equal_or_insufficient_service(self):
        for service, behaviour, final in [(10, "constant_backlog", 100), (7, "growing", 130)]:
            with self.subTest(drain_bytes_s=service):
                rows, result = telemetry(10, service, outage_s=10, observe_s=10)
                self.assertIsNone(result["clearance_after_reconnect_s"])
                self.assertEqual(result["post_reconnect_behaviour"], behaviour)
                self.assertEqual(list(rows)[-1]["backlog_bytes"], final)

    def test_off_grid_and_zero_duration(self):
        rows, result = telemetry(10, 14, outage_s=2.5, step_s=4, observe_s=7)
        samples = {r["elapsed_s"]: r["backlog_bytes"] for r in rows}
        self.assertEqual(result["clearance_after_reconnect_s"], 6.25)
        self.assertEqual(samples, {0:0, 2.5:25, 4:19, 8:3, 8.75:0, 9.5:0})
        empty_rows, empty = telemetry(10, 10, outage_s=0, observe_s=0)
        self.assertEqual(empty["clearance_after_reconnect_s"], 0)
        self.assertEqual(len(list(empty_rows)), 1)
        with self.assertRaises(ValueError):
            telemetry(step_s=0)


if __name__ == "__main__":
    unittest.main()

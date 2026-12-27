import json
import unittest
from pathlib import Path

from atlas.replay import review

EVENT_FILE = Path(__file__).resolve().parents[1] / "atlas" / "filter_events.jsonl"


class EvidenceReplayTests(unittest.TestCase):
    def setUp(self):
        self.events = [json.loads(line) for line in EVENT_FILE.read_text().splitlines()]

    def test_decision_time_prevents_using_a_late_record(self):
        self.assertEqual(review(self.events, 1000)["residual_kPa"], [0.192, 2.792])
        self.assertEqual(review(self.events, 1017)["outcome"], "continue monitoring")

    def test_receipt_and_age_bounds_are_inclusive(self):
        self.assertEqual(review(self.events, 1018)["residual_kPa"], [6.692, 9.292])
        self.assertEqual(review(self.events, 1040)["outcome"], "schedule inspection")
        self.assertEqual(review(self.events, 1041)["outcome"], "request evidence")

    def test_retransmission_and_file_order(self):
        again = dict(self.events[2], t_available_ms=1020)
        self.assertEqual(review(self.events, 1040), review([again] + self.events[::-1], 1040))

    def test_unknown_calibration_and_contradiction(self):
        bad = dict(self.events[2], calibration="other")
        self.assertEqual(review(self.events[:2] + [bad], 1040)["reason"], "configuration dp")
        self.assertEqual(review(self.events + [dict(self.events[2], value=10.0)], 1040)["reason"], "conflicting dp")

    def test_interval_straddles_threshold(self):
        records = self.events[:2] + [dict(self.events[2], value=25.0)]
        self.assertEqual(review(records, 1040)["outcome"], "request evidence")


if __name__ == "__main__":
    unittest.main()

import unittest

from extension.industrial_ai import RECORDS, density_interval, evaluate


class IndustrialAITests(unittest.TestCase):
    def test_paired_loss_accounting(self):
        _, result = evaluate()
        for counts in [*result["sites"].values(), result["pooled"]]:
            self.assertEqual(counts["candidate_errors"]-counts["old_errors"],
                             counts["newly_wrong"]-counts["corrected"])
        self.assertEqual((result["pooled"]["old_errors"], result["pooled"]["candidate_errors"]), (4,3))
        self.assertFalse(result["site_noninferiority_observed"])

    def test_eligibility_and_denominators(self):
        rows, result = evaluate()
        self.assertEqual((result["pooled"]["total"], result["pooled"]["eligible"]), (17,15))
        self.assertEqual(next(r for r in rows if r["roll"] == "A10")["policy_status"], "automatic")
        for r in rows:
            if r["roll"] in ("A11", "B06"):
                self.assertEqual(r["policy_status"], "unavailable")
                self.assertIsNone(r["candidate_high"])
                self.assertIsNone(r["advisory_high"])

    def test_review_budget_never_fabricates_a_label(self):
        rows, result = evaluate(review_budget=0)
        self.assertEqual(result["pooled"]["pending"],5)
        self.assertEqual(result["pooled"]["automatic"],10)
        self.assertTrue(all(r["advisory_high"] is None for r in rows if r["policy_status"] != "automatic"))
        self.assertEqual(evaluate(review_budget=9)[1]["pooled"]["review"],5)

    def test_bounds_and_sample_versus_roll(self):
        low, high = density_interval(2.07,.02)
        self.assertGreater(low, 200)
        self.assertLess(low,high)
        with self.assertRaises(ValueError):
            density_interval(2, .02, 1, 1)
        self.assertEqual(evaluate()[1]["pooled"]["automatic_errors"],1)

    def test_decisions_ignore_reference_labels(self):
        flipped = [(*r[:-1], 1-r[-1]) for r in RECORDS]
        first, _ = evaluate()
        second, _ = evaluate(flipped)
        for a,b in zip(first,second):
            for field in ("policy_status","advisory_high","incumbent_high","candidate_high"):
                self.assertEqual(a[field],b[field])


if __name__ == '__main__':
    unittest.main()

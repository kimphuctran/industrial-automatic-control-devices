"""Regression checks for the offline Chapter 10 extension."""
import unittest

from extension.edge_conveyors import calibrate, features, replay, run, stream


class EdgeTest(unittest.TestCase):
    def test_quality_gate(self):
        r = list(stream(0, 'test'))[60]
        self.assertIsNotNone(features(r))
        for bad in (dict(plc_run=False), dict(age_s=-1), dict(age_s=4),
                    dict(good=False), dict(current_a=float('nan'))):
            self.assertIsNone(features(dict(r, **bad)))

    def test_persistence_and_quality(self):
        r = list(stream(0, 'test'))[60]
        trace = replay([r, r, dict(r, good=False), r, r, r, r], 0, 3)
        self.assertEqual([x['streak'] for x in trace], [1, 2, 0, 1, 2, 3, 4])
        self.assertEqual([i for i,x in enumerate(trace) if x['new_alarm']], [5])
        self.assertIsNone(trace[2]['score'])

    def test_labels_do_not_drive_decisions(self):
        r = list(stream(1, 'test'))[60]
        a, b = replay([r, dict(r, injected=True)], 1, 1)
        self.assertEqual(a['score'], b['score'])
        self.assertEqual(a['alarm'], b['alarm'])
        self.assertAlmostEqual(a['score'], a['current_term'] + a['vibration_term'])

    def test_separate_calibration(self):
        self.assertTrue(all(not r['injected'] for r in stream(2, 'cal')))
        self.assertEqual(calibrate(range(1,101)), 99)
        with self.assertRaises(ValueError):
            calibrate([])
        with self.assertRaises(ValueError):
            replay([], 1, 0)

    def test_transfer(self):
        (_,source,a), (_,local,b) = run()
        self.assertEqual(a['coverage'], b['coverage'])
        self.assertAlmostEqual(a['coverage'], 3464/3600)
        self.assertGreater(a['alarm_fraction'], 0.75)
        self.assertEqual(b['false_per_hour'], 0)
        self.assertEqual(b['delay_s'], 2)
        self.assertEqual([r['current_a'] for r in source], [r['current_a'] for r in local])
        self.assertAlmostEqual(local[1252]['score'], 77.738, places=3)

    def test_miss_is_not_zero_delay(self):
        (_,_,a), (_,_,b) = run(target=0)
        self.assertIsNone(a['delay_s'])
        self.assertEqual(b['delay_s'], 2)

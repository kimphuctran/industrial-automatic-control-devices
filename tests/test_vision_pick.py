import itertools
import unittest

from extension.vision_pick import Trial, command_mm, constant_speed_bound_mm


class VisionPickTests(unittest.TestCase):
    def test_baseline_and_bias(self):
        trace = Trial()
        self.assertAlmostEqual(trace.observed_mm, 102)
        self.assertAlmostEqual(trace.reference_at_grasp_mm, 121)
        for age, bias, expected in [(0, 0, -19), (70, 0, 2), (70, 2, 0)]:
            aim = command_mm(trace.observed_mm, 0.30, age, bias)
            self.assertAlmostEqual(aim - trace.reference_at_grasp_mm, expected)

    def test_static_and_reversed_trials(self):
        for speed, expected in [(0, 2), (-0.30, 23)]:
            trace = Trial(actual_speed_mps=speed)
            self.assertAlmostEqual(trace.observed_mm - trace.reference_at_grasp_mm, expected)
            self.assertAlmostEqual(command_mm(trace.observed_mm, speed, 70, 2),
                                   trace.reference_at_grasp_mm)

    def test_bound_and_corner_cases(self):
        for speed in [0.30, -0.30]:
            bound = constant_speed_bound_mm(speed, 70, 0.8, 0.01, 3)
            self.assertAlmostEqual(bound, 2.43)
            errors = []
            for pos, dv, dt in itertools.product((-0.8, 0.8), (-0.01, 0.01), (-3, 3)):
                predicted = command_mm(100 + pos, speed, 70, 0)
                actual = Trial(grasp_ms=150 + dt, actual_speed_mps=speed + dv)
                errors.append(abs(predicted - actual.reference_at_grasp_mm))
            self.assertAlmostEqual(max(errors), bound)

    def test_acceleration_and_late_closure(self):
        for trace, expected in [(Trial(actual_accel_mps2=2), -4.9), (Trial(grasp_ms=170), -6)]:
            aim = command_mm(trace.observed_mm, 0.30, 70, 2)
            self.assertAlmostEqual(aim - trace.reference_at_grasp_mm, expected)
            self.assertGreater(abs(expected), 3)

    def test_invalid_times_and_uncertainty(self):
        with self.assertRaises(ValueError):
            _ = Trial(grasp_ms=60).reference_at_grasp_mm
        with self.assertRaises(ValueError):
            constant_speed_bound_mm(0.30, 70, 0.8, -0.01, 3)


if __name__ == "__main__":
    unittest.main()

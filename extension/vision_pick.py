"""A camera-guided pick in one dimension. Run with Python 3.8 or later."""
import argparse
import math
from dataclasses import dataclass


def duration_s(milliseconds):
    if not math.isfinite(milliseconds) or milliseconds < 0:
        raise ValueError("A duration must be finite and nonnegative")
    return milliseconds / 1000


@dataclass(frozen=True)
class Trial:
    # Position is in the robot base frame. Positive x follows the nominal belt.
    exposure_ms: float = 80
    grasp_ms: float = 150
    x_at_exposure_mm: float = 100
    actual_speed_mps: float = 0.30      # object speed at exposure
    actual_accel_mps2: float = 0.0     # constant over one trial
    camera_bias_mm: float = 2.0

    @property
    def age_ms(self):
        return self.grasp_ms - self.exposure_ms

    @property
    def observed_mm(self):
        return self.x_at_exposure_mm + self.camera_bias_mm

    @property
    def reference_at_grasp_mm(self):
        t = duration_s(self.age_ms)
        displacement_m = self.actual_speed_mps * t + 0.5 * self.actual_accel_mps2 * t * t
        return self.x_at_exposure_mm + 1000 * displacement_m


def command_mm(observed_mm, estimated_speed_mps, estimated_age_ms, estimated_bias_mm):
    """Controller calculation. Only supplied estimates enter the command."""
    advance_mm = 1000 * estimated_speed_mps * duration_s(estimated_age_ms)
    return observed_mm - estimated_bias_mm + advance_mm


def constant_speed_bound_mm(speed_mps, age_ms, position_error_mm, speed_error_mps, age_error_ms):
    """Upper bound when object speed is constant and tool position follows the command."""
    if min(position_error_mm, speed_error_mps, age_error_ms) < 0:
        raise ValueError("Absolute error bounds must be nonnegative")
    age_s = duration_s(age_ms)
    dt_s = duration_s(age_error_ms)
    return position_error_mm + 1000 * (
        abs(speed_mps) * dt_s + speed_error_mps * age_s + speed_error_mps * dt_s
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--speed", type=float, default=0.30, help="actual object speed at exposure (m/s)")
    parser.add_argument("--estimate-speed", type=float, default=0.30, help="speed used for prediction (m/s)")
    parser.add_argument("--grasp-ms", type=float, default=150, help="actual time of jaw closure (ms)")
    parser.add_argument("--estimate-age-ms", type=float, default=70, help="predicted exposure-to-closure time (ms)")
    parser.add_argument("--accel", type=float, default=0, help="actual constant acceleration (m/s²)")
    args = parser.parse_args()
    if not all(math.isfinite(x) for x in vars(args).values()):
        parser.error("Supply finite numerical values")
    trace = Trial(grasp_ms=args.grasp_ms, actual_speed_mps=args.speed, actual_accel_mps2=args.accel)
    if trace.age_ms < 0 or args.estimate_age_ms < 0:
        parser.error("Jaw closure must follow exposure and estimated age must be nonnegative")
    truth = trace.reference_at_grasp_mm
    print(f"Observed at exposure: {trace.observed_mm:.2f} mm; reference at jaw closure: {truth:.2f} mm")
    print("Rule                        Command/mm    Error/mm   Within ±3 mm")
    for name, age, bias in [
        ("Raw camera coordinate", 0, 0),
        ("Motion correction only", args.estimate_age_ms, 0),
        ("Motion and static bias", args.estimate_age_ms, 2),
    ]:
        aim = command_mm(trace.observed_mm, args.estimate_speed, age, bias)
        error = aim - truth
        print(f"{name:<27} {aim:9.2f}   {error:+9.2f}   {abs(error) <= 3}")
    bound = constant_speed_bound_mm(args.estimate_speed, args.estimate_age_ms, 0.8, 0.01, 3)
    print(f"Bound under the stated constant-speed assumptions: {bound:.2f} mm")
    if args.accel != 0:
        print("Acceleration is present in this trial; the constant-speed bound does not cover it.")


if __name__ == "__main__":
    main()

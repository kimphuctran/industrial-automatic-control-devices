"""Quality-gated condition monitoring with an independent healthy calibration interval."""

import math


def expected_current(load_kg, speed_rpm):
    return 0.65 + 0.032 * load_kg + 0.004 * speed_rpm


def run(age_limit_s=2.0):
    if not math.isfinite(age_limit_s) or age_limit_s < 0:
        raise ValueError("Maximum age must be finite and non-negative.")
    rows = []
    for t in range(90):
        sample_t = t - 4 if t in (32, 54, 55) else t + 1 if t == 77 else t
        load = 8.0 + 5.0 * math.sin(sample_t/6)
        speed = 140.0 + 25.0 * math.cos(sample_t/7)
        expected = expected_current(load, speed)
        phase = "calibration" if t < 20 else "fault" if 50 <= t < 70 else "healthy"
        injected_offset = 0.50 if 50 <= sample_t < 70 else 0.0
        actual = expected + 0.035*math.sin(1.7*sample_t) + injected_offset
        from_source_good = t not in (28, 62)
        age = t - sample_t
        valid = from_source_good and 0 <= age <= age_limit_s
        rows.append(dict(time_s=t, phase=phase, source_s=sample_t, age_s=age,
                         quality_good=int(from_source_good), eligible=int(valid),
                         load_kg=load, speed_rpm=speed, predicted_a=expected, measured_a=actual,
                         residual_a=actual-expected))
    threshold = max(abs(r["residual_a"]) for r in rows if r["phase"] == "calibration") + 0.06
    consecutive = 0
    for row in rows:
        if row["phase"] != "calibration" and row["eligible"] and abs(row["residual_a"]) > threshold:
            consecutive += 1
        else:
            consecutive = 0
        row.update(limit_a=threshold, quality_alarm=int(not row["eligible"]),
                   condition_alarm=int(consecutive >= 2))
    healthy = [r for r in rows if r["phase"] == "healthy" and r["eligible"]]
    fault = [r for r in rows if r["phase"] == "fault" and r["eligible"]]
    eval_rows = [r for r in rows if r["phase"] != "calibration"]
    alarms = [r for r in fault if r["condition_alarm"]]
    return rows, dict(calibration_n=20, threshold_a=threshold, heldout_total=len(eval_rows),
                      heldout_eligible=len(healthy)+len(fault), quality_alarms=sum(r["quality_alarm"] for r in eval_rows),
                      healthy_eligible=len(healthy), false_positive_samples=sum(r["condition_alarm"] for r in healthy),
                      fault_eligible=len(fault), detected_fault_samples=len(alarms),
                      first_alarm_s=alarms[0]["time_s"] if alarms else None)

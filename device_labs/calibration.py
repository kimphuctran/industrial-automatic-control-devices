"""Two-parameter calibration of a synthetic 4–20 mA weighing station."""

import math


def fit_line(xs, ys):
    if len(xs) != len(ys) or len(xs) < 2:
        raise ValueError("Calibration requires at least two paired readings.")
    x_mean = sum(xs) / len(xs)
    y_mean = sum(ys) / len(ys)
    xx = sum((x - x_mean) ** 2 for x in xs)
    if xx == 0:
        raise ValueError("Reference masses must span at least two values.")
    slope = sum((x - x_mean) * (y - y_mean) for x, y in zip(xs, ys)) / xx
    if slope <= 0:
        raise ValueError("Expected an increasing transmitter characteristic.")
    return y_mean - slope * x_mean, slope


def reference_current(kg):
    return 4.12 + 0.791 * kg


def engineering_value(current_ma, model):
    intercept, slope = model
    return (current_ma - intercept) / slope


def run(span_shift_pct=0.0):
    if not math.isfinite(span_shift_pct):
        raise ValueError("Span shift must be finite.")
    calibration_masses = [0, 5, 10, 15, 20]
    test_masses = [2, 7, 13, 18]
    training = [reference_current(x) for x in calibration_masses]
    model = fit_line(calibration_masses, training)
    perturbations = [0.008, -0.006, 0.004, -0.008]
    validation = [
        reference_current(x) + 0.791 * x * span_shift_pct / 100 + noise
        for x, noise in zip(test_masses, perturbations)
    ]
    rows = []
    for split, masses, currents in [
        ("calibration", calibration_masses, training),
        ("validation", test_masses, validation),
    ]:
        for x, ma in zip(masses, currents):
            nominal = (ma - 4.0) * 20 / 16
            corrected = engineering_value(ma, model)
            rows.append(dict(split=split, reference_kg=x, measured_ma=ma,
                             nominal_kg=nominal, corrected_kg=corrected,
                             nominal_error_kg=nominal-x, corrected_error_kg=corrected-x))
    test = [row for row in rows if row["split"] == "validation"]
    max_raw = max(abs(row["nominal_error_kg"]) for row in test)
    max_corrected = max(abs(row["corrected_error_kg"]) for row in test)
    return rows, dict(offset_ma=model[0], slope_ma_per_kg=model[1],
                      validation_n=len(test), max_nominal_error_kg=max_raw,
                      max_corrected_error_kg=max_corrected, tolerance_kg=0.05,
                      accepted=max_corrected <= 0.05)

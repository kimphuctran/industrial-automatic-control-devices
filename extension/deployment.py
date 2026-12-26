"""Simulate Appendix B's serial standby transfer and store-and-forward telemetry."""

import argparse
import csv
from heapq import merge
import json
import math
from pathlib import Path


def nonnegative(**quantities):
    for name, value in quantities.items():
        if not math.isfinite(value) or value < 0:
            raise ValueError(f"{name} must be finite and non-negative")


def standby(age_ms=3, detect_ms=8, transfer_ms=4, validate_ms=5, apply_ms=2, limit_ms=20):
    """Use failure as the zero of the event clock; all intervals are milliseconds."""
    nonnegative(age_ms=age_ms, detect_ms=detect_ms, transfer_ms=transfer_ms,
                validate_ms=validate_ms, apply_ms=apply_ms, limit_ms=limit_ms)
    events = [("last_applied_output", -age_ms), ("controller_failure", 0)]
    elapsed = 0
    for name, duration in [("failure_detected", detect_ms), ("ownership_transferred", transfer_ms),
                           ("state_validated", validate_ms), ("new_applied_output", apply_ms)]:
        elapsed += duration
        events.append((name, elapsed))
    gap = age_ms + elapsed
    rows = [dict(event=name, since_failure_ms=t, since_last_output_ms=t+age_ms) for name, t in events]
    return rows, dict(failure_to_new_output_ms=elapsed, applied_output_gap_ms=gap,
                      allowed_output_gap_ms=limit_ms, meets_gap_limit=gap <= limit_ms)


def telemetry(arrival_bytes_s=10240, drain_bytes_s=30720, outage_s=900, reserve_pct=25,
              step_s=60, observe_s=600):
    """Model a lossless, unbounded payload buffer; the step only samples the exact solution."""
    nonnegative(arrival_bytes_s=arrival_bytes_s, drain_bytes_s=drain_bytes_s, outage_s=outage_s,
                reserve_pct=reserve_pct, observe_s=observe_s)
    if not isinstance(step_s, int) or step_s <= 0:
        raise ValueError("step_s must be a positive whole number of seconds")
    initial = arrival_bytes_s * outage_s
    net = drain_bytes_s - arrival_bytes_s
    if net < 0:
        behaviour, clearance = "growing", None
    elif initial == 0:
        behaviour, clearance = "empty", 0.0
    elif net == 0:
        behaviour, clearance = "constant_backlog", None
    else:
        behaviour, clearance = "drains_to_zero", initial/net
    end = outage_s + observe_s
    breakpoints = [0, outage_s, end]
    if clearance is not None and clearance <= observe_s:
        breakpoints.append(outage_s + clearance)
    summary = dict(arrival_bytes_s=arrival_bytes_s, drain_bytes_s=drain_bytes_s,
                   net_clearance_bytes_s=net, backlog_at_reconnect_bytes=initial,
                   outage_buffer_with_reserve_bytes=math.ceil(initial*(1+reserve_pct/100)),
                   post_reconnect_behaviour=behaviour, clearance_after_reconnect_s=clearance)

    def trace():
        previous = None
        grid = range(0, math.floor(end)+1, step_s)
        for t in merge(grid, sorted(breakpoints)):
            if t == previous:
                continue
            previous = t
            reconnected = t >= outage_s
            backlog = max(0, initial - net*(t-outage_s)) if reconnected else arrival_bytes_s*t
            # At the analytical clearance time the exact value is zero.
            if reconnected and clearance is not None and t >= outage_s + clearance:
                backlog = 0
            yield dict(elapsed_s=t, phase="connected" if reconnected else "outage",
                       backlog_bytes=backlog)
    return trace(), summary


def write_csv(path, rows):
    rows = iter(rows)
    first = next(rows)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=first.keys())
        writer.writeheader()
        writer.writerow(first)
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("results/deployment"), help="output directory")
    for flag, default, meaning in [
        ("age-ms", 3, "age of previous applied command when failure occurs"),
        ("detect-ms", 8, "failure-detection delay"), ("transfer-ms", 4, "ownership-transfer delay"),
        ("validate-ms", 5, "state-validation delay"), ("apply-ms", 2, "output-delivery delay"),
        ("limit-ms", 20, "maximum allowed interval between applied outputs"),
        ("arrival-bytes-s", 10240, "continuous payload generation rate"),
        ("drain-bytes-s", 30720, "total service rate after reconnect"),
        ("outage-s", 900, "outage duration"), ("reserve-pct", 25, "extra payload capacity for the outage"),
        ("observe-s", 600, "trace duration after reconnect"),
    ]:
        parser.add_argument("--"+flag, type=float, default=default, help=meaning)
    parser.add_argument("--step-s", type=int, default=60, help="telemetry trace spacing in seconds")
    a = parser.parse_args()
    try:
        event_rows, transfer = standby(a.age_ms, a.detect_ms, a.transfer_ms, a.validate_ms, a.apply_ms, a.limit_ms)
        buffer_rows, buffer = telemetry(a.arrival_bytes_s, a.drain_bytes_s, a.outage_s, a.reserve_pct,
                                        a.step_s, a.observe_s)
    except ValueError as exc:
        parser.error(str(exc))
    a.out.mkdir(parents=True, exist_ok=True)
    write_csv(a.out/"standby.csv", event_rows)
    write_csv(a.out/"backlog.csv", buffer_rows)
    result = json.dumps(dict(standby=transfer, telemetry=buffer), indent=2, allow_nan=False)
    (a.out/"summary.json").write_text(result+"\n", encoding="utf-8")
    print(result)


if __name__ == "__main__":
    main()

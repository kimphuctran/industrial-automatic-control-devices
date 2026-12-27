"""Reconstruct filter reviews from an offline, synthetic event record."""
import argparse
import json
import math
from pathlib import Path

ASSET = "rinse-loop/filter-1"
UNITS = {"dp": "kPa", "flow": "m3/h"}
SOURCES = {"dp": ("DPT-17", "DP-2026-A"), "flow": ("FT-2", "F-2026-A")}


def current_observation(events, channel, decision_ms, max_age_ms):
    visible = [e for e in events if e["asset"] == ASSET
               and e["channel"] == channel and e["t_available_ms"] <= decision_ms]
    if not visible:
        return None, "missing " + channel
    latest = max(e["t_sample_ms"] for e in visible)
    newest = [e for e in visible if e["t_sample_ms"] == latest]
    # A retransmission may reach the consumer at a different time.
    payloads = {json.dumps({k: v for k, v in e.items() if k != "t_available_ms"},
                          sort_keys=True) for e in newest}
    if len(payloads) != 1:
        return None, "conflicting " + channel
    row = newest[0]
    if not 0 <= decision_ms - latest <= max_age_ms:
        return None, "age " + channel
    if row["t_available_ms"] < latest or row["quality"] != "good":
        return None, "clock or quality " + channel
    if row["unit"] != UNITS[channel] or (row["instrument"], row["calibration"]) != SOURCES[channel]:
        return None, "configuration " + channel
    if not all(math.isfinite(x) for x in [row["value"], row["absolute_error"]]) or row["absolute_error"] < 0:
        return None, "invalid number " + channel
    return row, ""


def review(events, decision_ms, max_age_ms=100):
    if max_age_ms < 0:
        raise ValueError("max_age_ms must be nonnegative")
    data = {}
    for channel in UNITS:
        row, reason = current_observation(events, channel, decision_ms, max_age_ms)
        if row is None:
            return {"decision_ms": decision_ms, "outcome": "request evidence", "reason": reason}
        data[channel] = row
    flow = data["flow"]["value"]
    df = data["flow"]["absolute_error"]
    if flow - df < 0:
        return {"decision_ms": decision_ms, "outcome": "request evidence", "reason": "flow outside model"}
    dp = data["dp"]["value"]
    dd = data["dp"]["absolute_error"]
    low = dp - dd - 20 * ((flow + df) / 0.75) ** 2
    high = dp + dd - 20 * ((flow - df) / 0.75) ** 2
    outcome = "schedule inspection" if low > 5 else "continue monitoring" if high <= 5 else "request evidence"
    return {"decision_ms": decision_ms, "outcome": outcome, "residual_kPa": [round(low, 3), round(high, 3)],
            "source_sequences": {name: [e["instrument"], e["session"], e["sequence"]] for name, e in data.items()}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--events", type=Path, default=Path(__file__).with_name("filter_events.jsonl"))
    parser.add_argument("--at", type=int, nargs="+", default=[1000, 1040, 1100], metavar="MS")
    opts = parser.parse_args()
    with opts.events.open(encoding="utf-8") as rows:
        events = [json.loads(row) for row in rows if row.strip()]
    for instant in opts.at:
        print(json.dumps(review(events, instant), sort_keys=True))


if __name__ == "__main__":
    main()

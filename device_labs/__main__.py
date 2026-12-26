"""Command-line runner for the five offline laboratory experiments."""

import argparse
import csv
import json
from pathlib import Path
import sys

from . import calibration, capstone, monitor, sequence, speed


EXPERIMENTS = dict(calibration=calibration.run, sequence=sequence.run, speed=speed.run,
                   monitor=monitor.run, capstone=capstone.run)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="lab", required=True)
    for name in [*EXPERIMENTS, "all"]:
        sub = subs.add_parser(name, help="run the " + name + " experiment" if name != "all" else "run every baseline")
        sub.add_argument("--out", default="results", type=Path, help="directory for CSV traces and JSON summary")
        if name == "calibration":
            sub.add_argument("--span-shift-pct", type=float, default=0.0, help="post-calibration span change, percent")
        if name == "sequence":
            sub.add_argument("--scenario", choices=["nominal", "stale", "jam"], default="stale")
        if name == "speed":
            sub.add_argument("--high-rpm", type=float, default=320.0, help="reference during the high-demand stage")
        if name == "monitor":
            sub.add_argument("--age-limit-s", type=float, default=2.0, help="maximum eligible source age, inclusive")
        if name == "capstone":
            sub.add_argument("--fault-age-ms", type=int, default=40, help="age of the challenged sensor frame")
    args = vars(parser.parse_args(argv))
    name, out = args.pop("lab"), args.pop("out")
    out.mkdir(parents=True, exist_ok=True)
    summaries = {}
    try:
        for lab in EXPERIMENTS if name == "all" else (name,):
            rows, summary = EXPERIMENTS[lab](**args)
            with (out / (lab + ".csv")).open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(rows)
            summaries[lab] = summary
    except ValueError as exc:
        parser.error(str(exc))
    content = json.dumps(summaries, indent=2, allow_nan=False, ensure_ascii=False)
    summary_file = "summary.json" if name == "all" else name + "_summary.json"
    (out / summary_file).write_text(content + "\n", encoding="utf-8")
    print(content)
    return 0


if __name__ == "__main__":
    sys.exit(main())

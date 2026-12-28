"""Build the desktop C++ replay and compare two controllers with expected outputs."""
import argparse
import csv
import itertools
from pathlib import Path
import subprocess
import tempfile

from inspection import Inspector

HERE = Path(__file__).resolve().parent
COLUMNS = ["t_ms", "run", "present", "quality_ok", "mass_g", "state_code", "event_code"]


def read_trace(path):
    with path.open(newline="") as stream:
        reader = csv.reader(stream)
        if next(reader, []) != COLUMNS:
            raise ValueError(f"{path}: expected columns {COLUMNS}")
        rows = []
        next_time = 0
        for line, fields in enumerate(reader, 2):
            if len(fields) != len(COLUMNS):
                raise ValueError(f"{path}:{line}: expected seven integers")
            t, run, present, valid, mass, state, event = map(int, fields)
            if t != next_time or any(b not in (0, 1) for b in (run, present, valid)):
                raise ValueError(f"{path}:{line}: check the 10 ms clock and input bits")
            if not -(2**31) <= mass < 2**31 or state not in range(3) or event not in range(3):
                raise ValueError(f"{path}:{line}: input mass or expected code outside its range")
            rows.append(((run, present, valid, mass), (state, event)))
            next_time += 10
        if not rows:
            raise ValueError(f"{path}: empty trace")
        return rows


def boundary_trace():
    # Build each initial state afresh, then exercise every input-bit combination.
    disabled = ((0, 0, 1, 1000), (0, 0))
    waiting = ((1, 1, 1, 1000), (1, 0))
    armed = ((1, 0, 1, 1000), (2, 0))
    rows = []
    for initial, setup in enumerate(([disabled], [disabled, waiting], [disabled, waiting, armed])):
        for run, present, valid in itertools.product((0, 1), repeat=3):
            for mass in (-(2**31), 989, 990, 1000, 1010, 1011, 2**31 - 1):
                rows.extend(setup)
                # Transition-table oracle, independent of the two controller functions.
                state_after = 0 if not run else (1 if initial == 0 or present else 2)
                triggered = run and present and initial == 2
                good = valid and 990 <= mass <= 1010
                event = (1 if good else 2) if triggered else 0
                rows.append(((run, present, valid, mass), (state_after, event)))
    return rows


def compare(rows, binary, show=False):
    station = Inspector()
    inputs = "".join(" ".join(map(str, image)) + "\n" for image, _ in rows)
    result = subprocess.run([binary], input=inputs, capture_output=True, text=True, check=True)
    cpp_rows = [tuple(map(int, line.split())) for line in result.stdout.splitlines()]
    if len(cpp_rows) != len(rows):
        raise AssertionError(f"Expected {len(rows)} replies, got {len(cpp_rows)}")
    if show:
        print("t_ms  run present quality  mass_g  state  event")
    for i, ((image, expected), cpp) in enumerate(zip(rows, cpp_rows)):
        python = station.scan(*image)
        if python != expected or cpp != expected:
            raise AssertionError(f"Scan {i}, image {image}: expected {expected}, Python {python}, C++ {cpp}")
        if show:
            print(f"{10*i:4}  {image[0]:3} {image[1]:7} {image[2]:7} {image[3]:7} {cpp[0]:6} {cpp[1]:6}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", type=Path, default=HERE / "trace.csv")
    parser.add_argument("--show", action="store_true", help="print the expected and matched classroom trace")
    args = parser.parse_args()
    fixture = read_trace(args.trace)
    with tempfile.TemporaryDirectory() as working:
        binary = Path(working) / "inspection-replay"
        subprocess.run(["c++", "-std=c++17", "-Wall", "-Wextra", "-pedantic", "-Werror",
                        str(HERE / "replay.cpp"), "-o", str(binary)], check=True)
        compare(fixture, binary, args.show)
        compare(boundary_trace(), binary)
    print(f"PASS: {len(fixture)} trace rows and 168 independent boundary transitions matched in Python and C++.")


if __name__ == "__main__":
    main()

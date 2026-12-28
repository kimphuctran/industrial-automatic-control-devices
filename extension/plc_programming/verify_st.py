"""Replay the classroom trace on the IronPLC virtual machine (optional toolchain)."""
from pathlib import Path
import subprocess
import tempfile

from verify import HERE, read_trace


def fixture_source(rows):
    cases = []
    for i, ((run, present, valid, mass), (state, event)) in enumerate(rows):
        bits = ["TRUE" if bit else "FALSE" for bit in (run, present, valid)]
        cases.append(
            f"    {i}: EnableScan := {bits[0]}; Part := {bits[1]}; Valid := {bits[2]}; "
            f"Mass := {mass}; ExpectedState := {state}; ExpectedEvent := {event};"
        )
    return """PROGRAM ReplayFixture
VAR
    Station : FB_Inspect;
    StepIndex : DINT := 0;
    Errors : DINT := 0;
    EnableScan, Part, Valid : BOOL;
    Mass : DINT;
    ExpectedState, ExpectedEvent : USINT;
END_VAR
CASE StepIndex OF
""" + "\n".join(cases) + """
END_CASE;
Station(Run := EnableScan, Present := Part, QualityOK := Valid, MassG := Mass);
IF (Station.StateCode <> ExpectedState) OR (Station.EventCode <> ExpectedEvent) THEN
    Errors := Errors + 1;
END_IF;
StepIndex := StepIndex + 1;
END_PROGRAM
CONFIGURATION TeachingBench
    RESOURCE Cpu ON PLC
        TASK Cycle(INTERVAL := T#10ms, PRIORITY := 1);
        PROGRAM Replay WITH Cycle : ReplayFixture;
    END_RESOURCE
END_CONFIGURATION
"""


def main():
    rows = read_trace(HERE / "trace.csv")
    with tempfile.TemporaryDirectory() as working:
        source = Path(working) / "fixture.st"
        bytecode = Path(working) / "fixture.iplc"
        source.write_text(fixture_source(rows))
        subprocess.run(["ironplcc", "compile", str(HERE / "FB_Inspect.st"), str(source),
                        "-o", str(bytecode)], check=True)
        result = subprocess.run(["ironplcvm", "run", str(bytecode), "--scans", str(len(rows)),
                                 "--dump-vars"], check=True, capture_output=True, text=True)
    values = dict(line.split(": ", 1) for line in result.stdout.splitlines() if ": " in line)
    if values.get("StepIndex") != str(len(rows)) or values.get("Errors") != "0":
        raise AssertionError(result.stdout)
    print(f"PASS: {len(rows)} PLC scans matched in the Structured Text VM.")


if __name__ == "__main__":
    main()

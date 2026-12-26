"""Commission a synthetic weighing conveyor and spring-return rejection gate."""

from .calibration import engineering_value, fit_line, reference_current
from .sequence import Diverter, Inputs
from .speed import SpeedLoop


def run(fault_age_ms=40):
    if fault_age_ms < 0:
        raise ValueError("Injected age must be non-negative.")
    references = [0, 5, 10, 15, 20]
    scale = fit_line(references, [reference_current(x) for x in references])
    arrivals = {3200: 8.0, 3600: 14.0, 4200: 16.0, 4800: 17.5}
    rows, reports = [], {}
    for case in ("baseline", "age_challenge"):
        ctl = Diverter()
        drive = SpeedLoop(dt=0.01)
        position = 0.0
        completed = 0
        case_rows = []
        for t in range(0, 5101, 10):
            mass = arrivals.get(t)
            observed = engineering_value(reference_current(mass)+0.004, scale) if mass is not None else None
            speed_ok = abs(drive.rpm-140) <= 3
            # This classifier runs only at a part arrival. An off-speed part is recorded as held for review.
            reject = observed is not None and observed > 12.0 and speed_ok
            injected = case == "age_challenge" and t == 4210
            src = t-fault_age_ms if injected else t
            s = Inputs(t, src, home=position <= 0.001, extended=position >= 0.999,
                       part=reject, reset=t in (10, 4500), start=t in (30, 4600))
            before = ctl.state
            cmd = ctl.scan(s)
            did_complete = before == "RETRACTING" and ctl.state == "READY"
            completed += int(did_complete)
            case_rows.append(dict(case=case, time_ms=t, sample_ms=src, measured_rpm=drive.rpm,
                                  mass_kg=mass, indicated_kg=observed, review=int(mass is not None and not speed_ok),
                                  reject_request=int(reject), home=int(s.home), extended=int(s.extended),
                                  reset=int(s.reset), start=int(s.start), state=ctl.state,
                                  extend_command=int(cmd), reason=ctl.reason, completed=int(did_complete)))
            # The physical models advance only after outputs are written.
            position = min(1.0, max(0.0, position + (0.25 if cmd else -0.25)))
            drive.step(140.0)
        by_t = {r["time_ms"]: r for r in case_rows}
        accepted = {t for t in arrivals if by_t[t]["extend_command"]}
        checks = dict(arrival_speed_ok=all(not by_t[t]["review"] for t in arrivals),
                      sorting_at_arrival=(accepted == {3600, 4200, 4800}),
                      completed_cycles=(completed == (3 if case == "baseline" else 2)))
        if case == "age_challenge":
            checks["fault_in_motion"] = by_t[4200]["extend_command"] == 1
            checks["stale_blocks_output"] = by_t[4210]["reason"] == "invalid_sample" and not by_t[4210]["extend_command"]
            checks["hold_until_reset"] = all(by_t[t]["state"] == "HOLD" for t in range(4220,4500,10))
            checks["separate_restart"] = by_t[4500]["state"] == "STOPPED" and by_t[4600]["state"] == "READY"
        reports[case] = dict(completed_cycles=completed, checks=checks, accepted=all(checks.values()))
        rows.extend(case_rows)
    return rows, reports

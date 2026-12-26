"""A scan-based diverter with one spring-return command and two position switches."""

from dataclasses import dataclass


@dataclass
class Inputs:
    now_ms: int
    sample_ms: int
    good: bool = True
    home: bool = True
    extended: bool = False
    part: bool = False
    reset: bool = False
    start: bool = False
    permit: bool = True


class Diverter:
    def __init__(self, max_age_ms=30, timeout_ms=80):
        self.state = "HOLD"
        self.reason = "power_up"
        self.max_age_ms = max_age_ms
        self.timeout_ms = timeout_ms
        self.entered_ms = 0
        self.last = Inputs(0, 0)

    def transition(self, state, now, reason=""):
        self.state, self.entered_ms, self.reason = state, now, reason

    def scan(self, s):
        age = s.now_ms - s.sample_ms
        edge_reset = s.reset and not self.last.reset
        edge_start = s.start and not self.last.start
        edge_part = s.part and not self.last.part
        if not s.permit:
            self.transition("HOLD", s.now_ms, "permit_lost")
        elif not s.good or not 0 <= age <= self.max_age_ms:
            self.transition("HOLD", s.now_ms, "invalid_sample")
        elif s.home and s.extended:
            self.transition("HOLD", s.now_ms, "position_conflict")
        elif self.state == "HOLD":
            if edge_reset and s.home and not s.start and not s.part:
                self.transition("STOPPED", s.now_ms)
        elif self.state == "STOPPED":
            if edge_start and s.home and not s.part:
                self.transition("READY", s.now_ms)
        elif self.state == "READY":
            if not s.home:
                self.transition("HOLD", s.now_ms, "home_lost")
            elif edge_part:
                self.transition("EXTENDING", s.now_ms)
        elif self.state in ("EXTENDING", "RETRACTING"):
            elapsed_ms = s.now_ms - self.entered_ms
            reached = s.extended if self.state == "EXTENDING" else s.home
            if reached and elapsed_ms <= self.timeout_ms:
                next_state = "RETRACTING" if self.state == "EXTENDING" else "READY"
                self.transition(next_state, s.now_ms)
            elif elapsed_ms >= self.timeout_ms:
                self.transition("HOLD", s.now_ms, "travel_timeout")
        self.last = s
        return self.state == "EXTENDING"


def run(scenario="stale"):
    if scenario not in ("nominal", "stale", "jam"):
        raise ValueError("Choose nominal, stale, or jam.")
    ctl = Diverter()
    rows = []
    for t in range(0, 241, 10):
        sample = t - 40 if t == 110 and scenario == "stale" else t
        delayed = scenario == "jam"
        home = t < 50 or t >= (150 if delayed else 90)
        extended = t == 60 and not delayed
        packet = Inputs(t, sample, home=home, extended=extended, part=t == 40,
                        reset=t in (10, 160), start=t in (30, 180))
        command = ctl.scan(packet)
        rows.append(dict(time_ms=t, sample_ms=sample, age_ms=t-sample,
                         home=int(home), extended=int(extended), part=int(packet.part),
                         reset=int(packet.reset), start=int(packet.start),
                         state=ctl.state, extend_command=int(command), reason=ctl.reason))
    hold_reasons = sorted({r["reason"] for r in rows if r["reason"] not in ("", "power_up")})
    return rows, dict(scenario=scenario, scans=len(rows),
                      extension_scans=sum(r["extend_command"] for r in rows),
                      hold_reasons=hold_reasons, final_state=ctl.state)

"""Inertial motor model with explicit scan order and a saturated PI drive."""

import math


class SpeedLoop:
    def __init__(self, antiwindup=True, dt=0.05):
        self.antiwindup = antiwindup
        self.dt = dt
        self.rpm = 0.0
        self.integral = 0.0

    def step(self, reference):
        error = reference - self.rpm
        proposed = self.integral + 0.025 * self.dt * error
        demand = 0.008 * error + proposed
        pushes_past_limit = (demand > 1 and error > 0) or (demand < 0 and error < 0)
        if not self.antiwindup or not pushes_past_limit:
            self.integral = proposed
        demand = 0.008 * error + self.integral
        drive = min(1.0, max(0.0, demand))
        # Exact solution with a constant input over one step, time constant 0.60 s.
        decay = math.exp(-self.dt / 0.60)
        self.rpm = self.rpm * decay + 240.0 * drive * (1-decay)
        return drive


def run(high_rpm=320.0):
    if not math.isfinite(high_rpm) or high_rpm <= 0:
        raise ValueError("The high reference must be finite and positive.")
    rows, summary = [], {}
    dt = 0.05
    for name in ("conditional", "plain"):
        loop = SpeedLoop(antiwindup=name == "conditional", dt=dt)
        post_errors = []
        for i in range(240):
            t = i * dt
            ref = 140.0 if i < 40 else high_rpm if i < 100 else 120.0
            before = loop.rpm
            drive = loop.step(ref)
            rows.append(dict(controller=name, time_s=t, reference_rpm=ref, measured_rpm=before,
                             duty=drive, integrator=loop.integral, end_of_step_rpm=loop.rpm))
            if i >= 100:
                post_errors.append(abs(ref-loop.rpm))
        # Earliest post-release sample after which every remaining sample is in band.
        outside = [i for i, err in enumerate(post_errors) if err > 3.0]
        first_stable = (max(outside) + 1) if outside else 0
        settling = (first_stable + 1) * dt if first_stable < len(post_errors) else None
        summary[name] = dict(recovery_iae_rpm_s=sum(post_errors)*dt,
                             recovery_settling_s=settling, final_rpm=loop.rpm)
    return rows, summary

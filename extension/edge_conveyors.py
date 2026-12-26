"""Offline classroom experiment, no machine connection and no measured data.

Run from the repository root with python -m extension.edge_conveyors.
"""
import argparse
import csv
from math import ceil, isfinite
from pathlib import Path
from random import Random

from device_labs.monitor import expected_current


def stream(machine, split):
    """One feature window per second. Fixed seeds separate calibration and test."""
    offsets = (0.0, 0.045, 0.17)
    if machine not in range(3) or split not in ('cal', 'test'):
        raise ValueError('Choose machine 0, 1 or 2 and split cal or test.')
    test = split == 'test'
    rng = Random(100 * machine + int(test))
    for t in range(3600 if test else 900):
        running = t % 300 >= 10
        high_load = (t // 60 + machine) % 2
        load = 8 + 6 * high_load + rng.uniform(-0.5, 0.5)
        rpm = 140 + machine * 10 + rng.uniform(-2, 2) if running else 0
        age = 4 if t % 431 == 50 else 0
        quality = t % 509 != 0
        event = test and 1250 <= t < 1370
        # The two measurements have independent noise, but share the disturbance.
        current = (expected_current(load, rpm) + offsets[machine] +
                   rng.gauss(0, 0.035) + (0.12 if event else 0)) if running else 0
        vibration = (0.25 + 0.002 * rpm + rng.gauss(0, 0.025) +
                     (0.065 if event else 0)) if running else 0
        yield dict(time_s=t, plc_run=running, age_s=age, good=quality,
                   load_kg=load, speed_rpm=rpm, current_a=current,
                   vibration_rms_mm_s=vibration, injected=event)


def features(r):
    """Reject invalid observations before calculating a model residual."""
    if not (r['plc_run'] and r['good'] and 0 <= r['age_s'] <= 2):
        return None
    load, rpm, current, vibration = (r[k] for k in
        ('load_kg', 'speed_rpm', 'current_a', 'vibration_rms_mm_s'))
    if not all(map(isfinite, (load, rpm, current, vibration))):
        return None
    return ((current - expected_current(load, rpm)) / 0.035,
            (vibration - (0.25 + 0.002 * rpm)) / 0.025)


def scores(rows):
    for r in rows:
        x = features(r)
        if x is not None:
            yield sum(v*v for v in x)


def calibrate(values):
    ordered = sorted(values)
    if not ordered:
        raise ValueError('Need eligible healthy calibration windows.')
    return ordered[ceil(0.99 * len(ordered)) - 1]


def replay(rows, threshold, persistence):
    if not isinstance(persistence, int) or persistence < 1:
        raise ValueError('Persistence must be a positive integer.')
    if not isfinite(threshold) or threshold < 0:
        raise ValueError('Invalid threshold.')
    streak = 0
    trace = []
    for r in rows:
        x = features(r)
        terms = [v*v for v in x] if x is not None else [None, None]
        score = sum(terms) if x is not None else None
        streak = streak + 1 if score is not None and score > threshold else 0
        trace.append(dict(r, eligible=x is not None, current_term=terms[0],
                          vibration_term=terms[1], score=score, threshold=threshold,
                          streak=streak, alarm=streak >= persistence,
                          new_alarm=streak == persistence))
    return trace


def metrics(trace):
    healthy = [r for r in trace if r['eligible'] and not r['injected']]
    event = [r for r in trace if r['injected']]
    if not healthy or not event:
        raise ValueError('Need eligible healthy time and one labelled event.')
    # An alarm already active at onset earns no detection credit.
    first = next((r for r in event if r['new_alarm']), None)
    return dict(coverage=sum(r['eligible'] for r in trace)/len(trace),
                false_per_hour=3600*sum(r['new_alarm'] for r in healthy)/len(healthy),
                delay_s=first['time_s']-event[0]['time_s'] if first else None,
                alarm_fraction=sum(r['alarm'] for r in healthy)/len(healthy))


def run(target=2, persistence=3):
    local = list(scores(stream(target, 'cal')))
    source = [v for i in range(3) if i != target for v in scores(stream(i, 'cal'))]
    rows = list(stream(target, 'test'))
    for name, calibration in [('source', source), ('local', local)]:
        limit = calibrate(calibration)
        trace = replay(rows, limit, persistence)
        yield name, trace, metrics(trace)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--target', type=int, choices=range(3), default=2)
    parser.add_argument('--persistence', type=int, default=3)
    parser.add_argument('--out', type=Path, default=Path('results/edge'))
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    for name, trace, stats in run(args.target, args.persistence):
        path = args.out / ('machine%d_k%d_%s.csv' % (args.target, args.persistence, name))
        with path.open('w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=list(trace[0]))
            writer.writeheader()
            writer.writerows(trace)
        print(path, 'threshold=%.3f' % trace[0]['threshold'], stats)


if __name__ == '__main__':
    main()

"""Appendix D: deterministic, offline, two-site audit of an advisory textile classifier."""

import argparse
import csv
import json
import math
from pathlib import Path


# Site, roll, optical estimate (g/m²), swatch mass (g), age (ms), quality, independent roll reference.
# References are synthetic retrospective labels and are read only when scoring the frozen policies.
RECORDS = [
    ("A", "A01", 203, 1.92, 100, True, 0), ("A", "A02", 197, 2.08, 100, True, 1),
    ("A", "A03", 198, 2.02, 120, True, 1), ("A", "A04", 202, 1.99, 150, True, 0),
    ("A", "A05", 203, 1.99, 200, True, 1), ("A", "A06", 195, 1.90, 180, True, 0),
    ("A", "A07", 208, 2.16, 300, True, 1), ("A", "A08", 196, 1.92, 240, True, 0),
    ("A", "A09", 192, 1.95, 220, True, 0), ("A", "A10", 206, 2.05, 500, True, 1),
    ("A", "A11", 206, 2.16, 800, True, 1), ("B", "B01", 195, 2.07, 130, True, 0),
    ("B", "B02", 204, 1.99, 170, True, 1), ("B", "B03", 195, 1.94, 210, True, 0),
    ("B", "B04", 206, 2.06, 170, True, 1), ("B", "B05", 201, 2.01, 200, True, 1),
    ("B", "B06", 199, 1.95, 100, False, 0),
]


def density_interval(mass_g, mass_bound_g, area_cm2=100.0, area_bound_cm2=1.0):
    """Propagate absolute measurement bounds for 10,000 m/A, in grams per square metre."""
    if not all(math.isfinite(x) for x in (mass_g, mass_bound_g, area_cm2, area_bound_cm2)):
        raise ValueError("Mass and area inputs must be finite.")
    if not 0 <= mass_bound_g <= mass_g or not 0 <= area_bound_cm2 < area_cm2:
        raise ValueError("Uncertainty bounds must leave non-negative mass and positive area.")
    return (10000*(mass_g-mass_bound_g)/(area_cm2+area_bound_cm2),
            10000*(mass_g+mass_bound_g)/(area_cm2-area_bound_cm2))


def evaluate(records=RECORDS, review_budget=1, max_age_ms=500, mass_bound_g=0.02):
    if not isinstance(review_budget, int) or review_budget < 0:
        raise ValueError("The per-site review budget must be a non-negative integer.")
    if not math.isfinite(max_age_ms) or max_age_ms < 0:
        raise ValueError("The age limit must be finite and non-negative.")
    if not math.isfinite(mass_bound_g) or mass_bound_g < 0:
        raise ValueError("The mass bound must be finite and non-negative.")
    sites, rows = {}, []
    for site, roll, optical, mass, age, good, reference in records:
        if site not in sites:
            sites[site] = dict(total=0, eligible=0, old_errors=0, candidate_errors=0, corrected=0,
                               newly_wrong=0, automatic=0, automatic_errors=0, review=0,
                               pending=0, unavailable=0)
        counts = sites[site]
        counts["total"] += 1
        old = int(optical > 200)
        low = high = candidate = advisory = None
        if not good or not 0 <= age <= max_age_ms:
            outcome = "unavailable"
        else:
            low, high = density_interval(mass, mass_bound_g)
            candidate = int(100 * mass > 200)  # nominal area is 100 cm²
            if low > 200 or high <= 200:
                outcome = "automatic"
                advisory = int(low > 200)
            elif counts["review"] < review_budget:
                outcome = "review"
            else:
                outcome = "pending"
            counts["eligible"] += 1
            counts["old_errors"] += int(old != reference)
            counts["candidate_errors"] += int(candidate != reference)
            counts["corrected"] += int(old != reference and candidate == reference)
            counts["newly_wrong"] += int(old == reference and candidate != reference)
        counts[outcome] += 1
        if advisory is not None:
            counts["automatic_errors"] += int(advisory != reference)
        rows.append(dict(site=site, roll=roll, optical_gsm=optical, mass_g=mass,
                         age_ms=age, good_quality=int(good), lower_gsm=low, upper_gsm=high,
                         incumbent_high=old, candidate_high=candidate, policy_status=outcome,
                         advisory_high=advisory, retrospective_reference_high=reference))
    totals = {key:sum(site[key] for site in sites.values()) for key in next(iter(sites.values()), {})}
    return rows, dict(sites=sites, pooled=totals, site_noninferiority_observed=bool(sites) and all(
        s["eligible"] > 0 and s["candidate_errors"] <= s["old_errors"] for s in sites.values()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("results/industrial_ai"))
    parser.add_argument("--review-budget", type=int, default=1, help="first uncertain records sent for review per site")
    parser.add_argument("--max-age-ms", type=float, default=500, help="inclusive maximum age of the swatch record")
    parser.add_argument("--mass-bound-g", type=float, default=0.02, help="absolute mass measurement bound, grams")
    settings = parser.parse_args()
    try:
        rows, result = evaluate(review_budget=settings.review_budget, max_age_ms=settings.max_age_ms,
                                mass_bound_g=settings.mass_bound_g)
    except ValueError as exc:
        parser.error(str(exc))
    settings.out.mkdir(parents=True, exist_ok=True)
    with (settings.out/"roll_audit.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    data = json.dumps(result, indent=2, allow_nan=False)
    (settings.out/"summary.json").write_text(data+"\n", encoding="utf-8")
    print(data)


if __name__ == "__main__":
    main()

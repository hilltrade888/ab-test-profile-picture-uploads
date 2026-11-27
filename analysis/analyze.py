"""Analyse experiment results from a per-user CSV.

Usage:
    python analysis/analyze.py data/sample_results.csv

CSV columns: user_id, variant, device, uploaded (0/1), completed_onboarding (0/1)
"""
from __future__ import annotations

import csv
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from abstats import srm_check, two_proportion_ztest  # noqa: E402

PLANNED = {"control": 34, "photo_spotlight": 33, "save_nudge": 33}
ALPHA = 0.05 / 2  # Bonferroni: two variations compared with control
GUARDRAIL_MAX_DROP = 0.01  # onboarding completion may not drop more than 1 point


def load(path: str) -> dict:
    groups = defaultdict(lambda: {"n": 0, "uploaded": 0, "completed": 0})
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            g = groups[row["variant"]]
            g["n"] += 1
            g["uploaded"] += int(row["uploaded"])
            g["completed"] += int(row["completed_onboarding"])
    return groups


def report(groups: dict) -> list[dict]:
    names = list(PLANNED)
    srm_p = srm_check([groups[v]["n"] for v in names], [PLANNED[v] for v in names])
    print(f"Sample ratio check p = {srm_p:.4f} ({'OK' if srm_p >= 0.001 else 'MISMATCH - do not trust results'})")
    c = groups["control"]
    results = []
    for v in names[1:]:
        t = groups[v]
        up = two_proportion_ztest(c["uploaded"], c["n"], t["uploaded"], t["n"])
        comp = two_proportion_ztest(c["completed"], c["n"], t["completed"], t["n"])
        guard_ok = comp["abs_lift"] > -GUARDRAIL_MAX_DROP or comp["p_value"] >= ALPHA
        win = up["p_value"] < ALPHA and up["abs_lift"] > 0 and guard_ok
        results.append({"variant": v, "upload": up, "completion": comp, "ship": win})
        lo, hi = up["ci95"]
        print(
            f"\n{v}: upload {up['treatment_rate']:.1%} vs control {up['control_rate']:.1%} "
            f"(+{up['abs_lift']*100:.1f} pts, 95% CI {lo*100:.1f} to {hi*100:.1f}, p = {up['p_value']:.4f})"
        )
        print(f"  completion {comp['treatment_rate']:.1%} vs {comp['control_rate']:.1%} -> guardrail {'OK' if guard_ok else 'FAILED'}")
        print(f"  decision: {'SHIP candidate' if win else 'do not ship'}")
    return results


if __name__ == "__main__":
    report(load(sys.argv[1] if len(sys.argv) > 1 else "data/sample_results.csv"))

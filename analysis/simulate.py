"""Generate a synthetic results file so the analysis can be run end to end.

The rates below are made-up assumptions for demonstration, not real data.
"""
import csv
import random
import sys

RATES = {  # (upload rate, onboarding completion rate)
    "control": (0.30, 0.92),
    "photo_spotlight": (0.37, 0.91),
    "save_nudge": (0.34, 0.92),
}
WEIGHTS = [34, 33, 33]


def main(path="data/sample_results.csv", n=5000, seed=42):
    rng = random.Random(seed)
    names = list(RATES)
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["user_id", "variant", "device", "uploaded", "completed_onboarding"])
        for i in range(n):
            v = rng.choices(names, WEIGHTS)[0]
            up, comp = RATES[v]
            w.writerow([f"u{i:05d}", v, rng.choice(["desktop", "mobile"]), int(rng.random() < up), int(rng.random() < comp)])


if __name__ == "__main__":
    main(*(sys.argv[1:2] or []))

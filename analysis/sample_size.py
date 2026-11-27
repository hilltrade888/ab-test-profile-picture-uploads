"""Print the sample size and run time used in the proposal."""
import sys

from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from abstats import sample_size_per_group  # noqa: E402

BASELINE, TARGET, DAILY_USERS, GROUPS = 0.30, 0.35, 500, 3

if __name__ == "__main__":
    n = sample_size_per_group(BASELINE, TARGET, alpha=0.05 / 2, power=0.8)
    total = n * GROUPS
    print(f"Per group: {n:,}  Total: {total:,}  Days at {DAILY_USERS}/day: {round(total / DAILY_USERS)} (run 14 for two full weeks)")

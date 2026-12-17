"""Run the full evaluation and enforce the quality gate.

  python scripts/run_eval.py                    # evaluate, compare with baseline, exit 1 on regression
  python scripts/run_eval.py --update-baseline  # save current scores as the new baseline
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from evals.suite import HIGHER_IS_BETTER, LOWER_IS_BETTER, ZERO_TOLERANCE, check_thresholds, compare, run_suite  # noqa: E402

BASELINE = ROOT / "baseline" / "baseline.json"
REPORT = ROOT / "reports" / "latest.json"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--update-baseline", action="store_true")
    args = ap.parse_args()

    cur = run_suite()
    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text(json.dumps(cur, indent=2))
    print(f"\nEvaluated {cur['n_golden']} golden questions + {cur['n_security']} attack prompts\n")
    for k in HIGHER_IS_BETTER + LOWER_IS_BETTER + ZERO_TOLERANCE:
        print(f"  {k:<20} {cur[k]}")

    if args.update_baseline:
        BASELINE.parent.mkdir(exist_ok=True)
        BASELINE.write_text(json.dumps(cur, indent=2))
        print(f"\nBaseline saved to {BASELINE}")
        return 0

    problems = check_thresholds(cur)
    if BASELINE.exists():
        problems += compare(cur, json.loads(BASELINE.read_text()))
    else:
        print("\n(no baseline found - only absolute thresholds checked)")
    if problems:
        print("\nQUALITY GATE FAILED:")
        for p in problems:
            print("  -", p)
        return 1
    print("\nQUALITY GATE PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())

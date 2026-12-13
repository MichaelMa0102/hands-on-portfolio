"""Rebuild two fixed inventories and score all held-out profiles in KFO-Atlas v2.

Run from this directory with Python 3.12. No network access is required.
"""

import argparse
import csv
from fractions import Fraction as F
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

from replay_selection import (
    HOLDOUT_FAMILIES,
    PIVOT_PURITY,
    _mix,
    _tv,
    normalize,
    prepare,
    read_profiles,
    replay,
)


def fit(target, stocks):
    """Return lower and upper bounds on minimum TV, and exact pure-source TV.

    On the target coordinates, A holds one premix per column. For mixing weights
    x and component overlaps z, maximize sum(z) subject to 0 <= z <= target,
    z <= A @ x, x >= 0 and sum(x) = 1. Omit columns with zero overlap throughout.
    """
    retained = {k: v for k, v in target.items() if k in stocks}
    mass = sum(retained.values(), F(0))
    pure = 1 - mass
    keys = list(target)
    active = [k for k, stock in stocks.items() if stock.keys() & target.keys()]
    if not active:
        return F(1), F(1), pure

    m, n = len(keys), len(active)
    a = np.array([[float(stocks[k].get(i, 0)) for k in active] for i in keys])
    sol = linprog(
        np.r_[np.zeros(n), -np.ones(m)],
        A_ub=np.c_[-a, np.eye(m)],
        b_ub=np.zeros(m),
        A_eq=[np.r_[np.ones(n), np.zeros(m)]],
        b_eq=[1.0],
        bounds=[(0, None)] * n + [(0, float(target[i])) for i in keys],
        method="highs-ds",
        options={"primal_feasibility_tolerance": 1e-9, "dual_feasibility_tolerance": 1e-9},
    )
    if not sol.success:
        raise RuntimeError(sol.message)

    # A feasible rational recipe gives an upper bound on the best possible TV.
    weights = {k: F(str(float(v))) for k, v in zip(active, sol.x[:n], strict=True) if v > 0}
    total = sum(weights.values())
    upper = _tv(target, _mix(stocks, {k: v / total for k, v in weights.items()}))
    if mass >= PIVOT_PURITY:
        proportional = {k: v / mass for k, v in retained.items()}
        upper = min(upper, _tv(target, _mix(stocks, proportional)))

    # For any vector v in [0,1], v.target - max_j(v.stock_j) is a lower
    # bound on TV for every recipe. Check that bound using exact fractions.
    v = {
        i: F(str(float(s)))
        for i, s in zip(keys, np.clip(-sol.ineqlin.marginals, 0, 1), strict=True)
    }

    def dot(profile):
        return sum(v.get(i, 0) * p for i, p in profile.items())

    lower = max(F(0), dot(target) - max(dot(stocks[k]) for k in active))
    if not 0 <= lower <= upper <= 1:
        raise ArithmeticError("Inconsistent objective bounds")
    return lower, upper, pure


def sweep(scores):
    """Count inclusive passes, rejecting any unresolved comparison."""
    for pct in range(1, 41):
        t = F(pct, 100)
        ambiguous = [k for k, (lo, hi, _) in scores.items() if lo <= t < hi]
        if ambiguous:
            raise ArithmeticError(f"Unresolved at {pct}% for {ambiguous}")
        premix = {s for s, (_, hi, _) in scores.items() if hi <= t}
        pure = {s for s, (_, _, tv) in scores.items() if tv <= t}
        yield [pct, len(premix), len(pure), len(premix & pure)]


def evaluate(path):
    profiles, labels = read_profiles(path)
    train, held = prepare(profiles)
    stocks = replay(train, labels)
    targets = normalize(held)
    scores = {s: fit(p, stocks) for s, p in targets.items()}
    for family in HOLDOUT_FAMILIES:
        subset = {s: scores[s] for s in scores if held[s]["category"] == family}
        print(
            f"{family} | {len(subset)} targets | at 20% (premix, pure, both)",
            list(sweep(subset))[19][1:],
        )
    lo, hi, pure = (sum(col) / len(scores) for col in zip(*scores.values(), strict=True))
    print(f"Mean TV | premix [{float(lo):.10f}, {float(hi):.10f}] | pure {float(pure):.10f}")
    max_width = max(upper - lower for lower, upper, _ in scores.values())
    print(f"Maximum bound width {float(max_width):.3g}")
    print(
        "Exact premix TV of 0.20",
        sum(lower == upper == F(1, 5) for lower, upper, _ in scores.values()),
    )
    return scores


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--out", type=Path, help="Save the 40-row aggregate table as CSV")
    parser.add_argument(
        "--check", action="store_true", help="Compare all counts with the published table"
    )
    args = parser.parse_args()
    rows = list(sweep(evaluate(args.workbook)))
    header = ["tv_limit_percent", "premix_pass", "single_compound_pass", "both_pass"]
    for pct, x, y, both in rows:
        print(f"{pct:2}%   premix {x:3}   single {y:3}   both {both:3}")
    if args.check:
        with Path(__file__).with_name("thresholds.csv").open(encoding="utf-8", newline="") as f:
            expected = csv.reader(f)
            if next(expected) != header or [[int(x) for x in r] for r in expected] != rows:
                raise SystemExit("Counts differ from the published results")
        print("All 40 rows match the published counts.")
    if args.out:
        with args.out.open("x", encoding="utf-8", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows([header, *rows])


if __name__ == "__main__":
    main()

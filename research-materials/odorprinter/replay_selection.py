"""Reproduce the OdorPrinter training split, pivot selection and fixed premix fit.

A standalone, AI-assisted research extract. See README.md for data attribution.
The input and all mixture coordinates are relative shares, not sensory ratings.
"""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import md5
from pathlib import Path

import numpy as np
from openpyxl import load_workbook
from scipy.optimize import linprog
from scipy.sparse import csc_matrix


EXPECTED_MD5 = "8ff2f8e6c07cb56178f3e09957aa5b92"
HOLDOUT_FAMILIES = (
    "Alcoholic beverages",
    "Coffee, cocoa, tea and infusions",
    "Fruit and fruit products",
)


def read_profiles(path):
    """Read only the published fields required by the concentration-share experiment."""
    if md5(path.read_bytes()).hexdigest() != EXPECTED_MD5:
        raise ValueError("Use the original 2,282-profile KFO-Atlas v2 file linked in README.md")
    book = load_workbook(path, read_only=True, data_only=True)
    profiles, labels = {}, {}
    try:
        rows = book.active.values
        next(rows)
        header = next(rows)
        fields = (
            "Food sample IDs",
            "Food names",
            "Food categories",
            "DOI",
            "PubChem CIDs",
            "Compound names",
            "Proportions",
            "Oodr threshold units",
        )
        columns = [header.index(field) for field in fields]  # spelling in the source
        for row in rows:
            sample, food, family, doi, cid, label, amount, unit = (row[i] for i in columns)
            source = (
                doi.lower()
                .strip()
                .removeprefix("https://doi.org/")
                .removeprefix("http://dx.doi.org/")
            )
            record = profiles.setdefault(
                sample, dict(name=food, category=family, doi=source, units=set(), amounts={})
            )
            key = f"pubchem:{cid}"
            if key in record["amounts"]:
                raise ValueError(f"Duplicate coordinate in {sample}")
            labels.setdefault(key, label)
            record["units"].add(unit)
            record["amounts"][key] = Fraction(str(amount))
    finally:
        book.close()
    return profiles, labels


def prepare(profiles):
    clean = {s: p for s, p in profiles.items() if len(p["units"]) == 1 and "/" not in p["units"]}
    held = {s: p for s, p in clean.items() if p["category"] in HOLDOUT_FAMILIES}
    withheld_dois = {p["doi"] for p in held.values()}
    train = {s: p for s, p in clean.items() if s not in held and p["doi"] not in withheld_dois}
    print(
        f"Profiles {len(profiles)} | excluded by units {len(profiles)-len(clean)} | "
        f"excluded by source {len(clean)-len(held)-len(train)}"
    )
    print(
        f"Train {len(train)} | held out {len(held)}",
        dict(Counter(p["category"] for p in held.values())),
    )
    return normalize(train), held


def normalize(profiles):
    targets = {}
    for sample, profile in profiles.items():
        amounts = profile["amounts"]
        total = sum(amounts.values())
        targets[sample] = {key: value / total for key, value in amounts.items() if value}
    return targets


# Core design routines from benchmark_kfo_premix_inventory.py.
TOLERANCE = Fraction(1, 5)
PIVOT_PURITY = Fraction(4, 5)
PIVOT_OMISSION_LIMIT = Fraction(13, 40)
_TAIL_MASS = 1 - PIVOT_PURITY
_SEARCH_MARGIN = 1e-7
_TAIL_ROUND_DIGITS = 10


def _pivot_inventory(profiles, omission_limit=PIVOT_OMISSION_LIMIT):
    """Try dropping each main ingredient in ascending order of total training share."""
    occurrences = defaultdict(list)
    for sample, profile in profiles.items():
        for coordinate, mass in profile.items():
            if mass:
                occurrences[coordinate].append((sample, mass))
    ranked = sorted(
        occurrences,
        key=lambda coordinate: (
            sum(mass for _, mass in occurrences[coordinate]),
            max(mass for _, mass in occurrences[coordinate]),
            coordinate,
        ),
    )
    omitted = dict.fromkeys(profiles, Fraction(0))
    pivots = []
    for coordinate in ranked:
        targets = occurrences[coordinate]
        if any(omitted[sample] + mass > omission_limit for sample, mass in targets):
            pivots.append(coordinate)
            continue
        for sample, mass in targets:
            omitted[sample] += mass
    return tuple(sorted(pivots))


def _required_tail_overlap(profiles, inventory):
    pivots = set(inventory)
    required = {}
    for sample, profile in profiles.items():
        absent = {
            coordinate: mass
            for coordinate, mass in profile.items()
            if mass and coordinate not in pivots
        }
        deficit = sum(absent.values()) - TOLERANCE
        if deficit > 0:
            required[sample] = absent, deficit
    return required


def _fit_rescue_tails(required, weights):
    """Fit the shared secondary ingredients needed to meet the training tolerance."""
    if not required:
        return {}
    destinations = defaultdict(set)
    for sample, (absent, _) in required.items():
        for pivot in weights[sample]:
            destinations[pivot].update(absent)
    stock_cells = [
        (pivot, coordinate)
        for pivot in sorted(destinations)
        for coordinate in sorted(destinations[pivot])
    ]
    stock_columns = {cell: index for index, cell in enumerate(stock_cells)}
    overlap_cells = [
        (sample, coordinate) for sample, (absent, _) in required.items() for coordinate in absent
    ]
    overlap_columns = {
        cell: index for index, cell in enumerate(overlap_cells, start=len(stock_columns))
    }

    rows, columns, coefficients, limits = [], [], [], []

    def constrain(terms, high):
        for column, coefficient in terms.items():
            rows.append(len(limits))
            columns.append(column)
            coefficients.append(float(coefficient))
        limits.append(float(high))

    for pivot, coordinates in sorted(destinations.items()):
        constrain(
            {stock_columns[pivot, coordinate]: 1 for coordinate in sorted(coordinates)},
            float(_TAIL_MASS) - _SEARCH_MARGIN,
        )
    for sample, (absent, deficit) in required.items():
        constrain(
            {overlap_columns[sample, coordinate]: -1 for coordinate in absent},
            -float(deficit) - _SEARCH_MARGIN,
        )
        for coordinate, amount in absent.items():
            overlap = overlap_columns[sample, coordinate]
            constrain({overlap: 1}, amount)
            terms = {
                stock_columns[pivot, coordinate]: -weight
                for pivot, weight in weights[sample].items()
            }
            constrain({**terms, overlap: 1}, 0)

    # Minimize secondary mass. Adding a filler later cannot reduce existing overlap.
    costs = np.r_[np.ones(len(stock_cells)), np.zeros(len(overlap_cells))]
    matrix = csc_matrix((coefficients, (rows, columns)), shape=(len(limits), len(costs)))
    solution = linprog(
        costs,
        A_ub=matrix,
        b_ub=limits,
        method="highs-ds",
        options={"primal_feasibility_tolerance": 1e-9, "time_limit": 10},
    )
    if not solution.success:
        raise RuntimeError(f"Could not construct fixed premix tails: {solution.message}")

    tails = defaultdict(dict)
    for (pivot, coordinate), value in zip(stock_cells, solution.x[: len(stock_cells)], strict=True):
        mass = Fraction(str(round(max(0, float(value)), _TAIL_ROUND_DIGITS)))
        if mass:
            tails[pivot][coordinate] = mass
    return tails


def _fit_premix_stocks(profiles, inventory, weights):
    tails = _fit_rescue_tails(_required_tail_overlap(profiles, inventory), weights)
    # Use the highest-mass alternative from the first reported co-occurrence
    # to complete each stock. All selected components occur in the catalogue.
    defaults = {}
    known = sorted(
        {
            coordinate
            for profile in profiles.values()
            for coordinate, mass in profile.items()
            if mass
        }
    )
    if len(known) < 2:
        raise ValueError("At least two observed coordinates are needed for a premix")
    pivots = set(inventory)
    for profile in profiles.values():
        ranked = sorted(
            (coordinate for coordinate, mass in profile.items() if mass),
            key=lambda coordinate: (-profile[coordinate], coordinate),
        )
        if len(ranked) > 1:
            for pivot in pivots.intersection(ranked):
                defaults.setdefault(pivot, ranked[1] if pivot == ranked[0] else ranked[0])

    stocks = {}
    for pivot in inventory:
        tail = tails.get(pivot, {}).copy()
        remaining = _TAIL_MASS - sum(tail.values())
        if remaining < 0 or pivot in tail:
            raise ArithmeticError("The recovered premix tail exceeds its exact mass budget")
        if remaining:
            filler = defaults.get(pivot, known[1] if pivot == known[0] else known[0])
            tail[filler] = tail.get(filler, Fraction(0)) + remaining
        stock = {pivot: PIVOT_PURITY, **dict(sorted(tail.items()))}
        if sum(stock.values()) != 1 or len(stock) < 2 or any(mass <= 0 for mass in stock.values()):
            raise ArithmeticError(
                "A fixed premix must have positive shares, exact unit mass, and a secondary ingredient"
            )
        stocks[pivot] = stock
    return stocks


def _mix(stocks, weights):
    output = defaultdict(Fraction)
    for pivot, amount in weights.items():
        for coordinate, share in stocks[pivot].items():
            output[coordinate] += amount * share
    return output


def _tv(target, output):
    return 1 - sum(min(mass, output.get(coordinate, 0)) for coordinate, mass in target.items())


def replay(targets, labels, list_stocks=False):
    print("Distinct training compounds", len({k for profile in targets.values() for k in profile}))
    for cap in (PIVOT_OMISSION_LIMIT, Fraction(8, 25), Fraction(3, 10), Fraction(1, 4), TOLERANCE):
        pivots = _pivot_inventory(targets, omission_limit=cap)
        print(f"Cap {float(cap):.1%} | pivots {len(pivots)}")
        # Keep the relative proportions of the selected main ingredients.
        allowed = set(pivots)
        weights = {}
        for sample, profile in targets.items():
            retained = {key: value for key, value in profile.items() if key in allowed}
            total = sum(retained.values())
            weights[sample] = {key: value / total for key, value in retained.items()}
        try:
            stocks = _fit_premix_stocks(targets, pivots, weights)
        except (ArithmeticError, RuntimeError) as error:
            print(f"No stock design recovered for this attempt. {error}")
            continue
        errors = [_tv(profile, _mix(stocks, weights[s])) for s, profile in targets.items()]
        if max(errors) > TOLERANCE:
            print("Training tolerance exceeded")
            continue
        molecules = {k for stock in stocks.values() for k in stock}
        print(
            f"Fixed premixes {len(stocks)} | unique compounds {len(molecules)} | "
            f"training profiles within tolerance {len(errors)} | worst TV {float(max(errors)):.2%}"
        )
        if list_stocks:
            for i, (pivot, stock) in enumerate(stocks.items(), 1):
                recipe = " + ".join(
                    f"{float(value):.5%} {labels[key]} ({key})" for key, value in stock.items()
                )
                print(f"{i:03d}  {recipe}")
        return stocks
    raise RuntimeError("No certified design in the attempted list")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument(
        "--list-stocks", action="store_true", help="Print each premix, main component first"
    )
    args = parser.parse_args()
    records, names = read_profiles(args.workbook)
    training, _ = prepare(records)
    replay(training, names, args.list_stocks)

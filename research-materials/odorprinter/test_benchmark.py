"""Small deterministic checks. Run with python -m unittest -v."""

import unittest
from fractions import Fraction as F

from benchmark import fit, sweep
from replay_selection import _pivot_inventory, _tv, prepare


class Checks(unittest.TestCase):
    def test_exclusions(self):
        def profile(family, doi, unit):
            return dict(category=family, doi=doi, units={unit}, amounts={"A": 1})

        train, held = prepare(
            {
                1: profile("Other", "x", "ppm"),
                2: profile("Alcoholic beverages", "y", "ppm"),
                3: profile("Other", "y", "ppm"),
                4: profile("Other", "z", "/"),
            }
        )
        self.assertEqual(set(train), {1})
        self.assertEqual(set(held), {2})

    def test_pivot_boundary(self):
        profiles = {1: {"A": F(321, 1000), "B": F(679, 1000)}}
        self.assertEqual(_pivot_inventory(profiles, F(325, 1000)), ("B",))
        self.assertEqual(_pivot_inventory(profiles, F(32, 100)), ("A", "B"))

    def test_exact_tv(self):
        target = {"A": F(7, 10), "B": F(3, 10)}
        self.assertEqual(_tv(target, {"A": F(4, 5), "B": F(1, 5)}), F(1, 10))

    def test_inclusive_boundary(self):
        stocks = {"A": {"A": F(4, 5), "B": F(1, 5)}}
        score = fit({"A": F(1)}, stocks)
        self.assertEqual(score, (F(1, 5), F(1, 5), F(0)))
        rows = list(sweep({1: score}))
        self.assertEqual(rows[18:20], [[19, 0, 1, 0], [20, 1, 1, 1]])
        self.assertEqual(fit({"C": F(1)}, stocks), (1, 1, 1))

    def test_mixing_two_sources(self):
        stocks = {
            "A": {"A": F(4, 5), "C": F(1, 5)},
            "B": {"B": F(4, 5), "C": F(1, 5)},
        }
        target = {"A": F(2, 5), "B": F(2, 5), "C": F(1, 5)}
        self.assertEqual(fit(target, stocks), (0, 0, F(1, 5)))

    def test_unresolved_bound_is_reported(self):
        with self.assertRaises(ArithmeticError):
            list(sweep({1: (F(1, 5), F(1, 5) + F(1, 10**12), F(0))}))


if __name__ == "__main__":
    unittest.main()

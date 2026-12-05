"""Tests for Task 3 (checkout_v2.py): eligible rules, validation, regression against v1."""
import json
import os
import random
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))  # this task folder
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(os.path.dirname(ROOT), "bai2"))  # v1 code + its boundary table, for regression tests

import checkout_v1 as v1  # noqa: E402
import checkout_v2 as v2  # noqa: E402
import test_checkout_v1  # noqa: E402

SCRIPT = os.path.join(ROOT, "checkout_v2.py")


def ok(id_, disc, ship, total):
    return {"id": id_, "automatic_discount": disc, "voucher_discount": 0, "shipping": ship, "total": total}


def bad(id_):
    return {"id": id_, "error": "INVALID_INPUT"}


def one(subtotal, shipping, eligible, **extra):
    return v2.process([{"id": "X", "subtotal": subtotal, "shipping": shipping, "eligible": eligible, **extra}])[0]


class TestEligibleRules(unittest.TestCase):
    # (subtotal, shipping, eligible, expected discount, expected shipping, expected total)
    CASES = [
        (1_200_000, 30_000, 500_000, 0, 0, 1_200_000),        # no discount (eligible too low), free shipping (subtotal)
        (1_000_000, 30_000, 560_000, 0, 30_000, 1_030_000),   # eligible at threshold: no discount
        (600_000, 30_000, 560_001, 61_600, 30_000, 568_400),  # eligible just above threshold
        (1_000_000, 30_000, 600_000, 66_000, 30_000, 964_000),
        (2_000_000, 30_000, 954_545, 104_999, 0, 1_895_001),  # just below the cap, computed on eligible
        (1_140_000, 30_000, 954_546, 105_000, 0, 1_035_000),    # hits the cap
        (1_139_999, 30_000, 1_139_999, 105_000, 30_000, 1_064_999),  # shipping depends on subtotal only
        (5_000_000, 30_000, 0, 0, 0, 5_000_000),               # eligible = 0 is valid
        (0, 30_000, 0, 0, 30_000, 30_000),
    ]

    def test_cases(self):
        for sub, ship, elig, disc, ship_out, total in self.CASES:
            with self.subTest(subtotal=sub, eligible=elig):
                self.assertEqual(one(sub, ship, elig), ok("X", disc, ship_out, total))

    def test_discount_depends_only_on_eligible(self):
        # Same eligible, different subtotal -> same discount.
        self.assertEqual(one(700_000, 0, 700_000)["automatic_discount"],
                         one(9_000_000, 0, 700_000)["automatic_discount"])


class TestEligibleValidation(unittest.TestCase):
    def test_eligible_required(self):
        self.assertEqual(v2.process([{"id": "A", "subtotal": 1, "shipping": 0}]), [bad("A")])

    def test_eligible_range_and_type(self):
        for v in [-1, 101, True, False, None, "50", 50.0, 1.5, []]:
            with self.subTest(eligible=v):
                self.assertEqual(one(100, 0, v), bad("X"))

    def test_eligible_bounds_ok(self):
        self.assertEqual(one(100, 0, 0), ok("X", 0, 0, 100))
        self.assertEqual(one(100, 0, 100), ok("X", 0, 0, 100))

    def test_invalid_subtotal_still_invalid(self):
        self.assertEqual(one("100", 0, 50), bad("X"))
        self.assertEqual(one(1_000_000_001, 0, 50), bad("X"))

    def test_one_bad_item_does_not_stop_array(self):
        out = v2.process([
            {"id": "A", "subtotal": 10, "shipping": 0, "eligible": 11},
            {"id": "B", "subtotal": 10, "shipping": 0, "eligible": 10},
        ])
        self.assertEqual(out, [bad("A"), ok("B", 0, 0, 10)])


class TestRegressionAgainstV1(unittest.TestCase):
    """With eligible == subtotal, v2 must return exactly what v1 returns."""

    def test_v1_boundary_table(self):
        for sub, ship, *_ in test_checkout_v1.TestBoundaries.CASES:
            with self.subTest(subtotal=sub):
                a = v1.process([{"id": "X", "subtotal": sub, "shipping": ship}])
                b = v2.process([{"id": "X", "subtotal": sub, "shipping": ship, "eligible": sub}])
                self.assertEqual(a, b)

    def test_random(self):
        rng = random.Random(8)  # fixed seed: reproducible
        items = []
        for i in range(5_000):
            sub = rng.choice([rng.randint(0, 2_000_000), rng.randint(0, 1_000_000_000),
                              rng.choice([560_000, 560_001, 954_545, 954_546, 1_139_999, 1_140_000])])
            items.append({"id": f"R{i}", "subtotal": sub, "shipping": rng.randint(0, 100_000)})
        expected = v1.process(items)
        got = v2.process([{**it, "eligible": it["subtotal"]} for it in items])
        self.assertEqual(got, expected)

    def test_invalid_inputs_still_invalid(self):
        for sub, ship in [(True, 0), (None, 0), (1.0, 0), (0, "1"), (-1, 0)]:
            a = v1.process([{"id": "X", "subtotal": sub, "shipping": ship}])
            b = v2.process([{"id": "X", "subtotal": sub, "shipping": ship, "eligible": 0}])
            self.assertEqual(a, b)


class TestCli(unittest.TestCase):
    def test_sample_file(self):
        r = subprocess.run([sys.executable, SCRIPT, os.path.join(ROOT, "data", "sample_v2.json")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout),
                         [ok("S1", 0, 30_000, 30_000), ok("S2", 0, 30_000, 30_001), ok("S3", 0, 30_000, 589_999)])

    def test_stdin(self):
        r = subprocess.run([sys.executable, SCRIPT], input='[{"id":"Z","subtotal":1200000,"shipping":30000,"eligible":600000}]',
                           capture_output=True, text=True)
        self.assertEqual(json.loads(r.stdout), [ok("Z", 66_000, 0, 1_134_000)])


if __name__ == "__main__":
    unittest.main()

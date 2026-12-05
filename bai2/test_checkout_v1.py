"""Tests for Task 2 (checkout_v1.py): boundaries, input validation, CLI."""
import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))  # this task folder
sys.path.insert(0, ROOT)

import checkout_v1 as v1  # noqa: E402

SCRIPT = os.path.join(ROOT, "checkout_v1.py")


def ok(id_, disc, ship, total):
    return {"id": id_, "automatic_discount": disc, "voucher_discount": 0, "shipping": ship, "total": total}


def bad(id_):
    return {"id": id_, "error": "INVALID_INPUT"}


def one(subtotal, shipping, **extra):
    return v1.process([{"id": "X", "subtotal": subtotal, "shipping": shipping, **extra}])[0]


class TestBoundaries(unittest.TestCase):
    # (subtotal, shipping, expected discount, expected shipping, expected total), computed by hand.
    # Also reused by the v2 regression tests.
    CASES = [
        (0, 30_000, 0, 30_000, 30_000),
        (1, 30_000, 0, 30_000, 30_001),
        (559_999, 30_000, 0, 30_000, 589_999),
        (560_000, 30_000, 0, 30_000, 590_000),            # at threshold: no discount (rule is >)
        (560_001, 30_000, 61_600, 30_000, 528_401),       # 61,600.11 rounded down
        (954_545, 30_000, 104_999, 30_000, 879_546),      # just below the cap
        (954_546, 30_000, 105_000, 30_000, 879_546),      # first value that hits the cap
        (1_000_000, 30_000, 105_000, 30_000, 925_000),    # 11% = 110,000, capped
        (1_139_999, 30_000, 105_000, 30_000, 1_064_999),  # shipping still charged
        (1_140_000, 30_000, 105_000, 0, 1_035_000),       # free shipping (rule is >=)
        (1_000_000_000, 1_000_000_000, 105_000, 0, 999_895_000),  # upper bounds
        (0, 0, 0, 0, 0),
    ]

    def test_cases(self):
        for sub, ship, disc, ship_out, total in self.CASES:
            with self.subTest(subtotal=sub, shipping=ship):
                self.assertEqual(one(sub, ship), ok("X", disc, ship_out, total))

    def test_discount_never_touches_shipping(self):
        # The discount is computed on subtotal only, never on shipping.
        self.assertEqual(one(600_000, 0)["automatic_discount"], one(600_000, 999_999)["automatic_discount"])

    def test_total_identity(self):
        # Invariants over a sweep of subtotals.
        for sub in range(0, 2_000_001, 7_919):
            r = one(sub, 25_000)
            self.assertEqual(r["total"], sub - r["automatic_discount"] - r["voucher_discount"] + r["shipping"])
            self.assertLessEqual(r["automatic_discount"], 105_000)


class TestValidation(unittest.TestCase):
    # bool, string, null, float (even integral), out of range, wrong JSON type.
    INVALID_VALUES = [True, False, None, "100", 1.0, 1.5, -1, 1_000_000_001, [], {}, float("nan")]

    def test_invalid_subtotal(self):
        for v in self.INVALID_VALUES:
            with self.subTest(v=v):
                self.assertEqual(one(v, 0), bad("X"))

    def test_invalid_shipping(self):
        for v in self.INVALID_VALUES:
            with self.subTest(v=v):
                self.assertEqual(one(0, v), bad("X"))

    def test_missing_fields(self):
        self.assertEqual(v1.process([{"id": "A", "subtotal": 1}]), [bad("A")])
        self.assertEqual(v1.process([{"id": "A", "shipping": 1}]), [bad("A")])

    def test_extra_fields_ignored(self):
        self.assertEqual(one(1, 2, voucher="SALE", note=None), ok("X", 0, 2, 3))

    def test_one_bad_item_does_not_stop_array(self):
        out = v1.process([
            {"id": "A", "subtotal": 1, "shipping": 0},
            {"id": "B", "subtotal": "1", "shipping": 0},
            "not-an-object",
            {"id": "C", "subtotal": 2, "shipping": 0},
        ])
        self.assertEqual(out, [ok("A", 0, 0, 1), bad("B"), bad(None), ok("C", 0, 0, 2)])

    def test_bad_or_duplicate_id(self):
        out = v1.process([
            {"id": 1, "subtotal": 1, "shipping": 0},
            {"subtotal": 1, "shipping": 0},
            {"id": "D", "subtotal": 1, "shipping": 0},
            {"id": "D", "subtotal": 2, "shipping": 0},
        ])
        self.assertEqual(out, [bad(1), bad(None), bad("D"), bad("D")])

    def test_empty_array(self):
        self.assertEqual(v1.process([]), [])


class TestCli(unittest.TestCase):
    EXPECTED_SAMPLE = [ok("S1", 0, 30_000, 30_000), ok("S2", 0, 30_000, 30_001), ok("S3", 0, 30_000, 589_999)]

    def run_cli(self, args, stdin=None):
        return subprocess.run([sys.executable, SCRIPT, *args], input=stdin, capture_output=True, text=True)

    def test_sample_file(self):
        r = self.run_cli([os.path.join(ROOT, "data", "sample_v1.json")])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout), self.EXPECTED_SAMPLE)

    def test_sample_stdin(self):
        with open(os.path.join(ROOT, "data", "sample_v1.json")) as f:
            r = self.run_cli([], stdin=f.read())
        self.assertEqual(json.loads(r.stdout), self.EXPECTED_SAMPLE)

    def test_json_float_literal_rejected(self):
        r = self.run_cli([], stdin='[{"id":"F","subtotal":100.0,"shipping":0}]')
        self.assertEqual(json.loads(r.stdout), [bad("F")])

    def test_top_level_not_array(self):
        r = self.run_cli([], stdin='{"id":"A"}')
        self.assertEqual(r.returncode, 2)
        r = self.run_cli([], stdin="not json")
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()

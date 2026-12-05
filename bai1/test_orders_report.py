"""Tests for Task 1 (orders_report.py): rule priority, real-data totals, CLI output."""
import csv
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))  # this task folder
sys.path.insert(0, ROOT)

import orders_report as orp  # noqa: E402

DATA = os.path.join(ROOT, "data", "orders.csv")


def rows(*lines):
    """Build process_rows input from (order_id, customer, status, amount, currency) tuples."""
    keys = ["order_id", "customer_id", "status", "amount", "currency"]
    return [(i + 2, dict(zip(keys, l))) for i, l in enumerate(lines)]


class TestRules(unittest.TestCase):
    def test_priority_duplicate_before_everything(self):
        clean, ex = orp.process_rows(rows(
            ("A", "C1", "PENDING", "", "EUR"),
            ("A", "C1", "PENDING", "", "EUR"),
        ))
        self.assertEqual(clean, [])
        self.assertEqual([e["reason"] for e in ex], ["STATUS", "DUPLICATE"])

    def test_priority_status_before_amount_and_currency(self):
        _, ex = orp.process_rows(rows(("A", "C1", "CANCELLED", "-5", "EUR")))
        self.assertEqual(ex[0]["reason"], "STATUS")

    def test_priority_missing_before_currency(self):
        _, ex = orp.process_rows(rows(("A", "C1", "COMPLETED", "", "EUR")))
        self.assertEqual(ex[0]["reason"], "MISSING_AMOUNT")

    def test_priority_negative_before_currency(self):
        _, ex = orp.process_rows(rows(("A", "C1", "COMPLETED", "-1", "EUR")))
        self.assertEqual(ex[0]["reason"], "NEGATIVE_AMOUNT")

    def test_currency(self):
        _, ex = orp.process_rows(rows(("A", "C1", "COMPLETED", "10", "EUR")))
        self.assertEqual(ex[0]["reason"], "CURRENCY")

    def test_zero_amount_is_kept(self):
        clean, ex = orp.process_rows(rows(("A", "C1", "COMPLETED", "0", "VND")))
        self.assertEqual(ex, [])
        self.assertEqual(clean[0]["revenue_vnd"], 0)

    def test_usd_conversion(self):
        clean, _ = orp.process_rows(rows(("A", "C1", "COMPLETED", "28", "USD")))
        self.assertEqual(clean[0]["revenue_vnd"], 28 * 24_800)

    def test_first_occurrence_kept_even_if_excluded(self):
        # The first row is excluded (missing amount); the later copy is still a DUPLICATE, not a replacement.
        clean, ex = orp.process_rows(rows(
            ("A", "C1", "COMPLETED", "", "VND"),
            ("A", "C1", "COMPLETED", "100", "VND"),
        ))
        self.assertEqual(clean, [])
        self.assertEqual([(e["row"], e["reason"]) for e in ex], [(2, "MISSING_AMOUNT"), (3, "DUPLICATE")])

    def test_non_integer_amount_fails_loudly(self):
        with self.assertRaises(orp.DataError):
            orp.process_rows(rows(("A", "C1", "COMPLETED", "12.5", "VND")))


class TestRealData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = orp.read_csv(DATA)
        cls.clean, cls.excluded = orp.process_rows(cls.raw)
        cls.summary = orp.summarize(cls.clean)

    def test_every_row_accounted_for_once(self):
        self.assertEqual(len(self.raw), 50)
        self.assertEqual(len(self.clean) + len(self.excluded), len(self.raw))
        ex_rows = [e["row"] for e in self.excluded]
        self.assertEqual(len(ex_rows), len(set(ex_rows)))

    def test_row_numbers_match_file_lines(self):
        with open(DATA, newline="") as f:
            lines = f.read().splitlines()
        for e in self.excluded:
            self.assertTrue(lines[e["row"] - 1].startswith(e["order_id"] + ","), e)

    def test_totals(self):
        self.assertEqual(self.summary["valid_orders"], 20)
        self.assertEqual(self.summary["revenue_vnd"], 9_844_400)
        self.assertEqual(sum(self.summary["revenue_by_customer"].values()), self.summary["revenue_vnd"])

    def test_reason_counts(self):
        counts = {}
        for e in self.excluded:
            counts[e["reason"]] = counts.get(e["reason"], 0) + 1
        self.assertEqual(counts, {"DUPLICATE": 5, "STATUS": 22, "MISSING_AMOUNT": 1,
                                  "NEGATIVE_AMOUNT": 1, "CURRENCY": 1})

    def test_by_customer(self):
        self.assertEqual(self.summary["revenue_by_customer"], {
            "C01": 1_860_000, "C02": 1_690_000, "C03": 1_300_000, "C04": 1_670_000,
            "C05": 690_000, "C06": 950_000, "C07": 1_684_400,
        })

    def test_clean_order_ids_unique(self):
        ids = [c["order_id"] for c in self.clean]
        self.assertEqual(len(ids), len(set(ids)))

    def test_draft_report_figure_is_raw_column_sum(self):
        # Reproduce the wrong figure in report.txt: it is the raw sum of the amount column.
        raw_sum = sum(int(r["amount"]) for _, r in self.raw if r["amount"].strip())
        self.assertEqual(raw_sum, 21_160_156)


class TestCli(unittest.TestCase):
    def test_cli_matches_committed_outputs(self):
        # The submitted clean.csv / excluded.csv / summary.json must be exactly what the CLI produces.
        with tempfile.TemporaryDirectory() as d:
            subprocess.run([sys.executable, os.path.join(ROOT, "orders_report.py"), DATA, "--out", d],
                           check=True, capture_output=True)
            for name in ("clean.csv", "excluded.csv", "summary.json"):
                with open(os.path.join(d, name)) as a, open(os.path.join(ROOT, name)) as b:
                    self.assertEqual(a.read(), b.read(), name)
            with open(os.path.join(d, "summary.json")) as f:
                self.assertEqual(json.load(f)["revenue_vnd"], 9_844_400)
            with open(os.path.join(d, "excluded.csv")) as f:
                self.assertEqual(next(csv.reader(f)), ["row", "order_id", "reason"])


if __name__ == "__main__":
    unittest.main()

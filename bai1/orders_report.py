"""Task 1: clean orders.csv and rebuild the revenue report.

Usage (from this folder):
    python3 orders_report.py data/orders.csv --out .

Writes clean.csv, excluded.csv and summary.json to --out.
Standard library only (Python >= 3.8).
"""
import argparse
import csv
import json
import os
import re
import sys

USD_TO_VND = 24_800
SUPPORTED_CURRENCIES = {"VND", "USD"}
VALID_STATUS = "COMPLETED"

# Exclusion reasons. When a row has several problems, the first matching
# reason in this order wins: DUPLICATE > STATUS > MISSING_AMOUNT > NEGATIVE_AMOUNT > CURRENCY.
DUPLICATE = "DUPLICATE"
STATUS = "STATUS"
MISSING_AMOUNT = "MISSING_AMOUNT"
NEGATIVE_AMOUNT = "NEGATIVE_AMOUNT"
CURRENCY = "CURRENCY"

_INT_RE = re.compile(r"^-?\d+$")


class DataError(ValueError):
    """Input the spec has no rule for. We fail loudly instead of guessing."""


def process_rows(rows):
    """Apply the cleaning rules in file order.

    Args:
        rows: iterable of (line_no, row_dict), where line_no is the 1-based
            line in the CSV (header = line 1).

    Returns:
        (clean, excluded):
            clean    -> [{order_id, customer_id, revenue_vnd}]
            excluded -> [{row, order_id, reason}]
    """
    seen = set()
    clean, excluded = [], []
    for line_no, r in rows:
        order_id = (r.get("order_id") or "").strip()
        customer_id = (r.get("customer_id") or "").strip()
        status = (r.get("status") or "").strip()
        amount_raw = (r.get("amount") or "").strip()
        currency = (r.get("currency") or "").strip()

        def drop(reason):
            excluded.append({"row": line_no, "order_id": order_id, "reason": reason})

        # Register the id before any other check, so the first occurrence
        # "owns" it even if that row is itself excluded for another reason.
        if order_id in seen:
            drop(DUPLICATE)
            continue
        seen.add(order_id)

        if status != VALID_STATUS:
            drop(STATUS)
            continue

        # Compare with "" (not falsiness) so that an amount of 0 is kept.
        if amount_raw == "":
            drop(MISSING_AMOUNT)
            continue

        if not _INT_RE.match(amount_raw):
            raise DataError(
                f"line {line_no} ({order_id}): amount={amount_raw!r} is not an integer "
                "and the spec defines no reason code for it"
            )
        amount = int(amount_raw)

        if amount < 0:
            drop(NEGATIVE_AMOUNT)
            continue

        if currency not in SUPPORTED_CURRENCIES:
            drop(CURRENCY)
            continue

        revenue = amount * USD_TO_VND if currency == "USD" else amount
        clean.append({"order_id": order_id, "customer_id": customer_id, "revenue_vnd": revenue})
    return clean, excluded


def summarize(clean):
    """Build summary.json. Only customers with at least one valid order appear."""
    by_customer = {}
    for c in clean:
        by_customer[c["customer_id"]] = by_customer.get(c["customer_id"], 0) + c["revenue_vnd"]
    return {
        "valid_orders": len(clean),
        "revenue_vnd": sum(c["revenue_vnd"] for c in clean),
        "revenue_by_customer": dict(sorted(by_customer.items())),
    }


def read_csv(path):
    """Return [(line_no, row_dict)]. Handles CRLF line endings and a UTF-8 BOM."""
    out = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        expected = {"order_id", "customer_id", "status", "amount", "currency"}
        missing = expected - set(reader.fieldnames or [])
        if missing:
            raise DataError(f"missing columns: {sorted(missing)}")
        for r in reader:
            # line_num is the physical line just read, so it stays correct
            # even if a quoted field spans several lines.
            out.append((reader.line_num, r))
    return out


def write_outputs(clean, excluded, summary, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "clean.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["order_id", "customer_id", "revenue_vnd"], lineterminator="\n")
        w.writeheader()
        w.writerows(clean)
    with open(os.path.join(out_dir, "excluded.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["row", "order_id", "reason"], lineterminator="\n")
        w.writeheader()
        w.writerows(excluded)
    with open(os.path.join(out_dir, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
        f.write("\n")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("csv_path")
    p.add_argument("--out", default=".", help="output folder (default: current folder)")
    a = p.parse_args(argv)
    rows = read_csv(a.csv_path)
    clean, excluded = process_rows(rows)
    summary = summarize(clean)
    write_outputs(clean, excluded, summary, a.out)
    print(f"rows={len(rows)} clean={len(clean)} excluded={len(excluded)} revenue_vnd={summary['revenue_vnd']:,}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

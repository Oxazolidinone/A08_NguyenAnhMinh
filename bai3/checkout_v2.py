"""Task 3: checkout calculator, v2 (adds the `eligible` field).

Usage (from this folder):
    python3 checkout_v2.py data/sample_v2.json
    python3 checkout_v2.py < data/sample_v2.json

Input:  JSON array of {id, subtotal, shipping, eligible}.
Output: same shape as v1.

Changes from v1 (lines marked "v2"):
  * `eligible` is required: an integer in [0, subtotal].
  * The discount threshold, rate and cap use `eligible` instead of `subtotal`.
  * Free shipping and the total still use the full `subtotal`.
v1 is kept unchanged in ../bai2 as the regression baseline.
"""
import json
import sys

MIN_AMOUNT = 0
MAX_AMOUNT = 1_000_000_000

DISCOUNT_THRESHOLD = 560_000         # discount applies when eligible is strictly above this
DISCOUNT_PERCENT = 11
DISCOUNT_CAP = 105_000
FREE_SHIPPING_THRESHOLD = 1_140_000  # still compared against subtotal

INVALID_INPUT = "INVALID_INPUT"


def is_valid_amount(v, upper=MAX_AMOUNT):
    """True if v is a JSON integer in [0, upper]. bool and float are rejected."""
    return type(v) is int and MIN_AMOUNT <= v <= upper


def automatic_discount(base):
    """11% of base, rounded down, capped at 105,000."""
    if base > DISCOUNT_THRESHOLD:
        return min(base * DISCOUNT_PERCENT // 100, DISCOUNT_CAP)
    return 0


def solve(item):
    """Price one order. Assumes the caller has already validated item["id"]."""
    subtotal = item.get("subtotal")
    shipping = item.get("shipping")
    eligible = item.get("eligible")  # v2
    if not (is_valid_amount(subtotal) and is_valid_amount(shipping)):
        return {"id": item["id"], "error": INVALID_INPUT}
    # v2: checked after subtotal, because subtotal is its upper bound.
    if not is_valid_amount(eligible, upper=subtotal):
        return {"id": item["id"], "error": INVALID_INPUT}

    auto = automatic_discount(eligible)  # v2
    voucher = 0
    # Only one discount exists (voucher = 0), so the 105,000 cap is also the
    # combined cap. The discount never exceeds eligible, since 11% < 100%.
    final_shipping = 0 if subtotal >= FREE_SHIPPING_THRESHOLD else shipping
    total = subtotal - auto - voucher + final_shipping
    return {
        "id": item["id"],
        "automatic_discount": auto,
        "voucher_discount": voucher,
        "shipping": final_shipping,
        "total": total,
    }


def process(items, solve_fn=solve):
    """Price every item. A bad item yields an error entry and never stops the batch."""
    if not isinstance(items, list):
        raise ValueError("input must be a JSON array")
    ids = [it.get("id") if isinstance(it, dict) else None for it in items]
    counts = {}
    for i in ids:
        if isinstance(i, str):
            counts[i] = counts.get(i, 0) + 1

    out = []
    for item, item_id in zip(items, ids):
        # Same id rules as v1: unique non-empty string, otherwise every copy is rejected.
        if not isinstance(item, dict) or not isinstance(item_id, str) or item_id == "" or counts[item_id] > 1:
            out.append({"id": item_id, "error": INVALID_INPUT})
            continue
        out.append(solve_fn(item))
    return out


def load_input(argv):
    if len(argv) > 1:
        with open(argv[1], encoding="utf-8") as f:
            return json.load(f)
    return json.load(sys.stdin)


def main(argv=None, solve_fn=solve):
    argv = sys.argv if argv is None else argv
    try:
        items = load_input(argv)
        result = process(items, solve_fn)
    except (ValueError, OSError) as e:  # malformed JSON, not an array, or unreadable file
        print(f"error: {e}", file=sys.stderr)
        return 2
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

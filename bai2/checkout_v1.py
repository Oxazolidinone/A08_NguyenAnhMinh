"""Task 2: checkout calculator, v1.

Usage (from this folder):
    python3 checkout_v1.py data/sample_v1.json      # read from a file
    python3 checkout_v1.py < data/sample_v1.json    # or from stdin

Input:  JSON array of {id, subtotal, shipping}.
Output: JSON array in the same order; each item is either
        {id, automatic_discount, voucher_discount, shipping, total}
        or {id, error: "INVALID_INPUT"}.
"""
import json
import sys

MIN_AMOUNT = 0
MAX_AMOUNT = 1_000_000_000

DISCOUNT_THRESHOLD = 560_000         # discount applies when subtotal is strictly above this
DISCOUNT_PERCENT = 11
DISCOUNT_CAP = 105_000
FREE_SHIPPING_THRESHOLD = 1_140_000  # free shipping when subtotal >= this (pre-discount)

INVALID_INPUT = "INVALID_INPUT"


def is_valid_amount(v, upper=MAX_AMOUNT):
    """True if v is a JSON integer in [0, upper].

    `type(v) is int` rather than isinstance(): bool is a subclass of int.
    Floats are rejected even when integral (e.g. 1.0), per spec.
    """
    return type(v) is int and MIN_AMOUNT <= v <= upper


def automatic_discount(base):
    """11% of base, rounded down, capped at 105,000. Integer math avoids float error."""
    if base > DISCOUNT_THRESHOLD:
        return min(base * DISCOUNT_PERCENT // 100, DISCOUNT_CAP)
    return 0


def solve(item):
    """Price one order. Assumes the caller has already validated item["id"]."""
    subtotal = item.get("subtotal")
    shipping = item.get("shipping")
    if not (is_valid_amount(subtotal) and is_valid_amount(shipping)):
        return {"id": item["id"], "error": INVALID_INPUT}

    auto = automatic_discount(subtotal)
    voucher = 0  # vouchers are out of scope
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
    """Price every item. A bad item yields an error entry and never stops the batch.

    Raises:
        ValueError: if items is not a list.
    """
    if not isinstance(items, list):
        raise ValueError("input must be a JSON array")
    ids = [it.get("id") if isinstance(it, dict) else None for it in items]
    counts = {}
    for i in ids:
        if isinstance(i, str):
            counts[i] = counts.get(i, 0) + 1

    out = []
    for item, item_id in zip(items, ids):
        # id must be a unique non-empty string. If it is repeated, every copy is
        # rejected, since results could not be matched back to inputs by id.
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

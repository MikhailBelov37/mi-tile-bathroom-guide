"""Compare two bids for matching scope. Do not enter unknown costs as zero."""
from decimal import Decimal, InvalidOperation
from pathlib import Path
import json
import sys
import re


def money(value):
    if not re.fullmatch(r"[0-9]{1,12}(?:\.[0-9]{1,2})?", str(value)):
        raise ValueError("Enter a nonnegative amount with up to two decimals. Confirm unknowns first.")
    try:
        amount = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError("An amount is unknown or invalid. Confirm it first.") from exc
    if not amount.is_finite() or amount < 0 or amount >= 10**12 or amount.as_tuple().exponent < -2:
        raise ValueError("Use nonnegative USD amounts under one trillion, with up to two decimal places.")
    return amount


def compare(a, extra_a, b, extra_b):
    return money(a) + money(extra_a), money(b) + money(extra_b)


def main(args):
    if not args:
        sample = json.loads(Path(__file__).with_name("guide.json").read_text(encoding="utf-8"))["example"]
        print(sample["scope"])
        args = [sample[k][field] for k in ("A","B") for field in ("base_usd","additional_glass_usd")]
    if len(args) != 4:
        raise SystemExit("Usage: python3 compare.py BID_A EXTRA_A BID_B EXTRA_B")
    try:
        a, b = compare(*args)
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
    print(f"Bid A with extras   ${a:,.2f}")
    print(f"Bid B with extras   ${b:,.2f}")
    if a == b:
        print("The totals match.")
    else:
        lower = "A" if a < b else "B"
        print(f"Bid {lower} costs ${abs(a-b):,.2f} less if the scope matches.")


if __name__ == "__main__":
    main(sys.argv[1:])

"""Reproduce Mi Tile planning examples with decimal arithmetic. No network or dependencies."""
import argparse
import json
from decimal import Decimal as D, ROUND_CEILING
from pathlib import Path

from compare import money

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / "guide.json").read_text(encoding="utf-8"))
WORK = {w["id"]: w for w in DATA["work_items"]}


def price(code, quantity):
    q = money(quantity)
    bounds = WORK[code]["usd"]
    if bounds is None or bounds["high"] is None:
        raise ValueError(f"{code} needs a complete price.")
    return tuple(q * D(str(bounds[b])) for b in ("low", "high"))


def parts(rows):
    values = [price(code, amount) for code, amount in rows.items()]
    return tuple(sum((x[k] for x in values), D(0)) for k in (0, 1))


def totals(example):
    products = sum(money(value) for value in example["products"].values())
    labor, package = (parts(example[k]) for k in ("labor", "package"))
    return tuple(labor[i] + package[i] + products for i in (0, 1))


def purchase(installed, box, complex_layout=False):
    area, coverage = money(installed), money(box)
    if not area or not coverage:
        raise ValueError("Supply positive installed area and coverage per carton.")
    field = "large_or_complex_extra_pct" if complex_layout else "standard_extra_pct"
    target = area * (100 + DATA["tile_order"][field]) / 100
    boxes = (target / coverage).to_integral_value(rounding=ROUND_CEILING)
    return target, int(boxes), boxes * coverage


def details(niches=0, edges=0, heated=0, pan=0):
    """One room, at most one heating system and one pan."""
    niches, edges, heated, pan = map(money, (niches, edges, heated, pan))
    if niches != int(niches):
        raise ValueError("Count whole niches.")
    if not any((niches, edges, heated, pan)):
        raise ValueError("Choose a detail first.")
    return parts({"W071": niches, "W074": edges, "W047": heated, "W048": int(heated > 0),
                  "W066": int(pan > 0), "W067": max(pan - 15, 0)})


def amount(x):
    return "$" + format(x, ",.2f")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command")
    tile = commands.add_parser("tile", help="One finish tile, in square feet")
    tile.add_argument("installed")
    tile.add_argument("box")
    tile.add_argument("--large-or-complex", action="store_true")
    detail = commands.add_parser("details", help="Selected labor only for one room")
    for key in ("niches", "edges", "heated", "pan"):
        detail.add_argument("--" + key, default="0")
    args = parser.parse_args()
    try:
        if args.command == "tile":
            target, count, actual = purchase(args.installed, args.box, args.large_or_complex)
            print(f"Target {target:f} sq ft. Order {count} cartons covering {actual:f} sq ft.")
        elif args.command == "details":
            lo, hi = details(args.niches, args.edges, args.heated, args.pan)
            print(f"Selected labor only  {amount(lo)} to {amount(hi)}")
            print("Confirm products, electrical work, base construction and any other work separately.")
        else:
            for example in DATA["scenarios"]:
                lo, hi = totals(example)
                print(example["name"], amount(lo), "to", amount(hi))
                print(example["summary"])
            print("Planning examples only. Permit allowance excluded. See COSTS.md for assumptions.")
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

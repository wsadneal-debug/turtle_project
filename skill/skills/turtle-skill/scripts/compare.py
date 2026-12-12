"""Compare prepared cash flows in one currency. Read JSON from stdin or a file."""
import argparse
import json
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path


SCENARIOS = ("base", "rebound", "common_decline", "b_disappointment")


def amount(record, key):
    try:
        value = Decimal(str(record[key]))
    except (KeyError, TypeError, InvalidOperation) as exc:
        raise ValueError(f"Missing or invalid amount: {key}") from exc
    if not value.is_finite() or value < 0:
        raise ValueError(f"Expected a finite, nonnegative amount: {key}")
    return value


def compare(data):
    capital = amount(data, "capital")
    sale = amount(data, "a_sale_net")
    purchase = amount(data, "b_purchase_total")
    if not 0 < purchase <= sale <= capital:
        raise ValueError("Expected 0 < purchase <= net sale <= marked starting capital")
    remainder = sale - purchase
    scenarios = data.get("scenarios")
    if not isinstance(scenarios, dict) or not scenarios or scenarios.keys() - set(SCENARIOS):
        raise ValueError(f"Provide scenarios keyed by {', '.join(SCENARIOS)}")
    result = {}
    for name in SCENARIOS:
        row = scenarios.get(name)
        if row is None:
            result[name] = None
            continue
        hold = amount(row, "a_exit_net") + amount(row, "a_distributions_net")
        switch = remainder + amount(row, "b_exit_net") + amount(row, "b_distributions_net")
        difference = switch - hold
        result[name] = dict(hold_wealth=hold, switch_wealth=switch, difference=difference,
                            difference_pp=difference * 100 / capital)
    ledger = dict(unspent_cash=remainder, scenarios=result)
    if result["b_disappointment"] is not None:
        base = scenarios.get("base")
        stress = scenarios["b_disappointment"]
        a_fields = ("a_exit_net", "a_distributions_net")
        if base is None or any(amount(stress, k) != amount(base, k) for k in a_fields):
            ledger["unverified_stress"] = result["b_disappointment"]
            ledger["stress_note"] = ("Missing A baseline" if base is None else
                                     "A also changed: this is a mixed shock")
            result["b_disappointment"] = None
    return ledger


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", help="JSON file (default: stdin)")
    args = parser.parse_args()
    try:
        raw = Path(args.file).read_text(encoding="utf-8") if args.file else sys.stdin.read()
        data = json.loads(raw, parse_float=Decimal)
        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object")
        result = compare(data)
    except (ValueError, OSError, ArithmeticError) as exc:
        parser.exit(2, f"{exc}\n")
    print(json.dumps(result, default=str, indent=2))


if __name__ == "__main__":
    main()

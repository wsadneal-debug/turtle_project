"""Portable scenario arithmetic. Python 3.10+, standard library, no I/O except JSON.
Inputs are already sourced, attributed and currency-normalized by the researcher.
This helper verifies numbers, not evidence, sustainability or investment eligibility.
"""
from __future__ import annotations

import argparse
from datetime import date
import json
import math
from pathlib import Path
import sys


def number(data, key, minimum=None, positive=False):
    value = data.get(key)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{key}: a known finite number is required; missing is not zero")
    value = float(value)
    if not math.isfinite(value):
        raise ValueError(f"{key}: must be finite")
    if minimum is not None and value < minimum or positive and value <= 0:
        raise ValueError(f"{key}: outside permitted range")
    return value


def legacy_cash_path(d):
    """Original six-year fixed-delta path from explicitly prepared K/F0/delta."""
    k = number(d, "cash_base")
    f0 = number(d, "starting_fcf", minimum=0)
    delta = number(d, "delta_base")
    if abs(delta) > .1 * f0 + 1e-12:
        raise ValueError("delta_base exceeds the original 10% starting-FCF bound")
    cap = number(d, "market_cap", positive=True)
    price = number(d, "price", positive=True)
    projection = d.get("projection")
    if projection not in {"baseline", "stop_growth", "declining"}:
        raise ValueError("projection must be baseline, stop_growth or declining")
    rate = d.get("annual_change_pct")
    upper = projection == "declining" and (rate is None or rate == 0)
    if projection == "baseline":
        if rate is not None:
            raise ValueError("baseline must not silently ignore annual_change_pct")
    elif projection == "stop_growth":
        if rate is not None and number(d, "annual_change_pct") != 0:
            raise ValueError("stop_growth accepts null or zero annual_change_pct")
        delta = min(delta, 0)
    else:
        if rate is not None:
            rate = number(d, "annual_change_pct")
            if rate > 0:
                raise ValueError("declining cannot use a positive rate")
        delta = min(delta, f0 * (rate or 0) / 100)
    raw = [f0 + t * delta for t in range(1, 7)]
    path = [max(0, v) for v in raw]
    return summarize_cash(k, f0, delta, path, raw, cap, price, upper, "legacy_reference")


def cash_path(d):
    """Use six prepared attributable annual cash estimates without clipping or slope."""
    k = number(d, "cash_base")
    cap = number(d, "market_cap", positive=True)
    price = number(d, "price", positive=True)
    path = forecast_values(d)
    return summarize_cash(k, path[0], None, path, path, cap, price, False,
                          "normalized_six_year_forecast")


def forecast_values(d):
    values = d.get("annual_fcf")
    if not isinstance(values, list) or len(values) != 6:
        raise ValueError("annual_fcf: exactly six annual cash estimates are required")
    return [number({"annual_fcf": value}, "annual_fcf") for value in values]


def align_boundary(value, threshold):
    """Resolve floating point roundoff only, without rounding reported prices."""
    return threshold if math.isclose(value, threshold, rel_tol=1e-15) else value


def summarize_cash(k, f0, delta, path, raw, cap, price, upper, basis):
    total = math.fsum(path)
    recovery = align_boundary(math.fsum([k, *path]), cap)
    surplus = recovery - cap
    covered_at_start = align_boundary(k, cap) >= cap
    payback = 0.0 if covered_at_start else None
    prior = k
    if payback is None:
        for year, value in enumerate(path, 1):
            current = align_boundary(math.fsum([k, *path[:year]]), cap)
            if current >= cap and value > 0:
                payback = year - 1 + min(1, (cap - prior) / value)
                break
            prior = current
    return {
        "calculation_basis": basis,
        "cash_base": k, "starting_fcf": f0, "annual_delta_used": delta,
        "projected_fcf_6y": path, "raw_unfloored_path": raw,
        "negative_fcf_floored": path != raw,
        "recovery_6y": recovery, "coverage_6y": recovery / cap,
        "flat_coverage_6y": (k + 6 * f0) / cap,
        "support_price_6y": price * max(0, recovery) / cap,
        "payback_years_within_six": payback,
        "arithmetic_threshold_met": recovery >= cap,
        "reference_upper_bound": upper,
        "cash_surplus": surplus,
        "annual_fcf_reduction_to_boundary": max(0, surplus) / 6,
        "decline_capacity_pct": 100 * min(1, max(0, surplus / total)) if total > 0 else None,
        "cash_base_covers_threshold": covered_at_start,
    }


def returns(d):
    """Ordinary dividends then qualifying cancellation buybacks share pre-tax cash."""
    owner = number(d, "owner_cash", minimum=0)
    dividends = number(d, "ordinary_dividends", minimum=0)
    buybacks = number(d, "qualified_buybacks", minimum=0)
    da = min(dividends, owner)
    ba = min(buybacks, max(0, owner - da))
    return distribution_result(d, da, ba)


def distribution_result(d, da, ba):
    tax = number(d, "dividend_tax_pct", minimum=0)
    if tax > 100:
        raise ValueError("dividend_tax_pct must be in [0, 100]")
    cap = number(d, "market_cap", positive=True)
    price = number(d, "price", positive=True)
    net = da * (1 - tax / 100) + ba
    gg = net / cap * 100
    ii = d.get("required_return_pct")
    result = {"dividends_allocated": da, "buybacks_allocated": ba,
              "shareholder_cash_net": net, "return_pct": gg,
              "arithmetic_threshold_met": None, "prices": None,
              "distribution_decline_capacity_pct": None}
    if ii is not None:
        ii = number(d, "required_return_pct")
        if ii <= 0:
            result["threshold_issue"] = "required_return_pct must be positive"
            return result
        gg = align_boundary(gg, ii)
        result.update(return_pct=gg, arithmetic_threshold_met=gg >= ii,
                      distribution_decline_capacity_pct=100 * max(0, 1 - ii / gg) if gg > 0 else 0)
        if gg > 0:
            observe, heavy = price * gg / ii, price * gg / max(10, ii)
            result["prices"] = {"observe": observe, "heavy": heavy,
                                "standard": (observe + heavy) / 2}
    return result


def adopted_return(d):
    """Use exactly one reviewed distribution basis, independent of payback."""
    selection = d.get("sustainable_return_selection")
    if selection == "ordinary_dividend_estimate":
        dividend = number(d, "gross_annual_cash", minimum=0)
        eligible = number(d, "qualified_buybacks", minimum=0)
        buyback = 0.0
        if eligible:
            # Later forecast gaps affect payback only. Never replace a withdrawn
            # forecast with a historical amount supplied for another purpose.
            values = d.get("annual_fcf")
            if isinstance(values, list) and values:
                capacity = number({"first_year_fcf": values[0]}, "first_year_fcf")
            elif "annual_fcf" not in d:
                capacity = number(d, "reference_parent_ttm_fcf")
            else:
                raise ValueError("Missing attributable cash capacity for buybacks")
            buyback = min(eligible, max(0, capacity - dividend))
    elif selection == "qualified_commitment":
        if d.get("funding_supported") is not True:
            raise ValueError("Current, full-term and scheduled funding must be supported")
        if date.fromisoformat(d.get("quote_date")) > date.fromisoformat(d.get("commitment_end")):
            raise ValueError("Selected commitment has expired")
        # Already reviewed combined components, including any retained distribution.
        dividend = number(d, "plan_dividends", minimum=0)
        buyback = number(d, "plan_buybacks", minimum=0)
    else:
        raise ValueError("No valid sustainable_return_selection")
    return dict(distribution_result(d, dividend, buyback), selection=selection, status="calculated")


def adopted(d):
    """Rebuild from the unadjusted snapshot every time, including on repricing."""
    number(d, "market_cap", positive=True)
    number(d, "price", positive=True)
    try:
        path = forecast_values(d)
        base = number(d, "original_cash_base")
        debt_add = 0.0
        if any(k in d for k in ("group_debt", "group_overlap", "stock_ratio")):
            overlap = number(d, "group_overlap", minimum=0)
            ratio = number(d, "stock_ratio", positive=True)
            if ratio > 1 or overlap > number(d, "group_debt", minimum=0):
                raise ValueError("Invalid attribution or overlap exceeds original debt")
            debt_add = overlap * ratio
        project = number(d, "matched_parent_cash", minimum=0) if "matched_parent_cash" in d else 0
        movement = number(d, "parent_movement") if "parent_movement" in d else 0
        k = math.fsum([base, debt_add, project, movement])
        cash = summarize_cash(k, path[0], None, path, path, d["market_cap"], d["price"],
                              False, "normalized_six_year_forecast")
        cash.update(status="calculated", debt_overlap_parent=debt_add,
                    matched_parent_cash=project, parent_movement=movement)
    except ValueError as exc:
        cash = {"status": "not_calculable", "reason": str(exc)}
    try:
        distribution = adopted_return(d)
    except (ValueError, TypeError) as exc:
        distribution = {"status": "not_calculable", "reason": str(exc)}
    return {"absolute_payback": cash, "shareholder_return": distribution}


def at_least(value, threshold):
    return value >= threshold or math.isclose(value, threshold, rel_tol=1e-12, abs_tol=1e-12)


def routing(d):
    """Optional candidate resource routing, never business quality or buy approval."""
    values = [d.get(k) for k in ("flat_coverage_6y", "conditional_return_pct", "required_return_pct")]
    if any(v is None for v in values):
        return {"route": "needs_input", "strict_cash_met": None, "strict_return_met": None}
    coverage = number(d, "flat_coverage_6y")
    ret = number(d, "conditional_return_pct")
    required = number(d, "required_return_pct", positive=True)
    return {"route": "research" if at_least(coverage, .65) and at_least(ret, .65 * required) else "defer",
            "strict_cash_met": align_boundary(coverage, 1) >= 1,
            "strict_return_met": align_boundary(ret, required) >= required}


def calculate(data):
    if not isinstance(data, dict):
        raise ValueError("Input must be a JSON object")
    operation = data.get("operation")
    dispatch = {"adopted": adopted, "cash_path": cash_path, "legacy_cash_path": legacy_cash_path,
                "returns": returns, "routing": routing}
    if operation not in dispatch:
        raise ValueError("operation must be one of " + ", ".join(dispatch))
    if not isinstance(data.get("inputs"), dict):
        raise ValueError("inputs must be an object")
    allowed = {
        "adopted": {"original_cash_base", "group_debt", "group_overlap", "stock_ratio",
                    "matched_parent_cash", "parent_movement", "annual_fcf", "market_cap", "price",
                    "reference_parent_ttm_fcf",
                    "sustainable_return_selection", "gross_annual_cash", "qualified_buybacks",
                    "plan_dividends", "plan_buybacks", "funding_supported", "commitment_end",
                    "quote_date", "dividend_tax_pct", "required_return_pct"},
        "cash_path": {"cash_base", "annual_fcf", "market_cap", "price"},
        "legacy_cash_path": {"cash_base", "starting_fcf", "delta_base", "projection", "annual_change_pct", "market_cap", "price"},
        "returns": {"owner_cash", "ordinary_dividends", "qualified_buybacks", "dividend_tax_pct", "market_cap", "price", "required_return_pct"},
        "routing": {"flat_coverage_6y", "conditional_return_pct", "required_return_pct"},
    }
    unknown = set(data["inputs"]) - allowed[operation]
    if unknown:
        raise ValueError("Unsupported inputs cannot be silently ignored: " + ", ".join(sorted(unknown)))
    result = dispatch[operation](data["inputs"])
    # Reject derived overflows as well as nonfinite inputs.
    json.dumps([data["inputs"], result], allow_nan=False)
    return {"method": "5.2.5", "operation": operation, "inputs": data["inputs"],
            "result": result, "evidence_verified": False,
            "strategy_eligibility": "not_assessed",
            "limits": "Arithmetic only. Preserve source dates, currency, attribution, sustainability and expiry separately. Headroom is not a loss forecast; the two margins cannot be added."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="JSON path, or - for stdin")
    args = parser.parse_args()
    try:
        raw = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
        output = calculate(json.loads(raw))
        print(json.dumps(output, ensure_ascii=False, indent=2, allow_nan=False))
    except (ValueError, TypeError, OverflowError, OSError) as exc:
        print(json.dumps({"status": "invalid_input", "error": str(exc)}), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# Comparing the two cash paths

Use a common quote date, horizon, currency and starting capital. Mark the A shares under comparison at their actual unadjusted quote. Deduct fees, slippage and conversion costs from selling A; size the purchase of B in tradable lots at its all-in cost and keep unspent cash. Disclose illustrative amounts, costs and currency if account details are unavailable. If the illustrative capital cannot buy one lot, explain this and optionally show conditional unit returns separately.

Use comparable realizable net exit proceeds for the shares held on each path. Check ex-dividend dates, entitlement at the intended trade time and actual after-tax cash for each path. Pre-switch entitlements shared by both may be excluded from both. For both paths, exit_net is realizable net exit proceeds on an ex-dividend basis. Use the proceeds directly for an ex-dividend quote or a valuation whose cash balance already reflects the payout. Only when starting from equity value that still includes that cash, subtract the corresponding gross amount paid by the company once before calculating net exit proceeds. Add the holder’s entitled after-tax cash once in distributions_net. Reflect buybacks in cash and share count. Convert at applicable dates and spreads. For rights subscriptions, capital calls or other complex flows, reconcile each flow using a host calculator. The bundled helper assumes a single self-financing switch with distributions and residual cash held in the base currency.

Anchor the base case in each Turtle report and the latest comparable financial period. Identify event effects already in the base so they enter once. Apply the same external conditions to both companies in a common rally or decline. Explain which operating assumptions change from base for each company and by how much. Keep A at base when only B disappoints. If the shock affects valuation alone, keep operations at base and explain why.

For each material event, cite the source and date available by the cutoff. Distinguish disclosed facts, assumed timing and estimated effects. Use the affected business size, volumes, prices and the portion realized within the horizon to estimate the change in group revenue. Estimate the change in attributable profit using incremental margins, expenses, tax and ownership. Explain the change in free cash flow through collections, working capital and necessary capital spending. Use comparable periods and currencies, or give percentages against an explicit base. Use supported ranges. If a decisive input is missing, give the supported direction, identify the gap and flag the affected terminal estimate as conditional. When there is no material new event, explain the evidence for operating continuity.

For each company’s selected driver, divide its incremental attributable profit by scenario diluted shares to show the contribution per share. Then derive scenario EPS from total attributable profit including that effect. Account separately for any dilution or buyback that changes the denominator. Use distributable cash, funding obligations and payout policy to calculate DPS and explain how much incremental cash can be paid out, including why DPS might stay flat.

Show two common-rally rows for the same capital. First price each stock at rally EPS × its own starting P/E (opening price divided by comparable opening EPS in the same currency). Then price it at the same rally EPS × its rally P/E and explain the basis for repricing. Keep rally dividends, actual holdings, residual cash, FX and fee rules identical across rows. Recalculate sale costs at each exit price. Report both exit prices, hold wealth, switch wealth and switch minus hold in each row. The difference between the two advantages is the contribution of repricing. When using the bundled calculator, run the two sets of rally proceeds separately and keep both inputs and outputs. If starting EPS makes P/E meaningless, identify the affected row and retain the supported comparison. Where realizable assets determine the valuation, explain the conditions for realization and the amount per share. Show six-year cash coverage separately. Compare terminal wealth in the same currency. A positive difference favors switching.

```text
hold = a_exit_net + a_distributions_net
switch = b_exit_net + b_distributions_net + (a_sale_net - b_purchase_total)
difference_pp = 100 * (switch - hold) / capital
```

For example, both paths start at 10,000 with no fees. A sells for 10,000 with no distribution. B sells ex-dividend for 9,500 and pays the holder 500. Both end at 10,000, a difference of zero. If starting with a cum-dividend equity value of 10,000 and a company payout of 500 of which the holder receives 450 after tax, enter 9,500 and 450 for B. Its terminal wealth is 9,950 and the difference is −50.

From the skill directory run `python3 scripts/compare.py input.json` or supply JSON on stdin. Enter total cash amounts for the relevant position in each field. Omit an entire unavailable scenario or supply null; its result remains null. Specify all four amounts for each supplied scenario, using zero for a known absence of distributions. The helper calculates prepared cash flows. Retain the evidence and cost basis in the report. In this synthetic defensive switch, selling A nets 9,980; purchasing B costs 9,960 and leaves 20.

```json
{
  "capital": 10000, "a_sale_net": 9980, "b_purchase_total": 9960,
  "scenarios": {
    "base": {"a_exit_net": 10800, "a_distributions_net": 200, "b_exit_net": 10480, "b_distributions_net": 400},
    "rebound": {"a_exit_net": 12100, "a_distributions_net": 200, "b_exit_net": 10880, "b_distributions_net": 400},
    "common_decline": {"a_exit_net": 7300, "a_distributions_net": 200, "b_exit_net": 8080, "b_distributions_net": 400},
    "b_disappointment": {"a_exit_net": 10800, "a_distributions_net": 200, "b_exit_net": 8730, "b_distributions_net": 250}
  }
}
```

Switching gives up 100 (one percentage point) in the base case and 1,000 in a rally, saves 1,000 in a common decline and gives up 2,000 if B alone disappoints. A defensive judgment turns on the evidence for B's cash distributions and whether the holder can absorb the B-specific loss. The rally offers little support for increasing sensitivity. Use contemporary evidence for an actual pair and recompute both paths when a decisive assumption changes.

If A also changes in the supplied B-specific stress, or its baseline is missing, the helper preserves the supplied calculation under `unverified_stress` and leaves the B-only result null. Report the original difference and verify attribution. Recalculate against unchanged A once the B cash flows are supported for the isolated shock.

# Optional zero-model calculator
Python 3.10+ standard library suffices. Run from the skill directory or use the script's absolute path from any working directory. No network, database, model calls or input writes. Without Python, use a host calculator for the same formulas; research is not blocked. All examples are synthetic, with consistent currency/scale. Percentage 20 means 20%, not 0.20.

```bash
python3 scripts/calculate.py --input /path/to/scenario.json
```
## V5.2.5 final calculation
Use `adopted` for both tests. Start with original attributable K_report. Optional adjustments are the verified group overlap, original group debt and stock attribution ratio together, already attributable matched project cash, and signed subsequent movement. Supply only reviewed adjustments, each once. For a quote refresh change price, corresponding market cap and observation date. Keep currency and scale consistent.

```json
{"operation":"adopted","inputs":{"original_cash_base":100,"group_debt":60,"group_overlap":20,"stock_ratio":0.8,"matched_parent_cash":8,"parent_movement":-4,"annual_fcf":[80,70,-10,90,90,100],"market_cap":600,"price":10,"sustainable_return_selection":"ordinary_dividend_estimate","gross_annual_cash":60,"qualified_buybacks":30,"dividend_tax_pct":20,"required_return_pct":6}}
```
K = 120, cash recovered = 540, coverage = 90%. Net cash is 60 × 0.8 + 20 = 68, yield 11.33%. Only the return clears its threshold. For a selected commitment, first [review funding](return-commitments.md) including the full schedule. Supply annual components after replacement and deduplication. The script takes your funding assessment as input.

```json
{"operation":"adopted","inputs":{"original_cash_base":120,"annual_fcf":[80,70,-10,90,90,100],"market_cap":600,"price":10,"sustainable_return_selection":"qualified_commitment","plan_dividends":40,"plan_buybacks":10,"funding_supported":true,"quote_date":"2026-06-30","commitment_end":"2027-12-31","dividend_tax_pct":20,"required_return_pct":6}}
```
Read each status separately. Missing later years leave known first-year buyback capacity intact. Only when no forecast exists, omit `annual_fcf` and supply verified `reference_parent_ttm_fcf` as a capacity reference. Do not use it to replace a withdrawn forecast. A missing selected amount or expired plan gives `not_calculable` for return and leaves valid payback intact. Keep the reason with the ledger. No automatic source or payment verification.

## Separate checks and historical scenarios
```json
{"operation":"cash_path","inputs":{"cash_base":180,"annual_fcf":[56,32,8,-16,-40,-64],"market_cap":660,"price":10}}
```
```json
{"operation":"returns","inputs":{"owner_cash":80,"ordinary_dividends":60,"qualified_buybacks":30,"dividend_tax_pct":20,"market_cap":660,"price":10,"required_return_pct":6}}
```
```json
{"operation":"routing","inputs":{"flat_coverage_6y":0.65,"conditional_return_pct":3.9,"required_return_pct":6}}
```

`cash_path` accepts same-currency/scale cash stock, six already-parent-attributed annual estimates in `annual_fcf`, market cap and price. Annual values may be positive or negative. Prepare normalization and project-stage analysis under [cash payback](absolute-valuation.md), then use the path directly without reattribution, flooring, slopes or caps. Flat comparison uses year-one cash. The script checks arithmetic, not evidence or investment eligibility.

Only for explicit legacy reproduction or when a forecast cannot reasonably be estimated, use `legacy_cash_path` with `starting_fcf`, `delta_base`, `projection`, `annual_change_pct` and cash stock/market cap/price. It labels results `calculation_basis=legacy_reference` and retains the old floor/10% rules; do not present it as a normalized forecast or verified cash safety. The default operation never silently accepts legacy fields.

`returns` is for historical scenarios only. It applies verified pre-tax shared capacity, ordinary dividends first and qualifying cancellation buybacks second, taxing dividends only. Negative amounts are rejected. Missing buyback records are not zero; zero requires verified absence of qualifying buybacks. The researcher handles sources, deduplication, sustainability, capacity adjustments, expiry and FX under [returns](lookthrough-return.md); the script does not classify events or extend commitments. Null required return still permits GG, but no prices/threshold result. Run both endpoints of an HK spread interval rather than selecting the favorable end.

`routing` only performs the 65% resource tests; missing required numbers returns needs_input. Verify sources before using it, never treat unverified input arithmetic as research approval. Every operation echoes inputs and states `evidence_verified=false` and `strategy_eligibility=not_assessed`. Invalid input exits 2 without becoming a pass. Use `--input -` to read JSON from stdin.

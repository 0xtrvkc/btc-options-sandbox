# Quantitative and interface audit — 2026-09-13

## Scope

Reviewed the complete `index.html`, README, external data URLs, and the companion repository's daily/intraday generation scripts. The app repository itself contained only `index.html` and README; the price-generation workflows belong to the companion repository and were not modified.

Baseline: `a3e7bbfa7bfef226a5ba91438cbb09c29247c129`.

This is an engineering/research audit, not a certification of profitability or exchange execution accuracy.

## Verified fixes

| Severity | Finding | Resolution |
| --- | --- | --- |
| Critical | Intraday regime filters could access the same calendar day's final daily close before it was available. | Daily features use the last bucket whose end is at or before the entry mark. |
| Critical | An unfinished 4H bucket could supply a close for an entry within that bucket. | Completed-bar lookup and exact mark alignment; invalid sessions are excluded. |
| High | A path with missing buckets could be scored as complete. | Require every expected bucket from entry to expiry, for both intraday and multi-day tests. |
| High | Current unfinished daily/intraday buckets could enter historical samples. | Filter buckets by availability time at load; expiry must also be no later than now. |
| High | Multi-day trade timestamps named the day bucket rather than the actual daily-close availability. | Actual entry/expiry timestamps use bucket end. The selected weekday still refers to the labeled daily close (Friday close becomes Saturday 00:00 UTC). |
| High | Live anchor fallback returned the first historical value even when entry preceded all history, or silently substituted current spot. | Return unavailable for missing/stale entry references; upcoming sessions retain clearly labeled previews. |
| High | Delayed entry-price requests could overwrite a newer session's reference. | Validate requested session/mode before accepting results, including the returned 1-minute bucket timestamp. |
| High | Expired model Greeks reused the full original tenor. | Expired horizon is zero; undefined Greeks display unavailable. |
| High | Quote return selection optimized only the training mean. | Separate training, validation and final chronological holdout; positive training/validation means and an explicit tail-loss constraint are required. No candidate is selected when all fail. |
| High | Quote returns did not expose BTC backing contribution. | Show option, BTC backing and combined returns separately. |
| High | CSP quote policies could differ only by irrelevant call targets or contain conflicting put quotes. | Group by put target in CSP mode and reject inconsistent same-session put quotes. |
| Medium | Full-sample automatically fitted ranges looked like forward-looking evidence. | Label as descriptive/full-sample; preserve the separately evaluated Explorer. |
| Medium | Some legacy holdout training windows included unexpired overlapping trades. | Purge them at the holdout boundary. Quote training and validation are each purged at their next boundary. |
| Medium | Minimum-width range fallback could miss the requested count with one-sided samples. | Search intervals expanded to include zero and retain the requested empirical observation count. |
| Medium | RV and moving-average labels could span gaps while claiming fixed-day windows. | Require consecutive daily intervals for RV, MA200 and 30-day momentum. |
| Medium | Invalid prices and conflicting duplicate timestamps were silently accepted. | Remove invalid/conflicting rows and report diagnostics. |
| Medium | The straddle desk displayed breakeven boundaries as strikes. | Display ATM strikes and label the separate breakeven band. |
| Medium | CSP live monitoring could flag an untraded call-side breach. | Put-only range status and no written-call display. General two-sided price-range diagnostics remain explicitly reference-band studies. |
| Medium | Zero-strike protective put generated NaN Greeks; singleton/constant chart ranges could divide by zero. | Zero Greeks for identically worthless put and guarded chart scales. |
| Medium | Applying precise delta-derived strikes conflicts with HTML's 0.5% input step. | Percentage-distance inputs allow arbitrary precision and validate positive strikes. |
| UX | Dense session statistics and comparison explanations dominated the entry desk. | Expandable secondary details; larger entry values; navigation shortcuts and current/applied-range status. |
| UX | Delta magnitude duplicated the same number and the seller sign was secondary. | Short-position / long-option order and explanatory labels. |
| UX | Small controls, unlabeled fields and wide tables hurt touch/keyboard use. | Associated labels, visible focus, 44px mobile controls, horizontal scroll hints, constrained grid widths and reduced-motion support. |
| Reliability | Changing settings waited for live network requests; failed data downloads had no timeout. | Research runs independently of entry fetch, source timeouts, and explicit failure status. |
| High | Imported premiums could be marks or unspecified prices even though return ranking requires executable entry credit. | Require `pricingBasis: "executable-bid"`; reject mark/unspecified quote files and state the full cost requirement. |
| Research | One trailing RV measure did not express volatility persistence or separate a scenario IV comparison from observed VRP. | Add an auditable 30/40/30 blend of RV5/RV20/RV60, label the manual-IV comparison as scenario-only, and explain why close-only data cannot support Yang–Zhang. |

## Validation

- `node tests/audit.test.cjs`: 24 regression groups, covering timestamp cutoffs, partial/gapped paths, multi-day tenor, RV causality, minimum-width coverage, delta inversion/parity, independent payoff and sequential-performance accounting, overlap rejection for path metrics, expired tenor, executable quote-basis enforcement, quote units/costs, validation and final-holdout separation, candidate rejection, volatility-context labeling, guide/hover coverage, and rendering all four research modes plus an empty sample.
- Real companion daily/4H JSON snapshot: 5,369 completed daily bars and 32,209 completed 4H bars; default Friday study produced 767 complete sessions, with 536 training and 231 holdout observations. Node test-double calculation/render took approximately 1.95 seconds in this environment. This is not a browser/mobile performance benchmark.
- Published interface inspected in Chrome. Browser QA caught and fixed a protective-wing default/step mismatch that blocked initial calculation, and a Greek-card overflow. Numeric default constraints now have a regression check. Verified initial calculation, automatic-range application, manual-delta application, and no document overflow at desktop width. The responsive harness checks 390/768/1280px frames. Localhost preview is blocked by the managed browser; checks use the published app. Both regression and Pages workflows passed.
- Actual historical option quotes were not supplied; quote tests use explicitly synthetic fixtures. No synthetic quotes enter the application defaults.

## Remaining limits

1. Price files contain bucket closes, not a complete minute path. Their upstream generator permits partially populated buckets. Excluding missing buckets does not certify completeness of every minute within each bucket.
2. Deribit delivery TWAP, inverse-contract conventions, historical exchange strikes, fills and IV are not reconstructed from BTC closes. Quote import requires an explicitly normalized USD-linear per-BTC dataset, supplied and verified by the operator.
3. No-touch is a measured-close/path proxy. Hourly/4-hour observation cannot establish the absence of an intrabar touch.
4. RV is a substitute for IV, not recovered historical option volatility. The optional DVOL source (from 24 Mar 2021) is observed implied volatility, but it is a 30-day ATM index from option marks, not the IV of the traded short-dated strike: it carries no skew or short-tenor term structure. Equal inputs, rounded tails and near-ATM options can still produce repetitive delta values.
5. Quote metrics are per-trade returns on the declared backed capital. They do not model an account equity path, overlapping position allocations, mark-to-market drawdown, execution liquidity or exchange margin. No APR or Calmar is claimed.
6. Repeated manual inspection/tuning can contaminate the final holdout. The app does not enforce a permanently locked research protocol. Minimum sample counts are operational gates, not statistical sufficiency guarantees.
7. The data-selected desk is a candidate preview. Applying it transfers distances to a retrospective fixed-range study, not a historical constant-delta contract backtest.
8. The app remains a large single-file implementation. The added regression gate reduces risk; a future module extraction should preserve these tests rather than rewrite the whole app without parity checks.

## Sources inspected

- [Daily source generator](https://github.com/0xtrvkc/dynamic-btc-analytics-dashboard/blob/main/generate_price_json.py)
- [Intraday source generator](https://github.com/0xtrvkc/dynamic-btc-analytics-dashboard/blob/main/generate_intraday_price_json.py)
- [Original weekend options study](https://insights.deribit.com/education/option-backtest-selling-weekend-vol/)
- [Bybit Options-Income Quant-Coach Compendium](https://github.com/seed2004/bybit-quant-coach-compendium)

## PyBroker-inspired upgrade — 2026-10-04

- Adapted the bootstrap-evaluation principle to hypothetical per-session backed ROI: central 95% percentile mean interval and 95th-percentile resampled maximum drawdown, with 5,000 seeded circular-block or IID resamples.
- Report effective block length; cap blocks below sample count to avoid full-cycle resamples that force identical means. Require at least eight finite returns. Drawdown remains disabled for overlapping or invalid-timestamp trades and returns at/below −100%.
- Fixed nested-position overlap detection by tracking the maximum expiry among all prior entries.
- Fixed payoff-canvas rendering when current spot exists but the historical entry anchor is unavailable: clear the chart and wait for valid model inputs.
- Added guide/hover documentation and explicit differentiation from PyBroker's per-bar BCa metrics. Existing full-sample selection bias and hypothetical-credit limitations remain.
- Validation: all 30 regression groups pass under Node 24, including constant-path analytical drawdown, numeric-return preservation, deterministic resampling, block/IID comparison, nested overlaps, missing anchors, and four-mode rendering. `git diff --check` passes.
- Fresh real-browser visual QA could not run locally because this environment has no Chromium executable. DOM/canvas tests exercise every panel; they do not replace browser layout inspection. Earlier browser validation above describes the earlier release.

Reference: [PyBroker bootstrap metrics guide](https://www.pybroker.com/en/latest/notebooks/3.%20Evaluating%20with%20Bootstrap%20Metrics.html).

## Calculation and desktop UX fixes — 2026-11-24

| Area | Finding | Resolution |
| --- | --- | --- |
| Scenario credit | Default 2% credit was about 10.8× the app's own Black–Scholes value (0.185% for ±2%, 8h, 55% IV), inflating every P&L metric. | Default credit = model fair value of the short legs (net of wings in defined-risk mode). Manual credits show their multiple of fair value and warn above 2×. |
| CSP | KPIs, heatmap, walk-forward and report scored upside moves as failures. | One-sided scoring (expiry ≥ put strike) everywhere in CSP mode; walk-forward and auto-range use a one-sided lower quantile. |
| Regime | Panel 09 ranked RV30 against full history while the filter used a trailing year (35th vs 79th percentile on the audit date). | Both use the trailing-year percentile; labels and help text updated. |
| Panels 16/17 | Always computed Friday 00→08 over all history. | Follow the active preset, weekday, lookback and start date; weekday comparison generalised. |
| Panel 13 | Hard-coded to Friday in custom intraday mode. | Uses the selected weekday; renamed Entry-Time Sensitivity. |
| Greeks | Θ/day exceeded the whole option value for 8h tenors. | Θ per hour for sub-day tenors; signed money formatting. |
| Holdout | Three differently defined "holdout" figures. | One shared split (`holdoutSplit`); panel 17 shows fitted-range and applied-range holdout on the split the report uses. |
| Sample | Default lookback included stale 2012 data. | Default lookback since 2019; stale-price years flagged in the data strip. |
| Smaller | Asymmetric live distances, signed unsigned values, Friday-only labels, no range rescale between presets, rich/cheap carry verdict, pre-entry live-strike tenor. | All corrected; live Δ strikes before entry use the session tenor. |
| UX | Very long page, tiny type, hidden start-date filter, silent hour resets, overwritten delta inputs, heatmap scroll-jump, overlapping payoff labels, no hover values or export. | Sectioned layout, 11–13px type with SF fonts, start date in sidebar, invalid hours disabled, keyboard-accessible heatmap, rebuilt payoff chart, chart hover, CSV export, persisted theme, collapsible notes. |

Validation: `node tests/audit.test.cjs` — 58 regression groups pass, including new checks for each fix above. Headless Chrome at 1512 px confirmed fair credit 0.185% and no page errors across all seven sections in light and dark themes. Live Deribit/Bybit/Binance feeds were unreachable from the test environment and were exercised in fallback state only.

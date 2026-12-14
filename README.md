# BTC Options Sandbox

A browser-based BTC range-risk research terminal for studying short strangle and short straddle setups using historical BTC price behavior, explicit collateral structures, and hypothetical-credit underwriting scenarios.

[Open the live app](https://0xtrvkc.github.io/btc-options-sandbox/)

The default workflow is built around a **Friday 0DTE short-premium session**:

- Entry reference: **Friday 00:00 UTC / 07:00 Bangkok**
- Expiry reference: **Friday 08:00 UTC / 15:00 Bangkok**
- Historical engine: BTC price only
- Live layer: current BTC reference for session monitoring and theoretical model diagnostics

The project is intentionally designed to answer a narrower and more defensible question than a full historical options backtest:

> Given a BTC entry price and a selected put/call range, how often did BTC finish inside that range at expiry, how often did price leave the range before expiry, and how stable was that behavior through history?

It does **not** reconstruct historical option premiums, historical IV, or observed historical option P&L. Scenario P&L is clearly labeled and applies one user-supplied hypothetical credit to every historical session.

## Interface

The research terminal is a desktop layout with a macOS-style glass theme (light and dark, following the system setting until you toggle it; the choice is remembered). The sidebar holds every control. The main area is split into seven sections — Desk, Market, Evidence, Validation, Scenario P&L, Cases and Report — so each view stays short; the headline KPIs stay visible in all of them. Canvas charts show values on hover, and Cases, the calendar table and the explorer export to CSV.

## Audited research workflow

See [AUDIT.md](AUDIT.md) for verified findings, fixes, tests, and remaining limitations.

- **Entry desk:** choose a containment target (80%, 85%, 90%, 95%), manual delta targets, or a quote-based return candidate. Selected estimates do not change the applied fixed range until **Apply** is clicked.
- **Historical data quality:** completed bars only; daily and intraday timestamps are bucket starts. Missing or unaligned session buckets are excluded. The status strip reports coverage, age, and gaps.
- **Historical delta:** pre-entry 30-day realized volatility by default, or manual IV. These are model estimates. Short-position delta appears first.
- **Quote comparison:** import normalized USD-linear per-BTC executable entry bids and costs using the schema in the desk. The top-level `pricingBasis` must be `executable-bid`; marks and unspecified pricing are rejected. Costs must cover applicable entry and expiry/close fees plus estimated slippage. Training ranks policies; a separate validation period must also show positive mean return and pass the specified worst-5% mean loss limit. The latest chronological holdout evaluates selections. Sample minimums: 30 training, 10 validation, 10 holdout.
- **Return attribution:** quoted results separate option return, BTC holding return, and their combined return on declared capital. They are per-trade returns, not APR. Loss thresholds are user assumptions, not recommended risk budgets.
- **Research notebook:** snapshots remain local to this browser; imported quotes are in memory only. Restoring settings recalculates against the current loaded data.

Repeated tuning can contaminate any holdout. This app does not claim a permanently untouched final test or an optimal future trade. Price-only and quote-based comparisons may have different sample coverage; quoted candidates use matched sessions with each other.

### Regression checks

```bash
node tests/audit.test.cjs
```

The suite uses synthetic fixtures, independent payoff checks, data-cutoff checks and a lightweight DOM/canvas test double. It does not replace real-browser testing. GitHub Actions runs it on pushes and pull requests using Node 24. For manual desktop/mobile inspection, open [tests/layout.html](tests/layout.html) while serving the repository over HTTP.

## DVOL (historical implied volatility)

`data/dvol/` holds Deribit's BTC DVOL index (30-day at-the-money implied volatility) as hourly closes from 24 Mar 2021, one file per UTC year plus `manifest.json`. Select **DVOL at entry** as the historical delta volatility source to price each session's entry delta at the DVOL of the last completed hourly bar before entry. Sessions before 2021-03-24 have no DVOL and show no delta; the app does not substitute RV. DVOL is real implied volatility but not the IV of the exact short-dated strike: it has no skew and no short-tenor term structure.

- **Updates:** `.github/workflows/update-dvol.yml` runs daily at 00:37 UTC, calls Deribit's public `get_volatility_index_data` endpoint (no key, a few requests), keeps completed bars only and commits only when something changed. Run it by hand with `python scripts/update_dvol.py` (`--full` rebuilds from scratch).
- **Size:** about 50 KB per year (15 KB gzipped). Closed years never change, so each daily commit touches only the current year's file and the manifest.
- **Loading:** the files load in the background after price data, from this site first, then jsDelivr, then raw GitHub. If they fail, RV30 and manual IV keep working and the sidebar says so.

DVOL data: Deribit.

## Why this exists

Short-premium strategies can show attractive win rates while hiding unstable regimes and severe tail events. This sandbox focuses on the underlying BTC price process first:

- expiry containment
- path/touch behavior
- tail breaches
- calibration
- walk-forward stability
- regime dependence
- parameter robustness

The goal is not to prove that selling options is profitable. The goal is to understand how reliably a chosen BTC range has historically contained price over the selected session.

## Main features

### Friday 0DTE default

Defaults: lookback starts in 2019 (the 2012–2016 hourly data is thin; in 2012 about half of hourly closes never change), and the shared hypothetical credit is the Black–Scholes fair value of the modeled short legs at the manual IV and session tenor. Untick **Model fair value** to type your own credit; the sidebar then shows it as a multiple of fair value and warns above 2×.

The default preset studies a Friday session from **00:00 UTC to 08:00 UTC**.

For a short strangle, a historical observation is classified as contained when BTC expires between the selected lower and upper boundaries.

For a short straddle, the app uses the same user-defined hypothetical net credit for its historical breakeven band, underwriting scenario, payoff diagram, and model display. This is a model assumption, not reconstructed historical premium.

### Research presets

- **Friday 0DTE** — default
- **Weekend benchmark** — Friday 16:00 UTC to Sunday 08:00 UTC
- **Custom same-day intraday**
- **Multi-day legacy research**

The weekend benchmark is included as a price-behavior control inspired by Deribit research on selling weekend volatility. It does not reproduce the original option P&L backtest because this app does not use historical option-chain data.

## Historical range analytics

The terminal includes:

- expiry containment rate
- lower-side breach rate
- upper-side breach rate
- no-touch proxy
- touched-and-recovered rate
- horizon return standard deviation
- mean and median return
- empirical quantiles
- skewness
- excess kurtosis
- Jarque-Bera normality diagnostic
- return autocorrelation
- absolute-return autocorrelation
- squared-return autocorrelation
- empirical vs Normal containment
- tail-frequency diagnostics

### Distribution views

- Histogram with Normal overlay
- Empirical CDF
- Normal Q-Q plot

The Normal model is treated as a comparison model, not an assumption that BTC returns are actually Gaussian.

## Automatic range construction

The app supports multiple ways to define the put/call range:

- Manual percentage boundaries
- Empirical equal-tail interval
- Empirical minimum-width interval
- Short-straddle breakeven-width proxy

A required-range ladder shows the historical range needed to contain selected percentages of observations, including 50%, 70%, 80%, 90%, and 95% targets.

## Walk-forward testing

The walk-forward engine estimates each historical range using only observations that were available before that trade.

Available controls include:

- training window length
- equal-tail vs minimum-width model
- target containment level

This is designed to reduce look-ahead bias and make the result closer to an actual historical decision process.

## Calibration

The calibration panel compares:

- target containment
- observed out-of-sample containment
- calibration error

For example, an estimated 80% historical range should contain close to 80% of future observations if the model is well calibrated.

## Chronological holdout

A later portion of the sample can be held out from model construction.

The earlier sample determines the range, and the later sample tests whether that range continued to behave as expected.

This is useful for detecting a strategy or range rule that only looks good because it was fitted to the same history being evaluated.

## Robustness and fragility

The parameter-robustness tools test nearby configurations rather than relying on one exact setting.

Examples include:

- nearby Friday entry times
- slightly narrower ranges
- current range
- slightly wider ranges

A result that changes dramatically after a tiny parameter adjustment should be treated as fragile.

Friday entry-time comparisons are paired by common expiry. The difference in containment is reported with a Newey-West heteroskedasticity-and-autocorrelation-consistent 95% interval rather than treating nearby rules as independent samples.

The containment bootstrap uses 5,000 resamples. Circular moving-block resampling is the default so short-run dependence is retained; IID resampling remains available as a comparison.

## Underwriting and declared capital

The research-informed underwriting layer separates premium income from terminal claims and normalizes results by explicit declared capital. It supports three structures:

- **Fully backed** — short put and call, one BTC covering the call, and cash equal to the put strike
- **Defined risk** — short put and call with user-sized long put/call protective wings
- **Cash-secured put** — short put only, with cash equal to the put strike

The default is fully backed. The app intentionally does not offer a naked-call capital mode.

For each historical terminal BTC price, the app reports:

- zero-claim rate
- option-layer positive rate
- backed-structure positive rate
- average option surplus per unit of declared capital
- average backed return per unit of declared capital
- raw second moment of the capital-normalized claim
- worst-5% backed mean
- maximum backed capital loss
- declared-capital exceedance count
- non-compounded option and backed P&L sums per one-BTC session
- mean and median ROI, ROI profit factor, average win/loss ratio, and outcome streaks
- sequential compounded multiple, scenario CAGR, and close-to-close maximum drawdown when trades do not overlap

The raw second moment is a quadratic claim-burden diagnostic. It is not CVaR, default probability, broker margin, or proof that the hypothetical premium was executable.

This separation follows the framework in Pasin Marupanthorn's [*Theory of European Option Underwriting Portfolios*](https://ssrn.com/abstract=7376939), while keeping the app's existing price-only evidence distinct from its hypothetical underwriting layer. The paper motivates the accounting and inference choices; it does not validate BTC 0DTE profitability.

## PyBroker-inspired scenario uncertainty

[PyBroker's bootstrap evaluation guide](https://www.pybroker.com/en/latest/notebooks/3.%20Evaluating%20with%20Bootstrap%20Metrics.html) motivates evaluating uncertainty and resampled drawdown rather than relying on point estimates alone. Panel 05B now adds:

- **Scenario mean ROI 95% CI:** central percentile interval for mean hypothetical backed return per trade.
- **Resampled max DD · P95:** 95th percentile of maximum drawdown across resampled paths with the same session count, using 100% sequential capital reinvestment.

Both use 5,000 reproducible seeded resamples and the existing Bootstrap / Block length controls. Circular moving blocks retain short adjacent sequences; IID is a comparison. Effective block length is capped at sample count minus one and reported in the panel. At least eight finite returns are required. Drawdown is unavailable when positions overlap, timestamps are invalid, or any return is at/below −100%. Overlap checks track the latest expiry of all preceding trades, including nested positions.

This is a browser-native adaptation, not a Python dependency or a claim to run PyBroker. PyBroker uses per-bar BCa intervals for profit factor/Sharpe; this app uses per-session percentile inference on hypothetical returns. The resampled drawdown percentile is not a confidence interval for observed max drawdown or a future loss bound. Unseen crashes, intratrade mark-to-market, historical premiums and costs remain absent. Fitting a range on the full sample or tuning repeatedly still adds selection bias; resampling does not remove it.

## Tail-risk diagnostics

Because short-volatility strategies can be negatively skewed, the app does not stop at containment rate.

It also studies:

- mean breach severity
- worst lower breach
- worst upper breach
- mean underlying return in the worst and best 5% of sessions, explicitly distinguished from strategy expected shortfall
- largest historical moves
- concentration of total boundary exceedance in the worst 1, 3, and 5 events

This helps distinguish "many small contained sessions" from the size of the sessions that escape the range.

## Path-risk analytics

When intraday data is available, the app estimates:

- path minimum and maximum
- first boundary touched
- time to first touch
- no-touch rate
- touched then recovered
- maximum adverse excursion proxies

The source data contains intraday closes rather than complete exchange-level tick paths, so touch statistics are explicitly labeled as proxies.

## Regime analysis

Historical observations can be filtered by market state, including:

- realized-volatility regime
- above/below 200-day moving average
- 30-day momentum
- drawdown regime

The app also shows realized-volatility term structure, volatility-of-volatility diagnostics, and a transparent HAR-like forecast:

`0.30 × RV5 + 0.40 × RV20 + 0.30 × RV60`

The source dataset currently contains closes only, so this is a close-to-close forecast rather than Yang–Zhang. The displayed manual-IV-minus-forecast comparison is scenario context, not an observed volatility-risk premium.

## Entry-time and day-of-week studies

The terminal includes:

- Friday entry-time sensitivity
- day-of-week comparison
- horizon x range surfaces
- Friday-vs-other-days comparisons

These help test whether an apparent edge is specific to the intended Friday session or simply a general property of BTC volatility.

## Deribit-style weekend benchmark

A separate benchmark compares the default Friday 0DTE session with a longer weekend window:

- Friday 16:00 UTC entry
- Sunday 08:00 UTC expiry

The comparison focuses on price behavior such as:

- median absolute move
- return standard deviation
- containment
- no-touch proxy
- required range
- realized-volatility differences

Reference research:

- [Option Backtest: Selling Weekend Vol](https://insights.deribit.com/education/option-backtest-selling-weekend-vol/)
- [Option Backtest: Selling Weekend Vol Revisited](https://insights.deribit.com/education/option-backtest-selling-weekend-vol-revisited/)

Additional design and risk reference:

- [Bybit Options-Income Quant-Coach Compendium](https://github.com/seed2004/bybit-quant-coach-compendium) — adapted concepts include executable-price discipline, explicit unit/settlement boundaries, fixed-weight multi-horizon RV context, and honest degradation when required market data is absent. Its naked-strangle material was not imported; this sandbox keeps fully backed, defined-risk, and CSP structures only.

## Live BTC layer

The app can pull a live **BTCUSDT market reference** and use it for the current-session layer.

Live price is used for:

- current BTC display
- current distance to put/call strikes
- live inside/below-put/above-call status
- current-session move
- remaining time to expiry
- remaining-IV expected move
- payoff marker
- theoretical Greeks

During an active Friday session, strike prices remain anchored to the session entry reference. They do not continuously move with BTC.

The live market reference is **not** treated as historical research data and does not modify historical backtest observations.

It is also not the Deribit settlement index or the exact Deribit settlement TWAP.

## IV by delta (live snapshot)

Panel **02C** shows the market-implied side that the price-only history cannot: mark implied volatility at fixed deltas (Δ−20, Δ−35, ATM, Δ+35, Δ+20) for every listed BTC expiry, with skew.

- **Source:** one call to Deribit's public `get_book_summary_by_currency` endpoint (`currency=BTC&kind=option`). No API key. It refreshes every two minutes while the tab is visible, and on demand with the Refresh button.
- **Delta is computed here, not read from the exchange.** The book summary has no delta field, so delta uses Black–76 with each expiry's own forward (`underlying_price`) and r = 0.
- **Strike selection:** for each target, the listed strike with delta nearest the target, accepted only within ±0.15Δ (otherwise shown as —). ATM is the strike nearest the forward, with call and put mark IV averaged.
- **Skew:** Δ−20 put IV minus Δ+20 call IV, in vol points.
- **Mark IV is not an executable price.** Cells with no bid are dimmed.
- **Snapshot only.** It is not stored and is not part of the historical sample. Nothing changes any range, containment result or scenario until you click **Apply** (below).

### Researching the live strikes

Under the table, the panel can turn the live Δ−20/Δ+20 (or Δ−35/Δ+35) strikes into the fixed range that drives the historical research, including **20 / Historical Cases**:

- **Expiry match.** The Deribit expiry must equal the research session's expiry (for Friday 0DTE, Friday 08:00 UTC). If none is listed, the preset has no single expiry (multi-day), the snapshot is older than 10 minutes, or the session has expired, Apply is disabled and the reason is shown.
- **Range.** The put and call strikes become % distances from the app's anchor price (the current BTC reference before entry; the session entry price once active) and are applied as a manual strangle range. A cash-secured put applies the put side only. A strike on the wrong side of the anchor is refused.
- **Credit.** The shared hypothetical credit is set to the short legs' best bids (converted from BTC to USD with Deribit's index price) as a % of the anchor. If either leg has no bid, the credit input is left unchanged. Protective wings are not priced, so a defined-risk credit is short legs only.
- **Implied vs realized.** Shows the risk-neutral probability of finishing inside the two strikes (each strike's own IV, Black–76) next to the historical containment of the same range over the loaded sample, plus the gap in points. The gap is not an edge by itself: implied probabilities include a risk premium, and past premiums at these deltas are unknown.
- **Labeling.** While the applied range is active, the Historical Cases header is tagged with the live snapshot (delta, expiry, snapshot time). Changing the range or strategy removes the tag.

Historical P&L from this action is still scenario P&L: one credit reused for every past session, as everywhere else in the app. The credit input now accepts any decimal (previously steps of 0.1).
- **Browser access:** the panel needs Deribit to allow cross-origin requests from wherever the app is hosted. If the request is blocked, the panel says so and the rest of the app is unaffected.

To compare implied against realized over time, snapshots would have to be recorded on a schedule (for example Friday 00:00 UTC) in the companion data repository; this app does not do that.

## Carry monitor (live snapshot)

Panel **02D** puts the dated-futures carry trade next to the option-selling panels, so you can see which income source is paying right now. It is context only. It does not feed the historical research and changes no range or result.

- **Source:** Bybit's public v5 market endpoints, no API key: `tickers` (mark, index, best bid/ask for the dated `BTCUSDT-DDMMMYY` futures and the perpetual), `instruments-info` (each future's `deliveryTime`), and `funding/history` (last 21 funding prints). It refreshes every two minutes while the tab is visible, and on demand with the Refresh button.
- **Basis:** `mark ÷ index − 1`. **Annualized:** `basis × 365 ÷ days to delivery` (simple, not compounded). Dated futures have no funding; their basis converges to zero at delivery.
- **Executable column:** the same annualization using the best bid instead of mark, which is what a cash-and-carry seller actually gets for the future. It still excludes buying spot at the ask and all fees, so treat it as an upper bound.
- **Score and best contract:** the SCORE column is the bid-based annualized carry above. The ★ goes to the highest score among contracts with at least 2 days to delivery and a bid. **VS BEST** shows every other contract's gap to that score in percentage points, so a near-tie (for example 0.1 pts) is visible instead of looking like a clear win. Shorter contracts are dimmed and marked EXCLUDED, because annualizing a tiny basis over a few hours is noise; contracts with no bid are marked NO BID. The score ignores bid size and depth, fees and spot execution, so it is a ranking aid, not a recommendation.
- **Perpetual funding:** the current rate and the average of the last 21 prints, annualized by the perpetual's own funding interval (from `instruments-info`; 8h is assumed and flagged if it is missing). A positive rate means longs pay shorts. Funding floats each interval and can turn negative, while a dated future locks its rate to delivery.
- **Vol context:** Deribit ATM mark IV for the expiry nearest 7 days (from the IV-by-delta panel) divided by the HAR-like RV forecast. If the IV panel has not loaded it falls back to the manual IV input and says so. Below 0.95× reads "underpaid", above 1.05× "paid", otherwise "roughly fair". This is scenario context, not an observed variance risk premium.
- **Not modelled:** spot purchase, margin, borrow, fees, and any USD yield you would earn elsewhere. The app does not trade.
- **Browser access:** the panel needs Bybit to allow cross-origin requests from wherever the app is hosted, and some regions are blocked by Bybit. If the request fails the panel says so and the rest of the app is unaffected.

## Structure-aware payoff and Greeks

The sandbox includes a model layer for the selected capital structure:

- payoff diagram
- net Delta
- net Gamma
- net Theta/day
- net Vega
- model put/call strikes
- structure-aware hypothetical breakevens
- declared capital

The fully backed model includes the long BTC leg. The defined-risk model includes both protective wings. The cash-secured-put model removes the call leg. All calculations use inputs such as IV, rate, assumed credit, live BTC when available, and remaining time to expiry.

They are theoretical diagnostics only.

## Data architecture

Historical data is loaded dynamically from the companion repository:

[`0xtrvkc/dynamic-btc-analytics-dashboard`](https://github.com/0xtrvkc/dynamic-btc-analytics-dashboard)

The app looks for:

- `btc_daily_price.json`
- `btc_1h_price.json`
- `btc_4h_price.json`

It first supports local copies and then falls back to remote GitHub/jsDelivr sources.

Because dates and sample sizes are discovered dynamically, future BTC observations can be added without changing the HTML itself. New completed sessions automatically become part of the statistical sample when the underlying JSON data updates.

## Bangkok schedule

The default Friday workflow translates to Bangkok time as:

```text
06:37 BKK  historical intraday data refresh
07:00 BKK  Friday 0DTE entry reference
07:17 BKK  daily data refresh
15:00 BKK  08:00 UTC expiry reference
15:37 BKK  post-expiry intraday refresh
```

The data-generation workflows live in the companion BTC analytics repository.

## Running locally

The project is intentionally a single-file browser app.

Clone the repository:

```bash
git clone https://github.com/0xtrvkc/btc-options-sandbox.git
cd btc-options-sandbox
```

Serve it with any simple static server, for example:

```bash
python -m http.server 8000
```

Then open:

```text
http://localhost:8000
```

Using a local web server is recommended instead of opening `index.html` directly because browsers may restrict network requests from `file://` pages.

## GitHub Pages

The app requires no backend and is suitable for GitHub Pages.

In the repository:

1. Open **Settings -> Pages**.
2. Select **Deploy from a branch**.
3. Choose `main` and `/ (root)`.
4. Save.

## Project structure

```text
btc-options-sandbox/
├── index.html                       single-file app
├── README.md
├── AUDIT.md                         audit findings and fixes
├── tests/
│   ├── audit.test.cjs               Node regression suite
│   └── layout.html                  manual layout harness
└── .github/workflows/research-checks.yml
```

Historical JSON is intentionally kept in the companion data repository instead of being duplicated here.

## Important limitations

This project is a research sandbox, not an execution engine and not a historical options-chain backtester.

It does not know the historical:

- option bid/ask
- option premium
- implied volatility surface (the live IV-by-delta panel is a current snapshot only)
- option delta used by the exchange (the live panel computes its own)
- slippage
- fees
- margin impact
- liquidation path

Therefore scenario option P&L must not be interpreted as observed historical performance. The displayed profit factor, compounded multiple, CAGR and drawdown are explicitly hypothetical: they reuse one assumed credit, roll 100% of declared capital after each expiry, and omit execution costs and intratrade mark-to-market. CAGR and drawdown are disabled when selected trades overlap. Sharpe, Calmar and historical strategy APR are not presented as real results.

`Expiry containment` means BTC finished inside a selected price range. It does **not** automatically mean the corresponding short option position was profitable.

## Disclaimer

For research and educational use only. Nothing in this repository is financial advice or a recommendation to trade BTC or options. Even fully backed and defined-risk structures can lose substantial capital.

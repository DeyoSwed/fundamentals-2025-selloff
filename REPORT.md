# Did Fundamentals Predict Who Fell in the 2025 Sell-off?

Kristofer DeYoung · December 2026

## Abstract

Between 19 February and 8 April 2025 the S&P 500 fell 18.8% after two years of AI-driven gains, then rose 38.5% from the low by the end of the year. This report tests whether companies with stronger finances held up better. For 334 S&P 500 stocks, it asks whether FY2024 fundamentals explain how far each stock fell and how much it recovered, beyond what beta, sector, size and momentum already explain. They did not, in any way that matters. Sector and market exposure explain 59% of the variation in drawdowns, and beta alone moves a stock's fall by 9.8 percentage points per standard deviation. Nine fundamentals together add 4.5 points of adjusted R², mostly through profitability and valuation, and leverage has no detectable effect. Out of sample, fundamentals do not improve the identification of the hardest-hit stocks (ROC-AUC 0.843 with them, 0.856 without). In a fast, policy-driven sell-off, stocks moved with the market.

## 1. Introduction

Periods of rapid expansion invite a familiar argument: when hype carries prices up, the companies with solid finances will be the ones left standing when the market turns. A study I carried out in 2023 tested a long-run version of this idea. It classified about 8,400 US-listed companies by their 2011–2016 balance-sheet ratios, taken from SEC XBRL filings and including companies that later lost all their value, into five groups by stock performance from January 2017 to November 2023. A random forest placed companies in the right group 40% of the time, against 20% by chance: a modest but real signal over six years.

This report tests the short-run version. The February–April 2025 sell-off is a clean case: it followed two years of gains concentrated in AI-related stocks, it was sharp (seven weeks), and it was followed by a full recovery. If balance-sheet strength protects companies when sentiment turns, it should show up here.

The bar is set deliberately high. A stock's beta and sector already explain much of any market-wide fall: high-beta technology stocks fall more than utilities whatever their balance sheets. Fundamentals only matter if they add explanatory power on top of those.

## 2. Data

**Event.** The dates are read from SPY prices rather than assumed: the first-quarter peak on 19 February 2025, the low on 8 April 2025, and the last trading day of 2025.

![SPY around the 2025 sell-off](figures/event_window.png)

**Universe.** Current S&P 500 members that joined the index before 2025: 465 stocks. Financials and Real Estate are excluded from the models, because for banks, insurers and REITs debt is the raw material of the business and leverage and margin ratios mean something different. That leaves 364 stocks, of which 334 have complete data.

**Outcomes.** For each stock: the drawdown (return from the peak to the low), the recovery (from the low to year end) and the full-period return (peak to year end).

| Outcome | Mean | Median | SD | Min | Max |
| --- | --- | --- | --- | --- | --- |
| Drawdown | −15.8% | −15.9% | 12.8% | −47.4% | +16.7% |
| Recovery | +33.6% | +20.8% | 49.5% | −39.1% | +448.1% |
| Full period | +9.4% | +4.1% | 30.8% | −51.4% | +220.0% |

**Fundamentals.** From the latest fiscal year ending on or before 31 December 2024, all public before the peak or soon after: debt to assets, net debt to EBITDA, interest coverage, operating margin, return on assets, current ratio, revenue growth, earnings yield and sales to price (both valued at the peak).

**Controls.** Beta (2023 to the peak), 12-month momentum before the peak, size (log market capitalisation) and sector.

Ratios are winsorised at the 1st and 99th percentiles and standardised, so every coefficient reads as the effect of a one-standard-deviation difference.

## 3. Method

1. **Raw pattern.** Median drawdown by quintile of each measure, to see the unadjusted relationships.
2. **Nested regressions.** Three OLS models per outcome, all with sector fixed effects and HC3 robust standard errors: sector only; sector plus the market controls; and the market model plus the nine fundamentals. An F-test asks whether the nine fundamentals jointly improve on the market model.
3. **Out-of-sample check.** Regressions describe the sample they are fitted on. As a stricter test, a logistic classifier predicts whether a stock lands in the worst quarter of drawdowns, scored by ROC-AUC with 5-fold cross-validation repeated 10 times.

## 4. Results

### 4.1 Raw pattern

![Median drawdown by quintile of each measure](figures/drawdown_by_quintile.png)

Unadjusted, the most indebted companies appear to have fallen *less*. This is the first sign of confounding: highly indebted S&P 500 companies are mostly utilities and consumer staples, which have low betas.

### 4.2 How much fundamentals add

| Outcome | Adj. R², sector only | + market controls | + fundamentals | Gain from fundamentals | F-test p |
| --- | --- | --- | --- | --- | --- |
| Drawdown | 0.280 | 0.594 | 0.639 | 0.045 | < 0.001 |
| Recovery | 0.094 | 0.245 | 0.286 | 0.041 | 0.005 |
| Full period | 0.005 | 0.028 | 0.071 | 0.043 | 0.029 |

Market controls more than double the explained share of drawdowns, from 28% to 59%. The fundamentals are jointly significant, but they add only 4 to 5 points of adjusted R² for every outcome.

### 4.3 Which measures matter

Change in return, in percentage points, for a one-standard-deviation higher value of each measure, holding sector and all other measures fixed (full model).

| Measure | Drawdown (pp) | p | Recovery (pp) | p |
| --- | --- | --- | --- | --- |
| Beta | −9.75 | < 0.001 | +25.10 | < 0.001 |
| 12-month momentum | −2.09 | < 0.001 | +4.63 | 0.131 |
| Size (log market cap) | +1.20 | 0.023 | +2.01 | 0.475 |
| Debt / assets | −0.22 | 0.795 | −4.39 | 0.502 |
| Net debt / EBITDA | +0.69 | 0.476 | +9.77 | 0.344 |
| Interest coverage | −1.55 | 0.026 | +0.06 | 0.990 |
| Operating margin | +0.40 | 0.536 | −1.96 | 0.644 |
| Return on assets | +2.98 | < 0.001 | −6.59 | 0.141 |
| Current ratio | +1.04 | 0.056 | +3.86 | 0.225 |
| Revenue growth | +1.98 | 0.009 | −1.42 | 0.812 |
| Earnings yield (E/P) | −1.37 | 0.034 | +0.02 | 0.995 |
| Sales / price | +2.03 | < 0.001 | +1.73 | 0.60 |

![Full-model coefficients with 95% confidence intervals](figures/coefficients.png)

- **Beta dominates both legs.** High-beta stocks fell harder and rebounded harder.
- **Leverage has no detectable effect** on the fall or the recovery once beta and sector are controlled for.
- **Profitable, cheaper, growing companies held up slightly better**: return on assets, sales to price and revenue growth each cushioned the fall by 2 to 3 points per standard deviation.
- **Momentum carries the hype signal.** Stocks with the largest run-up in the year before the peak fell 2.1 points more per standard deviation, consistent with crowded trades unwinding first.

Two signs point the "wrong" way: higher interest coverage and higher earnings yield go with slightly deeper falls. Profitability and valuation measures overlap, so individual coefficients among them should not be over-read; the joint F-test is the reliable summary.

### 4.4 Out of sample

| Features | ROC-AUC | ± SD |
| --- | --- | --- |
| Sector only | 0.746 | 0.077 |
| Sector + fundamentals | 0.721 | 0.086 |
| Sector + market | **0.856** | 0.047 |
| Sector + market + fundamentals | 0.843 | 0.049 |

Market measures identify the hardest-hit quarter of stocks well. Adding fundamentals makes the classifier slightly worse: the in-sample gain does not generalise. On their own, fundamentals do worse than sector alone.

## 5. Discussion

The 2025 sell-off was decided by market exposure, not balance-sheet strength. The intuitive story, that indebted companies are punished when sentiment turns, finds no support once beta and sector are known. The apparent protection of indebted companies in the raw data is a sector effect.

Read together with the 2023 study, the results suggest that fundamentals and time horizon interact. Over six years, balance-sheet ratios carried a modest signal for which companies compounded. Over seven weeks, they carried almost none beyond market exposure. A plausible reading is that a short, policy-driven shock reprices stocks by how sensitive they are to the market as a whole, while balance sheets matter when a downturn lasts long enough for refinancing risk to bite. A multi-year bust such as 2000–2002 or 2008 would be the natural next test.

## 6. Limitations

- **One episode.** A single seven-week sell-off and 334 stocks; the conclusions may not carry over to longer or credit-driven downturns.
- **Survivorship.** The universe is today's S&P 500 members that joined before 2025, so companies removed since early 2025 are missing. These are likely to include some of the worst performers.
- **Data source.** Fundamentals come from Yahoo Finance, not audited filings, and Yahoo revises its data over time.
- **Timing.** Most December year-end annual reports were filed in February–March 2025, so a few FY2024 figures were only partly public at the peak. Quarterly results had covered most of the same ground.
- **Collinearity.** Profitability and valuation measures overlap, which makes individual coefficients among them unstable.

## Reproducing the results

The code, the notebook with every table and chart, and instructions to reproduce the analysis are in this repository; see the [README](README.md). The 2023 study's LaTeX source is in [`paper_2023/`](paper_2023/).

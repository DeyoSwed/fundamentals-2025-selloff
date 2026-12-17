# Did Fundamentals Predict Who Fell in the 2025 Sell-off?

In a market driven by hype, do companies with stronger finances hold up better when it turns? Between 19 February and 8 April 2025 the S&P 500 fell 18.8% after two years of AI-driven gains, then rose 38.5% from the low by year end. This project tests whether FY2024 fundamentals (leverage, debt service, profitability, growth and valuation, all public before the fall) explain how far each of 334 S&P 500 stocks fell and how much it recovered, beyond what beta and sector already explain.

It is a follow-up to a 2023 study from the Machine Learning course in the BSc Applied Data Science at Noroff University College. That study ([`paper_2023/`](paper_2023/)) asked the same question over the long run: it classified 3,652 US-listed companies by the ratios in their latest annual balance sheet before 2017 (mostly fiscal 2016; from SEC XBRL filings, keeping companies that later lost all their value) into five groups by stock performance from January 2017 to November 2023. A random forest reached 35% accuracy against 20% for chance. (The paper submitted in 2023 reported 40%; that figure could not be reproduced from the saved files, so the paper was corrected in 2026 using a re-run of the original notebook.) The 2026 study tests the short run: one sharp sell-off. The analysis was carried out in December 2026.

![S&P 500 around the 2025 sell-off](figures/event_window.png)

## Findings

**Market exposure decided who fell, not balance-sheet strength.**

| Question | Answer |
| --- | --- |
| What explained the fall? | Beta, above all: +1 SD of beta meant a 9.8 pp deeper fall and a 25 pp stronger rebound. Sector, beta, momentum and size explain 59% of the variation in drawdowns. |
| Did debt make stocks fall harder? | No detectable effect once beta and sector are controlled for. Raw quintiles suggest indebted firms fell *less*, but those are mostly low-beta utilities and staples. |
| Did any fundamentals help? | Slightly. Profitable, cheaper, growing companies held up better: return on assets +3.0 pp, sales-to-price +2.0 pp, revenue growth +2.0 pp per SD. All nine together add 4.5 points of adjusted R² (0.594 to 0.639). |
| Did hype show up? | Yes, as momentum: the biggest run-ups in the year before the peak fell 2.1 pp more per SD. |
| Do fundamentals predict out of sample? | No. Flagging the worst-hit quarter of stocks: sector + market measures ROC-AUC 0.856; adding fundamentals 0.843. |

![Full-model coefficients](figures/coefficients.png)

**How it fits with the 2023 study.** Over six years, balance-sheet ratios carried a modest signal (2023: 35% accuracy on five groups vs 20% chance). Over seven weeks in 2025 they carried almost none once market exposure was known. Read together: fundamentals may matter for which companies compound over years, but in a fast, policy-driven sell-off, stocks move with the market. A multi-year bust such as 2000–2002 or 2008, where refinancing risk can sink indebted firms, would be the natural next test.

## Method

- **Universe:** current S&P 500 members that joined the index before 2025 (465 stocks). Financials and Real Estate are excluded from the models because debt and margins mean something different for banks, insurers and REITs, leaving 334 stocks with complete data.
- **Event dates** are read from SPY prices, not assumed: the Q1 2025 peak (19 Feb), the low after it (8 Apr) and the last trading day of 2025.
- **Fundamentals:** the latest fiscal year ending on or before 31 Dec 2024: debt/assets, net debt/EBITDA, interest coverage, operating margin, return on assets, current ratio, revenue growth, earnings yield and sales-to-price (valued at the peak).
- **Controls:** beta (2023 to the peak), 12-month momentum, size (log market cap) and sector.
- **Models:** nested OLS regressions with sector fixed effects and HC3 robust standard errors, an F-test of the nine fundamentals jointly, and a logistic classifier for the worst-hit quarter scored by repeated 5-fold cross-validated ROC-AUC. Ratios are winsorised at the 1st/99th percentiles and standardised.

## Repository

| Path | What it is |
| --- | --- |
| [`notebooks/analysis.ipynb`](notebooks/analysis.ipynb) | The analysis, with all tables and charts |
| [`src/fetch_data.py`](src/fetch_data.py) | Downloads constituents (Wikipedia), prices and annual statements (Yahoo Finance) |
| [`src/build_features.py`](src/build_features.py) | Builds one row per stock: fundamentals, controls and outcomes |
| `figures/` | Charts exported by the notebook |
| [`paper_2023/`](paper_2023/) | LaTeX source of the 2023 study, edited in Overleaf; see [Editing the 2023 paper](#editing-the-2023-paper) |
| [`proposal_2023/`](proposal_2023/) | The 2023 research proposal and a first exploratory notebook |

## Reproduce

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python src/fetch_data.py        # about 5 minutes; cached in data/raw/
python src/build_features.py
jupyter notebook notebooks/analysis.ipynb
```

Data is not committed: Yahoo Finance data is for personal use, so fetch your own copy. Yahoo revises statements over time, so a fresh download can shift the numbers slightly. Results above use data downloaded in December 2026.

## Editing the 2023 paper

The 2023 paper's LaTeX source in `paper_2023/` is edited in Overleaf, which syncs it to a separate private repo included here with `git subtree`.

| To... | Do this |
| --- | --- |
| Bring Overleaf edits here | In Overleaf: Menu → GitHub → **Push changes**. Then run `./sync-paper.sh pull` |
| Send edits made here to Overleaf | Commit them, run `./sync-paper.sh push`, then in Overleaf: Menu → GitHub → **Pull changes** |

Sync before switching sides, and never force-push to the paper repo: rewriting its history breaks Overleaf's sync.

## Limits

- One seven-week episode and 334 stocks.
- Survivorship: companies that left the S&P 500 since early 2025 are missing.
- Fundamentals come from Yahoo Finance, not audited filings, and Berkshire Hathaway's share count is in Class A equivalents (it sits in the excluded Financials sector).
- Most December year-end annual reports were filed in February–March 2025, so a few FY2024 figures were only partly public at the peak; quarterly results had covered most of the same ground.

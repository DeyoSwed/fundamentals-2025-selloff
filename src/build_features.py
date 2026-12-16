"""Turn the raw downloads into one row per stock: fundamentals, market measures, outcomes.

Fundamentals come from the latest fiscal year ending on or before 2024-12-31
(FY2024), the last annual figures known going into the sell-off. Market
measures are taken at the S&P 500 peak; outcomes are measured from the peak
to the trough and from the trough to the end of 2025.

    python src/build_features.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, OUT = ROOT / "data" / "raw", ROOT / "data" / "processed"

SNAPSHOT_CUTOFF = pd.Timestamp("2024-12-31")
BETA_START = "2023-01-01"


def event_dates(spy: pd.Series) -> tuple[pd.Timestamp, pd.Timestamp, pd.Timestamp]:
    """Peak in Q1 2025, the low after it, and the last trading day of 2025, read from SPY."""
    q1 = spy["2025-01-01":"2025-03-31"]
    peak = q1.idxmax()
    trough = spy[peak:"2025-06-30"].idxmin()
    year_end = spy[:"2025-12-31"].index[-1]
    return peak, trough, year_end


def safe_div(a, b):
    a, b = pd.to_numeric(a, errors="coerce"), pd.to_numeric(b, errors="coerce")
    return np.where((b == 0) | b.isna() | a.isna(), np.nan, a / b)


def fundamentals(ticker: str) -> dict | None:
    path = RAW / "statements" / f"{ticker}.parquet"
    if not path.exists():
        return None
    df = pd.read_parquet(path)
    df["fiscal_year_end"] = pd.to_datetime(df["fiscal_year_end"])
    df = df.sort_values("fiscal_year_end").set_index("fiscal_year_end")
    past = df[df.index <= SNAPSHOT_CUTOFF]
    if past.empty:
        return None
    cur = past.iloc[-1]
    prev = past.iloc[-2] if len(past) > 1 else None
    g = cur.get
    revenue = g("is_Operating Revenue")
    row = {
        "ticker": ticker,
        "fiscal_year_end": past.index[-1].date(),
        "revenue": revenue,
        "net_income": g("is_Net Income"),
        "shares": g("bs_Ordinary Shares Number"),
        "debt_to_assets": safe_div(pd.Series([g("bs_Total Debt")]), pd.Series([g("bs_Total Assets")]))[0],
        "net_debt_to_ebitda": np.nan,
        "interest_coverage": np.nan,
        "operating_margin": safe_div(pd.Series([g("is_Operating Income")]), pd.Series([revenue]))[0],
        "return_on_assets": safe_div(pd.Series([g("is_Net Income")]), pd.Series([g("bs_Total Assets")]))[0],
        "current_ratio": safe_div(pd.Series([g("bs_Current Assets")]), pd.Series([g("bs_Current Liabilities")]))[0],
        "revenue_growth": np.nan,
    }
    ebitda = pd.to_numeric(g("is_Normalized EBITDA"), errors="coerce")
    net_debt = pd.to_numeric(g("bs_Total Debt"), errors="coerce") - pd.to_numeric(
        g("bs_Cash And Cash Equivalents"), errors="coerce")
    if pd.notna(ebitda) and ebitda > 0 and pd.notna(net_debt):
        row["net_debt_to_ebitda"] = net_debt / ebitda
    op_inc = pd.to_numeric(g("is_Operating Income"), errors="coerce")
    interest = pd.to_numeric(g("is_Interest Expense"), errors="coerce")
    if pd.notna(op_inc) and pd.notna(interest):
        # no interest expense = no debt burden: cap coverage instead of dividing by zero
        row["interest_coverage"] = 100.0 if interest <= 0 else min(op_inc / interest, 100.0)
    if prev is not None:
        prev_rev = pd.to_numeric(prev.get("is_Operating Revenue"), errors="coerce")
        if pd.notna(prev_rev) and prev_rev > 0 and pd.notna(revenue):
            row["revenue_growth"] = revenue / prev_rev - 1
    return row


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    universe = pd.read_csv(RAW / "universe.csv")
    prices = pd.read_parquet(RAW / "prices.parquet")
    spy = prices["SPY"].dropna()
    peak, trough, year_end = event_dates(spy)
    print(f"peak {peak.date()}  trough {trough.date()}  year end {year_end.date()}")

    rets = prices.pct_change(fill_method=None)
    pre = rets[BETA_START:peak - pd.Timedelta(days=1)]
    beta = pre.drop(columns="SPY").apply(
        lambda s: s.cov(pre["SPY"]) / pre["SPY"].var() if s.notna().sum() > 250 else np.nan)

    rows = [r for t in universe["ticker"] if (r := fundamentals(t))]
    df = pd.DataFrame(rows).merge(universe, on="ticker")

    p = prices.ffill()
    df["price_peak"] = df["ticker"].map(p.loc[peak])
    df["price_trough"] = df["ticker"].map(p.loc[trough])
    df["price_year_end"] = df["ticker"].map(p.loc[year_end])
    df["price_year_before"] = df["ticker"].map(p.loc[:peak - pd.Timedelta(days=365)].iloc[-1])

    df["market_cap_bn"] = df["price_peak"] * pd.to_numeric(df["shares"], errors="coerce") / 1e9
    df["log_market_cap"] = np.log(df["market_cap_bn"])
    df["earnings_yield"] = pd.to_numeric(df["net_income"], errors="coerce") / (df["market_cap_bn"] * 1e9)
    df["sales_to_price"] = pd.to_numeric(df["revenue"], errors="coerce") / (df["market_cap_bn"] * 1e9)
    df["momentum_12m"] = df["price_peak"] / df["price_year_before"] - 1
    df["beta"] = df["ticker"].map(beta)

    spy_dd = spy[trough] / spy[peak] - 1
    spy_rec = spy[year_end] / spy[trough] - 1
    spy_full = spy[year_end] / spy[peak] - 1
    df["drawdown"] = df["price_trough"] / df["price_peak"] - 1
    df["recovery"] = df["price_year_end"] / df["price_trough"] - 1
    df["full_period"] = df["price_year_end"] / df["price_peak"] - 1
    df["excess_drawdown"] = df["drawdown"] - spy_dd
    df["excess_full_period"] = df["full_period"] - spy_full

    df = df.dropna(subset=["drawdown", "recovery"])
    df.to_csv(OUT / "dataset.csv", index=False)
    pd.Series({"peak": peak.date(), "trough": trough.date(), "year_end": year_end.date(),
               "spy_drawdown": spy_dd, "spy_recovery": spy_rec, "spy_full_period": spy_full}
              ).to_csv(OUT / "event.csv", header=["value"])
    print(f"dataset: {len(df)} stocks; SPY drawdown {spy_dd:.1%}, recovery {spy_rec:.1%}")


if __name__ == "__main__":
    main()

"""Download the raw data for the study and cache it under data/raw/.

1. S&P 500 constituents (Wikipedia), kept if added to the index before 2025.
2. Daily adjusted prices 2022-01-01 to 2026-01-31 for those stocks and SPY.
3. Annual balance sheet and income statement per stock (yfinance).

Safe to re-run: statements already on disk are skipped.

    python src/fetch_data.py
"""
from __future__ import annotations

import io
import time
import urllib.request
from pathlib import Path

import pandas as pd
import yfinance as yf

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
STATEMENTS = RAW / "statements"
WIKI_URL = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"


def fetch_universe() -> pd.DataFrame:
    path = RAW / "universe.csv"
    if path.exists():
        return pd.read_csv(path)
    req = urllib.request.Request(WIKI_URL, headers={"User-Agent": "research-script/1.0"})
    html = urllib.request.urlopen(req, timeout=30).read().decode()
    table = pd.read_html(io.StringIO(html))[0]
    table["Date added"] = pd.to_datetime(table["Date added"], errors="coerce")
    table = table[table["Date added"] < "2025-01-01"].copy()
    table["ticker"] = table["Symbol"].str.replace(".", "-", regex=False)  # BRK.B -> BRK-B
    out = table[["ticker", "Security", "GICS Sector", "GICS Sub-Industry", "Date added"]]
    out.columns = ["ticker", "name", "sector", "sub_industry", "date_added"]
    out.to_csv(path, index=False)
    return out


def fetch_prices(tickers: list[str]) -> pd.DataFrame:
    path = RAW / "prices.parquet"
    if path.exists():
        return pd.read_parquet(path)
    data = yf.download(tickers + ["SPY"], start="2022-01-01", end="2026-01-31",
                       auto_adjust=True, progress=False, threads=True)
    close = data["Close"]
    close.to_parquet(path)
    return close


def fetch_statements(tickers: list[str]) -> None:
    STATEMENTS.mkdir(parents=True, exist_ok=True)
    for i, ticker in enumerate(tickers, 1):
        out = STATEMENTS / f"{ticker}.parquet"
        if out.exists():
            continue
        for attempt in range(3):
            try:
                t = yf.Ticker(ticker)
                bs = t.balance_sheet.T.add_prefix("bs_")
                inc = t.income_stmt.T.add_prefix("is_")
                df = bs.join(inc, how="outer")
                df.index.name = "fiscal_year_end"
                df.reset_index().to_parquet(out, index=False)
                break
            except Exception as exc:  # network hiccup or rate limit
                print(f"{ticker}: attempt {attempt + 1} failed ({exc}); retrying")
                time.sleep(5 * (attempt + 1))
        if i % 50 == 0:
            print(f"statements: {i}/{len(tickers)}")
        time.sleep(0.3)


if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    universe = fetch_universe()
    tickers = universe["ticker"].tolist()
    print(f"universe: {len(tickers)} stocks added before 2025")
    prices = fetch_prices(tickers)
    print(f"prices: {prices.shape[0]} days x {prices.shape[1]} series")
    fetch_statements(tickers)
    print(f"statements on disk: {len(list(STATEMENTS.glob('*.parquet')))}")

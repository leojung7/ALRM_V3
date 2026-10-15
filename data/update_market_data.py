from pathlib import Path

import yfinance as yf

ROOT = Path(__file__).resolve().parent

TICKERS = {
    "^GSPC": "raw_spx.csv",
    "^NDX": "raw_ndx.csv",
    "BTC-USD": "raw_btc.csv",
    "ETH-USD": "raw_eth.csv",
    "SOL-USD": "raw_sol.csv",
}

ROOT.mkdir(parents=True, exist_ok=True)

for ticker, filename in TICKERS.items():

    print(f"Downloading {ticker}")

    df = yf.download(
        ticker,
        period="max",
        auto_adjust=True,
        progress=False,
    )

    if df.empty:
        raise RuntimeError(
            f"No data returned for {ticker}"
        )

    df.reset_index().to_csv(
        ROOT / filename,
        index=False,
    )

    print(
        f"Saved: {ROOT / filename}"
    )

print("Done.")
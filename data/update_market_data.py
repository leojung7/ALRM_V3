from pathlib import Path
import sys
import time

import pandas as pd
import yfinance as yf


# ============================================================
# ALRM V3 MARKET DATA UPDATE
# ============================================================

# Anchor ROOT to the repository root directory (one level up from 'data/')
ROOT = Path(__file__).resolve().parent.parent / "data"

TICKERS = {
    "^GSPC": "raw_spx.csv",
    "^NDX": "raw_ndx.csv",
    "IWM": "raw_iwm.csv",
    "BTC-USD": "raw_btc.csv",
    "ETH-USD": "raw_eth.csv",
    "SOL-USD": "raw_sol.csv",
}


def normalize_dataframe(df, ticker):
    """Normalize yfinance output into a flat CSV format."""

    if df is None or df.empty:
        raise RuntimeError(f"No data returned for {ticker}")

    df = df.copy()

    # Handle yfinance MultiIndex columns.
    if isinstance(df.columns, pd.MultiIndex):
        fields = {
            "Open", "High", "Low", "Close",
            "Adj Close", "Volume",
        }

        normalized = []

        for column in df.columns:
            parts = [str(x) for x in column]
            field = next(
                (part for part in parts if part in fields),
                parts[0],
            )
            normalized.append(field)

        df.columns = normalized

    df = df.loc[:, ~df.columns.duplicated()].copy()
    df.reset_index(inplace=True)

    # Normalize the date column.
    if "Date" not in df.columns:
        if "Datetime" in df.columns:
            df.rename(columns={"Datetime": "Date"}, inplace=True)
        elif "index" in df.columns:
            df.rename(columns={"index": "Date"}, inplace=True)
        else:
            raise RuntimeError(
                f"{ticker}: Missing Date column. "
                f"Columns: {list(df.columns)}"
            )

    if "Close" not in df.columns:
        raise RuntimeError(
            f"{ticker}: Missing Close column. "
            f"Columns: {list(df.columns)}"
        )

    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df["Close"] = pd.to_numeric(df["Close"], errors="coerce")

    df.dropna(subset=["Date", "Close"], inplace=True)
    df = df[df["Close"] > 0]
    df.sort_values("Date", inplace=True)
    df.drop_duplicates(subset=["Date"], keep="last", inplace=True)

    if df.empty:
        raise RuntimeError(
            f"{ticker}: No valid rows remain after cleaning"
        )

    return df.reset_index(drop=True)


def download_ticker(ticker, filename):
    output = ROOT / filename
    temporary = ROOT / f"{filename}.tmp"

    print(f"\nDownloading {ticker}...", flush=True)

    last_error = None

    for attempt in range(1, 4):
        try:
            df = yf.download(
                ticker,
                period="max",
                auto_adjust=True,
                progress=False,
                threads=False,
                timeout=30,
            )

            df = normalize_dataframe(df, ticker)

            # Write to a temporary file before replacing the old one.
            df.to_csv(temporary, index=False)

            # Verify the written CSV.
            check = pd.read_csv(temporary)

            if check.empty or "Close" not in check.columns:
                raise RuntimeError(
                    f"{ticker}: Invalid CSV output"
                )

            temporary.replace(output)

            if not output.is_file() or output.stat().st_size == 0:
                raise RuntimeError(
                    f"{ticker}: Output file missing or empty"
                )

            print(f"Saved: {output}", flush=True)
            print(f"Rows: {len(check)}", flush=True)
            print(f"Latest date: {check['Date'].iloc[-1]}", flush=True)

            return

        except Exception as exc:
            last_error = exc

            print(
                f"Attempt {attempt}/3 failed for {ticker}: {exc}",
                file=sys.stderr,
                flush=True,
            )

            temporary.unlink(missing_ok=True)

            if attempt < 3:
                time.sleep(attempt * 2)

    raise RuntimeError(
        f"Unable to download {ticker} after 3 attempts"
    ) from last_error


def main():
    ROOT.mkdir(parents=True, exist_ok=True)

    print("=" * 60)
    print("ALRM V3 MARKET DATA UPDATE")
    print(f"Output directory: {ROOT}")
    print("=" * 60, flush=True)

    for ticker, filename in TICKERS.items():
        download_ticker(ticker, filename)

    print("\nFinal output files:", flush=True)

    for filename in TICKERS.values():
        path = ROOT / filename

        if not path.is_file() or path.stat().st_size == 0:
            raise RuntimeError(f"Required output missing: {path}")

        print(f"{path}: {path.stat().st_size:,} bytes")

    print("\nMarket data update complete.", flush=True)


if __name__ == "__main__":
    main()
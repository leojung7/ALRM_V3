from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import time

import pandas as pd
import yfinance as yf

if __package__:
    from .exchange_corroboration import corroborate_completed_bar
    from .crypto_history import (
        CRYPTO_ASSETS,
        CRYPTO_COLUMNS,
        merge_crypto_history,
        utc_completed_through,
    )
else:
    from exchange_corroboration import corroborate_completed_bar
    from crypto_history import (
        CRYPTO_ASSETS,
        CRYPTO_COLUMNS,
        merge_crypto_history,
        utc_completed_through,
    )


# ============================================================
# ALRM V3 MARKET DATA UPDATE
# ============================================================

# Anchor ROOT to the repository root directory (one level up from 'data/')
ROOT = Path(__file__).resolve().parent.parent / "data"
ACCEPTED_CRYPTO = ROOT / "accepted_crypto"
CRYPTO_VALIDATION = ROOT / "crypto_validation.json"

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
            downloaded = yf.download(
                ticker,
                period="max",
                auto_adjust=True,
                progress=False,
                threads=False,
                timeout=30,
            )

            df = normalize_dataframe(downloaded, ticker)

            if ticker == "IWM":
                latest_date = df["Date"].max()
                raw_latest_date = pd.Timestamp(
                    downloaded.index[-1]
                ).date()
                if raw_latest_date > latest_date.date():
                    for refresh_attempt in range(1, 4):
                        try:
                            recent_download = yf.download(
                                ticker,
                                period="5d",
                                auto_adjust=True,
                                progress=False,
                                threads=False,
                                timeout=30,
                            )
                            recent = normalize_dataframe(
                                recent_download,
                                ticker,
                            )
                        except Exception as exc:
                            print(
                                "IWM recent refresh failed; retaining "
                                f"max-history download: {exc}",
                                file=sys.stderr,
                                flush=True,
                            )
                            break
                        newer_rows = recent[recent["Date"] > latest_date]
                        raw_latest_date = pd.Timestamp(
                            recent_download.index[-1]
                        ).date()
                        valid_latest_date = recent["Date"].max().date()
                        if (
                            raw_latest_date > latest_date.date()
                            and valid_latest_date < raw_latest_date
                        ):
                            print(
                                "IWM recent refresh returned an incomplete "
                                f"{raw_latest_date} bar without a valid Close "
                                f"(attempt {refresh_attempt}/3)",
                                file=sys.stderr,
                                flush=True,
                            )
                            if refresh_attempt < 3:
                                time.sleep(refresh_attempt * 2)
                            continue
                        if not newer_rows.empty:
                            df = pd.concat(
                                [df, newer_rows],
                                ignore_index=True,
                            ).sort_values("Date")
                            print(
                                "IWM recent refresh added "
                                f"{len(newer_rows)} newer row(s); "
                                f"latest date: {df['Date'].iloc[-1]}",
                                flush=True,
                            )
                        break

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


def download_crypto_ticker(ticker, filename, completed_through):
    asset = ticker.split("-", maxsplit=1)[0]
    accepted_path = ACCEPTED_CRYPTO / filename
    output = ROOT / filename
    has_accepted_history = accepted_path.is_file()
    period = "1mo" if has_accepted_history else "max"
    print(
        f"\nDownloading {ticker} ({period}; monthly overlap when available)...",
        flush=True,
    )

    last_error = None
    for attempt in range(1, 4):
        try:
            df = yf.download(
                ticker,
                period=period,
                interval="1d",
                auto_adjust=True,
                ignore_tz=True,
                progress=False,
                threads=False,
                timeout=30,
            )
            result = merge_crypto_history(
                asset,
                df,
                accepted_path,
                output,
                completed_through,
                corroborate_missing_day=corroborate_completed_bar,
            )
            print(
                f"[CRYPTO VALIDATION] {asset}: "
                f"status={result['status']}; "
                f"provider_latest={result['provider_latest_date']}; "
                f"accepted_as_of={result['accepted_as_of']}",
                flush=True,
            )
            result["output_sha256"] = hashlib.sha256(
                output.read_bytes()
            ).hexdigest()
            for error in result["errors"]:
                print(
                    f"[CRYPTO VALIDATION] {asset}: {error}",
                    file=sys.stderr,
                    flush=True,
                )
            return result
        except Exception as exc:
            last_error = exc
            print(
                f"Attempt {attempt}/3 failed for {ticker}: {exc}",
                file=sys.stderr,
                flush=True,
            )
            if attempt < 3:
                time.sleep(attempt * 2)

    result = merge_crypto_history(
        asset,
        pd.DataFrame(columns=CRYPTO_COLUMNS),
        accepted_path,
        output,
        completed_through,
    )
    result["errors"].insert(0, {
        "code": "download_failed",
        "dates": [completed_through.isoformat()],
        "detail": str(last_error),
    })
    result["status"] = "INVALID"
    result["output_sha256"] = hashlib.sha256(
        output.read_bytes()
    ).hexdigest()
    print(
        f"[CRYPTO VALIDATION] {asset}: download failed; "
        f"expected through {completed_through.isoformat()}",
        file=sys.stderr,
        flush=True,
    )
    return result


def write_validation_report(report):
    temporary = CRYPTO_VALIDATION.with_name(
        CRYPTO_VALIDATION.name + ".tmp"
    )
    temporary.write_text(
        json.dumps(report, indent=2) + "\n",
        encoding="utf-8",
    )
    temporary.replace(CRYPTO_VALIDATION)


def main(now=None):
    ROOT.mkdir(parents=True, exist_ok=True)
    ACCEPTED_CRYPTO.mkdir(parents=True, exist_ok=True)
    completed_through = utc_completed_through(now)

    print("=" * 60)
    print("ALRM V3 MARKET DATA UPDATE")
    print(f"Output directory: {ROOT}")
    print(f"Crypto completed through: {completed_through.isoformat()}")
    print("=" * 60, flush=True)

    crypto_results = {}
    for ticker, filename in TICKERS.items():
        if ticker.split("-", maxsplit=1)[0] in CRYPTO_ASSETS:
            result = download_crypto_ticker(
                ticker,
                filename,
                completed_through,
            )
            crypto_results[result["asset"]] = result
        else:
            download_ticker(ticker, filename)

    write_validation_report({
        "completed_through": completed_through.isoformat(),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "assets": crypto_results,
    })

    print("\nFinal output files:", flush=True)

    for filename in TICKERS.values():
        path = ROOT / filename

        if not path.is_file() or path.stat().st_size == 0:
            raise RuntimeError(f"Required output missing: {path}")

        print(f"{path}: {path.stat().st_size:,} bytes")

    print("\nMarket data update complete.", flush=True)


if __name__ == "__main__":
    main()